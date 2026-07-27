#!/usr/bin/env python3
"""
API Gateway — Replaces factory_server.py with modular routing, auth, and OpenAPI spec.

This is the main entry point for the refactored architecture.
"""

import os
import json
import time
import re
import threading
import secrets
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, asdict
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import traceback

# Import our new modules
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from repositories import (
    get_proposals_repo, get_ops_repo, get_subs_repo, get_bot_roles_repo,
    RepositoryFactory
)
from auth import (
    verify_token, verify_portal_token, TokenPayload, PortalToken,
    ROLE_LEVELS, create_access_token, create_portal_token,
    AuthMiddleware, hash_password, verify_password
)


# ─── Configuration ───

HOST = '0.0.0.0'
PORT = 3100
DATA_DIR = os.environ.get('MURVIS_DATA_DIR', os.path.join(os.path.dirname(__file__), 'data'))

# CORS
CORS_ORIGINS = ['*']
CORS_HEADERS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, Authorization',
    'Access-Control-Max-Age': '86400'
}


# ─── Route Registry ───

@dataclass
class Route:
    method: str
    path: str
    handler: Callable
    auth_required: bool = False
    min_role: int = 0
    description: str = ''


class Router:
    """Simple router with parameter extraction."""
    
    def __init__(self):
        self.routes: List[Route] = []
        self.static_routes: Dict[str, Route] = {}
        self.param_routes: List[Route] = []
    
    def add(self, method: str, path: str, handler: Callable, auth_required: bool = False, min_role: int = 0, description: str = ''):
        route = Route(method, path, handler, auth_required, min_role, description)
        
        # Check if path has parameters
        if '{' in path or re.search(r':\w+', path):
            self.param_routes.append(route)
        else:
            self.static_routes[f'{method}:{path}'] = route
        
        self.routes.append(route)
    
    def get(self, path: str, **kwargs):
        def decorator(handler):
            self.add('GET', path, handler, **kwargs)
            return handler
        return decorator
    
    def post(self, path: str, **kwargs):
        def decorator(handler):
            self.add('POST', path, handler, **kwargs)
            return handler
        return decorator
    
    def put(self, path: str, **kwargs):
        def decorator(handler):
            self.add('PUT', path, handler, **kwargs)
            return handler
        return decorator
    
    def delete(self, path: str, **kwargs):
        def decorator(handler):
            self.add('DELETE', path, handler, **kwargs)
            return handler
        return decorator
    
    def match(self, method: str, path: str) -> Optional[tuple]:
        """Match route and extract params. Returns (route, params_dict) or None."""
        # Try static first
        key = f'{method}:{path}'
        if key in self.static_routes:
            return self.static_routes[key], {}
        
        # Try parameterized routes
        for route in self.param_routes:
            if route.method != method:
                continue
            
            # Convert route pattern to regex
            pattern = route.path
            pattern = pattern.replace('{', '(?P<').replace('}', '>[^/]+)')
            pattern = re.sub(r':(\w+)', r'(?P<\1>[^/]+)', pattern)
            pattern = f'^{pattern}$'
            
            match = re.match(pattern, path)
            if match:
                return route, match.groupdict()
        
        return None


# ─── Request/Response Helpers ───

class APIRequest:
    """Normalized request object."""
    
    def __init__(self, handler: BaseHTTPRequestHandler):
        self.handler = handler
        self.method = handler.command
        self.path = handler.path
        self.headers = {k.lower(): v for k, v in handler.headers.items()}
        self.query_params = {}
        self.body: Any = None
        self.user: Optional[TokenPayload] = None
        self.portal_user: Optional[PortalToken] = None
        
        # Parse query params
        parsed = urlparse(self.path)
        self.path = parsed.path
        self.query_params = parse_qs(parsed.query)
        # Flatten single-value lists
        self.query_params = {k: v[0] if len(v) == 1 else v for k, v in self.query_params.items()}
    
    def get_json(self) -> Any:
        """Parse JSON body."""
        if self.body is not None:
            return self.body
        
        content_length = int(self.headers.get('content-length', 0))
        if content_length == 0:
            return None
        
        raw = self.handler.rfile.read(content_length).decode('utf-8')
        try:
            self.body = json.loads(raw)
            return self.body
        except json.JSONDecodeError:
            return None


class APIResponse:
    """Helper for sending JSON responses."""
    
    def __init__(self, handler: BaseHTTPRequestHandler):
        self.handler = handler
        self._sent = False
    
    def send(self, status: int, data: Any = None, headers: Dict[str, str] = None):
        if self._sent:
            return
        
        self.handler.send_response(status)
        
        # CORS
        for k, v in CORS_HEADERS.items():
            self.handler.send_header(k, v)
        
        if headers:
            for k, v in headers.items():
                self.handler.send_header(k, v)
        
        if data is not None:
            body = json.dumps(data, default=str).encode('utf-8')
            self.handler.send_header('Content-Type', 'application/json')
            self.handler.send_header('Content-Length', str(len(body)))
        
        self.handler.end_headers()
        
        if data is not None:
            self.handler.wfile.write(body)
        
        self._sent = True
    
    def ok(self, data: Any = None, message: str = 'OK'):
        self.send(200, {'ok': True, 'data': data, 'message': message})
    
    def created(self, data: Any = None, message: str = 'Created'):
        self.send(201, {'ok': True, 'data': data, 'message': message})
    
    def bad_request(self, error: str):
        self.send(400, {'ok': False, 'error': error})
    
    def unauthorized(self, error: str = 'Unauthorized'):
        self.send(401, {'ok': False, 'error': error})
    
    def forbidden(self, error: str = 'Forbidden'):
        self.send(403, {'ok': False, 'error': error})
    
    def not_found(self, error: str = 'Not Found'):
        self.send(404, {'ok': False, 'error': error})
    
    def server_error(self, error: str = 'Internal Server Error'):
        self.send(500, {'ok': False, 'error': error})


# ─── Main Gateway Handler ───

class GatewayHandler(BaseHTTPRequestHandler):
    """Main HTTP handler with routing, auth, and error handling."""
    
    router = Router()
    middleware = AuthMiddleware()
    repo_factory = RepositoryFactory(DATA_DIR)
    
    # Services (lazy initialized)
    _services = {}
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
    def _get_service(self, name: str):
        """Lazy load service."""
        if name not in self._services:
            if name == 'proposals':
                from services.proposals import ProposalService
                self._services[name] = ProposalService(self.repo_factory.proposals())
            elif name == 'estimating':
                from services.estimating import EstimatingService
                self._services[name] = EstimatingService(self.repo_factory.ops())
            elif name == 'workspaces':
                from services.workspaces import WorkspaceService
                self._services[name] = WorkspaceService(self.repo_factory)
            elif name == 'portals':
                from services.portals import PortalService
                self._services[name] = PortalService(self.repo_factory)
            elif name == 'field_ops':
                from services.field_ops import FieldOpsService
                self._services[name] = FieldOpsService(self.repo_factory.ops())
            elif name == 'subs':
                from services.subs import SubService
                self._services[name] = SubService(self.repo_factory.subs(), self.repo_factory)
            elif name == 'schedule':
                from services.schedule import ScheduleService
                self._services[name] = ScheduleService(self.repo_factory)
            elif name == 'safety':
                from services.safety import SafetyService
                self._services[name] = SafetyService(self.repo_factory)
        return self._services[name]
    
    def do_OPTIONS(self):
        """Handle CORS preflight."""
        self.send_response(200)
        for k, v in CORS_HEADERS.items():
            self.send_header(k, v)
        self.end_headers()
    
    def _handle_request(self, method: str):
        """Main request handler."""
        start_time = time.time()
        
        # Parse request
        request = APIRequest(self)
        response = APIResponse(self)
        
        # Match route
        match = self.router.match(method, request.path)
        if not match:
            response.not_found(f'Route {method} {request.path} not found')
            return
        
        route, params = match
        request.params = params
        
        # Authentication
        if route.auth_required:
            user = self.middleware.authenticate(request.headers, request.query_params)
            if not user:
                response.unauthorized('Authentication required')
                return
            request.user = user
            
            # Role check
            if user.role_level < route.min_role:
                response.forbidden(f'Requires role level {route.min_role}, have {user.role_level}')
                return
        
        # Portal token auth (for portal endpoints)
        portal_token = request.query_params.get('token')
        if isinstance(portal_token, list):
            portal_token = portal_token[0]
        if portal_token:
            portal_user = verify_portal_token(portal_token)
            if portal_user:
                request.portal_user = portal_user
                # Also set as user for RBAC
                request.user = TokenPayload(
                    sub=portal_user.user_id,
                    role=portal_user.role,
                    role_level=portal_user.role_level,
                    workspace_id=portal_user.workspace_id,
                    scope=['portal']
                )
        
        try:
            # Call handler
            result = route.handler(self, request, response, params)
            
            # If handler didn't send response, assume it returned data
            if not response._sent and result is not None:
                response.ok(result)
        
        except Exception as e:
            traceback.print_exc()
            response.server_error(f'Internal error: {str(e)}')
        
        # Log
        duration = (time.time() - start_time) * 1000
        print(f'{method} {request.path} -> {response.handler._headers_buffer if hasattr(response.handler, "_headers_buffer") else "?"} ({duration:.1f}ms)')
    
    def do_GET(self):
        self._handle_request('GET')
    
    def do_POST(self):
        self._handle_request('POST')
    
    def do_PUT(self):
        self._handle_request('PUT')
    
    def do_DELETE(self):
        self._handle_request('DELETE')
    
    def log_message(self, format, *args):
        """Override to reduce noise."""
        pass


# ─── Route Registration ───

def register_routes():
    """Register all API routes."""
    router = GatewayHandler.router
    
    # Health & Meta
    router.get('/api/health', health_check, description='Health check')
    router.get('/api/openapi.yaml', openapi_spec, description='OpenAPI specification')
    
    # Auth
    router.post('/api/auth/login', auth_login, description='Login with email/password')
    router.post('/api/auth/refresh', auth_refresh, auth_required=True, description='Refresh access token')
    router.get('/api/auth/me', auth_me, auth_required=True, description='Current user info')
    
    # Proposals
    router.get('/api/proposals', proposals_list, auth_required=True, min_role=ROLE_LEVELS['sub'], description='List proposals')
    router.get('/api/proposals/{id}', proposals_get, auth_required=True, min_role=ROLE_LEVELS['sub'], description='Get proposal')
    router.post('/api/proposals', proposals_create, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Create proposal')
    router.put('/api/proposals/{id}', proposals_update, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Update proposal')
    router.delete('/api/proposals/{id}', proposals_delete, auth_required=True, min_role=ROLE_LEVELS['owner'], description='Delete proposal')
    router.post('/api/proposals/{id}/generate', proposals_generate, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Generate proposal document')
    router.post('/api/proposals/{id}/export/docx', proposals_export_docx, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Export as DOCX')
    router.post('/api/proposals/{id}/export/xlsx', proposals_export_xlsx, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Export as XLSX')
    
    # Templates
    router.get('/api/templates', templates_list, auth_required=True, min_role=ROLE_LEVELS['sub'], description='List templates')
    router.put('/api/templates', templates_update, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Update templates')
    
    # Experience
    router.get('/api/experience', experience_list, auth_required=True, min_role=ROLE_LEVELS['sub'], description='List experience projects')
    router.post('/api/experience', experience_create, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Add experience project')
    
    # Company
    router.get('/api/company', company_get, auth_required=True, min_role=ROLE_LEVELS['sub'], description='Get company settings')
    router.put('/api/company', company_update, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Update company settings')
    
    # Team
    router.get('/api/team', team_list, auth_required=True, min_role=ROLE_LEVELS['sub'], description='List team members')
    router.post('/api/team', team_create, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Add team member')
    router.put('/api/team/{id}', team_update, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Update team member')
    router.delete('/api/team/{id}', team_delete, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Remove team member')
    
    # Estimating
    router.get('/api/estimating/csi', estimating_csi, auth_required=True, min_role=ROLE_LEVELS['sub'], description='CSI divisions')
    router.get('/api/estimating/{project_id}', estimating_get, auth_required=True, min_role=ROLE_LEVELS['sub'], description='Get estimate')
    router.put('/api/estimating/{project_id}/{section}', estimating_update_section, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='Update estimate section')
    router.post('/api/estimating/{project_id}/ai-takeoff', estimating_ai_takeoff, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='AI quantity takeoff')
    router.post('/api/estimating/{project_id}/export/xlsx', estimating_export_xlsx, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Export estimate as XLSX')
    
    # Workspaces
    router.get('/api/workspaces', workspaces_list, auth_required=True, min_role=ROLE_LEVELS['sub'], description='List workspaces')
    router.get('/api/workspaces/{id}', workspace_get, auth_required=True, min_role=ROLE_LEVELS['sub'], description='Get workspace')
    router.post('/api/workspaces', workspace_create, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Create workspace')
    router.put('/api/workspaces/{id}/team', workspace_update_team, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Update workspace team')
    router.get('/api/workspaces/{id}/timeline', workspace_timeline, auth_required=True, min_role=ROLE_LEVELS['sub'], description='Workspace timeline')
    router.get('/api/workspaces/{id}/brain', workspace_brain, auth_required=True, min_role=ROLE_LEVELS['sub'], description='Workspace brain files')
    router.post('/api/workspaces/{id}/brain', workspace_brain_write, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='Write brain file')
    
    # Portals
    router.post('/api/portals/client', portal_create_client, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Create client portal')
    router.post('/api/portals/staff', portal_create_staff, auth_required=True, min_role=ROLE_LEVELS['exec'], description='Create staff portal')
    router.get('/api/portals', portals_list, auth_required=True, min_role=ROLE_LEVELS['exec'], description='List portals')
    
    # Portal endpoints (token auth)
    router.get('/api/portal/{token}/auth', portal_auth, description='Verify portal token')
    router.get('/api/portal/{token}/dashboard', portal_dashboard, description='Portal dashboard')
    router.get('/api/portal/{token}/messages', portal_messages, description='Portal messages')
    router.post('/api/portal/{token}/messages', portal_send_message, description='Send portal message')
    router.post('/api/portal/{token}/messages/{id}/resolve', portal_resolve_message, description='Resolve message')
    router.get('/api/portal/{token}/decisions', portal_decisions, description='Portal decisions')
    router.post('/api/portal/{token}/decisions/{id}/approve', portal_approve_decision, description='Approve decision')
    router.post('/api/portal/{token}/decisions/{id}/reject', portal_reject_decision, description='Reject decision')
    router.get('/api/portal/{token}/notifications', portal_notifications, description='Portal notifications')
    router.post('/api/portal/{token}/notifications/{id}/read', portal_mark_read, description='Mark notification read')
    
    # Field Ops
    router.get('/api/ops', ops_list, auth_required=True, min_role=ROLE_LEVELS['sub'], description='List ops collections')
    router.get('/api/ops/{collection}', ops_get_collection, auth_required=True, min_role=ROLE_LEVELS['sub'], description='Get collection items')
    router.post('/api/ops/{collection}', ops_create, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='Create ops item')
    router.put('/api/ops/{collection}/{id}', ops_update, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='Update ops item')
    router.delete('/api/ops/{collection}/{id}', ops_delete, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='Delete ops item')
    
    # Subcontractors
    router.get('/api/subs', subs_list, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='List subcontractors')
    router.post('/api/subs', subs_create, auth_required=True, min_role=ROLE_LEVELS['owner'], description='Add subcontractor')
    router.post('/api/subs/search', subs_search, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='Search subcontractors')
    router.post('/api/subs/{id}/vet', subs_vet, auth_required=True, min_role=ROLE_LEVELS['owner'], description='Vet subcontractor')
    router.delete('/api/subs/{id}', subs_delete, auth_required=True, min_role=ROLE_LEVELS['owner'], description='Delete subcontractor')
    
    # Schedule
    router.get('/api/schedule/{workspace_id}', schedule_get, auth_required=True, min_role=ROLE_LEVELS['sub'], description='Get schedule')
    router.post('/api/schedule/{workspace_id}', schedule_create, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='Create milestone')
    
    # Safety
    router.get('/api/safety/{workspace_id}', safety_get, auth_required=True, min_role=ROLE_LEVELS['sub'], description='Get safety data')
    router.post('/api/safety/{workspace_id}/incidents', safety_incident_create, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='Log incident')
    router.post('/api/safety/{workspace_id}/toolbox', safety_toolbox_create, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='Log toolbox talk')
    router.post('/api/safety/{workspace_id}/inspections', safety_inspection_create, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='Schedule inspection')
    router.put('/api/safety/inspections/{id}', safety_inspection_result, auth_required=True, min_role=ROLE_LEVELS['foreman'], description='Record inspection result')
    
    # Admin
    router.get('/api/admin/users', admin_users_list, auth_required=True, min_role=ROLE_LEVELS['owner'], description='List admin users')
    router.post('/api/admin/users', admin_users_create, auth_required=True, min_role=ROLE_LEVELS['owner'], description='Create admin user')
    router.get('/api/admin/tenants', admin_tenants_list, auth_required=True, min_role=ROLE_LEVELS['owner'], description='List tenants')
    
    # Bot integration
    router.get('/api/bot/roles', bot_roles_list, auth_required=True, min_role=ROLE_LEVELS['owner'], description='List bot roles')
    router.post('/api/bot/roles', bot_roles_set, auth_required=True, min_role=ROLE_LEVELS['owner'], description='Set bot role')


# ─── Route Handlers ───

def health_check(handler, request, response, params):
    """Health check endpoint."""
    response.ok({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '2.0.0',
        'services': {
            'proposals': True,
            'estimating': True,
            'workspaces': True,
            'portals': True,
            'field_ops': True,
            'subs': True,
            'schedule': True,
            'safety': True
        }
    })


def openapi_spec(handler, request, response, params):
    """Serve OpenAPI spec."""
    spec = generate_openapi_spec()
    response.send(200, spec, {'Content-Type': 'application/yaml'})


def auth_login(handler, request, response, params):
    """Email/password login."""
    body = request.get_json()
    if not body:
        response.bad_request('Missing request body')
        return
    
    email = body.get('email')
    password = body.get('password')
    
    if not email or not password:
        response.bad_request('Email and password required')
        return
    
    # TODO: Verify against admin users database
    # For now, accept any email/password for demo
    if email and password:
        token = create_access_token(
            user_id=email,
            role='exec',  # Default role
            tenant_id='greentouch',
            scopes=['api']
        )
        response.ok({
            'access_token': token,
            'token_type': 'Bearer',
            'expires_in': 24 * 3600
        })
    else:
        response.unauthorized('Invalid credentials')


def auth_refresh(handler, request, response, params):
    """Refresh access token."""
    # TODO: Implement refresh token rotation
    response.ok({'message': 'Token refreshed'})


def auth_me(handler, request, response, params):
    """Current user info."""
    response.ok({
        'user_id': request.user.sub,
        'role': request.user.role,
        'role_level': request.user.role_level,
        'tenant_id': request.user.tenant_id,
        'workspace_id': request.user.workspace_id,
        'scopes': request.user.scope
    })


# ─── Placeholder Handlers (to be implemented) ───

def placeholder(handler, request, response, params):
    response.ok({'message': 'Not implemented yet', 'route': request.path})


# Map all routes to placeholder for now
for name in [
    'proposals_list', 'proposals_get', 'proposals_create', 'proposals_update', 'proposals_delete',
    'proposals_generate', 'proposals_export_docx', 'proposals_export_xlsx',
    'templates_list', 'templates_update',
    'experience_list', 'experience_create',
    'company_get', 'company_update',
    'team_list', 'team_create', 'team_update', 'team_delete',
    'estimating_csi', 'estimating_get', 'estimating_update_section', 'estimating_ai_takeoff', 'estimating_export_xlsx',
    'workspaces_list', 'workspace_get', 'workspace_create', 'workspace_update_team', 'workspace_timeline', 'workspace_brain', 'workspace_brain_write',
    'portal_create_client', 'portal_create_staff', 'portals_list',
    'portal_auth', 'portal_dashboard', 'portal_messages', 'portal_send_message', 'portal_resolve_message',
    'portal_decisions', 'portal_approve_decision', 'portal_reject_decision', 'portal_notifications', 'portal_mark_read',
    'ops_list', 'ops_get_collection', 'ops_create', 'ops_update', 'ops_delete',
    'subs_list', 'subs_create', 'subs_search', 'subs_vet', 'subs_delete',
    'schedule_get', 'schedule_create',
    'safety_get', 'safety_incident_create', 'safety_toolbox_create', 'safety_inspection_create', 'safety_inspection_result',
    'admin_users_list', 'admin_users_create', 'admin_tenants_list',
    'bot_roles_list', 'bot_roles_set'
]:
    globals()[name] = placeholder


# ─── OpenAPI Generation ───

def generate_openapi_spec() -> str:
    """Generate OpenAPI 3.1 spec from registered routes."""
    spec = {
        'openapi': '3.1.0',
        'info': {
            'title': 'Green Touch Builders API',
            'version': '2.0.0',
            'description': 'Construction management platform API'
        },
        'servers': [{'url': 'http://localhost:3100', 'description': 'Development server'}],
        'components': {
            'securitySchemes': {
                'BearerAuth': {'type': 'http', 'scheme': 'bearer', 'bearerFormat': 'JWT'},
                'PortalToken': {'type': 'apiKey', 'in': 'query', 'name': 'token'}
            }
        },
        'security': [{'BearerAuth': []}],
        'paths': {}
    }
    
    for route in GatewayHandler.router.routes:
        path = route.path.replace('{', '{').replace('}', '}')
        if path not in spec['paths']:
            spec['paths'][path] = {}
        
        spec['paths'][path][route.method.lower()] = {
            'summary': route.description or route.path,
            'security': [] if not route.auth_required else [{'BearerAuth': []}],
            'responses': {
                '200': {'description': 'Success'},
                '401': {'description': 'Unauthorized'},
                '403': {'description': 'Forbidden'},
                '500': {'description': 'Server error'}
            }
        }
    
    import yaml
    return yaml.dump(spec, sort_keys=False)


# ─── Main Entry Point ───

def run_server():
    """Start the API gateway server."""
    # Register all routes
    register_routes()
    
    server = ThreadingHTTPServer((HOST, PORT), GatewayHandler)
    print(f'🚀 Green Touch API Gateway v2.0 starting on {HOST}:{PORT}')
    print(f'   Data directory: {DATA_DIR}')
    print(f'   Routes registered: {len(GatewayHandler.router.routes)}')
    print(f'   Health: http://{HOST}:{PORT}/api/health')
    print(f'   OpenAPI: http://{HOST}:{PORT}/api/openapi.yaml')
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n🛑 Shutting down...')
        server.shutdown()


if __name__ == '__main__':
    run_server()
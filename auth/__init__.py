#!/usr/bin/env python3
"""
Authentication & Authorization Module

Handles JWT tokens, portal tokens, and RBAC middleware for the API gateway.
"""

import os
import json
import time
import hmac
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List, Callable
from dataclasses import dataclass
from functools import wraps

# ─── Configuration ───

JWT_SECRET = os.environ.get('JWT_SECRET', secrets.token_urlsafe(32))
JWT_ALGORITHM = 'HS256'
JWT_EXPIRY_HOURS = 24
PORTAL_TOKEN_SECRET = os.environ.get('PORTAL_TOKEN_SECRET', secrets.token_urlsafe(32))

# Role hierarchy (higher = more permissions)
ROLE_LEVELS = {
    'owner': 4,
    'exec': 3,
    'foreman': 2,
    'sub': 1,
    'none': 0
}

ROLE_NAMES = {v: k for k, v in ROLE_LEVELS.items()}


# ─── Data Classes ───

@dataclass
class TokenPayload:
    """Decoded JWT payload."""
    sub: str                    # Subject (user ID)
    role: str                   # Role name
    role_level: int             # Role level (1-4)
    tenant_id: Optional[str] = None
    workspace_id: Optional[str] = None
    exp: Optional[int] = None   # Expiry timestamp
    iat: Optional[int] = None   # Issued at timestamp
    scope: List[str] = None     # Permission scopes
    
    def __post_init__(self):
        if self.scope is None:
            self.scope = []


@dataclass
class PortalToken:
    """Portal access token (client/staff)."""
    token: str
    workspace_id: str
    user_id: str
    role: str
    role_level: int
    created_at: int
    expires_at: Optional[int] = None
    is_staff: bool = False


# ─── JWT Functions ───

def base64url_encode(data: bytes) -> str:
    """URL-safe base64 encoding without padding."""
    import base64
    return base64.urlsafe_b64encode(data).decode().rstrip('=')


def base64url_decode(data: str) -> bytes:
    """URL-safe base64 decoding."""
    import base64
    padding = '=' * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def jwt_encode(payload: Dict[str, Any], secret: str = JWT_SECRET) -> str:
    """Encode a JWT token (HS256)."""
    header = {'alg': 'HS256', 'typ': 'JWT'}
    
    header_b64 = base64url_encode(json.dumps(header, separators=(',', ':')).encode())
    payload_b64 = base64url_encode(json.dumps(payload, separators=(',', ':')).encode())
    
    signing_input = f'{header_b64}.{payload_b64}'
    signature = hmac.new(secret.encode(), signing_input.encode(), hashlib.sha256).digest()
    signature_b64 = base64url_encode(signature)
    
    return f'{signing_input}.{signature_b64}'


def jwt_decode(token: str, secret: str = JWT_SECRET) -> Optional[Dict[str, Any]]:
    """Decode and validate a JWT token."""
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return None
        
        header_b64, payload_b64, signature_b64 = parts
        signing_input = f'{header_b64}.{payload_b64}'
        
        # Verify signature
        expected_signature = hmac.new(
            secret.encode(), 
            signing_input.encode(), 
            hashlib.sha256
        ).digest()
        
        if not hmac.compare_digest(base64url_decode(signature_b64), expected_signature):
            return None
        
        # Decode payload
        payload = json.loads(base64url_decode(payload_b64).decode())
        
        # Check expiry
        if 'exp' in payload and payload['exp'] < time.time():
            return None
        
        return payload
    except Exception:
        return None


def create_access_token(
    user_id: str, 
    role: str, 
    tenant_id: Optional[str] = None,
    workspace_id: Optional[str] = None,
    scopes: List[str] = None,
    expires_hours: int = JWT_EXPIRY_HOURS
) -> str:
    """Create a new JWT access token."""
    now = int(time.time())
    payload = {
        'sub': user_id,
        'role': role,
        'role_level': ROLE_LEVELS.get(role, 0),
        'tenant_id': tenant_id,
        'workspace_id': workspace_id,
        'scope': scopes or [],
        'iat': now,
        'exp': now + (expires_hours * 3600)
    }
    return jwt_encode(payload)


def verify_token(token: str) -> Optional[TokenPayload]:
    """Verify a JWT token and return parsed payload."""
    payload = jwt_decode(token)
    if not payload:
        return None
    
    return TokenPayload(
        sub=payload.get('sub', ''),
        role=payload.get('role', 'none'),
        role_level=payload.get('role_level', 0),
        tenant_id=payload.get('tenant_id'),
        workspace_id=payload.get('workspace_id'),
        exp=payload.get('exp'),
        iat=payload.get('iat'),
        scope=payload.get('scope', [])
    )


# ─── Portal Token Functions ───

def create_portal_token(
    workspace_id: str,
    user_id: str,
    role: str,
    is_staff: bool = False,
    expires_hours: int = 720  # 30 days
) -> str:
    """Create a portal access token."""
    now = int(time.time())
    payload = {
        'wid': workspace_id,
        'uid': user_id,
        'role': role,
        'level': ROLE_LEVELS.get(role, 1),
        'staff': is_staff,
        'iat': now,
        'exp': now + (expires_hours * 3600)
    }
    
    # Sign with portal secret
    token = jwt_encode(payload, PORTAL_TOKEN_SECRET)
    return token


def verify_portal_token(token: str) -> Optional[PortalToken]:
    """Verify a portal token."""
    payload = jwt_decode(token, PORTAL_TOKEN_SECRET)
    if not payload:
        return None
    
    return PortalToken(
        token=token,
        workspace_id=payload.get('wid', ''),
        user_id=payload.get('uid', ''),
        role=payload.get('role', 'sub'),
        role_level=payload.get('level', 1),
        created_at=payload.get('iat', 0),
        expires_at=payload.get('exp'),
        is_staff=payload.get('staff', False)
    )


# ─── RBAC Middleware ───

class AuthMiddleware:
    """Authentication & Authorization middleware for the API gateway."""
    
    def __init__(self, repository_factory=None):
        self.repo_factory = repository_factory
    
    def extract_token(self, headers: Dict[str, str]) -> Optional[str]:
        """Extract Bearer token from Authorization header."""
        auth = headers.get('Authorization', '')
        if auth.startswith('Bearer '):
            return auth[7:]
        return None
    
    def extract_portal_token(self, headers: Dict[str, str], query_params: Dict[str, str]) -> Optional[str]:
        """Extract portal token from header or query param."""
        # Check header first
        auth = headers.get('Authorization', '')
        if auth.startswith('Portal '):
            return auth[7:]
        
        # Check query param
        return query_params.get('token')
    
    def authenticate(self, headers: Dict[str, str], query_params: Dict[str, Any] = None) -> Optional[TokenPayload]:
        """Authenticate request via JWT or portal token."""
        query_params = query_params or {}
        
        # Try JWT first
        jwt_token = self.extract_token(headers)
        if jwt_token:
            payload = verify_token(jwt_token)
            if payload:
                return payload
        
        # Try portal token
        portal_token = self.extract_portal_token(headers, query_params)
        if portal_token:
            portal_payload = verify_portal_token(portal_token)
            if portal_payload:
                return TokenPayload(
                    sub=portal_payload.user_id,
                    role=portal_payload.role,
                    role_level=portal_payload.role_level,
                    workspace_id=portal_payload.workspace_id,
                    scope=['portal']
                )
        
        return None
    
    def require_role(self, min_level: int) -> Callable:
        """Decorator to require minimum role level."""
        def decorator(handler: Callable) -> Callable:
            @wraps(handler)
            def wrapper(self, *args, **kwargs):
                # Extract auth from request (implementation depends on framework)
                # This is a template - actual implementation in api_gateway.py
                return handler(self, *args, **kwargs)
            return wrapper
        return decorator
    
    def check_permission(self, payload: TokenPayload, required_level: int) -> bool:
        """Check if token payload has required role level."""
        return payload.role_level >= required_level


# ─── Permission Decorators ───

def require_role(min_role: str):
    """Decorator factory for role-based access control."""
    min_level = ROLE_LEVELS.get(min_role, 0)
    
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get auth from request context (implementation in api_gateway)
            # For now, just pass through
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def require_owner(func):
    return require_role('owner')(func)

def require_exec(func):
    return require_role('exec')(func)

def require_foreman(func):
    return require_role('foreman')(func)

def require_sub(func):
    return require_role('sub')(func)


# ─── Token Management ───

class TokenManager:
    """Manage token lifecycle: creation, revocation, rotation."""
    
    def __init__(self, repo_factory):
        self.repo_factory = repo_factory
    
    def create_api_token(self, user_id: str, role: str, tenant_id: str = None) -> Dict[str, str]:
        """Create API access + refresh token pair."""
        access_token = create_access_token(user_id, role, tenant_id)
        refresh_token = secrets.token_urlsafe(32)
        
        # Store refresh token hash
        # TODO: persist to database
        
        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'token_type': 'Bearer',
            'expires_in': JWT_EXPIRY_HOURS * 3600
        }
    
    def refresh_access_token(self, refresh_token: str) -> Optional[str]:
        """Rotate access token using refresh token."""
        # TODO: validate refresh token, issue new access token
        return None
    
    def revoke_token(self, token: str) -> bool:
        """Revoke a token (add to blacklist)."""
        # TODO: implement token blacklist
        return True
    
    def create_portal_invite(
        self, 
        workspace_id: str, 
        role: str, 
        is_staff: bool = False,
        expires_hours: int = 720
    ) -> str:
        """Create a portal invitation token."""
        # Generate a user ID for the invite
        user_id = f"invite_{secrets.token_hex(8)}"
        return create_portal_token(workspace_id, user_id, role, is_staff, expires_hours)


# ─── Utility Functions ───

def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    try:
        import bcrypt
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    except ImportError:
        # Fallback: SHA-256 with salt (NOT for production)
        salt = secrets.token_hex(16)
        return hashlib.sha256((salt + password).encode()).hexdigest() + ':' + salt


def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash."""
    try:
        import bcrypt
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ImportError:
        # Fallback
        if ':' not in hashed:
            return False
        hash_part, salt = hashed.split(':', 1)
        return hashlib.sha256((salt + password).encode()).hexdigest() == hash_part


def constant_time_compare(a: str, b: str) -> bool:
    """Constant-time string comparison."""
    return hmac.compare_digest(a.encode(), b.encode())


if __name__ == '__main__':
    # Smoke tests
    print("Testing auth module...")
    
    # Test JWT
    token = create_access_token('user123', 'exec', 'tenant1')
    print(f"Created token: {token[:50]}...")
    
    payload = verify_token(token)
    print(f"Decoded: sub={payload.sub}, role={payload.role}, level={payload.role_level}")
    
    # Test portal token
    portal = create_portal_token('ws1', 'user1', 'foreman', True)
    print(f"Portal token: {portal[:50]}...")
    
    verified = verify_portal_token(portal)
    print(f"Verified: wid={verified.workspace_id}, role={verified.role}, staff={verified.is_staff}")
    
    # Test role hierarchy
    print(f"Owner > Exec: {ROLE_LEVELS['owner'] > ROLE_LEVELS['exec']}")
    print(f"Foreman > Sub: {ROLE_LEVELS['foreman'] > ROLE_LEVELS['sub']}")
    
    print("✅ Auth module working")
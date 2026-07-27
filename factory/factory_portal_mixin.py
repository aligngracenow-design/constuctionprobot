"""Domain mixin for FactoryHandler."""
import os, json, time, secrets, re
import urllib.request, urllib.parse


class PortalMixin:
    def _portal_dir(self, wid):
        d = os.path.join(PROJECTS_DIR, wid, 'portal')
        os.makedirs(d, exist_ok=True)
        return d
    def _portal_read(self, wid, fname, default=None):
        f = os.path.join(self._portal_dir(wid), fname)
        if not os.path.exists(f):
            return default if default is not None else []
        with open(f) as fh:
            return json.load(fh)
    def _portal_write(self, wid, fname, data):
        f = os.path.join(self._portal_dir(wid), fname)
        with open(f, 'w') as fh:
            json.dump(data, fh, indent=2)
    def _portal_add_activity(self, wid, text, type='info'):
        acts = self._portal_read(wid, 'activity.json', [])
        acts.insert(0, {'type': type, 'text': text, 'time': time.strftime('%Y-%m-%d %H:%M')})
        if len(acts) > 50:
            acts = acts[:50]
        self._portal_write(wid, 'activity.json', acts)
    def _portal_add_notification(self, wid, user_name, ntype, text, source_id=''):
        """Create a notification for a specific user (by name)."""
        notifs = self._portal_read(wid, 'notifications.json', [])
        notif = {
            'id': secrets.token_hex(6),
            'user': user_name,
            'type': ntype,
            'text': text,
            'read': False,
            'timestamp': time.strftime('%Y-%m-%d %H:%M'),
            'sourceId': source_id,
        }
        notifs.insert(0, notif)
        if len(notifs) > 200:
            notifs = notifs[:200]
        self._portal_write(wid, 'notifications.json', notifs)
        return notif
    def _portal_get_notifications(self, wid, user_name):
        """Get notifications for a user (by name). Unread first, then by time."""
        notifs = self._portal_read(wid, 'notifications.json', [])
        return [n for n in notifs if n.get('user') == user_name]
    def _portal_mark_notification_read(self, wid, notif_id):
        """Mark a single notification as read."""
        notifs = self._portal_read(wid, 'notifications.json', [])
        for n in notifs:
            if n.get('id') == notif_id:
                n['read'] = True
                break
        self._portal_write(wid, 'notifications.json', notifs)
    def _portal_find_by_token(self, token):
        """Scan all workspaces for a matching portal token (client or staff).
        Returns (wid, user, role) where role is 'client' or 'staff', or (None, None, None)."""
        if not os.path.isdir(PROJECTS_DIR):
            return None, None, None
        for name in os.listdir(PROJECTS_DIR):
            # Check client token
            cf = os.path.join(PROJECTS_DIR, name, 'portal', 'client.json')
            if os.path.exists(cf):
                try:
                    with open(cf) as f:
                        client = json.load(f)
                    if client.get('token') == token:
                        return name, client, 'client'
                except Exception:
                    pass
            # Check staff tokens
            sf = os.path.join(PROJECTS_DIR, name, 'portal', 'staff.json')
            if os.path.exists(sf):
                try:
                    with open(sf) as f:
                        staff = json.load(f)
                    for s in staff:
                        if s.get('token') == token:
                            return name, s, 'staff'
                except Exception:
                    pass
        return None, None, None
    def handle_invite_client(self):
        """Generate a portal token for a client (admin side)."""
        # Rate limit: 10 invites per minute per IP
        allowed, remaining = self._check_rate_limit(self._get_client_ip())
        if not allowed:
            self.send_json({'ok': False, 'error': 'Rate limit exceeded. Try again in 60s'}, 429)
            return
        
        try:
            wid = self.path.split('/')[3]
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            name = self._sanitize_input(body.get('name', ''), max_len=100)
            email = self._sanitize_input(body.get('email', ''), max_len=200)
            if not name:
                self.send_json({'ok': False, 'error': 'Client name required'}, 400)
                return
            # Validate workspace exists
            if not os.path.isdir(os.path.join(PROJECTS_DIR, wid)):
                self.send_json({'ok': False, 'error': 'Workspace not found'}, 404)
                return
            token = secrets.token_urlsafe(32)
            client = {'token': token, 'name': name, 'email': email, 'created': time.strftime('%Y-%m-%d')}
            self._portal_write(wid, 'client.json', client)
            self._portal_add_activity(wid, f'Client portal created for {name}', 'system')
            self.send_json({'ok': True, 'token': token, 'portalUrl': f'/portal.html?token={token}',
                            'client': client})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)
    def handle_invite_staff(self):
        """Generate a portal token for a staff member (admin side)."""
        # Rate limit: 10 invites per minute per IP
        allowed, remaining = self._check_rate_limit(self._get_client_ip())
        if not allowed:
            self.send_json({'ok': False, 'error': 'Rate limit exceeded. Try again in 60s'}, 429)
            return
        
        try:
            wid = self.path.split('/')[3]
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            role_id = self._sanitize_input(body.get('roleId', ''), max_len=50)
            name = self._sanitize_input(body.get('name', ''), max_len=100)
            email = self._sanitize_input(body.get('email', ''), max_len=200)
            if not name or not role_id:
                self.send_json({'ok': False, 'error': 'roleId and name required'}, 400)
                return
            # Validate workspace exists
            if not os.path.isdir(os.path.join(PROJECTS_DIR, wid)):
                self.send_json({'ok': False, 'error': 'Workspace not found'}, 404)
                return
            # Look up role label from team.json
            tfile = os.path.join(PROJECTS_DIR, wid, 'team.json')
            role_label = role_id
            if os.path.exists(tfile):
                with open(tfile) as f:
                    team = json.load(f)
                role = next((r for r in team if r.get('id') == role_id), None)
                if role:
                    role_label = role.get('label', role_id)
            token = secrets.token_urlsafe(32)
            staff_entry = {'token': token, 'roleId': role_id, 'roleLabel': role_label,
                           'name': name, 'email': email, 'created': time.strftime('%Y-%m-%d')}
            staff = self._portal_read(wid, 'staff.json', [])
            staff.append(staff_entry)
            self._portal_write(wid, 'staff.json', staff)
            self._portal_add_activity(wid, f'Staff portal created for {name} ({role_label})', 'system')
            self.send_json({'ok': True, 'token': token, 'portalUrl': f'/portal.html?token={token}',
                            'staff': staff_entry})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)
    def handle_portal_auth(self, token):
        """Validate a portal token (client or staff)."""
        wid, user, role = self._portal_find_by_token(token)
        if wid:
            self.send_json({'valid': True, 'workspaceId': wid, 'client': user, 'user': user, 'role': role})
        else:
            self.send_json({'valid': False})
    def handle_portal_dashboard(self, token):
        """Get dashboard data for a portal user (client or staff)."""
        wid, user, role = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        pfile = os.path.join(PROJECTS_DIR, wid, 'project.json')
        with open(pfile) as f:
            proj = json.load(f)
        tfile = os.path.join(PROJECTS_DIR, wid, 'team.json')
        team = []
        if os.path.exists(tfile):
            with open(tfile) as f:
                team = json.load(f)
        activity = self._portal_read(wid, 'activity.json', [])
        messages = self._portal_read(wid, 'messages.json', [])
        decisions = self._portal_read(wid, 'decisions.json', [])

        # Role-based message filtering (Phase 4)
        my_messages = messages
        my_decisions = decisions
        role_id = user.get('roleId', '') if role == 'staff' else ''
        if role == 'staff':
            # Permission map: which categories each role can see
            role_perms = {
                'exec-sponsor': None,      # None = see all
                'construction-mgr': None,
                'project-mgr': None,
                'superintendent': ['Schedule', 'Safety', 'Quality'],
                'safety-officer': ['Safety'],
                'estimator': ['Budget'],
                'accounting': ['Budget'],
                'foreman': ['Schedule', 'Quality'],
                'assistant-pm': None,
                'design-coord': None,
            }
            allowed = role_perms.get(role_id, None)
            if allowed is not None:
                my_messages = [m for m in messages if m.get('category') in allowed]
            # PM/Exec see all decisions; others see only their role's
            if role_id not in ('exec-sponsor', 'construction-mgr', 'project-mgr', 'assistant-pm'):
                my_decisions = [d for d in decisions if d.get('assignedRole') == role_id or d.get('status') == 'pending']

        self.send_json({
            'project': proj,
            'team': team,
            'client': user,
            'user': user,
            'role': role,
            'roleId': role_id,
            'activity': activity[:10],
            'myMessages': my_messages,
            'myDecisions': my_decisions,
            'stats': {
                'budget': proj.get('budget', 0),
                'progress': proj.get('progress', 0),
                'openItems': len([d for d in decisions if d.get('status') == 'pending']),
                'messageCount': len(messages),
                'teamCount': len([r for r in team if r.get('teamMember')]),
                'myMessageCount': len(my_messages),
                'myDecisionCount': len([d for d in my_decisions if d.get('status') == 'pending']),
            }
        })
    def handle_portal_messages_get(self, token):
        """Get all messages for a portal user."""
        wid, _, _ = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        messages = self._portal_read(wid, 'messages.json', [])
        self.send_json({'messages': messages})
    def handle_portal_messages_post(self, token):
        """Send a message from client, routed to correct team member."""
        # Rate limit: 20 messages per minute per IP
        allowed, remaining, retry_after = self._check_rate_limit('portal_messages')
        if not allowed:
            self.send_json({'ok': False, 'error': f'Rate limit exceeded. Try again in {retry_after}s'}, 429)
            return
        
        wid, client, _ = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            category = body.get('category', 'General')
            text = body.get('text', '').strip()
            if not text:
                self.send_json({'ok': False, 'error': 'Message text required'}, 400)
                return
            # Sanitize input using helper
            text = self._sanitize_input(text, max_len=2000)
            if not text:
                self.send_json({'ok': False, 'error': 'Message text required'}, 400)
                return
            valid_cats = ['General', 'Schedule', 'Budget', 'Safety', 'Quality', 'Change Order']
            if category not in valid_cats:
                category = 'General'
            # Route to correct team member
            team = self._portal_read(wid, '../team.json', [])
            # ponytail: reuse team.json
            tfile = os.path.join(PROJECTS_DIR, wid, 'team.json')
            if os.path.exists(tfile):
                with open(tfile) as f:
                    team = json.load(f)
            route_map = {
                'General': ['project-mgr', 'construction-mgr'],
                'Schedule': ['superintendent', 'project-mgr'],
                'Budget': ['project-mgr', 'accounting'],
                'Safety': ['safety-officer', 'project-mgr'],
                'Quality': ['superintendent', 'project-mgr'],
                'Change Order': ['project-mgr', 'construction-mgr'],
            }
            routed_to = ''
            routed_role = None
            for rid in route_map.get(category, ['project-mgr']):
                role = next((r for r in team if r.get('id') == rid and r.get('teamMember')), None)
                if role:
                    routed_to = role['teamMember']
                    routed_role = role
                    break
            msg = {
                'id': secrets.token_hex(8),
                'from': client.get('name', 'Client'),
                'category': category,
                'text': text,
                'routedTo': routed_to,
                'timestamp': time.strftime('%Y-%m-%d %H:%M'),
            }
            messages = self._portal_read(wid, 'messages.json', [])
            messages.insert(0, msg)
            self._portal_write(wid, 'messages.json', messages)
            self._portal_add_activity(wid, f'💬 New message from {client.get("name","Client")} ({category}) → {routed_to or "unassigned"}', 'message')
            # Phase 4: Notify the routed team member
            if routed_to:
                self._portal_add_notification(wid, routed_to, 'message',
                    f'💬 New {category} message from {client.get("name","Client")}', msg['id'])
            # Telegram bridge: DM the routed staff member (or fall back to OWNER_ID)
            proj_name = ''
            try:
                _pf = os.path.join(PROJECTS_DIR, wid, 'project.json')
                if os.path.exists(_pf):
                    with open(_pf) as f:
                        proj_name = json.load(f).get('name', '')
            except Exception:
                pass
            tg_chat_id = (routed_role or {}).get('telegramChatId', '') if routed_role else ''
            if not tg_chat_id:
                tg_chat_id = _BOT_OWNER_ID  # fallback to bot owner
            if tg_chat_id:
                tg_text = (
                    f"💬 *New Portal Message*\n"
                    f"Project: {proj_name or wid}\n"
                    f"From: {client.get('name', 'Client')}\n"
                    f"Category: {category}\n"
                    f"Routed to: {routed_to or 'unassigned'}\n\n"
                    f"\"{text[:500]}\""
                )
                self._send_telegram_notify(tg_chat_id, tg_text)
            self.send_json({'ok': True, 'message': msg, 'routedTo': routed_to})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)
    def handle_portal_decisions_get(self, token):
        """Get pending decisions for a portal user."""
        wid, _, _ = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        decisions = self._portal_read(wid, 'decisions.json', [])
        self.send_json({'decisions': decisions})
    def handle_portal_decision_action(self, token, decision_id, action):
        """Approve or reject a decision."""
        wid, client, _ = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        decisions = self._portal_read(wid, 'decisions.json', [])
        for d in decisions:
            if d.get('id') == decision_id:
                d['status'] = action
                d['resolvedBy'] = client.get('name', 'Client')
                d['resolvedAt'] = time.strftime('%Y-%m-%d %H:%M')
                break
        self._portal_write(wid, 'decisions.json', decisions)
        self._portal_add_activity(wid, f'{"✅" if action=="approved" else "❌"} Decision {action}: {decision_id}', 'decision')
        # Phase 4: Notify PM of decision resolution
        tfile = os.path.join(PROJECTS_DIR, wid, 'team.json')
        if os.path.exists(tfile):
            with open(tfile) as f:
                team = json.load(f)
            pm = next((r for r in team if r.get('id') == 'project-mgr' and r.get('teamMember')), None)
            if pm:
                self._portal_add_notification(wid, pm['teamMember'], 'decision',
                    f'{"✅" if action=="approved" else "❌"} Decision {action} by {client.get("name","Client")}', decision_id)
        self.send_json({'ok': True, 'status': action})
    def handle_portal_notifications_get(self, token):
        """Get notifications for the portal user (by name)."""
        wid, user, role = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        # Phase 4d: Check for escalations before returning
        self._portal_check_escalations(wid)
        name = user.get('name', '')
        notifs = self._portal_get_notifications(wid, name)
        unread = len([n for n in notifs if not n.get('read')])
        self.send_json({'notifications': notifs, 'unreadCount': unread})
    def handle_portal_notification_read(self, token, notif_id):
        """Mark a notification as read."""
        wid, _, _ = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        self._portal_mark_notification_read(wid, notif_id)
        self.send_json({'ok': True})
    def handle_portal_message_resolve(self, token, msg_id):
        """Mark a message as resolved (stops escalations). Staff only."""
        wid, user, role = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        messages = self._portal_read(wid, 'messages.json', [])
        for m in messages:
            if m.get('id') == msg_id:
                m['resolved'] = True
                m['resolvedBy'] = user.get('name', 'Staff')
                m['resolvedAt'] = time.strftime('%Y-%m-%d %H:%M')
                break
        self._portal_write(wid, 'messages.json', messages)
        self._portal_add_activity(wid, f'✅ Message resolved by {user.get("name","Staff")}', 'message')
        self.send_json({'ok': True})

    def _portal_next_escalation_role(self, wid, role_id):
        """Return the next role up the hierarchy for escalation."""
        chain = ['foreman', 'superintendent', 'assistant-pm', 'project-mgr',
                 'construction-mgr', 'exec-sponsor']
        try:
            idx = chain.index(role_id)
            return chain[idx + 1] if idx + 1 < len(chain) else None
        except ValueError:
            # Unknown role → escalate to PM
            return 'project-mgr'
    def _portal_check_escalations(self, wid):
        """Check for unresolved messages past timeout and escalate. Called lazily on dashboard/notification load."""
        import datetime
        messages = self._portal_read(wid, 'messages.json', [])
        team = []
        tfile = os.path.join(PROJECTS_DIR, wid, 'team.json')
        if os.path.exists(tfile):
            with open(tfile) as f:
                team = json.load(f)
        now = datetime.datetime.now()
        changed = False
        for m in messages:
            if m.get('resolved') or m.get('escalated'):
                continue
            # Parse timestamp
            try:
                msg_time = datetime.datetime.strptime(m.get('timestamp', ''), '%Y-%m-%d %H:%M')
            except ValueError:
                continue
            age_h = (now - msg_time).total_seconds() / 3600
            # Safety escalates at 4h, everything else at 24h
            timeout = 4 if m.get('category') == 'Safety' else 24
            if age_h < timeout:
                continue
            # Find the role of the person it was routed to
            routed_to = m.get('routedTo', '')
            role_id = ''
            for r in team:
                if r.get('teamMember') == routed_to:
                    role_id = r.get('id', '')
                    break
            if not role_id:
                role_id = 'project-mgr'
            # Escalate to next level
            next_role_id = self._portal_next_escalation_role(wid, role_id)
            if next_role_id:
                next_role = next((r for r in team if r.get('id') == next_role_id and r.get('teamMember')), None)
                if next_role:
                    next_person = next_role['teamMember']
                    self._portal_add_notification(wid, next_person, 'escalation',
                        f'⬆️ Escalated: {m.get("category","")} message from {m.get("from","")} unanswered for {int(age_h)}h', m.get('id', ''))
            # Safety always CCs the Executive
            if m.get('category') == 'Safety':
                exec_role = next((r for r in team if r.get('id') == 'exec-sponsor' and r.get('teamMember')), None)
                if exec_role:
                    self._portal_add_notification(wid, exec_role['teamMember'], 'escalation',
                        f'🚨 Safety escalation: {m.get("from","")} message unresolved for {int(age_h)}h', m.get('id', ''))
            m['escalated'] = True
            m['escalatedAt'] = time.strftime('%Y-%m-%d %H:%M')
            changed = True
        if changed:
            self._portal_write(wid, 'messages.json', messages)


"""Domain mixin for FactoryHandler."""
import os, json, time, secrets, re
import urllib.request, urllib.parse


class WorkspaceMixin:
    def handle_workspaces_list(self):
        """List all project workspaces."""
        workspaces = []
        for name in sorted(os.listdir(PROJECTS_DIR)):
            p = os.path.join(PROJECTS_DIR, name, 'project.json')
            if os.path.exists(p):
                try:
                    with open(p) as f:
                        workspaces.append(json.load(f))
                except Exception:
                    pass
        self.send_json({'workspaces': workspaces})
    def handle_workspace_get(self, wid):
        """Get a single workspace with team + brain files."""
        wdir = os.path.join(PROJECTS_DIR, wid)
        pfile = os.path.join(wdir, 'project.json')
        if not os.path.exists(pfile):
            self.send_json({'error': 'Workspace not found'}, 404)
            return
        with open(pfile) as f:
            proj = json.load(f)
        # Load team
        tfile = os.path.join(wdir, 'team.json')
        team = []
        if os.path.exists(tfile):
            with open(tfile) as f:
                team = json.load(f)
        # Load brain files
        brain_files = []
        bdir = os.path.join(wdir, 'brain')
        if os.path.isdir(bdir):
            for fn in sorted(os.listdir(bdir)):
                fp = os.path.join(bdir, fn)
                if os.path.isfile(fp):
                    brain_files.append({'name': fn, 'size': os.path.getsize(fp)})
        self.send_json({'project': proj, 'team': team, 'brain_files': brain_files})
    def handle_workspace_timeline(self, wid):
        """GET /api/workspace/{id}/timeline — unified event log.

        Merges portal messages, decisions, notifications, activity, and
        estimate-section changes into a single chronologically-sorted list.
        Each entry is normalized to {type, timestamp, title, detail, source}.
        """
        wdir = os.path.join(PROJECTS_DIR, wid)
        if not os.path.isdir(wdir):
            self.send_json({'error': 'Workspace not found'}, 404)
            return
        events = []

        def _add(type, timestamp, title, detail='', source='', source_id=''):
            events.append({
                'type': type,
                'timestamp': timestamp or '',
                'title': title,
                'detail': detail,
                'source': source,
                'sourceId': source_id,
            })

        # Messages
        messages = self._portal_read(wid, 'messages.json', [])
        for m in messages:
            status_bits = []
            if m.get('resolved'):
                status_bits.append(f"resolved by {m.get('resolvedBy','?')} @ {m.get('resolvedAt','')}")
            if m.get('escalated'):
                status_bits.append(f"escalated @ {m.get('escalatedAt','')}")
            detail = m.get('text', '')
            if status_bits:
                detail += f" [{' • '.join(status_bits)}]"
            _add('message', m.get('timestamp', ''),
                 f"{m.get('from','?')} → {m.get('routedTo','unassigned')} ({m.get('category','General')})",
                 detail, 'messages.json', m.get('id', ''))

        # Decisions
        decisions = self._portal_read(wid, 'decisions.json', [])
        for d in decisions:
            ts = d.get('resolvedAt') or d.get('timestamp', '')
            _add('decision', ts,
                 f"{d.get('title','Decision')} — {d.get('status','pending')}",
                 d.get('details', ''), 'decisions.json', d.get('id', ''))

        # Notifications
        notifs = self._portal_read(wid, 'notifications.json', [])
        for n in notifs:
            flag = 'unread' if not n.get('read') else 'read'
            _add('notification', n.get('timestamp', ''),
                 f"[{n.get('type','info')}] → {n.get('user','?')} ({flag})",
                 n.get('text', ''), 'notifications.json', n.get('id', ''))

        # Activity log
        activity = self._portal_read(wid, 'activity.json', [])
        for a in activity:
            _add(a.get('type', 'activity'), a.get('time', ''),
                 a.get('text', ''), '', 'activity.json', '')

        # Estimate section changes — use each section file's mtime as the
        # timestamp and the section name as the title.
        edir = os.path.join(wdir, 'estimate')
        if os.path.isdir(edir):
            import datetime as _dt
            for fn in sorted(os.listdir(edir)):
                if not fn.endswith('.json'):
                    continue
                fp = os.path.join(edir, fn)
                if not os.path.isfile(fp):
                    continue
                try:
                    mtime = os.path.getmtime(fp)
                    ts = _dt.datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M')
                except Exception:
                    ts = ''
                section = fn[:-5]
                # Try to pull a short summary out of the section data
                detail = ''
                try:
                    with open(fp) as f:
                        sdata = json.load(f)
                    if isinstance(sdata, dict):
                        keys = list(sdata.keys())[:3]
                        if keys:
                            detail = 'fields: ' + ', '.join(keys)
                except Exception:
                    pass
                _add('estimate', ts, f"Estimate section updated: {section}",
                     detail, f'estimate/{fn}', section)

        # Sort newest-first by timestamp (string compare works for %Y-%m-%d %H:%M)
        events.sort(key=lambda e: e.get('timestamp', ''), reverse=True)

        self.send_json({
            'workspaceId': wid,
            'count': len(events),
            'timeline': events,
        })

    def _normalize_team_schema(self, team):
        """Ensure every team role carries the telegramChatId field (defaults to '').
        This keeps team.json forward-compatible with the Telegram notification bridge:
        roles created before the bridge existed get the field added on next save."""
        if not isinstance(team, list):
            return team
        for r in team:
            if isinstance(r, dict):
                r.setdefault('telegramChatId', '')
        return team

    def handle_workspace_create(self):
        """Create a project workspace from a won proposal."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            proposal = body.get('proposal', {})
            project = body.get('project', {})
            team = self._normalize_team_schema(body.get('team', []))
            if not proposal.get('project') and not project.get('name'):
                self.send_json({'ok': False, 'error': 'No project name'}, 400)
                return
            # Generate ID
            slug = re.sub(r'[^a-z0-9]+', '-', (project.get('name') or proposal.get('project', 'project')).lower()).strip('-')
            wid = f"{slug}-{secrets.token_hex(3)}"
            wdir = os.path.join(PROJECTS_DIR, wid)
            os.makedirs(os.path.join(wdir, 'brain'), exist_ok=True)
            proj = {
                'id': wid,
                'name': project.get('name') or proposal.get('project'),
                'client': project.get('client', ''),
                'type': project.get('type', ''),
                'budget': project.get('budget') or proposal.get('amount', 0),
                'sqft': project.get('sqft', 0),
                'status': 'Active',
                'progress': 0,
                'created': time.strftime('%Y-%m-%d'),
                'proposal_no': proposal.get('no', ''),
                'proposal_preset': proposal.get('preset', ''),
                'proposal_exp': proposal.get('exp', []),
                'team': team,
            }
            with open(os.path.join(wdir, 'project.json'), 'w') as f:
                json.dump(proj, f, indent=2)
            with open(os.path.join(wdir, 'team.json'), 'w') as f:
                json.dump(team, f, indent=2)
            # Seed brain with project info
            brain_content = f"# {proj['name']}\n\n**Client:** {proj['client']}\n**Budget:** ${proj['budget']}M\n**Type:** {proj['type']}\n**Created:** {proj['created']}\n**Proposal #:** {proj['proposal_no']}\n\n## Team\n"
            for r in team:
                if r.get('teamMember'):
                    brain_content += f"- **{r['label']}**: {r['teamMember']}\n"
            brain_content += f"\n## Matching Experience\n"
            for e in proj.get('proposal_exp', []):
                brain_content += f"- {e}\n"
            with open(os.path.join(wdir, 'brain', 'project-overview.md'), 'w') as f:
                f.write(brain_content)
            self.send_json({'ok': True, 'id': wid, 'project': proj})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)
    def handle_workspace_update_team(self):
        """Update team assignments for a workspace."""
        try:
            wid = self.path.split('/')[3]
            wdir = os.path.join(PROJECTS_DIR, wid)
            if not os.path.isdir(wdir):
                self.send_json({'ok': False, 'error': 'Workspace not found'}, 404)
                return
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            team = self._normalize_team_schema(body.get('team', []))
            with open(os.path.join(wdir, 'team.json'), 'w') as f:
                json.dump(team, f, indent=2)
            # Also update project.json
            pfile = os.path.join(wdir, 'project.json')
            if os.path.exists(pfile):
                with open(pfile) as f:
                    proj = json.load(f)
                proj['team'] = team
                with open(pfile, 'w') as f:
                    json.dump(proj, f, indent=2)
            self.send_json({'ok': True})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)
    # ─── ESTIMATING ENGINE (Phase 4) ───
    ESTIMATE_SECTIONS = [
        'takeoff', 'vendor-bids', 'sub-bids', 'labor', 'equipment',
        'general-conditions', 'risk', 'schedule', 'cost-summary',
        'review', 'submission', 'qualification', 'documents',
    ]
    def _estimate_dir(self, wid):
        """Return (and create) the estimate directory for a workspace."""
        d = os.path.join(PROJECTS_DIR, wid, 'estimate')
        os.makedirs(d, exist_ok=True)
        return d
    def handle_estimate_get(self, wid, section=None):
        """GET /api/workspace/{id}/estimate[/{section}]."""
        try:
            if not os.path.isdir(os.path.join(PROJECTS_DIR, wid)):
                self.send_json({'error': 'Workspace not found'}, 404)
                return
            edir = self._estimate_dir(wid)
            if section:
                fname = section if section.endswith('.json') else f"{section}.json"
                f = os.path.join(edir, fname)
                if not os.path.exists(f):
                    self.send_json({'section': section, 'data': None})
                    return
                with open(f) as fh:
                    data = json.load(fh)
                self.send_json({'section': section, 'data': data})
            else:
                result = {}
                for fn in sorted(os.listdir(edir)):
                    if fn.endswith('.json'):
                        fp = os.path.join(edir, fn)
                        if os.path.isfile(fp):
                            try:
                                with open(fp) as fh:
                                    result[fn[:-5]] = json.load(fh)
                            except Exception:
                                pass
                self.send_json({'estimate': result})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)
    def handle_estimate_post(self, wid, section=None):
        """POST /api/workspace/{id}/estimate[/{section}]."""
        try:
            if not os.path.isdir(os.path.join(PROJECTS_DIR, wid)):
                self.send_json({'error': 'Workspace not found'}, 404)
                return
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            edir = self._estimate_dir(wid)
            if section:
                fname = section if section.endswith('.json') else f"{section}.json"
                with open(os.path.join(edir, fname), 'w') as fh:
                    json.dump(body, fh, indent=2)
                self.send_json({'ok': True, 'section': section})
            else:
                # body is a dict of {section: data}
                if not isinstance(body, dict):
                    self.send_json({'ok': False, 'error': 'Expected a dict of sections'}, 400)
                    return
                saved = []
                for sec, data in body.items():
                    if sec not in self.ESTIMATE_SECTIONS:
                        # allow arbitrary section names but warn
                        pass
                    fname = sec if sec.endswith('.json') else f"{sec}.json"
                    with open(os.path.join(edir, fname), 'w') as fh:
                        json.dump(data, fh, indent=2)
                    saved.append(sec)
                self.send_json({'ok': True, 'saved': saved})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)
    # Fallback CSI divisions (mirrors proposal-data.js) used when the client
    # does not supply a divisions list in the request body.
    _CSI_FALLBACK = [
        {'id': 'general-requirements', 'number': '01', 'name': 'General Requirements', 'quantities': ['submittals', 'meetings', 'QC', 'closeout']},
        {'id': 'existing-conditions', 'number': '02', 'name': 'Existing Conditions', 'quantities': ['demolition', 'abatement', 'site clearing']},
        {'id': 'concrete', 'number': '03', 'name': 'Concrete', 'quantities': ['footings', 'slabs', 'walls', 'columns', 'flatwork - cubic yards', 'rebar - tons']},
        {'id': 'masonry', 'number': '04', 'name': 'Masonry', 'quantities': ['block', 'brick', 'stone - sqft', 'units']},
        {'id': 'metals', 'number': '05', 'name': 'Metals', 'quantities': ['steel beams', 'columns', 'decking', 'railings - tons', 'sqft']},
        {'id': 'wood-plastics', 'number': '06', 'name': 'Wood/Plastics', 'quantities': ['framing lumber', 'studs', 'trusses', 'millwork - board feet', 'linear feet']},
        {'id': 'thermal-moisture', 'number': '07', 'name': 'Thermal/Moisture', 'quantities': ['insulation', 'roofing', 'waterproofing', 'siding - sqft', 'squares']},
        {'id': 'doors-windows-glazing', 'number': '08', 'name': 'Doors/Windows/Glazing', 'quantities': ['doors', 'frames', 'windows', 'hardware - units']},
        {'id': 'finishes', 'number': '09', 'name': 'Finishes', 'quantities': ['drywall', 'paint', 'flooring', 'ceilings', 'wall coverings - sqft']},
        {'id': 'specialties', 'number': '10', 'name': 'Specialties', 'quantities': ['signage', 'toilet partitions', 'lockers', 'chalkboards - units']},
        {'id': 'equipment', 'number': '11', 'name': 'Equipment', 'quantities': ['kitchen', 'lab', 'laundry', 'vending - units']},
        {'id': 'furnishings', 'number': '12', 'name': 'Furnishings', 'quantities': ['casework', 'furniture', 'blinds', 'art - units', 'sqft']},
        {'id': 'special-construction', 'number': '13', 'name': 'Special Construction', 'quantities': ['clean rooms', 'sound studios', 'pre-engineered - units', 'sqft']},
        {'id': 'conveying', 'number': '14', 'name': 'Conveying', 'quantities': ['elevators', 'escalators', 'lifts - units']},
        {'id': 'fire-suppression', 'number': '21', 'name': 'Fire Suppression', 'quantities': ['sprinklers', 'fire pumps - sqft', 'units']},
        {'id': 'plumbing', 'number': '22', 'name': 'Plumbing', 'quantities': ['fixtures', 'pipe', 'valves', 'drains - units', 'linear feet']},
        {'id': 'hvac', 'number': '23', 'name': 'HVAC', 'quantities': ['air handlers', 'ductwork', 'controls', 'exhaust - units', 'linear feet', 'sqft']},
        {'id': 'electrical', 'number': '26', 'name': 'Electrical', 'quantities': ['panelboards', 'wire', 'conduit', 'fixtures', 'devices - units', 'linear feet']},
        {'id': 'communications', 'number': '27', 'name': 'Communications', 'quantities': ['data', 'voice', 'video', 'access control - units', 'linear feet']},
        {'id': 'electronic-security', 'number': '28', 'name': 'Electronic Security', 'quantities': ['access control', 'CCTV', 'intrusion', 'intercom - units']},
        {'id': 'earthwork', 'number': '31', 'name': 'Earthwork', 'quantities': ['excavation', 'fill', 'grading', 'compaction - cubic yards', 'sqft']},
        {'id': 'exterior-improvements', 'number': '32', 'name': 'Exterior Improvements', 'quantities': ['paving', 'curbs', 'sidewalks', 'landscaping', 'irrigation - sqft', 'linear feet', 'units']},
        {'id': 'utilities', 'number': '33', 'name': 'Utilities', 'quantities': ['water', 'sewer', 'gas', 'electric service - linear feet']},
    ]
    def handle_estimate_ai_takeoff(self, wid):
        """POST /api/workspace/{id}/estimate/ai-takeoff — AI-powered CSI takeoff/cost suggestions.

        Body: {projectType, sqft, projectLocation, mode: 'quantities'|'costs', divisions?}
        Returns: {ok, mode, estimates}
        """
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            project_type = str(body.get('projectType', 'Commercial')).strip()[:100]
            sqft = int(body.get('sqft', 10000) or 10000)
            location = str(body.get('projectLocation', 'Washington, DC')).strip()[:100]
            mode = str(body.get('mode', 'quantities')).strip().lower()
            divisions = body.get('divisions') or self._CSI_FALLBACK

            # Optionally enrich from workspace project.json if it exists
            pfile = os.path.join(PROJECTS_DIR, wid, 'project.json')
            if os.path.exists(pfile):
                try:
                    with open(pfile) as fh:
                        proj = json.load(fh)
                    if not body.get('projectType') and proj.get('type'):
                        project_type = str(proj['type'])[:100]
                    if not body.get('sqft') and proj.get('sqft'):
                        sqft = int(proj['sqft'])
                except Exception:
                    pass

            if mode == 'costs':
                div_list = '\n'.join(
                    f"- {d['id']} (CSI {d['number']} {d['name']})"
                    for d in divisions
                )
                user_prompt = (
                    f"You are a senior construction estimator. For a {sqft} sqft {project_type} "
                    f"project in {location}, estimate the direct construction cost in USD for each "
                    f"CSI division below. Return ONLY valid JSON (no markdown, no explanation) "
                    f"mapping division IDs to dollar amounts (integers).\n\n"
                    f"Divisions:\n{div_list}\n\n"
                    f"Example format: {{\"general-requirements\": 25000, \"concrete\": 180000}}"
                )
            else:
                div_list = '\n'.join(
                    f"- {d['id']} (CSI {d['number']} {d['name']}): quantities = {', '.join(d.get('quantities', []))}"
                    for d in divisions
                )
                user_prompt = (
                    f"You are a senior construction estimator. For a {sqft} sqft {project_type} "
                    f"project in {location}, estimate realistic construction quantities for each "
                    f"CSI division and quantity type listed below. Return ONLY valid JSON (no markdown, "
                    f"no explanation) with division IDs as keys and objects mapping quantity types to "
                    f"numeric values.\n\nDivisions:\n{div_list}\n\n"
                    f"Example format: {{\"concrete\": {{\"footings\": 150, \"slabs\": 5000}}}}"
                )

            messages = [
                {'role': 'system', 'content': 'You are a construction estimating AI. Always respond with valid JSON only — no markdown formatting, no code fences, no explanations.'},
                {'role': 'user', 'content': user_prompt},
            ]

            payload = json.dumps({
                'model': 'google/gemini-3.5-flash-lite',
                'messages': messages,
                'max_tokens': 2000,
                'temperature': 0.4,
            }).encode()

            req = urllib.request.Request(
                'https://openrouter.ai/api/v1/chat/completions',
                data=payload,
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {OR_KEY}',
                    'HTTP-Referer': 'https://greentouch.pro',
                    'X-Title': 'Green Touch Estimating AI',
                },
            )

            with urllib.request.urlopen(req, timeout=30) as r:
                resp = json.loads(r.read())

            content = resp.get('choices', [{}])[0].get('message', {}).get('content', '{}')

            # Extract JSON — strip markdown code fences if the model added them
            import re as _re
            stripped = _re.sub(r'^```(?:json)?\s*', '', content.strip(), flags=_re.IGNORECASE)
            stripped = _re.sub(r'\s*```$', '', stripped.strip())
            json_match = _re.search(r'\{[\s\S]*\}', stripped)
            if json_match:
                estimates = json.loads(json_match.group())
            else:
                estimates = {}

            self.send_json({'ok': True, 'mode': mode, 'estimates': estimates})

        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)


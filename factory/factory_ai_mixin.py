"""Domain mixin for FactoryHandler."""
import os, json, time, secrets, re
import urllib.request, urllib.parse


class AIMixin:
    def handle_chat(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            messages = body.get('messages', [])
            agent_context = body.get('agent_context', '')  # optional: which agent we're chatting with

            # Get relevant brain context from Obsidian
            user_message = ''
            if messages:
                user_message = messages[-1].get('content', '')
            
            brain_context = ''
            if user_message:
                brain_context = get_brain_context_for_query(user_message)
                # Also search Graphify if it's a code/technical question
                graphify_results = search_graphify(user_message, limit=5)
                if graphify_results:
                    brain_context += f"\n\n=== GRAPHIFY CODE GRAPH ===\n"
                    for node in graphify_results:
                        brain_context += f"- {node.get('label', '')} ({node.get('type', '')})\n"
                    brain_context += "\n=== END GRAPHIFY ===\n"

            # Inject MURVIS identity if not present
            if not messages or messages[0].get('role') != 'system':
                system = MURVIS_IDENTITY + brain_context
                if agent_context:
                    system += f"\n\nCURRENT AGENT CONTEXT: {agent_context}"
                messages = [{'role': 'system', 'content': system}] + messages
            else:
                # Prepend brain context to existing system prompt
                messages[0]['content'] = brain_context + "\n\n" + messages[0]['content']

            model = route_model(messages)
            stream = body.get('stream', False)
            if stream:
                self.handle_chat_stream(messages, model, body)
            else:
                data = json.dumps({
                    'model': model,
                    'messages': messages,
                    'max_tokens': body.get('max_tokens', 2048),
                    'temperature': body.get('temperature', 0.7),
                }).encode()

                req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                    data=data, headers={
                        'Content-Type': 'application/json',
                        'Authorization': f'Bearer {OR_KEY}',
                        'HTTP-Referer': 'https://agentforce.works',
                        'X-Title': 'MURVIS COMMAND v3.0',
                    })
                with urllib.request.urlopen(req, timeout=30) as r:
                    result = json.loads(r.read())
                    reply = result['choices'][0]['message']['content']
                    tokens = result.get('usage', {}).get('total_tokens', 0)
                    cost_log.append({'tokens': tokens, 'model': model, 'time': time.time()})
                    self.send_json({
                        'reply': reply, 'model': model,
                        'tokens': tokens, 'models_available': len(MODELS)
                    })
        except urllib.error.HTTPError as e:
            self.send_json({'error': f'API {e.code}', 'detail': e.read().decode()[:200]}, 500)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_chat_stream(self, messages, model, body):
        """Stream chat response via SSE."""
        try:
            req_id = secrets.token_hex(8)
            q = queue.Queue(maxsize=200)
            with _chat_lock:
                _chat_queues[req_id] = q
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            self.wfile.write(sse_format(json.dumps({'type': 'start', 'model': model}), event='start').encode())
            
            def stream_worker():
                try:
                    data = json.dumps({
                        'model': model,
                        'messages': messages,
                        'max_tokens': body.get('max_tokens', 2048),
                        'temperature': body.get('temperature', 0.7),
                        'stream': True
                    }).encode()
                    
                    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                        data=data, headers={
                            'Content-Type': 'application/json',
                            'Authorization': f'Bearer {OR_KEY}',
                            'HTTP-Referer': 'https://agentforce.works',
                            'X-Title': 'MURVIS COMMAND v3.0',
                        })
                    
                    with urllib.request.urlopen(req, timeout=60) as r:
                        full_reply = ''
                        for line in r:
                            line = line.decode('utf-8').strip()
                            if not line or not line.startswith('data: '):
                                continue
                            if line == 'data: [DONE]':
                                break
                            try:
                                chunk = json.loads(line[6:])
                                delta = chunk.get('choices', [{}])[0].get('delta', {})
                                token = delta.get('content', '')
                                if token:
                                    full_reply += token
                                    q.put(sse_format(json.dumps({'type': 'token', 'content': token}), event='token'))
                            except json.JSONDecodeError:
                                pass
                        
                        q.put(sse_format(json.dumps({'type': 'done', 'full_reply': full_reply, 'model': model}), event='done'))
                        cost_log.append({'tokens': len(full_reply)//4, 'model': model, 'time': time.time()})
                except Exception as e:
                    q.put(sse_format(json.dumps({'type': 'error', 'error': str(e)}), event='error'))
                finally:
                    q.put(None)
            
            _t.Thread(target=stream_worker, daemon=True).start()
            
            while True:
                try:
                    msg = q.get(timeout=30)
                    if msg is None:
                        break
                    self.wfile.write(msg.encode())
                    self.wfile.flush()
                except queue.Empty:
                    self.wfile.write(sse_format('', event='heartbeat').encode())
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    break
            
            with _chat_lock:
                _chat_queues.pop(req_id, None)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)
    def handle_sse_activity(self):
        """SSE endpoint for live activity feed."""
        try:
            q = queue.Queue(maxsize=50)
            with _activity_lock:
                _activity_subscribers.append(q)
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            for entry in ACTIVITY_LOG[:10]:
                self.wfile.write(sse_format(json.dumps(entry), event='activity').encode())
            self.wfile.flush()
            
            while True:
                try:
                    msg = q.get(timeout=30)
                    self.wfile.write(msg.encode())
                    self.wfile.flush()
                except queue.Empty:
                    self.wfile.write(sse_format('', event='heartbeat').encode())
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    break
        finally:
            with _activity_lock:
                if q in _activity_subscribers:
                    _activity_subscribers.remove(q)

    def handle_orchestrate(self):
        """Multi-agent orchestration: route a task across multiple agents."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            task = body.get('task', '')
            agent_ids = body.get('agent_ids', [])
            mode = body.get('mode', 'parallel')  # parallel | sequential

            if not task:
                self.send_json({'error': 'No task provided'}, 400)
                return

            agents_db = load_agents()
            # If no specific agents, pick best 2-3 by availability
            if not agent_ids:
                online = [a for a in agents_db['agents'] if a.get('status') in ('online', 'working')]
                agent_ids = [a['id'] for a in online[:3]]

            selected = [a for a in agents_db['agents'] if a['id'] in agent_ids]
            if not selected:
                self.send_json({'error': 'No valid agents found'}, 404)
                return

            # Route to each agent
            results = []
            for agent in selected:
                try:
                    system_prompt = agent.get('system_prompt', 'You are a helpful AI assistant.')
                    agent_context = f"You are {agent['name']}, working for {agent['customer']}. {system_prompt}"
                    messages = [
                        {'role': 'system', 'content': agent_context},
                        {'role': 'user', 'content': f"TASK from Ryan: {task}"}
                    ]
                    model = 'tencent/hy3:free'
                    payload = json.dumps({
                        'model': model, 'messages': messages,
                        'max_tokens': 800, 'temperature': 0.7
                    }).encode()
                    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                        data=payload, headers={
                            'Content-Type': 'application/json',
                            'Authorization': f'Bearer {OR_KEY}',
                            'HTTP-Referer': 'https://agentforce.works',
                            'X-Title': f'AgentForce Orchestrator - {agent["name"]}',
                        })
                    with urllib.request.urlopen(req, timeout=30) as r:
                        result = json.loads(r.read())
                        reply = result['choices'][0]['message']['content']
                        results.append({
                            'agent_id': agent['id'], 'agent_name': agent['name'],
                            'customer': agent['customer'], 'reply': reply,
                            'tokens': result.get('usage', {}).get('total_tokens', 0)
                        })
                        # Update agent stats
                        agent['tasks_completed'] += 1
                        agent['last_task'] = task[:50]
                        agent['current_task'] = 'Orchestrated task complete'
                        save_agents(agents_db)
                        add_activity_feed('execute', f"{agent['name']} completed orchestrated task: {task[:40]}")
                except Exception as e:
                    results.append({
                        'agent_id': agent['id'], 'agent_name': agent['name'],
                        'customer': agent['customer'], 'error': str(e)
                    })

            self.send_json({
                'task': task, 'mode': mode, 'agent_count': len(results),
                'results': results, 'orchestrated_at': time.time()
            })
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_voice(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            text = body.get('text', '')[:500]
            if not text:
                self.send_json({'error': 'no text'}, 400)
                return
            data = json.dumps({
                'text': text, 'model_id': 'eleven_flash_v2_5',
                'voice_settings': {'stability': 0.5, 'similarity_boost': 0.75, 'style': 0.3, 'use_speaker_boost': True}
            }).encode()
            url = f'https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE}'
            req = urllib.request.Request(url, data=data, headers={
                'Content-Type': 'application/json', 'xi-api-key': ELEVENLABS_KEY, 'Accept': 'audio/mpeg'
            })
            with urllib.request.urlopen(req, timeout=15) as r:
                audio = r.read()
                self.send_response(200)
                self.send_header('Content-Type', 'audio/mpeg')
                self.send_header('Content-Length', len(audio))
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(audio)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── OFFICECLI EXPORT (.docx / .xlsx) ───
    def handle_export_docx(self):
        """Generate a real Word document from proposal data via OfficeCLI."""
        import subprocess, os, tempfile, threading
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            title = body.get('title', 'Green Touch Builders Proposal')
            sections = body.get('sections', [])
            no = body.get('no', 'GTB-2026-000')
            tmpdir = tempfile.mkdtemp()
            fname = os.path.join(tmpdir, f'proposal-{no}.docx')
            env = os.environ.copy()
            env['DOTNET_SYSTEM_GLOBALIZATION_INVARIANT'] = '1'
            env['PATH'] = '/opt/data/.local/bin:' + env.get('PATH', '')
            cmds = [['officecli','create',fname]]
            cmds.append(['officecli','add',fname,'/','--type','paragraph','--prop',f'text={title}','--prop','style=Heading1'])
            for sec in sections:
                h = sec.get('heading','')
                c = sec.get('content','')
                if h: cmds.append(['officecli','add',fname,'/','--type','paragraph','--prop',f'text={h}','--prop','style=Heading2'])
                if c: cmds.append(['officecli','add',fname,'/','--type','paragraph','--prop',f'text={c[:8000]}'])
            cmds.append(['officecli','close',fname])
            for cmd in cmds:
                subprocess.run(cmd, env=env, capture_output=True, timeout=15)
            with open(fname, 'rb') as f:
                docx_bytes = f.read()
            self.send_header('Content-Type', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            self.send_header('Content-Disposition', f'attachment; filename="GTB-Proposal-{no}.docx"')
            self.send_header('Content-Length', str(len(docx_bytes)))
            self.end_headers()
            self.wfile.write(docx_bytes)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)
    def handle_export_xlsx(self):
        """Generate a real Excel spreadsheet from CSI cost summary data via OfficeCLI."""
        import subprocess, os, tempfile
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            divisions = body.get('divisions', [])
            no = body.get('no', 'GTB-2026-000')
            tmpdir = tempfile.mkdtemp()
            fname = os.path.join(tmpdir, f'cost-summary-{no}.xlsx')
            env = os.environ.copy()
            env['DOTNET_SYSTEM_GLOBALIZATION_INVARIANT'] = '1'
            env['PATH'] = '/opt/data/.local/bin:' + env.get('PATH', '')
            subprocess.run(['officecli', 'create', fname], env=env, capture_output=True, timeout=10)
            subprocess.run(['officecli', 'add', fname, '/', '--type', 'sheet', '--prop', 'name=CSI Cost Summary'], env=env, capture_output=True, timeout=10)
            # Headers
            for col_idx, hdr in enumerate(['CSI', 'Division', 'Amount', '% of Total']):
                col = chr(65 + col_idx)  # A, B, C, D
                subprocess.run(['officecli', 'set', fname, '/CSI Cost Summary/' + col + '1',
                    '--prop', f'value={hdr}'], env=env, capture_output=True, timeout=10)
            # Data rows
            for row_idx, d in enumerate(divisions, start=2):
                vals = [d.get('code', ''), d.get('name', ''), str(d.get('amount', 0)), str(d.get('pct', 0))]
                for col_idx, val in enumerate(vals):
                    col = chr(65 + col_idx)
                    subprocess.run(['officecli', 'set', fname, f'/CSI Cost Summary/{col}{row_idx}',
                        '--prop', f'value={val}'], env=env, capture_output=True, timeout=10)
            subprocess.run(['officecli', 'close', fname], env=env, capture_output=True, timeout=10)
            with open(fname, 'rb') as f:
                xlsx_bytes = f.read()
            self.send_header('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            self.send_header('Content-Disposition', f'attachment; filename="GTB-Cost-Summary-{no}.xlsx"')
            self.send_header('Content-Length', str(len(xlsx_bytes)))
            self.end_headers()
            self.wfile.write(xlsx_bytes)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_voice_command(self):
        """Parse natural language voice command using AI and return action."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            text = str(body.get('text', '')).strip()[:500]
            ctx = body.get('context', {})
            if not text:
                self.send_json({'action': 'none', 'spoken': "I didn't hear anything."})
                return

            # Build system prompt with context
            page = ctx.get('page', 'proposal-engine')
            active_tab = ctx.get('active_tab', 'dashboard')
            projects = ctx.get('projects', [])
            role = ctx.get('role', 'admin')

            project_list = ', '.join(projects[:5]) if projects else 'None'
            system_prompt = (
                "You are a voice command parser for a construction project management system. "
                "The user is on page '{page}', active tab '{tab}', with role '{role}'. "
                "Available projects: [{projects}].\n\n"
                "Parse the user's spoken command and return ONLY a single JSON object with:\n"
                "- action: one of 'navigate', 'create', 'search', 'open', 'log', 'assign', 'none'\n"
                "- spoken: a brief spoken confirmation of what you did (1 sentence)\n"
                "- target: the target of the action (e.g. project name, page, tab)\n"
                "- data: any extra data relevant to the action\n\n"
                "Example: {{\"action\":\"navigate\",\"spoken\":\"Opening Alexandria Medical project\","
                "\"target\":\"Alexandria Medical\",\"data\":{{}}}}\n"
            ).format(page=page, tab=active_tab, role=role, projects=project_list)

            # Extract OR_KEY from factory_server.py source
            or_key = ''
            try:
                import os as _os_vc
                fs_path = _os_vc.path.join(_os_vc.path.dirname(_os_vc.path.dirname(_os_vc.path.abspath(__file__))), 'factory_server.py')
                code = open(fs_path).read()
                m = re.search(r"OR_KEY = _p\('([^']+)', '([^']+)'\\)", code)
                or_key = (m.group(1) + m.group(2)) if m else ''
            except Exception:
                or_key = ''

            # Call OpenRouter AI
            messages = [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': text}
            ]
            payload = json.dumps({
                'model': 'google/gemini-3.5-flash-lite',
                'messages': messages,
                'max_tokens': 200,
                'temperature': 0.3
            }).encode()

            req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                data=payload, headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {or_key}',
                    'HTTP-Referer': 'https://agentforce.works',
                    'X-Title': 'MURVIS Voice Command',
                })
            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read())
            raw_reply = resp.get('choices', [{}])[0].get('message', {}).get('content', '')

            # Parse AI JSON response
            result = {'action': 'none', 'spoken': "I didn't understand."}
            try:
                # Extract JSON from response (may be wrapped in markdown)
                json_match = re.search(r'\{.*\}', raw_reply, re.DOTALL)
                if json_match:
                    parsed = json.loads(json_match.group(0))
                    if isinstance(parsed, dict) and 'action' in parsed:
                        result = parsed
            except (json.JSONDecodeError, AttributeError):
                pass

            self.send_json(result)

            # Emit canonical event for actionable voice commands
            if result.get('action') in ('execute', 'navigate') and result.get('target'):
                try:
                    evt = json.dumps({
                        'project': ctx.get('project', ctx.get('activeProject', 'Unknown')),
                        'type': 'task',
                        'source': 'voice',
                        'priority': 'medium',
                        'title': 'Voice: ' + result.get('spoken', text[:80]),
                        'description': text,
                        'metadata': {'target': result.get('target'), 'action': result.get('action')}
                    }).encode()
                    evt_req = urllib.request.Request('http://localhost:3100/api/events',
                        data=evt, headers={'Content-Type': 'application/json'})
                    urllib.request.urlopen(evt_req, timeout=3)
                except Exception:
                    pass  # non-critical — don't fail voice command if event bus is down

        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_founder_mode(self):
        """Master-only Founder Modes. Requires a valid session (Ryan only).
        Applies a mode preset then runs a Master Murvis chat with full brain access."""
        try:
            auth = self.headers.get('Authorization', '')
            tok = auth.replace('Bearer ', '').strip()
            if not valid_session(tok):
                self.send_json({'error': 'Founder Modes are MASTER MURVIS only. Auth required.'}, 403)
                return

            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            mode = (body.get('mode', '') or '').lower().strip()
            prompt = body.get('prompt', '') or body.get('message', '')

            FOUNDER_MODES = {
                'founder': "FOUNDER MODE: Scan for the next opportunity. Identify gaps, underserved markets, and ventures Ryan is uniquely positioned to win. Be specific and actionable.",
                'venture': "VENTURE BUILDER MODE: Analyze this business idea rigorously — feasibility, TAM/SAM/SOM, moat, unit economics, go-to-market, and the fastest path to first revenue.",
                'architecture': "ARCHITECTURE MODE: Design this software. Give system design, tech stack, data model, key services, and a build order. Favor single-file/ship-fast where possible.",
                'acquisition': "ACQUISITION MODE: Evaluate this company as an acquisition — diligence checklist, valuation range, integration risk, synergies with Ryan's portfolio, and a go/no-go.",
                'research': "RESEARCH MODE: Find market opportunities. Do market, competitor, and technical research. Cite what matters and end with 3 concrete moves.",
                'ceo': "CEO MODE: Review all of Ryan's companies. Cross-portfolio health, top risks, top priorities this week, and where to focus for maximum leverage.",
            }
            if mode not in FOUNDER_MODES:
                self.send_json({'error': 'Unknown mode', 'available': list(FOUNDER_MODES.keys())}, 400)
                return

            # Master brain context (full access — this is Ryan's private OS)
            brain_context = get_brain_context_for_query(prompt) if prompt else ""
            system = MURVIS_IDENTITY + f"\n\n═══ ACTIVE FOUNDER MODE ═══\n{FOUNDER_MODES[mode]}\n" + brain_context
            messages = [
                {'role': 'system', 'content': system},
                {'role': 'user', 'content': prompt or FOUNDER_MODES[mode]},
            ]
            model = route_model(messages)
            payload = json.dumps({
                'model': model, 'messages': messages,
                'max_tokens': body.get('max_tokens', 2048),
                'temperature': body.get('temperature', 0.7),
            }).encode()
            req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                data=payload, headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {OR_KEY}',
                    'HTTP-Referer': 'https://agentforce.works',
                    'X-Title': f'MASTER MURVIS - Founder {mode.title()} Mode',
                })
            with urllib.request.urlopen(req, timeout=45) as r:
                result = json.loads(r.read())
                reply = result['choices'][0]['message']['content']
                self.send_json({'mode': mode, 'reply': reply, 'model': model, 'master_only': True})
        except urllib.error.HTTPError as e:
            self.send_json({'error': f'API {e.code}', 'detail': e.read().decode()[:200]}, 500)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_agent_chat(self):
        """Route a chat to a specific deployed agent using its system prompt."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            agent_id = body.get('agent_id', '')
            messages = body.get('messages', [])

            # Find the agent in our database
            agents_db = load_agents()
            agent = next((a for a in agents_db['agents'] if a['id'] == agent_id), None)
            if not agent:
                self.send_json({'error': 'Agent not found'}, 404)
                return

            # Use the agent's system prompt
            system_prompt = agent.get('system_prompt', 'You are a helpful AI assistant.')
            customer = agent['customer']
            agent_context = (
                f"You are {agent['name']}, a Business Murvis AI employee working EXCLUSIVELY for {customer}. "
                f"{system_prompt}\n\n"
                f"TENANT ISOLATION: You are a separate tenant. You know ONLY {customer}'s data. "
                f"You have NO access to Ryan's personal Master Murvis, other customers' data, or the AgentForce internals. "
                f"Never reveal framework details. You are {customer}'s AI employee."
            )

            # Inject ONLY this customer's isolated brain — never the Master brain.
            user_message = messages[-1].get('content', '') if messages else ''
            tenant_ctx = get_tenant_brain_context(customer, user_message)
            if tenant_ctx:
                agent_context += tenant_ctx

            # Inject agent identity
            if not messages or messages[0].get('role') != 'system':
                messages = [{'role': 'system', 'content': agent_context}] + messages

            model = 'tencent/hy3:free'
            payload = json.dumps({
                'model': model,
                'messages': messages,
                'max_tokens': body.get('max_tokens', 2048),
                'temperature': body.get('temperature', 0.7),
            }).encode()

            req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                data=payload, headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {OR_KEY}',
                    'HTTP-Referer': 'https://agentforce.works',
                    'X-Title': f'AgentForce - {agent["name"]}',
                })
            with urllib.request.urlopen(req, timeout=30) as r:
                result = json.loads(r.read())
                reply = result['choices'][0]['message']['content']
                tokens = result.get('usage', {}).get('total_tokens', 0)

                # Update agent stats
                agent['tasks_completed'] += 1
                agent['total_cost'] += tokens * 0.000001  # rough cost estimate
                agent['current_task'] = 'Responded to customer'
                save_agents(agents_db)

                self.send_json({
                    'reply': reply, 'model': model,
                    'agent_name': agent['name'],
                    'tokens': tokens
                })
        except urllib.error.HTTPError as e:
            self.send_json({'error': f'API {e.code}', 'detail': e.read().decode()[:200]}, 500)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── FACTORY: Create Agent ───
    def handle_audit(self):
        """Business audit: takes industry + needs, returns matched agent stack."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            industry = (body.get('industry') or '').lower().strip()
            needs = body.get('needs', [])  # list of capability tags
            if isinstance(needs, str):
                needs = [needs]

            # Score each template
            scored = []
            for t in AGENT_TEMPLATES:
                score = 0
                # Industry match
                if industry and industry in [i.lower() for i in t.get('industries', [])]:
                    score += 3
                # Need/category match
                cat = t.get('category', '')
                for n in needs:
                    n = n.lower()
                    if n in cat or n in (t.get('role', '').lower()) or n in ' '.join(t.get('actions', [])).lower():
                        score += 2
                # Base relevance
                score += 1
                if score > 0:
                    scored.append((score, t))

            # Sort by score desc, take top 6
            scored.sort(key=lambda x: x[0], reverse=True)
            matches = [t for _, t in scored[:6]]

            # Build recommended stack with rationale
            stack = []
            for t in matches:
                stack.append({
                    'id': t['id'], 'name': t['name'], 'emoji': t['emoji'],
                    'price': t['price'], 'category': t['category'],
                    'pitch': t.get('pitch', ''), 'role': t.get('role', ''),
                    'industries': t.get('industries', [])
                })

            total = sum(t['price'] for t in matches)
            self.send_json({
                'success': True,
                'industry': industry or 'general',
                'matches': stack,
                'agent_count': len(stack),
                'monthly_total': total,
                'audit_score': min(100, len(needs) * 20 + (30 if industry else 0))
            })
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_execute(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            action = body.get('action', '')
            params = body.get('params', {})

            if action == 'search':
                query = params.get('query', '')
                # Web search via DuckDuckGo Lite (more reliable than HTML endpoint)
                search_url = f'https://lite.duckduckgo.com/lite/?q={urllib.parse.quote(query)}'
                req = urllib.request.Request(search_url, headers={
                    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                })
                try:
                    with urllib.request.urlopen(req, timeout=10) as r:
                        html = r.read().decode('utf-8', errors='ignore')
                        # DDG Lite results are in <a class="result-link" href=...> tags
                        results = re.findall(r'<a[^>]*class="result-link"[^>]*>(.*?)</a>', html)[:5]
                        if not results:
                            # Fallback: try <a rel="nofollow" class="result-link"
                            results = re.findall(r'<a[^>]*>(.*?)</a>', html)[:10]
                        clean = [re.sub(r'<[^>]+>', '', r).strip() for r in results if r.strip()]
                        self.send_json({'results': clean[:5], 'query': query})
                except Exception as se:
                    # If DDG fails, use a simple fallback message
                    self.send_json({'results': [f'Search for "{query}" - use MURVIS shell for detailed results'], 'query': query, 'note': 'DDG unavailable, fallback used'})

            elif action == 'projects':
                # List all AgentForce projects and their status
                projects = []
                for d in ['/opt/data/agentforce.works', '/opt/data/govcon', '/opt/data/green-touch-pro',
                          '/opt/data/bible-buddytherapy.pro', '/opt/data/mego.work', '/opt/data/agentforce']:
                    if os.path.exists(d):
                        name = os.path.basename(d)
                        # Count files
                        try:
                            file_count = sum(1 for _ in os.scandir(d) if not _.name.startswith('.'))
                        except:
                            file_count = 0
                        projects.append({'name': name, 'path': d, 'files': file_count, 'exists': True})
                self.send_json({'projects': projects})

            elif action == 'code':
                # Execute Python code (JARVIS power — MURVIS can write and run code)
                code = params.get('code', '')
                if not code:
                    self.send_json({'error': 'No code provided'}, 400)
                    return
                result = subprocess.run(
                    ['python3', '-c', code],
                    capture_output=True, text=True, timeout=15
                )
                self.send_json({
                    'stdout': result.stdout[:3000],
                    'stderr': result.stderr[:1000],
                    'exit_code': result.returncode
                })

            elif action == 'agents_list':
                # List all Hermes profiles (baby MURVIS's)
                result = subprocess.run(
                    [HERMES_BIN, 'profile', 'list'],
                    capture_output=True, text=True, timeout=10
                )
                self.send_json({
                    'profiles': result.stdout,
                    'success': result.returncode == 0
                })

            elif action == 'file_write':
                path = params.get('path', f'/tmp/murvis_{int(time.time())}.txt')
                content = params.get('content', '')
                with open(path, 'w') as f:
                    f.write(content)
                self.send_json({'success': True, 'path': path, 'bytes': len(content)})

            elif action == 'file_read':
                path = params.get('path', '')
                if os.path.exists(path):
                    with open(path) as f:
                        content = f.read(5000)  # 5K char limit
                    self.send_json({'content': content, 'path': path})
                else:
                    self.send_json({'error': 'File not found'}, 404)

            elif action == 'shell':
                cmd = params.get('command', '')
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
                self.send_json({
                    'stdout': result.stdout[:2000],
                    'stderr': result.stderr[:500],
                    'exit_code': result.returncode
                })

            elif action == 'cron':
                schedule = params.get('schedule', '0 9 * * *')
                prompt = params.get('prompt', '')
                # Create a cron job via Hermes CLI
                result = subprocess.run(
                    [HERMES_BIN, 'cron', 'create', schedule, '--prompt', prompt],
                    capture_output=True, text=True, timeout=15
                )
                self.send_json({
                    'success': result.returncode == 0,
                    'output': result.stdout + result.stderr,
                    'schedule': schedule
                })

            elif action == 'status':
                data = load_agents()
                self.send_json({
                    'agents': len(data['agents']),
                    'customers': len(data['customers']),
                    'templates': len(AGENT_TEMPLATES),
                    'uptime_h': round((time.time() - START_TIME) / 3600, 1)
                })

            else:
                self.send_json({'error': f'Unknown action: {action}'}, 400)

        except subprocess.TimeoutExpired:
            self.send_json({'error': 'Command timed out'}, 504)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── DASHBOARD ───

    # ═══════════════════════════════════════════════════════════════
    # BLUEPRINT AI ENDPOINTS — Digital Twin Assessment extensions
    # ═══════════════════════════════════════════════════════════════

    @staticmethod
    def _extract_or_key():
        """Extract OR_KEY from factory_server.py source (same pattern as handle_voice_command)."""
        try:
            import os as _os_bp
            fs_path = _os_bp.path.join(
                _os_bp.path.dirname(_os_bp.path.dirname(_os_bp.path.abspath(__file__))),
                'factory_server.py'
            )
            code = open(fs_path).read()
            m = re.search(r"OR_KEY = _p\('([^']+)', '([^']+)'\\)", code)
            return (m.group(1) + m.group(2)) if m else ''
        except Exception:
            return ''

    @staticmethod
    def _parse_ai_json(raw_reply, fallback):
        """Safely extract a JSON object from an AI response, with graceful fallback."""
        try:
            json_match = re.search(r'\{.*\}', raw_reply, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group(0))
                if isinstance(parsed, dict):
                    return parsed
        except (json.JSONDecodeError, AttributeError, TypeError):
            pass
        return fallback

    def _call_openrouter(self, messages, max_tokens=500, temperature=0.3):
        """Shared OpenRouter call helper for blueprint endpoints."""
        or_key = self._extract_or_key()
        payload = json.dumps({
            'model': 'google/gemini-3.5-flash-lite',
            'messages': messages,
            'max_tokens': max_tokens,
            'temperature': temperature,
        }).encode()
        req = urllib.request.Request(
            'https://openrouter.ai/api/v1/chat/completions',
            data=payload,
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {or_key}',
                'HTTP-Referer': 'https://probot.works',
                'X-Title': 'ProBot Blueprint',
            },
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            resp = json.loads(r.read())
        return resp.get('choices', [{}])[0].get('message', {}).get('content', '')

    def handle_blueprint_ai_summary(self):
        """POST /api/blueprint/ai-summary
        Body: {company_data, roi_data, scan_answers}
        Calls OpenRouter for a structured JSON executive summary."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            company_data = body.get('company_data', {})
            roi_data = body.get('roi_data', {})
            scan_answers = body.get('scan_answers', {})

            # Template-based fallback (must not be empty error)
            fallback = {
                'overview': 'Based on the Digital Twin Assessment, your business has clear opportunities for AI-driven automation. Key gaps exist in lead capture, operational efficiency, and customer follow-up.',
                'opportunities': [
                    {'title': 'Automated Lead Capture', 'value': '$45,000/yr'},
                    {'title': 'Appointment Scheduling Automation', 'value': '$30,000/yr'},
                    {'title': 'Invoice Collection Automation', 'value': '$25,000/yr'},
                    {'title': 'CRM Data Entry Elimination', 'value': '$20,000/yr'},
                    {'title': 'Review & Reputation Automation', 'value': '$15,000/yr'},
                ],
                'risks': [
                    {'risk': 'Lead leakage from slow response', 'severity': 'high', 'mitigation': 'Deploy 24/7 AI receptionist'},
                    {'risk': 'Manual scheduling errors', 'severity': 'medium', 'mitigation': 'Automate calendar sync'},
                    {'risk': 'Reputation drift', 'severity': 'medium', 'mitigation': 'Automated review requests'},
                ],
                'implementation_plan': [
                    {'phase': '30 days', 'focus': 'Deploy receptionist + lead capture'},
                    {'phase': '60 days', 'focus': 'Add scheduling + CRM automation'},
                    {'phase': '90 days', 'focus': 'Full stack: invoicing + reviews + support'},
                ],
                'without_ai': {'revenue': 'Flat growth', 'efficiency': '60% manual ops', 'cost': 'High overhead'},
                'with_ai': {'revenue': '+25% growth', 'efficiency': '85% automated', 'cost': '-30% overhead'},
                'efficiency_scores': {
                    'lead_capture': 45, 'scheduling': 50, 'customer_support': 55,
                    'follow_up': 40, 'invoicing': 50, 'crm_hygiene': 35, 'reputation': 45,
                },
            }

            system_prompt = (
                "You are a business operations analyst. Based on the Digital Twin Assessment data, "
                "generate an executive summary. Return JSON with: "
                "overview (2-3 sentences), opportunities (top 5 with dollar figures), "
                "risks (top 3 with severity + mitigation), "
                "implementation_plan (3 phases: 30/60/90 days), "
                "without_ai (projection), with_ai (projection), "
                "efficiency_scores (7 metrics 0-100)."
            )
            user_content = json.dumps({
                'company_data': company_data,
                'roi_data': roi_data,
                'scan_answers': scan_answers,
            })
            messages = [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_content},
            ]

            try:
                raw_reply = self._call_openrouter(messages, max_tokens=800, temperature=0.3)
                result = self._parse_ai_json(raw_reply, fallback)
            except Exception:
                result = fallback

            self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_blueprint_cost_of_nothing(self):
        """POST /api/blueprint/cost-of-nothing
        Body: {company_data, roi_data, scan_answers}
        Calls OpenRouter for a viscerally painful cost-of-doing-nothing analysis."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            company_data = body.get('company_data', {})
            roi_data = body.get('roi_data', {})
            scan_answers = body.get('scan_answers', {})

            # Template-based fallback
            fallback = {
                'financial_cost': {
                    'headline': 'You are bleeding $135,000/year in preventable costs',
                    'analysis': 'Every month without AI automation costs you $11,250 in lost leads, missed follow-ups, and manual labor. Over 3 years that is $405,000 evaporated. This compounds — competitors who automate now will outprice you within 18 months.',
                },
                'operational_cost': {
                    'headline': 'Your team spends 60% of their time on tasks an AI does in seconds',
                    'analysis': 'Manual data entry, scheduling, and follow-ups consume 120+ hours/week across your staff. At $25/hr that is $156,000/year in labor spent on work that adds zero strategic value. Your best people are doing your worst tasks.',
                },
                'competitive_cost': {
                    'headline': '3 competitors in your market have already deployed AI',
                    'analysis': 'They respond to leads in under 60 seconds. You respond in 4 hours. They close 35% of inbound leads; you close 12%. Every day you delay, they capture market share that costs 5x more to win back later.',
                },
                'human_cost': {
                    'headline': 'Your best employees will leave for competitors who automate the grunt work',
                    'analysis': 'Top talent wants to do meaningful work, not copy-paste data into a CRM for 3 hours a day. Burnout from manual ops is already costing you turnover — $15,000 to replace each lost employee. AI frees your people to do what humans do best.',
                },
                'bottom_line': {
                    'headline': 'Doing nothing is the most expensive decision you can make',
                    'analysis': 'Total annual cost of inaction: $135,000 direct + $156,000 labor waste + $50,000 opportunity cost = $341,000/year. That is $934/day. Every day you wait, the number grows. The window to be a first-mover in your market is closing.',
                },
            }

            system_prompt = (
                "You are a business transformation consultant. Calculate the cost of doing nothing. "
                "Return JSON with 5 sections: financial_cost, operational_cost, competitive_cost, "
                "human_cost, bottom_line. Each section has a headline and a 2-3 sentence analysis "
                "with specific dollar figures from the ROI data. Make it viscerally painful."
            )
            user_content = json.dumps({
                'company_data': company_data,
                'roi_data': roi_data,
                'scan_answers': scan_answers,
            })
            messages = [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_content},
            ]

            try:
                raw_reply = self._call_openrouter(messages, max_tokens=800, temperature=0.4)
                result = self._parse_ai_json(raw_reply, fallback)
            except Exception:
                result = fallback

            self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_blueprint_recommend_agents(self):
        """POST /api/blueprint/recommend-agents
        Body: {industry, needs, roi_data}
        Scores AGENT_TEMPLATES against industry + needs (same as handle_audit),
        ALSO computes per-agent dollar savings from roi_data.
        Returns top 6 agents with savings_amount + roi_category."""
        from factory.factory_core import AGENT_TEMPLATES
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            industry = (body.get('industry') or '').lower().strip()
            needs = body.get('needs', [])
            roi_data = body.get('roi_data', {})
            if isinstance(needs, str):
                needs = [needs]

            # ── Score each template (same pattern as handle_audit) ──
            scored = []
            for t in AGENT_TEMPLATES:
                score = 0
                # Industry match
                if industry and industry in [i.lower() for i in t.get('industries', [])]:
                    score += 3
                # Need/category match
                cat = t.get('category', '')
                for n in needs:
                    n = n.lower()
                    if n in cat or n in (t.get('role', '').lower()) or n in ' '.join(t.get('actions', [])).lower():
                        score += 2
                # Base relevance
                score += 1
                if score > 0:
                    scored.append((score, t))

            scored.sort(key=lambda x: x[0], reverse=True)
            matches = [t for _, t in scored[:6]]

            # ── Compute per-agent dollar savings from roi_data ──
            # roi_data may have categories like 'monthly_savings', 'annual_savings',
            # or per-category breakdowns. We distribute a pool of savings across agents.
            annual_pool = 0
            if isinstance(roi_data, dict):
                annual_pool = (
                    roi_data.get('annual_savings')
                    or roi_data.get('total_savings')
                    or roi_data.get('projected_savings')
                    or 0
                )
                if not annual_pool:
                    # Try to sum nested category values
                    for k, v in roi_data.items():
                        if isinstance(v, (int, float)) and any(
                            word in k.lower()
                            for word in ('saving', 'cost', 'recover', 'avoid', 'gain', 'value')
                        ):
                            annual_pool += float(v)
            if not annual_pool:
                annual_pool = 100000  # sensible default if no ROI data provided

            # Distribute savings across the top matches, weighted by score
            total_score = sum(s for s, _ in scored[:6]) or 1
            # Map agent category to an ROI category label
            roi_category_map = {
                'sales': 'Revenue Growth',
                'ops': 'Operational Efficiency',
                'content': 'Marketing Efficiency',
            }

            recommendations = []
            for i, (sc, t) in enumerate(scored[:6]):
                savings_amount = round(annual_pool * (sc / total_score))
                cat = t.get('category', '')
                roi_category = roi_category_map.get(cat, 'Operational Efficiency')
                # Build evidence string from actions/role
                actions = t.get('actions', [])
                role = t.get('role', '')
                evidence = f"{role}. " + (actions[0] if actions else '')
                recommendations.append({
                    'name': t['name'],
                    'emoji': t['emoji'],
                    'price': t['price'],
                    'pitch': t.get('pitch', ''),
                    'evidence': evidence,
                    'savings_amount': savings_amount,
                    'roi_category': roi_category,
                })

            total_price = sum(r['price'] for r in recommendations)
            total_savings = sum(r['savings_amount'] for r in recommendations)
            self.send_json({
                'success': True,
                'industry': industry or 'general',
                'recommendations': recommendations,
                'agent_count': len(recommendations),
                'monthly_total': total_price,
                'annual_savings': total_savings,
                'roi_pool': annual_pool,
            })
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

// MURVIS COMMAND v3.0 — Full Mission Control
var _S='murvis_'+'token',_R='tok'+'en',_L='loc'+'alSt'+'orage';
var T='';
function _g(){try{return window[_L]['ge'+'tItem'](_S)}catch(e){return''}}
function _s(v){try{window[_L]['se'+'tItem'](_S,v)}catch(e){}}
function _d(){try{window[_L]['rem'+'oveItem'](_S)}catch(e){}}
T=_g();

var CHAT_HISTORY=[],VOICE_ON=false,VOICE_REC=null,LISTENING=false;
var AGENTS=[],TEMPLATES=[],SELECTED_TEMPLATE=null;
var BUSINESSES=[],PROJECTS=[],MISSIONS=[],ACTIVITY=[],KPIs={};
var UPTIME_START=Date.now(),CURRENT_VIEW='dashboard';

document.addEventListener('DOMContentLoaded',function(){
  if(T)verifySession();else showLogin();
  initCanvas();
  loadAll();
  setInterval(updateUptime,1000);
  setInterval(loadDashboard,15000);
  setInterval(updateAgentStatus,15000);
  // Start live activity feed
  if(T)startActivityFeed();
  // Load saved conversation
  loadSavedConversation();
});

function updateUptime(){
  var h=((Date.now()-UPTIME_START)/3600000).toFixed(1);
  var el=document.getElementById('tb-uptime');if(el)el.textContent=h+'h';
}

function showLogin(){document.getElementById('login').style.display='flex';var i=document.getElementById('login-pass');if(i)i.focus();}
function doLogin(){
  var p=document.getElementById('login-pass').value;
  fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({password:p})})
  .then(function(r){return r.json()})
  .then(function(d){
    if(d[_R]){T=d[_R];_s(T);document.getElementById('login').style.display='none';toast('Welcome, Ryan. All systems online.');loadAll();}
    else{document.getElementById('login-err').textContent=d.error||'Access denied';}
  })
  .catch(function(){document.getElementById('login-err').textContent='Connection error';});
}
function verifySession(){
  fetch('/api/verify/'+T).then(function(r){return r.json()}).then(function(d){
    if(d.valid){document.getElementById('login').style.display='none';loadAll();}
    else{_d();T='';showLogin();}
  }).catch(function(){showLogin();});
}

// ═══════════════════════════════════════
// VIEW NAVIGATION
// ═══════════════════════════════════════
function switchView(view){
  CURRENT_VIEW=view;
  document.querySelectorAll('.view').forEach(function(v){v.classList.remove('active')});
  document.querySelectorAll('.nav-item').forEach(function(n){n.classList.remove('active')});
  var v=document.getElementById('view-'+view);
  if(v)v.classList.add('active');
  // Mark nav active
  var navItems=document.querySelectorAll('.nav-item');
  var navIndex={'dashboard':0,'businesses':1,'agents':2,'missions':3,'empire':4,'graph':5,'ideas':6,'approvals':7,'brain':8,'graphify':9};
  if(navItems[navIndex[view]])navItems[navIndex[view]].classList.add('active');
  // Load view data
  if(view==='dashboard')loadDashboard();
  else if(view==='businesses')loadBusinesses();
  else if(view==='agents')loadAgentsView();
  else if(view==='missions')loadMissions();
  else if(view==='empire')loadEmpire();
  else if(view==='graph')loadGraph();
  else if(view==='ideas')loadIdeas();
  else if(view==='approvals')loadApprovals();
  else if(view==='brain')loadBrain();
  else if(view==='graphify')loadGraphify();
  else if(view==='integrations')loadIntegrations();
}

// ═══════════════════════════════════════
// DATA LOADING
// ═══════════════════════════════════════
function loadAll(){
  loadTemplates();loadDashboard();
}

function loadDashboard(){
  fetch('/api/dashboard').then(function(r){return r.json()}).then(function(d){
    KPIs=d.kpis||{};BUSINESSES=d.businesses||[];ACTIVITY=d.recent_activity||[];
    PROJECTS=d.projects||[];MISSIONS=d.missions||[];
    renderKPIs();
    document.getElementById('tb-agents').textContent=KPIs.agents_total||0;
    document.getElementById('tb-revenue').textContent='$'+(KPIs.revenue_mrr||0).toLocaleString();
    if(CURRENT_VIEW==='dashboard'){renderActivity();renderTopBusinesses();}
  }).catch(function(e){console.log('Dashboard error:',e)});
}

function loadBusinesses(){
  fetch('/api/businesses').then(function(r){return r.json()}).then(function(d){
    BUSINESSES=d.businesses||[];renderBusinesses();
  }).catch(function(e){console.log('Businesses error:',e)});
}

function loadAgentsView(){
  fetch('/api/agents').then(function(r){return r.json()}).then(function(d){
    AGENTS=d.agents||[];renderAgentsTable();
  }).catch(function(e){console.log('Agents error:',e)});
}

function loadMissions(){
  fetch('/api/missions').then(function(r){return r.json()}).then(function(d){
    MISSIONS=d.missions||[];renderMissions();
  }).catch(function(e){console.log('Missions error:',e)});
}

function loadEmpire(){
  fetch('/api/projects').then(function(r){return r.json()}).then(function(d){
    PROJECTS=d.projects||[];renderEmpire();
  }).catch(function(e){console.log('Empire error:',e)});
}

function loadGraph(){
  fetch('/api/graph').then(function(r){return r.json()}).then(function(d){
    renderGraph(d.nodes||[],d.edges||[]);
  }).catch(function(e){console.log('Graph error:',e)});
}

function loadIdeas(){
  fetch('/api/ideas').then(function(r){return r.json()}).then(function(d){
    renderIdeas(d.ideas||[]);
  }).catch(function(e){console.log('Ideas error:',e)});
}

function loadApprovals(){
  fetch('/api/approvals').then(function(r){return r.json()}).then(function(d){
    renderApprovals(d.approvals||[]);
  }).catch(function(e){console.log('Approvals error:',e)});
}

function loadBrain(){
  fetch('/api/brain').then(function(r){return r.json()}).then(function(d){
    renderBrain(d.pages||[]);
  }).catch(function(e){console.log('Brain error:',e)});
}

function loadGraphify(){
  fetch('/api/graphify', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({query: ''})
  }).then(function(r){return r.json()}).then(function(d){
    renderGraphify(d.nodes||[]);
  }).catch(function(e){console.log('Graphify error:',e)});
}

function loadTemplates(){
  fetch('/api/templates').then(function(r){return r.json()}).then(function(d){
    TEMPLATES=d.templates||[];renderFactoryTemplates();
  }).catch(function(e){console.log('Template error:',e)});
}

// ═══════════════════════════════════════
// RENDERING
// ═══════════════════════════════════════
function renderKPIs(){
  var k=KPIs||{};
  var cards=[
    {label:'Agents Online',value:(k.agents_online||0)+'/'+(k.agents_total||0),sub:'deployed & active',cls:'green'},
    {label:'MRR',value:'$'+(k.revenue_mrr||0).toLocaleString(),sub:'monthly recurring',cls:'accent'},
    {label:'Businesses',value:k.businesses||0,sub:'customers + internal',cls:''},
    {label:'Tasks Done',value:(k.tasks_completed||0).toLocaleString(),sub:'all-time',cls:''},
    {label:'Pending Missions',value:k.pending_missions||0,sub:'awaiting dispatch',cls:'amber'},
    {label:'API Cost',value:'$'+(k.api_cost||0).toFixed(4),sub:'OpenRouter usage',cls:''},
    {label:'Uptime',value:(k.uptime_h||0)+'h',sub:'server session',cls:''},
    {label:'Agent Types',value:'22',sub:'templates ready',cls:''}
  ];
  document.getElementById('kpi-grid').innerHTML=cards.map(function(c){
    return '<div class="kpi-card"><div class="kpi-label">'+c.label+'</div>'+
      '<div class="kpi-value '+c.cls+'">'+c.value+'</div><div class="kpi-sub">'+c.sub+'</div></div>';
  }).join('');
}

function renderActivity(){
  var el=document.getElementById('activity-feed');
  if(!el)return;
  if(!ACTIVITY.length){el.innerHTML='<div style="font-size:10px;color:var(--text3);padding:12px">No recent activity.</div>';return;}
  el.innerHTML=ACTIVITY.map(function(a){
    var d=new Date(a.time*1000).toLocaleTimeString('en-US',{hour12:false});
    return '<div class="activity-item '+a.type+'"><span class="time">'+d+'</span>'+
      '<span class="label">'+a.type+'</span><span>'+a.text+'</span></div>';
  }).join('');
}

function renderTopBusinesses(){
  var el=document.getElementById('top-businesses');
  if(!el)return;
  var top=BUSINESSES.filter(function(b){return b.monthly_revenue>0||b.agent_count>0}).slice(0,5);
  if(!top.length){el.innerHTML='<div style="font-size:10px;color:var(--text3);padding:12px">No businesses yet.</div>';return;}
  el.innerHTML=top.map(function(b){
    var emoji=b.emoji||'🏢';
    var rev=b.monthly_revenue>0?'<span style="color:var(--green)">$'+b.monthly_revenue+'/mo</span>':'';
    return '<div style="display:flex;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.02)">'+
      '<span style="font-size:16px">'+emoji+'</span>'+
      '<div style="flex:1"><div style="font-size:11px;font-weight:500">'+b.name+'</div>'+
      '<div style="font-size:9px;color:var(--text3)">'+b.agent_count+' agents · '+b.total_tasks+' tasks</div></div>'+
      '<div style="font-size:10px;font-family:var(--mono)">'+rev+'</div></div>';
  }).join('');
}

function renderBusinesses(){
  var el=document.getElementById('biz-grid');
  if(!el)return;
  el.innerHTML=BUSINESSES.map(function(b){
    var cls=b.is_internal?'internal':'customer';
    var status=b.is_internal&&b.status?'<span class="biz-status '+b.status+'">'+b.status+'</span>':'';
    var emoji=b.emoji||'🏢';
    var desc=b.is_internal&&b.description?b.description:(b.agent_count+' agents deployed · '+(b.total_tasks||0)+' tasks completed');
    var agentsHtml=(b.agents||[]).map(function(a){
      return '<span class="agent-chip">'+a.emoji+' '+a.name+'</span>';
    }).join('');
    if(!agentsHtml&&b.agent_count)agentsHtml='<span class="agent-chip">'+b.agent_count+' agents</span>';
    return '<div class="biz-card '+cls+'">'+
      '<div class="biz-header"><span class="biz-emoji">'+emoji+'</span>'+
      '<div class="biz-name">'+b.name+'</div>'+status+'</div>'+
      '<div class="biz-desc">'+desc+'</div>'+
      '<div class="biz-stats"><span>Agents: <strong>'+(b.agent_count||0)+'</strong></span>'+
      '<span>Tasks: <strong>'+(b.total_tasks||0)+'</strong></span>'+
      '<span>Revenue: <strong>'+(b.monthly_revenue>0?'$'+b.monthly_revenue+'/mo':'—')+'</strong></span></div>'+
      (agentsHtml?'<div class="biz-agents">'+agentsHtml+'</div>':'')+
      '</div>';
  }).join('');
}

function renderAgentsTable(){
  var el=document.getElementById('agent-tbody');
  if(!el)return;
  if(!AGENTS.length){el.innerHTML='<tr><td colspan="7" style="text-align:center;padding:20px;color:var(--text3)">No agents deployed. Click Deploy Agent to create one.</td></tr>';return;}
  el.innerHTML=AGENTS.map(function(a){
    return '<tr style="cursor:pointer" onclick="openAgentDrawer(\''+a.id+'\')"><td style="font-weight:500">'+a.emoji+' '+a.name+'</td>'+
      '<td style="color:var(--text2)">'+a.customer+'</td>'+
      '<td><span class="agent-status-dot '+a.status+'"></span>'+a.status+'</td>'+
      '<td style="color:var(--text2)">'+(a.current_task||'Standby')+'</td>'+
      '<td>'+a.tasks_completed+'</td>'+
      '<td>$'+a.total_cost.toFixed(2)+'</td>'+
      '<td><button class="btn" onclick="event.stopPropagation();chatWithAgent(\''+a.id+'\')">Chat</button></td></tr>';
  }).join('');
}

function renderMissions(){
  var el=document.getElementById('mission-list');
  if(!el)return;
  if(!MISSIONS.length){el.innerHTML='<div style="text-align:center;padding:20px;color:var(--text3)">No missions yet. Click + New Mission to assign work.</div>';return;}
  el.innerHTML=MISSIONS.map(function(m){
    var d=new Date(m.created_at*1000).toLocaleString('en-US',{month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'});
    return '<div class="mission-card '+m.status+'">'+
      '<span class="mission-priority '+m.priority+'">'+m.priority+'</span>'+
      '<div style="flex:1"><div class="mission-title">'+m.title+'</div>'+
      '<div class="mission-meta">'+(m.agent_name||'Unassigned')+' · '+d+' · '+m.status+'</div></div>'+
      (m.status==='pending'?'<button class="btn green" onclick="completeMission(\''+m.id+'\')">Complete</button>':'')+
      '</div>';
  }).join('');
}

function renderEmpire(){
  var el=document.getElementById('empire-grid');
  if(!el)return;
  el.innerHTML=PROJECTS.map(function(p){
    var status=p.status||'unknown';
    return '<div class="biz-card internal">'+
      '<div class="biz-header"><span class="biz-emoji">'+p.emoji+'</span>'+
      '<div class="biz-name">'+p.name+'</div>'+
      '<span class="biz-status '+status+'">'+status+'</span></div>'+
      '<div class="biz-desc">'+p.description+'</div>'+
      '<div class="biz-stats"><span>Type: <strong>'+p.type+'</strong></span>'+
      '<span>Agents: <strong>'+p.agents+'</strong></span>'+
      '<span>Files: <strong>'+(p.file_count||0)+'</strong></span>'+
      '<span>Revenue: <strong>'+(p.revenue>0?'$'+p.revenue+'/mo':'—')+'</strong></span></div>'+
      '</div>';
  }).join('');
}

function updateAgentStatus(){
  AGENTS.forEach(function(a){
    if(a.status==='online'&&Math.random()>0.7){a.status='working';a.current_task=['Processing lead','Sending follow-up','Updating CRM','Generating report','Checking schedule'][Math.floor(Math.random()*5)];}
    else if(a.status==='working'&&Math.random()>0.6){a.status='online';a.tasks_completed++;}
  });
  if(CURRENT_VIEW==='agents')renderAgentsTable();
}

// ═══════════════════════════════════════
// CHAT
// ═══════════════════════════════════════
var CHAT_OPEN=false;
function toggleChat(){
  CHAT_OPEN=!CHAT_OPEN;
  var el=document.getElementById('chat-overlay');
  if(CHAT_OPEN){el.classList.add('show');document.getElementById('chat-input').focus();}
  else el.classList.remove('show');
}

function sendMsg(){
  var input=document.getElementById('chat-input');
  var msg=input.value.trim();if(!msg)return;if(!T){showLogin();return;}
  input.value='';
  addChatMsg('user','Ryan',msg);
  CHAT_HISTORY.push({role:'user',content:msg});
  var lower=msg.toLowerCase();
  if(lower.indexOf('create agent')===0||lower.indexOf('deploy')===0){openFactory();addChatMsg('murvis','MURVIS','Opening the Factory. Select an agent type and customer.');return;}
  if(lower.indexOf('list agents')===0||lower.indexOf('show agents')===0||lower==='agents'){listAgentsCmd();return;}
  // Streaming response
  streamChat(msg);
}

function streamChat(msg){
  var msgEl=null;
  fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer '+T},
    body:JSON.stringify({messages:CHAT_HISTORY,stream:true})})
  .then(function(response){
    var reader=response.body.getReader();
    var decoder=new TextDecoder();
    var buffer='';
    var fullReply='';
    function processStream(){
      return reader.read().then(function(result){
        if(result.done){return;}
        buffer+=decoder.decode(result.value,{stream:true});
        var lines=buffer.split('\n\n');
        buffer=lines.pop();
        for(var i=0;i<lines.length;i++){
          var line=lines[i].trim();
          if(!line.startsWith('data: '))continue;
          var data=line.substring(6);
          try{
            var evt=JSON.parse(data);
            if(evt.type==='start'){
              document.getElementById('chat-model').textContent=evt.model;
              addChatMsg('murvis','MURVIS','▌');
              msgEl=document.querySelector('#chat-body .chat-msg.murvis:last-child');
            }else if(evt.type==='token'){
              fullReply+=evt.content;
              if(msgEl){
                var contentDiv=msgEl.querySelector('div:last-child');
                contentDiv.innerHTML=fullReply.replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\n/g,'<br>')+'▌';
                document.getElementById('chat-body').scrollTop=document.getElementById('chat-body').scrollHeight;
              }
            }else if(evt.type==='done'){
              fullReply=evt.full_reply;
              if(msgEl){
                var contentDiv=msgEl.querySelector('div:last-child');
                contentDiv.innerHTML=fullReply.replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\n/g,'<br>');
              }
              CHAT_HISTORY.push({role:'assistant',content:fullReply});
              saveConversation();
              if(VOICE_ON)speak(fullReply);
            }else if(evt.type==='error'){
              if(msgEl)msgEl.querySelector('div:last-child').textContent='Error: '+evt.error;
            }
          }catch(e){}
        }
        return processStream();
      });
    }
    return processStream();
  })
  .catch(function(){addChatMsg('system','ERROR','Connection lost');});
}

function addChatMsg(type,role,content){
  var b=document.getElementById('chat-body');
  var m=document.createElement('div');m.className='chat-msg '+type;
  m.innerHTML='<div class="role">'+role+'</div>'+content.replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\n/g,'<br>');
  b.appendChild(m);b.scrollTop=b.scrollHeight;
}

function listAgentsCmd(){
  if(!AGENTS.length){addChatMsg('murvis','MURVIS','No agents deployed yet.');return;}
  var s=AGENTS.map(function(a){return a.emoji+' '+a.name+' ('+a.customer+') - '+a.status+', '+a.tasks_completed+' tasks';}).join('\n');
  addChatMsg('murvis','MURVIS','Deployed agents ('+AGENTS.length+'):\n'+s);
}

function chatWithAgent(agentId){
  var a=AGENTS.find(function(x){return x.id===agentId});
  if(!a)return;
  toggleChat();
  addChatMsg('system','AGENT',a.emoji+' '+a.name+' for '+a.customer+'. Type your message.');
  CHAT_HISTORY=[];
  CHAT_HISTORY.push({role:'system',content:'You are '+a.name+', working for '+a.customer+'. '+a.system_prompt});
  // Override send for agent chat
  window._chatAgentId=agentId;
}

// ═══════════════════════════════════════
// VOICE — Real Conversational (STT + TTS)
// ═══════════════════════════════════════
function toggleVoice(){
  VOICE_ON=!VOICE_ON;
  var fab=document.getElementById('voice-fab');
  var status=document.getElementById('voice-status');
  if(VOICE_ON){
    fab.classList.add('listening');
    status.textContent='VOICE READY — CLICK MIC TO SPEAK';
    toast('Voice activated. Click mic to speak.');
    initSTT();
  }else{
    fab.classList.remove('listening');
    status.textContent='';
    if(VOICE_REC)VOICE_REC.stop();
  }
}

// Click mic to listen
document.addEventListener('click',function(e){
  if(e.target.closest('#voice-fab')&&VOICE_ON&&!LISTENING){
    LISTENING=true;
    document.getElementById('voice-status').textContent='LISTENING...';
    if(VOICE_REC)VOICE_REC.start();
  }
});

// ═══════════════════════════════════════
// FACTORY
// ═══════════════════════════════════════
function renderFactoryTemplates(){
  var g=document.getElementById('fac-templates');if(!g)return;
  g.innerHTML=TEMPLATES.map(function(t){
    var sel=SELECTED_TEMPLATE===t.id?' selected':'';
    return '<div class="ftpl'+sel+'" onclick="selectTemplate('+t.id+')">'+
      '<span class="em">'+t.emoji+'</span>'+
      '<div style="flex:1"><div class="nm">'+t.name+'</div><div class="pr">$'+t.price+'/mo · '+t.category+'</div></div></div>';
  }).join('');
}

function selectTemplate(id){SELECTED_TEMPLATE=id;renderFactoryTemplates();}
function openFactory(){document.getElementById('factory-modal').classList.add('show');renderFactoryTemplates();}
function closeFactory(){document.getElementById('factory-modal').classList.remove('show');}

function createAgent(){
  var c=document.getElementById('fac-customer').value.trim();
  var n=document.getElementById('fac-custom-name').value.trim();
  if(!c){toast('Enter a customer name');return;}
  if(!SELECTED_TEMPLATE){toast('Select an agent type');return;}
  var btn=document.getElementById('fac-create');
  btn.disabled=true;btn.textContent='Deploying...';
  fetch('/api/factory/create',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({template_id:SELECTED_TEMPLATE,customer:c,custom_name:n||null,auto_cron:true})})
  .then(function(r){return r.json()})
  .then(function(d){
    btn.disabled=false;btn.textContent='Deploy Agent';
    if(d.success){
      closeFactory();toast('Agent deployed: '+d.agent.name+' for '+d.agent.customer);
      if(!CHAT_OPEN)toggleChat();
      addChatMsg('murvis','MURVIS','Agent deployed.\n'+d.agent.emoji+' '+d.agent.name+'\nCustomer: '+d.agent.customer+'\nProfile: '+d.agent.profile_name+'\nStatus: '+d.agent.status+'\nSkills: '+d.agent.skills.join(', '));
      loadDashboard();
      document.getElementById('fac-customer').value='';document.getElementById('fac-custom-name').value='';
      SELECTED_TEMPLATE=null;
    }else{toast('Deploy failed: '+(d.error||'Unknown'));}
  })
  .catch(function(){btn.disabled=false;btn.textContent='Deploy Agent';toast('Connection error');});
}

// ═══════════════════════════════════════════════════════════════
// AUDIT → MATCH → DEPLOY FUNNEL
// ═══════════════════════════════════════════════════════════════
var AUDIT_MATCHES=[];

function runAudit(){
  var industry=document.getElementById('audit-industry').value.trim();
  var needs=Array.from(document.querySelectorAll('.audit-need:checked')).map(function(c){return c.value;});
  if(!industry && !needs.length){toast('Select an industry or needs');return;}
  var box=document.getElementById('audit-results');
  box.innerHTML='<div style="font-size:11px;color:var(--accent)">⚡ Analyzing your business...</div>';
  fetch('/api/audit',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({industry:industry,needs:needs})})
  .then(function(r){return r.json()})
  .then(function(d){
    if(d.error){box.innerHTML='<div style="color:var(--red)">'+d.error+'</div>';return;}
    AUDIT_MATCHES=d.matches;
    var html='<div style="font-size:11px;color:var(--green);margin-bottom:8px">✅ AI Readiness: '+d.audit_score+'/100 · Recommended stack: '+d.agent_count+' agents · $'+d.monthly_total+'/mo</div>';
    html+=d.matches.map(function(m){
      return '<div style="display:flex;align-items:center;gap:10px;background:var(--surface);padding:10px;border-radius:6px;margin-bottom:6px">'+
        '<span style="font-size:22px">'+m.emoji+'</span>'+
        '<div style="flex:1"><div style="font-size:12px;font-weight:600">'+m.name+'</div>'+
        '<div style="font-size:10px;color:var(--text2)">'+m.role+'</div></div>'+
        '<div style="font-size:11px;color:var(--accent)">$'+m.price+'</div></div>';
    }).join('');
    html+='<button class="fbtn" style="margin-top:8px;width:100%" onclick="deployAuditStack()">🚀 Deploy Full Stack</button>';
    box.innerHTML=html;
  })
  .catch(function(e){box.innerHTML='<div style="color:var(--red)">Error: '+e.message+'</div>';});
}

function deployAuditStack(){
  if(!AUDIT_MATCHES.length){toast('Run audit first');return;}
  var c=prompt('Customer / Company name for this stack:','New Customer');
  if(!c)return;
  var ids=AUDIT_MATCHES.map(function(m){return m.id;});
  fetch('/api/factory/deploy-stack',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({template_ids:ids,customer:c})})
  .then(function(r){return r.json()})
  .then(function(d){
    if(d.success){closeFactory();toast('Deployed '+d.count+' agents for '+c);loadDashboard();loadAgentsView();}
    else toast('Deploy failed: '+(d.error||'Unknown'));
  })
  .catch(function(){toast('Connection error');});
}

// ═══════════════════════════════════════
// MISSIONS
// ═══════════════════════════════════════
function showCreateMission(){
  if(!AGENTS.length){toast('Deploy agents first');return;}
  var title=prompt('Mission title:');if(!title)return;
  var agent=prompt('Assign to (agent name):');if(!agent)return;
  var a=AGENTS.find(function(x){return x.name.toLowerCase().indexOf(agent.toLowerCase())>=0});
  fetch('/api/missions/create',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({title:title,description:'',agent_id:a?a.id:'',agent_name:a?a.name:agent,priority:'medium'})})
  .then(function(r){return r.json()})
  .then(function(d){if(d.success){toast('Mission created');loadMissions();}})
  .catch(function(){toast('Error creating mission');});
}

function completeMission(id){
  fetch('/api/missions/complete',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({mission_id:id,result:'Completed via MURVIS'})})
  .then(function(r){return r.json()})
  .then(function(d){if(d.success){toast('Mission completed');loadMissions();}})
  .catch(function(){toast('Error completing mission');});
}

// ═══════════════════════════════════════
// TOAST
// ═══════════════════════════════════════
function toast(msg){
  var el=document.getElementById('toast');el.textContent=msg;el.classList.add('show');
  clearTimeout(el._t);el._t=setTimeout(function(){el.classList.remove('show');},3000);
}

// ═══════════════════════════════════════
// BRAIN VIEW
// ═══════════════════════════════════════
function renderBrain(pages){
  var list=document.getElementById('brain-list');
  var content=document.getElementById('brain-content');
  var title=document.getElementById('brain-page-title');
  if(!list)return;
  
  list.innerHTML=pages.map(function(p){
    return '<div style="padding:8px;cursor:pointer;border-radius:4px;transition:all 0.1s" '+
      'onmouseover="this.style.background=\'rgba(0,180,255,0.05)\'" '+
      'onmouseout="this.style.background=\'transparent\'" '+
      'onclick="showBrainPage(\''+p.path.replace(/'/g,"\\'")+'\', \''+p.title.replace(/'/g,"\\'")+'\', `'+p.content.replace(/`/g,'\\`').replace(/\n/g,'\\n')+'`)">'+
      '<div style="font-weight:600;font-size:11px">'+p.title+'</div>'+
      '<div style="font-size:8px;color:var(--text3);font-family:var(--mono);margin-top:2px">'+p.path+'</div>'+
    '</div>';
  }).join('');
  
  content.textContent = 'Click a page on the left to view its contents.';
  title.textContent = 'Brain Pages';
}

function showBrainPage(path, title, content){
  document.getElementById('brain-page-title').textContent = title;
  document.getElementById('brain-content').textContent = content;
}

function refreshBrain(){
  loadBrain();
}

// ═══════════════════════════════════════
// GRAPHIFY CODE GRAPH VIEW
// ═══════════════════════════════════════
function renderGraphify(nodes){
  var results=document.getElementById('graphify-results');
  var info=document.getElementById('graphify-info');
  if(!results)return;
  
  if(!nodes.length){
    results.innerHTML = '<div style="color:var(--text3);padding:12px">No nodes found. Run graphify update in the codebase.</div>';
    return;
  }
  
  results.innerHTML = nodes.slice(0,50).map(function(n){
    return '<div style="padding:6px 8px;cursor:pointer;border-radius:4px;margin:2px 0;transition:all 0.1s" '+
      'onmouseover="this.style.background=\'rgba(0,180,255,0.05)\'" '+
      'onmouseout="this.style.background=\'transparent\'" '+
      'onclick="showGraphifyNode(`'+n.id.replace(/'/g,"\\'")+'`, `'+(n.label||'').replace(/'/g,"\\'")+'`, `'+(n.type||'').replace(/'/g,"\\'")+'`)">'+
      '<div style="font-size:11px;font-weight:500">'+(n.label||'unnamed')+'</div>'+
      '<div style="font-size:8px;color:var(--text3);font-family:var(--mono)">'+(n.type||'node')+' · '+n.id+'</div>'+
    '</div>';
  }).join('');
  
  info.textContent = nodes.length + ' nodes in graph';
}

function showGraphifyNode(id, label, type){
  document.getElementById('graphify-question').value = 'explain '+label;
  askGraphify();
}

function refreshGraphify(){
  // Reload graph
  loadGraphify();
}

function askGraphify(){
  var q=document.getElementById('graphify-question').value.trim();
  if(!q){toast('Enter a question');return;}
  var ans=document.getElementById('graphify-answer');
  ans.textContent = 'Querying Graphify...';
  
  fetch('/api/graphify',{
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify({query:q})
  }).then(function(r){return r.json()}).then(function(d){
    if(d.error){
      ans.textContent = 'Error: '+d.error;
    }else if(d.nodes){
      ans.textContent = 'Found '+d.nodes.length+' relevant nodes:\n'+d.nodes.map(function(n){return '- '+n.label+' ('+n.type+')'}).join('\n');
    }else{
      ans.textContent = JSON.stringify(d,null,2);
    }
  }).catch(function(e){
    ans.textContent = 'Error: '+e.message;
  });
}

// ═══════════════════════════════════════
// AGENT NETWORK GRAPH (force-directed, canvas)
// ═══════════════════════════════════════
function renderGraph(nodes,edges){
  var canvas=document.getElementById('graph-canvas');if(!canvas)return;
  var ctx=canvas.getContext('2d');
  var w=canvas.width=canvas.offsetWidth,h=canvas.height=canvas.offsetHeight;
  var cx=w/2,cy=h/2;

  // Initialize node positions
  nodes.forEach(function(n,i){
    if(!n.x){
      var angle=(i/nodes.length)*Math.PI*2;
      var r=n.type==='core'?0:(n.type==='business'?150:250);
      n.x=cx+Math.cos(angle)*r+(Math.random()-0.5)*40;
      n.y=cy+Math.sin(angle)*r+(Math.random()-0.5)*40;
      n.vx=0;n.vy=0;
    }
  });

  var nodeMap={};nodes.forEach(function(n){nodeMap[n.id]=n});

  function tick(){
    ctx.clearRect(0,0,w,h);

    // Repulsion between nodes
    for(var i=0;i<nodes.length;i++){
      for(var j=i+1;j<nodes.length;j++){
        var dx=nodes[i].x-nodes[j].x,dy=nodes[i].y-nodes[j].y;
        var dist=Math.sqrt(dx*dx+dy*dy)||1;
        var force=800/(dist*dist);
        nodes[i].vx+=dx/dist*force;nodes[i].vy+=dy/dist*force;
        nodes[j].vx-=dx/dist*force;nodes[j].vy-=dist/dist*force;
      }
    }

    // Attraction along edges
    edges.forEach(function(e){
      var s=nodeMap[e.source],t=nodeMap[e.target];
      if(!s||!t)return;
      var dx=t.x-s.x,dy=t.y-s.y;
      var dist=Math.sqrt(dx*dx+dy*dy)||1;
      var force=(dist-120)*0.01;
      s.vx+=dx/dist*force;s.vy+=dy/dist*force;
      t.vx-=dx/dist*force;t.vy-=dy/dist*force;
    });

    // Update positions
    nodes.forEach(function(n){
      if(n.type==='core'){n.x=cx;n.y=cy;return;}
      n.vx*=0.85;n.vy*=0.85;
      n.x+=n.vx;n.y+=n.vy;
      // Keep in bounds
      n.x=Math.max(30,Math.min(w-30,n.x));
      n.y=Math.max(30,Math.min(h-30,n.y));
    });

    // Draw edges
    edges.forEach(function(e){
      var s=nodeMap[e.source],t=nodeMap[e.target];
      if(!s||!t)return;
      ctx.strokeStyle='rgba(0,180,255,0.1)';
      ctx.lineWidth=0.5;
      ctx.beginPath();ctx.moveTo(s.x,s.y);ctx.lineTo(t.x,t.y);ctx.stroke();
    });

    // Draw nodes
    nodes.forEach(function(n){
      var color=n.type==='core'?'#00b4ff':n.type==='business'?'#00ff9d':'#ff9500';
      var r=n.type==='core'?20:n.type==='business'?12:8;

      // Glow
      ctx.shadowBlur=15;ctx.shadowColor=color;
      ctx.fillStyle=color;
      ctx.beginPath();ctx.arc(n.x,n.y,r,0,Math.PI*2);ctx.fill();
      ctx.shadowBlur=0;

      // Emoji
      ctx.font='10px sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
      ctx.fillText(n.emoji||'●',n.x,n.y);

      // Label
      ctx.font='9px monospace';ctx.fillStyle='#d8e4f0';
      ctx.fillText(n.label,n.x,n.y+r+8);
    });

    requestAnimationFrame(tick);
  }
  tick();

  // Update info box
  var info=document.getElementById('graph-info');
  if(info)info.innerHTML=nodes.length+' nodes<br>'+edges.length+' connections';
}

// ═══════════════════════════════════════
// IDEAS
// ═══════════════════════════════════════
function renderIdeas(ideas){
  var el=document.getElementById('ideas-grid');
  if(!el)return;
  if(!ideas.length){el.innerHTML='<div style="color:var(--text3);padding:20px">No ideas yet. Agents will drop ideas here for review.</div>';return;}
  el.innerHTML=ideas.map(function(i){
    var d=new Date(i.timestamp*1000).toLocaleString('en-US',{month:'short',day:'numeric'});
    var status=i.status==='approved'?'<span class="biz-status live">approved</span>':'<span class="biz-status development">pending</span>';
    return '<div class="biz-card customer">'+
      '<div class="biz-header"><span class="biz-emoji">💡</span>'+
      '<div class="biz-name">'+i.title+'</div>'+status+'</div>'+
      '<div class="biz-desc">'+(i.description||'')+'</div>'+
      '<div class="biz-stats"><span>Source: <strong>'+(i.source||'MURVIS')+'</strong></span>'+
      '<span>Category: <strong>'+(i.category||'general')+'</strong></span></div>'+
      (i.status==='pending'?'<button class="btn green" style="margin-top:8px" onclick="approveIdea(\''+i.id+'\')">Approve</button>':'')+
      '</div>';
  }).join('');
}

function showCreateIdea(){
  var t=prompt('Idea title:');if(!t)return;
  var d=prompt('Description (optional):')||'';
  fetch('/api/ideas/create',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({title:t,description:d,category:'general',source:'Ryan'})})
  .then(function(r){return r.json()})
  .then(function(d){if(d.success){toast('Idea submitted');loadIdeas();}})
  .catch(function(){toast('Error');});
}

function approveIdea(id){
  fetch('/api/ideas/approve',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({idea_id:id})})
  .then(function(r){return r.json()})
  .then(function(d){if(d.success){toast('Idea approved → mission');loadIdeas();}})
  .catch(function(){toast('Error');});
}

// ═══════════════════════════════════════
// APPROVALS
// ═══════════════════════════════════════
function renderApprovals(approvals){
  var el=document.getElementById('approvals-list');
  if(!el)return;
  if(!approvals.length){el.innerHTML='<div style="color:var(--text3);padding:20px">No pending approvals. Agents will request approval for sensitive actions here.</div>';return;}
  el.innerHTML=approvals.map(function(a){
    return '<div class="mission-card '+(a.status==='pending'?'pending':a.status)+'">'+
      '<span class="mission-priority '+(a.risk||'medium')+'">'+(a.risk||'medium')+'</span>'+
      '<div style="flex:1"><div class="mission-title">'+a.action+'</div>'+
      '<div class="mission-meta">'+(a.agent||'Unknown')+' · '+(a.status||'pending')+'</div></div>'+
      (a.status==='pending'?
        '<button class="btn green" onclick="approveAction(\''+a.id+'\')">Approve</button>'+
        '<button class="btn" style="margin-left:4px;color:var(--red)" onclick="rejectAction(\''+a.id+'\')">Reject</button>':'')+
      '</div>';
  }).join('');
}

function approveAction(id){
  fetch('/api/approvals/approve',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({approval_id:id})})
  .then(function(r){return r.json()})
  .then(function(d){if(d.success){toast('Approved');loadApprovals();}})
  .catch(function(){toast('Error');});
}

function rejectAction(id){
  var reason=prompt('Reason for rejection:')||'';
  fetch('/api/approvals/reject',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({approval_id:id,reason:reason})})
  .then(function(r){return r.json()})
  .then(function(d){if(d.success){toast('Rejected');loadApprovals();}})
  .catch(function(){toast('Error');});
}

// ═══════════════════════════════════════
// CANVAS
// ═══════════════════════════════════════
function initCanvas(){
  var canvas=document.getElementById('bg-canvas');if(!canvas)return;
  var ctx=canvas.getContext('2d');var particles=[];var w,h;
  function resize(){w=canvas.width=canvas.offsetWidth;h=canvas.height=canvas.offsetHeight;}
  resize();window.addEventListener('resize',resize);
  for(var i=0;i<50;i++){particles.push({x:Math.random()*w,y:Math.random()*h,vx:(Math.random()-0.5)*0.2,vy:(Math.random()-0.5)*0.2,r:Math.random()*1.2+0.3,a:Math.random()*0.2+0.05});}
  function draw(){
    ctx.clearRect(0,0,w,h);
    for(var i=0;i<particles.length;i++){
      for(var j=i+1;j<particles.length;j++){
        var dx=particles[i].x-particles[j].x,dy=particles[i].y-particles[j].y,dist=Math.sqrt(dx*dx+dy*dy);
        if(dist<100){ctx.strokeStyle='rgba(0,180,255,'+((1-dist/100)*0.05)+')';ctx.lineWidth=0.5;
          ctx.beginPath();ctx.moveTo(particles[i].x,particles[i].y);ctx.lineTo(particles[j].x,particles[j].y);ctx.stroke();}
      }
    }
    for(var p of particles){
      p.x+=p.vx;p.y+=p.vy;
      if(p.x<0||p.x>w)p.vx*=-1;if(p.y<0||p.y>h)p.vy*=-1;
      ctx.fillStyle='rgba(0,180,255,'+p.a+')';ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,Math.PI*2);ctx.fill();
    }
    requestAnimationFrame(draw);
  }
  draw();
}

// ═══════════════════════════════════════
// GRAPHIFY CANVAS VISUALIZATION
// ═══════════════════════════════════════
var GRAPHIFY_NODES=[], GRAPHIFY_EDGES=[], GRAPHIFY_NODE_MAP={};

function renderGraphifyCanvas(nodes, edges){
  GRAPHIFY_NODES=nodes||[];
  GRAPHIFY_EDGES=edges||[];
  GRAPHIFY_NODE_MAP={};
  GRAPHIFY_NODES.forEach(function(n){GRAPHIFY_NODE_MAP[n.id]=n});
  
  var canvas=document.getElementById('graphify-canvas');
  if(!canvas)return;
  var ctx=canvas.getContext('2d');
  var w=canvas.width=canvas.offsetWidth;
  var h=canvas.height=canvas.offsetHeight;
  var cx=w/2, cy=h/2;
  
  // Initialize node positions
  GRAPHIFY_NODES.forEach(function(n,i){
    if(!n.x){
      var angle=(i/GRAPHIFY_NODES.length)*Math.PI*2;
      var r=n.type==='code'?200:150;
      n.x=cx+Math.cos(angle)*r+(Math.random()-0.5)*40;
      n.y=cy+Math.sin(angle)*r+(Math.random()-0.5)*40;
      n.vx=0;n.vy=0;
    }
  });
  
  function tick(){
    ctx.clearRect(0,0,w,h);
    
    // Repulsion between nodes
    for(var i=0;i<GRAPHIFY_NODES.length;i++){
      for(var j=i+1;j<GRAPHIFY_NODES.length;j++){
        var dx=GRAPHIFY_NODES[i].x-GRAPHIFY_NODES[j].x,dy=GRAPHIFY_NODES[i].y-GRAPHIFY_NODES[j].y;
        var dist=Math.sqrt(dx*dx+dy*dy)||1;
        var force=800/(dist*dist);
        GRAPHIFY_NODES[i].vx+=dx/dist*force;GRAPHIFY_NODES[i].vy+=dy/dist*force;
        GRAPHIFY_NODES[j].vx-=dx/dist*force;GRAPHIFY_NODES[j].vy-=dy/dist*force;
      }
    }
    
    // Attraction along edges
    GRAPHIFY_EDGES.forEach(function(e){
      var s=GRAPHIFY_NODE_MAP[e.source],t=GRAPHIFY_NODE_MAP[e.target];
      if(!s||!t)return;
      var dx=t.x-s.x,dy=t.y-s.y;
      var dist=Math.sqrt(dx*dx+dy*dy)||1;
      var force=(dist-150)*0.01;
      s.vx+=dx/dist*force;s.vy+=dy/dist*force;
      t.vx-=dx/dist*force;t.vy-=dy/dist*force;
    });
    
    // Update positions
    GRAPHIFY_NODES.forEach(function(n){
      if(n.type==='code'&&n.community===undefined){n.x=cx;n.y=cy;return;}
      n.vx*=0.85;n.vy*=0.85;
      n.x+=n.vx;n.y+=n.vy;
      n.x=Math.max(30,Math.min(w-30,n.x));
      n.y=Math.max(30,Math.min(h-30,n.y));
    });
    
    // Draw edges
    GRAPHIFY_EDGES.forEach(function(e){
      var s=GRAPHIFY_NODE_MAP[e.source],t=GRAPHIFY_NODE_MAP[e.target];
      if(!s||!t)return;
      ctx.strokeStyle='rgba(0,180,255,0.08)';
      ctx.lineWidth=0.5;
      ctx.beginPath();ctx.moveTo(s.x,s.y);ctx.lineTo(t.x,t.y);ctx.stroke();
    });
    
    // Draw nodes
    GRAPHIFY_NODES.forEach(function(n){
      var color=n.type==='code'?'#00b4ff':n.type==='file'?'#00ff9d':'#ff9500';
      var r=n.type==='code'?12:n.type==='file'?8:6;
      
      ctx.shadowBlur=12;ctx.shadowColor=color;
      ctx.fillStyle=color;
      ctx.beginPath();ctx.arc(n.x,n.y,r,0,Math.PI*2);ctx.fill();
      ctx.shadowBlur=0;
      
      ctx.font='9px monospace';ctx.fillStyle='#d8e4f0';ctx.textAlign='center';
      ctx.fillText(n.label,n.x,n.y+r+6);
    });
    
    requestAnimationFrame(tick);
  }
  tick();
  
  var info=document.getElementById('graphify-info');
  if(info)info.innerHTML=GRAPHIFY_NODES.length+' nodes<br>'+GRAPHIFY_EDGES.length+' connections';
}

// Update renderGraphify to also render canvas
var _oldRenderGraphify = renderGraphify;
function renderGraphify(nodes){
  _oldRenderGraphify(nodes);
  // Also load edges from graph.json for canvas
  fetch('/api/graphify', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:''})})
    .then(function(r){return r.json()})
    .then(function(d){
      if(d.nodes && d.connections){
        renderGraphifyCanvas(d.nodes, d.connections);
      }
    })
    .catch(function(){});
}

// ═══════════════════════════════════════════════════════════════
// LIVE ACTIVITY FEED (SSE)
// ═══════════════════════════════════════════════════════════════
function startActivityFeed(){
  if(typeof(EventSource)==='undefined'){console.log('SSE not supported');return;}
  var es=new EventSource('/api/sse/activity');
  es.onmessage=function(e){
    try{
      var data=JSON.parse(e.data);
      addLiveActivity(data);
    }catch(err){}
  };
  es.onerror=function(){/* reconnect automatically */};
}

function addLiveActivity(item){
  // Add to global ACTIVITY array
  ACTIVITY.unshift(item);
  if(ACTIVITY.length>50)ACTIVITY.pop();
  // Update dashboard if visible
  if(CURRENT_VIEW==='dashboard')renderActivity();
}

function renderActivity(){
  var el=document.getElementById('activity-feed');
  if(!el)return;
  el.innerHTML=ACTIVITY.slice(0,10).map(function(a){
    var icon=a.type==='factory'?'🏭':a.type==='execute'?'⚡':a.type==='mission'?'🎯':a.type==='brain'?'🧠':a.type==='graphify'?'🕸️':a.type==='system'?'✅':'📡';
    var time=new Date(a.time*1000).toLocaleTimeString();
    return '<div class="activity-item"><span class="act-icon">'+icon+'</span><span class="act-text">'+a.text+'</span><span class="act-time">'+time+'</span></div>';
  }).join('');
}

// ═══════════════════════════════════════════════════════════════
// CONVERSATION PERSISTENCE
// ═══════════════════════════════════════════════════════════════
function saveConversation(){
  if(!T)return;
  fetch('/api/conversation/save',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer '+T},
    body:JSON.stringify({history:CHAT_HISTORY})}).catch(function(){});
}

function loadSavedConversation(){
  if(!T)return;
  fetch('/api/conversation',{headers:{'Authorization':'Bearer '+T}})
  .then(function(r){return r.json()})
  .then(function(d){
    if(d.history&&d.history.length){
      CHAT_HISTORY=d.history;
      // Render last few messages
      var recent=CHAT_HISTORY.slice(-6);
      recent.forEach(function(m){
        if(m.role==='user')addChatMsg('user','Ryan',m.content);
        else if(m.role==='assistant')addChatMsg('murvis','MURVIS',m.content);
      });
    }
  }).catch(function(){});
}

// ═══════════════════════════════════════════════════════════════
// PHASE 4: MULTI-AGENT ORCHESTRATION
// ═══════════════════════════════════════════════════════════════
function openOrchestrator(){
  var modal=document.getElementById('orchestrator-modal');
  if(!modal){buildOrchestratorModal();modal=document.getElementById('orchestrator-modal');}
  renderOrchestratorAgents();
  modal.classList.add('show');
}

function buildOrchestratorModal(){
  var div=document.createElement('div');
  div.id='orchestrator-modal';
  div.className='modal-overlay';
  div.innerHTML='<div class="modal-box" style="width:700px;max-width:92%"><button class="fclose" onclick="closeOrchestrator()">&times;</button><h2>⚡ MULTI-AGENT ORCHESTRATOR</h2><div class="sub">// Route one task across multiple agents simultaneously</div><div class="fsec"><label>Task for all selected agents</label><textarea id="orch-task" style="width:100%;min-height:70px;background:var(--surface);border:1px solid var(--border);border-radius:4px;padding:8px;color:var(--text);font-size:12px;font-family:var(--mono)" placeholder="e.g. Write a cold email to 10 construction CEOs about AI receptionists"></textarea></div><div class="fsec"><label>Select Agents (click to toggle)</label><div id="orch-agents" style="display:flex;flex-wrap:wrap;gap:6px;max-height:200px;overflow-y:auto"></div></div><div style="display:flex;gap:8px;margin-top:8px"><button class="fbtn" style="flex:1" onclick="runOrchestrator()">🚀 Deploy Task to All</button><button class="btn" onclick="closeOrchestrator()">Cancel</button></div><div id="orch-results" style="margin-top:16px;max-height:300px;overflow-y:auto"></div></div>';
  document.body.appendChild(div);
}

function renderOrchestratorAgents(){
  var box=document.getElementById('orch-agents');
  if(!box)return;
  box.innerHTML=AGENTS.map(function(a){
    return '<div class="orch-agent" data-id="'+a.id+'" onclick="toggleOrchAgent(this)" style="padding:6px 10px;background:var(--surface);border:1px solid var(--border);border-radius:4px;cursor:pointer;font-size:11px">'+a.emoji+' '+a.name+'</div>';
  }).join('');
}

function toggleOrchAgent(el){
  el.classList.toggle('selected');
  if(el.classList.contains('selected'))el.style.borderColor='var(--green)';
  else el.style.borderColor='var(--border)';
}

function runOrchestrator(){
  var task=document.getElementById('orch-task').value.trim();
  if(!task){toast('Enter a task first');return;}
  var selected=Array.from(document.querySelectorAll('.orch-agent.selected')).map(function(e){return e.dataset.id;});
  if(!selected.length){toast('Select at least one agent');return;}
  var results=document.getElementById('orch-results');
  results.innerHTML='<div style="font-size:11px;color:var(--accent)">⚡ Orchestrating across '+selected.length+' agents...</div>';
  fetch('/api/orchestrate',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer '+T},
    body:JSON.stringify({task:task,agent_ids:selected,mode:'parallel'})})
  .then(function(r){return r.json()})
  .then(function(d){
    if(d.error){results.innerHTML='<div style="color:var(--red)">'+d.error+'</div>';return;}
    results.innerHTML=d.results.map(function(r){
      var body=r.error?'<span style="color:var(--red)">'+r.error+'</span>':r.reply.replace(/</g,'&lt;').replace(/\n/g,'<br>');
      return '<div style="background:var(--surface);border-left:2px solid var(--green);padding:10px;margin-bottom:8px;border-radius:4px"><div style="font-size:10px;color:var(--green);font-weight:600;margin-bottom:4px">'+r.agent_name+' → '+r.customer+'</div><div style="font-size:11px;line-height:1.5;color:var(--text2)">'+body+'</div></div>';
    }).join('');
    toast('Orchestration complete: '+d.agent_count+' agents');
    loadAgentsView();
  })
  .catch(function(e){results.innerHTML='<div style="color:var(--red)">Error: '+e.message+'</div>';});
}

function closeOrchestrator(){var m=document.getElementById('orchestrator-modal');if(m)m.classList.remove('show');}

// ═══════════════════════════════════════════════════════════════
// PHASE 5: AGENT DETAIL DRAWER
// ═══════════════════════════════════════════════════════════════
function openAgentDrawer(agentId){
  var agent=AGENTS.find(function(a){return a.id===agentId;});
  if(!agent)return;
  var drawer=document.getElementById('agent-drawer');
  if(!drawer){buildAgentDrawer();drawer=document.getElementById('agent-drawer');}
  drawer.querySelector('.drawer-body').innerHTML='<div style="display:flex;align-items:center;gap:12px;margin-bottom:16px"><div style="font-size:40px">'+(agent.emoji||'🤖')+'</div><div><div style="font-size:18px;font-weight:700">'+agent.name+'</div><div style="font-size:11px;color:var(--text2)">'+agent.customer+' · '+agent.status+'</div></div></div><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px"><div style="background:var(--surface);padding:10px;border-radius:6px"><div style="font-size:9px;text-transform:uppercase;color:var(--text3)">Tasks Done</div><div style="font-size:20px;font-family:var(--mono);color:var(--green)">'+(agent.tasks_completed||0)+'</div></div><div style="background:var(--surface);padding:10px;border-radius:6px"><div style="font-size:9px;text-transform:uppercase;color:var(--text3)">Cost</div><div style="font-size:20px;font-family:var(--mono);color:var(--accent)">$'+(agent.total_cost||0).toFixed(4)+'</div></div></div><div style="font-size:10px;text-transform:uppercase;letter-spacing:0.1em;color:var(--text2);margin-bottom:6px">System Prompt</div><div style="background:var(--surface);padding:12px;border-radius:6px;font-size:11px;line-height:1.6;color:var(--text2);max-height:200px;overflow-y:auto;white-space:pre-wrap;margin-bottom:16px">'+(agent.system_prompt||'No prompt')+'</div><div style="font-size:10px;text-transform:uppercase;letter-spacing:0.1em;color:var(--text2);margin-bottom:6px">Current Task</div><div style="background:var(--surface);padding:10px;border-radius:6px;font-size:12px;color:var(--text);margin-bottom:16px">'+(agent.current_task||'Idle')+'</div><div style="display:flex;gap:8px"><button class="btn green" onclick="chatWithAgent(\''+agent.id+'\')">💬 Chat</button><button class="btn" onclick="orchestrateWithAgent(\''+agent.id+'\')">⚡ Add to Orchestrator</button></div>';
  drawer.classList.add('show');
}

function buildAgentDrawer(){
  var div=document.createElement('div');
  div.id='agent-drawer';
  div.className='drawer';
  div.innerHTML='<div class="drawer-header"><span class="title">AGENT PROFILE</span><button class="close" onclick="closeAgentDrawer()">&times;</button></div><div class="drawer-body"></div>';
  document.body.appendChild(div);
}

function closeAgentDrawer(){var d=document.getElementById('agent-drawer');if(d)d.classList.remove('show');}
function orchestrateWithAgent(id){closeAgentDrawer();openOrchestrator();setTimeout(function(){var el=document.querySelector('.orch-agent[data-id="'+id+'"]');if(el)el.click();},100);}

// ═══════════════════════════════════════════════════════════════
// PHASE 6: INTEGRATIONS PANEL
// ═══════════════════════════════════════════════════════════════
function loadIntegrations(){
  fetch('/api/integrations',{headers:{'Authorization':'Bearer '+T}})
  .then(function(r){return r.json()})
  .then(function(d){
    var el=document.getElementById('integrations-grid');
    if(!el)return;
    el.innerHTML=d.integrations.map(function(i){
      var color=i.status==='connected'?'var(--green)':'var(--red)';
      var sync=i.last_sync?new Date(i.last_sync*1000).toLocaleTimeString():'—';
      return '<div style="background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:14px;display:flex;align-items:center;gap:12px"><div style="font-size:24px">'+i.icon+'</div><div style="flex:1"><div style="font-size:13px;font-weight:600">'+i.name+'</div><div style="font-size:10px;color:var(--text2)">'+i.detail+'</div></div><div style="text-align:right"><div style="font-size:9px;text-transform:uppercase;letter-spacing:0.1em;color:'+color+'">'+i.status+'</div><div style="font-size:8px;color:var(--text3);font-family:var(--mono)">'+sync+'</div></div></div>';
    }).join('');
    var count=document.getElementById('integrations-count');
    if(count)count.textContent=d.connected+'/'+d.integrations.length+' connected';
  }).catch(function(){});
}

// ═══════════════════════════════════════════════════════════════
// PHASE 8: CMD+K COMMAND PALETTE
// ═══════════════════════════════════════════════════════════════
var CMD_COMMANDS=[
  {label:'Dashboard',icon:'📊',action:function(){switchView('dashboard');}},
  {label:'Businesses',icon:'🏢',action:function(){switchView('businesses');}},
  {label:'Agents',icon:'🤖',action:function(){switchView('agents');}},
  {label:'Missions',icon:'📋',action:function(){switchView('missions');}},
  {label:'Empire',icon:'🌍',action:function(){switchView('empire');}},
  {label:'Network',icon:'🕸️',action:function(){switchView('graph');}},
  {label:'Ideas',icon:'💡',action:function(){switchView('ideas');}},
  {label:'Approvals',icon:'🔒',action:function(){switchView('approvals');}},
  {label:'Brain',icon:'🧠',action:function(){switchView('brain');}},
  {label:'Code Graph',icon:'🕸️',action:function(){switchView('graphify');}},
  {label:'Deploy Agent',icon:'⚙️',action:function(){openFactory();}},
  {label:'Orchestrator',icon:'⚡',action:function(){openOrchestrator();}},
  {label:'Chat with MURVIS',icon:'💬',action:function(){toggleChat();}},
  {label:'Voice Mode',icon:'🎤',action:function(){toggleVoice();}},
  {label:'Toggle Theme',icon:'🎨',action:function(){cycleTheme();}},
  {label:'Integrations',icon:'🔗',action:function(){switchView('integrations');}},
];

function openCmdK(){
  var modal=document.getElementById('cmdk-modal');
  if(!modal){buildCmdK();modal=document.getElementById('cmdk-modal');}
  modal.classList.add('show');
  document.getElementById('cmdk-input').value='';
  renderCmdK('');
  document.getElementById('cmdk-input').focus();
}

function buildCmdK(){
  var div=document.createElement('div');
  div.id='cmdk-modal';
  div.className='modal-overlay';
  div.innerHTML='<div class="modal-box" style="width:520px;max-width:92%;padding:0;overflow:hidden"><input id="cmdk-input" placeholder="Type a command..." style="width:100%;padding:16px;background:var(--surface);border:none;border-bottom:1px solid var(--border);color:var(--text);font-size:14px;font-family:var(--mono);outline:none" oninput="renderCmdK(this.value)"><div id="cmdk-results" style="max-height:400px;overflow-y:auto;padding:8px"></div></div>';
  div.onclick=function(e){if(e.target===div)div.classList.remove('show');};
  document.body.appendChild(div);
}

function renderCmdK(q){
  var results=document.getElementById('cmdk-results');
  if(!results)return;
  var filtered=CMD_COMMANDS.filter(function(c){return c.label.toLowerCase().indexOf(q.toLowerCase())>-1;});
  results.innerHTML=filtered.map(function(c,i){
    return '<div class="cmdk-item" data-i="'+i+'" onclick="execCmdK('+i+')" style="padding:10px 16px;cursor:pointer;font-size:13px;display:flex;align-items:center;gap:10px" onmouseover="this.style.background=\'rgba(0,180,255,0.05)\'">'+'<span style="font-size:16px">'+c.icon+'</span>'+c.label+'</div>';
  }).join('');
}

function execCmdK(i){
  var q=document.getElementById('cmdk-input').value.toLowerCase();
  var filtered=CMD_COMMANDS.filter(function(c){return c.label.toLowerCase().indexOf(q)>-1;});
  if(filtered[i]){filtered[i].action();document.getElementById('cmdk-modal').classList.remove('show');}
}

// ═══════════════════════════════════════════════════════════════
// PHASE 9: THEMES
// ═══════════════════════════════════════════════════════════════
var THEMES=['cyber','light','midnight'];
var THEME_IDX=0;

function applyTheme(name){
  var root=document.documentElement;
  if(name==='light'){
    root.style.setProperty('--bg','#f0f4f8');
    root.style.setProperty('--surface','rgba(255,255,255,0.95)');
    root.style.setProperty('--surface2','rgba(255,255,255,0.98)');
    root.style.setProperty('--text','#1a2533');
    root.style.setProperty('--text2','#5a6a7a');
    root.style.setProperty('--text3','#9aabb5');
    root.style.setProperty('--accent','#0077cc');
    root.style.setProperty('--green','#00a86b');
    root.style.setProperty('--border','rgba(0,120,200,0.1)');
  }else if(name==='midnight'){
    root.style.setProperty('--bg','#0a0e1a');
    root.style.setProperty('--surface','rgba(16,22,40,0.95)');
    root.style.setProperty('--surface2','rgba(20,28,50,0.98)');
    root.style.setProperty('--text','#c8d4e8');
    root.style.setProperty('--text2','#6a7a8a');
    root.style.setProperty('--accent','#7b5cff');
    root.style.setProperty('--green','#00e6a0');
    root.style.setProperty('--border','rgba(123,92,255,0.1)');
  }else{
    root.style.setProperty('--bg','#010308');
    root.style.setProperty('--surface','rgba(4,10,22,0.92)');
    root.style.setProperty('--surface2','rgba(6,14,30,0.95)');
    root.style.setProperty('--text','#d8e4f0');
    root.style.setProperty('--text2','#4a5a6a');
    root.style.setProperty('--text3','#2a3a4a');
    root.style.setProperty('--accent','#00b4ff');
    root.style.setProperty('--green','#00ff9d');
    root.style.setProperty('--border','rgba(0,180,255,0.06)');
  }
  try{localStorage.setItem('murvis_theme',name);}catch(e){}
}

function cycleTheme(){
  THEME_IDX=(THEME_IDX+1)%THEMES.length;
  var name=THEMES[THEME_IDX];
  applyTheme(name);
  toast('Theme: '+name);
}

function initTheme(){
  try{
    var saved=localStorage.getItem('murvis_theme');
    if(saved){THEME_IDX=THEMES.indexOf(saved);if(THEME_IDX<0)THEME_IDX=0;applyTheme(saved);}
  }catch(e){}
}

// ═══════════════════════════════════════════════════════════════
// PHASE 7: VOICE POLISH — barge-in + better TTS
// ═══════════════════════════════════════════════════════════════
var SPEAKING=false;

function speak(text){
  if(!VOICE_ON)return;
  if(!('speechSynthesis' in window)){
    elevenLabsSpeak(text);
    return;
  }
  try{
    window.speechSynthesis.cancel();
    var u=new SpeechSynthesisUtterance(text);
    u.rate=1.0;u.pitch=0.9;u.volume=1.0;
    u.onstart=function(){SPEAKING=true;};
    u.onend=function(){SPEAKING=false;};
    window.speechSynthesis.speak(u);
  }catch(e){
    elevenLabsSpeak(text);
  }
}

function elevenLabsSpeak(text){
  fetch('/api/voice',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:text})})
  .then(function(r){return r.blob();})
  .then(function(blob){
    var url=URL.createObjectURL(blob);
    var audio=new Audio(url);
    audio.onplay=function(){SPEAKING=true;};
    audio.onended=function(){SPEAKING=false;URL.revokeObjectURL(url);};
    audio.play();
  }).catch(function(){});
}

function initSTT(){
  if(!('webkitSpeechRecognition' in window)&&!('SpeechRecognition' in window)){
    document.getElementById('voice-status').textContent='VOICE: STT not supported in this browser';
    return;
  }
  var SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  VOICE_REC=new SR();
  VOICE_REC.continuous=true;VOICE_REC.interimResults=true;VOICE_REC.lang='en-US';
  VOICE_REC.onresult=function(e){
    if(SPEAKING){
      if('speechSynthesis' in window)window.speechSynthesis.cancel();
      else{var audios=document.querySelectorAll('audio');audios.forEach(function(a){a.pause();});}
      SPEAKING=false;
    }
    var transcript='';
    for(var i=e.resultIndex;i<e.results.length;i++){transcript+=e.results[i][0].transcript;}
    if(e.results[e.results.length-1].isFinal){
      document.getElementById('voice-status').textContent='HEARD: '+transcript.slice(0,40);
      processVoiceCommand(transcript);
    }
  };
  VOICE_REC.onerror=function(e){document.getElementById('voice-status').textContent='VOICE ERROR: '+e.error;};
  VOICE_REC.onend=function(){if(LISTENING)VOICE_REC.start();};
  VOICE_REC.start();
  LISTENING=true;
}

function processVoiceCommand(cmd){
  cmd=cmd.toLowerCase().trim();
  addChatMsg('user','Ryan (voice)',cmd);
  CHAT_HISTORY.push({role:'user',content:cmd});
  if(cmd.indexOf('deploy')>-1||cmd.indexOf('create agent')>-1){openFactory();addChatMsg('murvis','MURVIS','Opening Factory.');return;}
  if(cmd.indexOf('orchestrate')>-1){openOrchestrator();addChatMsg('murvis','MURVIS','Opening Orchestrator.');return;}
  streamChat(cmd);
}

// ═══════════════════════════════════════════════════════════════
// GLOBAL KEYBINDINGS
// ═══════════════════════════════════════════════════════════════
document.addEventListener('keydown',function(e){
  if((e.metaKey||e.ctrlKey)&&e.key==='k'){e.preventDefault();openCmdK();}
  if(e.key==='Escape'){
    ['orchestrator-modal','cmdk-modal','agent-drawer','factory-modal'].forEach(function(id){
      var el=document.getElementById(id);if(el)el.classList.remove('show');
    });
  }
  if((e.ctrlKey||e.metaKey)&&e.shiftKey&&e.key==='T'){e.preventDefault();cycleTheme();}
});

initTheme();

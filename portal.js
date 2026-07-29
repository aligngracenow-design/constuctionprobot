// ===== GREEN TOUCH BUILDERS — CLIENT/STAFF PORTAL =====
const PORTAL = {};
const $ = s => document.querySelector(s);
const app = $('#app');
const tabsEl = $('#tabs');
const bellEl = $('#bell');

// ── XSS-safe HTML escape ──
const esc = s => String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');

const CLIENT_TABS = [
  {id:'dashboard', label:'Dashboard'},
  {id:'team', label:'Team'},
  {id:'messages', label:'Messages'},
  {id:'decisions', label:'Decisions'},
  {id:'photos', label:'Photos'},
  {id:'docs', label:'Documents'},
];
const STAFF_TABS = [
  {id:'dashboard', label:'Dashboard'},
  {id:'team', label:'Team'},
  {id:'subs', label:'🔧 Subs'},
  {id:'messages', label:'Inbox'},
  {id:'decisions', label:'Decisions'},
  {id:'photos', label:'Photos'},
  {id:'docs', label:'Documents'},
];

const money = n => '$'+Number(n).toFixed(1)+'M';

// ── Auth ──
async function portalInit(){
  const params = new URLSearchParams(window.location.search);
  const token = params.get('token');
  if(!token){
    renderDenied('No Access Token', 'This portal link is invalid. Please contact your Green Touch project manager for a valid portal link.');
    return;
  }
  try{
    const r = await fetch('/api/portal/'+encodeURIComponent(token)+'/auth');
    if(!r.ok) throw new Error('Server error');
    const d = await r.json();
    if(!d || !d.valid){
      renderDenied('Access Denied', 'This portal link has expired or is invalid. Please contact your Green Touch project manager for a new link.');
      return;
    }
    PORTAL.token = token;
    PORTAL.wid = d.workspaceId;
    PORTAL.client = d.client;
    PORTAL.user = d.user;
    PORTAL.role = d.role; // 'client' or 'staff'
    PORTAL.tabs = d.role === 'staff' ? STAFF_TABS : CLIENT_TABS;
    // Show bell for all users
    if(bellEl) bellEl.style.display = 'flex';
    await loadDashboard();
    await loadNotifications();
  }catch(e){
    renderDenied('Connection Error', 'Unable to connect to the portal. Please try again or contact your project manager.');
  }
}

function renderDenied(title, msg){
  app.innerHTML = `<div class="denied">
    <div class="icon">🔒</div>
    <h2>${title}</h2>
    <p>${msg}</p>
  </div>`;
  tabsEl.innerHTML = '';
  if(bellEl) bellEl.style.display = 'none';
}

function renderTabs(active){
  tabsEl.innerHTML = PORTAL.tabs.map(t=>`<div class="tab ${t.id===active?'active':''}" data-t="${t.id}">${t.label}</div>`).join('');
  tabsEl.querySelectorAll('.tab').forEach(el=>el.onclick=()=>goPortal(el.dataset.t));
}

function goPortal(id){
  renderTabs(id);
  if(id==='dashboard') loadDashboard();
  else if(id==='team') loadTeam();
  else if(id==='subs') loadSubs();
  else if(id==='messages') loadMessages();
  else if(id==='decisions') loadDecisions();
  else if(id==='photos') loadPhotos();
  else if(id==='docs') loadDocs();
  window.scrollTo(0,0);
}

// ── Dashboard ──
async function loadDashboard(){
  try{
    const r = await fetch('/api/portal/'+encodeURIComponent(PORTAL.token)+'/dashboard');
    if(!r.ok) throw new Error('Server error');
    const d = await r.json();
    if(!d || d.error){ renderDenied('Error', d?.error || 'Unable to load dashboard'); return; }
    PORTAL.data = d;
    const p = d.project||{}, s = d.stats||{}, team = d.team||[], act = d.activity||[];
    const assigned = team.filter(r=>r.teamMember);
    renderTabs('dashboard');

    if(PORTAL.role === 'staff'){
      renderStaffDashboard(d, p, s, team, act, assigned);
    } else {
      renderClientDashboard(d, p, s, team, act, assigned);
    }
  }catch(e){
    app.innerHTML = '<div class="card" style="color:var(--red)">⚠️ Error loading dashboard. Please refresh the page.</div>';
  }
}

function renderClientDashboard(d, p, s, team, act, assigned){
  app.innerHTML = `<div class="view active">
    <h2 class="section">Welcome, ${esc(PORTAL.client.name)}</h2>
    <div class="sub">${esc(p.name)} · ${esc(p.client)} · ${esc(p.type)}</div>
    <div class="stats">
      <div class="stat"><div class="n">${money(s.budget)}</div><div class="l">Budget</div></div>
      <div class="stat"><div class="n">${s.progress||0}%</div><div class="l">Progress</div>
        <div class="bar"><span style="width:${s.progress||0}%"></span></div></div>
      <div class="stat"><div class="n" style="color:var(--amber)">${s.openItems}</div><div class="l">Pending Decisions</div></div>
      <div class="stat"><div class="n" style="color:var(--blue)">${s.messageCount}</div><div class="l">Messages</div></div>
    </div>
    <h2 class="section" style="margin-top:24px">Your GreenTouch Team</h2>
    <div class="sub">${assigned.length} team members assigned to your project</div>
    <div class="grid g3">${assigned.map(r=>{
      const m = (d.team||[]).find(x=>x.name===r.teamMember) || {};
      const init = (m.name||'?').charAt(0);
      return `<div class="card" style="text-align:center">
        <div style="width:48px;height:48px;border-radius:50%;background:linear-gradient(135deg,var(--green),#15803d);color:#fff;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:800;margin:0 auto 8px">${init}</div>
        <h3>${r.teamMember}</h3>
        <div class="role">${r.label}</div>
      </div>`;
    }).join('')}</div>
    <h2 class="section" style="margin-top:24px">Recent Activity</h2>
    <div class="card">
      ${act.length ? act.map(a=>`<div class="activity-item">
        <div>${a.text}</div>
        <div class="activity-time">${a.time}</div>
      </div>`).join('') : '<div class="empty">No recent activity</div>'}
    </div>
  </div>`;
}

function renderStaffDashboard(d, p, s, team, act, assigned){
  const roleLabel = esc(d.user?.roleLabel || d.roleId || 'Staff');
  const myMsgs = d.myMessages || [];
  const myDecs = (d.myDecisions||[]).filter(x=>x.status==='pending');
  const escalated = myMsgs.filter(m=>m.escalated);
  app.innerHTML = `<div class="view active">
    <h2 class="section">Welcome, ${esc(PORTAL.user.name)}</h2>
    <div class="sub">
      <span class="chip g" style="font-size:11px;padding:4px 10px">${roleLabel}</span>
      ${esc(p.name)} · ${esc(p.client)} · ${esc(p.type)}
    </div>
    <div class="stats">
      <div class="stat"><div class="n" style="color:var(--blue)">${s.myMessageCount}</div><div class="l">My Messages</div></div>
      <div class="stat"><div class="n" style="color:var(--amber)">${s.myDecisionCount}</div><div class="l">My Pending Decisions</div></div>
      <div class="stat"><div class="n" style="color:var(--green)">${s.progress||0}%</div><div class="l">Progress</div>
        <div class="bar"><span style="width:${s.progress||0}%"></span></div></div>
      <div class="stat"><div class="n" style="color:${escalated.length?'var(--red)':'var(--muted)'}">${escalated.length}</div><div class="l">Escalated</div></div>
    </div>

    <h2 class="section" style="margin-top:24px">📬 Messages Routed to You</h2>
    <div class="sub">${myMsgs.length} message${myMsgs.length!==1?'s':''} need your attention</div>
    <div id="dash-msgs">${myMsgs.length ? myMsgs.slice(0,5).map(m=>`<div class="msg ${m.escalated?'escalated':''}">
      <div class="msg-head">
        <span class="msg-from">${esc(m.from)}</span>
        <span class="msg-cat chip ${m.category==='Safety'?'b-red':m.category==='Budget'?'b-amber':'b-blue'}" style="background:rgba(59,130,246,0.12);color:var(--blue)">${esc(m.category)}</span>
        ${m.escalated?'<span class="badge b-red" style="margin-left:4px">ESCALATED</span>':''}
      </div>
      <div class="msg-text">${esc(m.text)}</div>
      <div class="msg-route">${esc(m.timestamp)}${m.resolved?' · ✅ Resolved':''}</div>
    </div>`).join('') : '<div class="empty">No messages routed to you</div>'}</div>

    <h2 class="section" style="margin-top:24px">📋 Your Pending Decisions</h2>
    <div id="dash-decs">${myDecs.length ? myDecs.map(dec=>`<div class="decision pending">
      <h3>${esc(dec.title)}</h3>
      <div class="det">${esc(dec.details)}</div>
    </div>`).join('') : '<div class="empty">✅ No decisions pending for your role</div>'}</div>

    <h2 class="section" style="margin-top:24px">Recent Activity</h2>
    <div class="card">
      ${act.length ? act.map(a=>`<div class="activity-item">
        <div>${esc(a.text)}</div>
        <div class="activity-time">${esc(a.time)}</div>
      </div>`).join('') : '<div class="empty">No recent activity</div>'}
    </div>
  </div>`;
}

// ── Team ──
async function loadTeam(){
  if(!PORTAL.data) await loadDashboard();
  const team = PORTAL.data?.team || [];
  const levelColors = {1:'#f59e0b',2:'#3b82f6',3:'#22c55e',4:'#8b5cf6',5:'#6b7280'};
  renderTabs('team');
  app.innerHTML = `<div class="view active">
    <h2 class="section">Project Team</h2>
    <div class="sub">Full team hierarchy for ${PORTAL.data?.project?.name||'your project'}</div>
    <div class="grid g2">${team.map(r=>{
      const c = levelColors[r.level]||'#666';
      return `<div class="card" style="border-left:3px solid ${c}">
        <h3>${r.label}</h3>
        <div class="role" style="color:${c}">Level ${r.level}</div>
        ${r.teamMember ? `<p style="margin-top:6px;font-weight:600;color:var(--text)">${r.teamMember}</p>` : '<p style="margin-top:6px;color:var(--muted)">Not yet assigned</p>'}
      </div>`;
    }).join('')}</div>
  </div>`;
}

// ── Messages ──
let _selectedCat = 'General';
const CATS = ['General','Schedule','Budget','Safety','Quality','Change Order'];

async function loadMessages(){
  renderTabs('messages');
  if(PORTAL.role === 'staff'){
    await loadStaffMessages();
    return;
  }
  app.innerHTML = `<div class="view active">
    <h2 class="section">Message Your Team</h2>
    <div class="sub">Your message is routed to the right person automatically</div>
    <div class="card" style="margin-bottom:16px">
      <p style="font-size:12px;color:var(--muted);margin-bottom:8px">What's this about?</p>
      <div class="cat-btns" id="cat-btns">${CATS.map(c=>`<div class="cat-btn ${c===_selectedCat?'active':''}" data-cat="${c}">${c}</div>`).join('')}</div>
      <textarea id="msg-text" placeholder="Type your message here..."></textarea>
      <button class="btn btn-green" style="margin-top:10px;width:100%" onclick="sendMessage()">📨 Send Message</button>
      <div id="msg-status" style="margin-top:8px;font-size:12px"></div>
    </div>
    <h2 class="section">Message History</h2>
    <div id="msg-list">Loading...</div>
  </div>`;
  document.querySelectorAll('.cat-btn').forEach(el=>el.onclick=()=>{
    _selectedCat = el.dataset.cat;
    document.querySelectorAll('.cat-btn').forEach(b=>b.classList.toggle('active', b.dataset.cat===_selectedCat));
  });
  try{
    const r = await fetch('/api/portal/'+encodeURIComponent(PORTAL.token)+'/messages');
    if(!r.ok) throw new Error('Server error');
    const d = await r.json();
    const msgs = d.messages||[];
    const list = $('#msg-list');
    if(!msgs.length){
      list.innerHTML = '<div class="empty">No messages yet. Send your first message above.</div>';
    } else {
      list.innerHTML = msgs.map(m=>`<div class="msg ${m.escalated?'escalated':''}">
        <div class="msg-head">
          <span class="msg-from">${esc(m.from)}</span>
          <span class="msg-cat chip ${m.category==='Safety'?'b-red':m.category==='Budget'?'b-amber':'b-blue'}" style="background:rgba(59,130,246,0.12);color:var(--blue)">${esc(m.category)}</span>
          ${m.escalated?'<span class="badge b-red" style="margin-left:4px">ESCALATED</span>':''}
        </div>
        <div class="msg-text">${esc(m.text)}</div>
        <div class="msg-route">→ Routed to: ${esc(m.routedTo||'Unassigned')} · ${esc(m.timestamp)}${m.resolved?' · ✅ Resolved':''}</div>
      </div>`).join('');
    }
  }catch(e){
    $('#msg-list').innerHTML = '<div class="empty">⚠️ Error loading messages. Please refresh.</div>';
  }
}

async function loadStaffMessages(){
  app.innerHTML = `<div class="view active">
    <h2 class="section">📬 Your Inbox</h2>
    <div class="sub">Messages routed to you — mark resolved to stop escalations</div>
    <div id="msg-list">Loading...</div>
  </div>`;
  try{
    // Use dashboard data (already has myMessages filtered by role)
    if(!PORTAL.data) await loadDashboard();
    const msgs = PORTAL.data?.myMessages || [];
    const list = $('#msg-list');
    if(!msgs.length){
      list.innerHTML = '<div class="empty">No messages routed to you. You\'re all caught up!</div>';
    } else {
      list.innerHTML = msgs.map(m=>`<div class="msg ${m.escalated?'escalated':''}">
        <div class="msg-head">
          <span class="msg-from">${esc(m.from)}</span>
          <span class="msg-cat chip ${m.category==='Safety'?'b-red':m.category==='Budget'?'b-amber':'b-blue'}" style="background:rgba(59,130,246,0.12);color:var(--blue)">${esc(m.category)}</span>
          ${m.escalated?'<span class="badge b-red" style="margin-left:4px">ESCALATED</span>':''}
          ${m.resolved?'<span class="badge b-green" style="margin-left:4px">RESOLVED</span>':''}
        </div>
        <div class="msg-text">${esc(m.text)}</div>
        <div class="msg-route">${esc(m.timestamp)} · Routed to: ${esc(m.routedTo||'You')}</div>
        ${!m.resolved ? `<button class="btn btn-green" style="margin-top:8px;font-size:12px;padding:6px 14px" onclick="resolveMessage('${esc(m.id)}')">✅ Mark Resolved</button>` : ''}
      </div>`).join('');
    }
  }catch(e){
    $('#msg-list').innerHTML = '<div class="empty">⚠️ Error loading messages. Please refresh.</div>';
  }
}

async function resolveMessage(msgId){
  try{
    const r = await fetch('/api/portal/'+encodeURIComponent(PORTAL.token)+'/messages/'+encodeURIComponent(msgId)+'/resolve', {method:'POST'});
    if(!r.ok) throw new Error('Server error');
  }catch(e){ /* fallback below */ }
  await loadDashboard();
  await loadStaffMessages();
  await loadNotifications();
}

async function sendMessage(){
  const text = $('#msg-text').value.trim();
  if(!text) return;
  if(text.length > 2000){ alert('Message too long (2000 char max)'); return; }
  const st = $('#msg-status');
  st.textContent = 'Sending...';
  try{
    const r = await fetch('/api/portal/'+encodeURIComponent(PORTAL.token)+'/messages', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({category:_selectedCat, text:text})
    });
    if(!r.ok) throw new Error('Server error');
    const d = await r.json();
    if(d.ok){
      st.innerHTML = '<span style="color:var(--green)">✅ Sent! Routed to '+esc(d.routedTo||'team')+'</span>';
      $('#msg-text').value = '';
      loadMessages();
      loadNotifications();
    } else {
      st.innerHTML = '<span style="color:var(--red)">❌ '+esc(d.error||'Failed')+'</span>';
    }
  }catch(e){
    st.innerHTML = '<span style="color:var(--red)">❌ Network error. Please try again.</span>';
  }
}

// ── Decisions ──
async function loadDecisions(){
  renderTabs('decisions');
  app.innerHTML = `<div class="view active">
    <h2 class="section">Pending Decisions</h2>
    <div class="sub">Review and approve or reject items needing your input</div>
    <div id="dec-list">Loading...</div>
  </div>`;
  try{
    const r = await fetch('/api/portal/'+encodeURIComponent(PORTAL.token)+'/decisions');
    if(!r.ok) throw new Error('Server error');
    const d = await r.json();
    let decs = d.decisions||[];
    // Staff: filter to myDecisions from dashboard if available
    if(PORTAL.role === 'staff' && PORTAL.data?.myDecisions){
      const myIds = PORTAL.data.myDecisions.map(x=>x.id);
      decs = decs.filter(x=>myIds.includes(x.id));
    }
    const list = $('#dec-list');
    if(!decs.length){
      list.innerHTML = '<div class="empty">✅ No decisions pending — you\'re all caught up!</div>';
    } else {
      list.innerHTML = decs.map(dec=>`<div class="decision ${esc(dec.status)}">
        <h3>${esc(dec.title)}</h3>
        <div class="det">${esc(dec.details)}</div>
        <div class="req">Requested by: ${esc(dec.requestedBy||'Project Team')} · ${esc(dec.timestamp||'')}</div>
        ${dec.status==='pending' ? `<div style="display:flex;gap:8px">
          <button class="btn btn-green" style="flex:1" onclick="resolveDecision('${esc(dec.id)}','approve')">✅ Approve</button>
          <button class="btn btn-red" style="flex:1" onclick="resolveDecision('${esc(dec.id)}','reject')">❌ Reject</button>
        </div>` : `<div><span class="badge ${dec.status==='approved'?'b-green':'b-red'}">${esc(dec.status.toUpperCase())}</span> <span style="font-size:11px;color:var(--muted)">by ${esc(dec.resolvedBy||'')} on ${esc(dec.resolvedAt||'')}</span></div>`}
      </div>`).join('');
    }
  }catch(e){
    $('#dec-list').innerHTML = '<div class="empty">⚠️ Error loading decisions. Please refresh.</div>';
  }
}

async function resolveDecision(id, action){
  try{
    await fetch('/api/portal/'+encodeURIComponent(PORTAL.token)+'/decisions/'+encodeURIComponent(id)+'/'+action, {method:'POST'});
    loadDecisions();
    loadNotifications();
  }catch(e){
    alert('Error: '+e.message);
  }
}

// ── Photos ──
async function loadPhotos(){
  renderTabs('photos');
  app.innerHTML = `<div class="view active">
    <h2 class="section">Site Photos</h2>
    <div class="sub">Progress photos from your project</div>
    <div id="photo-grid" class="photo-grid">Loading...</div>
  </div>`;
  try{
    const r = await fetch('/api/uploads');
    const d = await r.json();
    const imgExts = ['.png','.jpg','.jpeg','.gif','.webp'];
    const imgs = (d.files||[]).filter(f=>imgExts.some(e=>f.toLowerCase().endsWith(e)));
    const grid = $('#photo-grid');
    if(!imgs.length){
      grid.innerHTML = '<div class="empty">No photos uploaded yet</div>';
    } else {
      grid.innerHTML = imgs.map(f=>`<div class="photo-thumb" onclick="window.open('/uploads/${encodeURIComponent(f)}','_blank')"><img src="/uploads/${encodeURIComponent(f)}" alt="${f}"></div>`).join('');
    }
  }catch(e){
    $('#photo-grid').innerHTML = '<div class="empty">Error loading photos</div>';
  }
}

// ── Documents ──
async function loadDocs(){
  renderTabs('docs');
  app.innerHTML = `<div class="view active">
    <h2 class="section">Project Documents</h2>
    <div class="sub">Drawings, specs, contracts, and other files</div>
    <div id="doc-list">Loading...</div>
  </div>`;
  try{
    const r = await fetch('/api/uploads');
    const d = await r.json();
    const imgExts = ['.png','.jpg','.jpeg','.gif','.webp'];
    const docs = (d.files||[]).filter(f=>!imgExts.some(e=>f.toLowerCase().endsWith(e)));
    const list = $('#doc-list');
    if(!docs.length){
      list.innerHTML = '<div class="empty">No documents uploaded yet</div>';
    } else {
      list.innerHTML = docs.map(f=>{
        return `<div class="doc-item">
          <div><div class="doc-name">📄 ${f}</div><div class="doc-size">—</div></div>
          <button class="btn btn-outline" onclick="window.open('/uploads/${encodeURIComponent(f)}','_blank')">Download</button>
        </div>`;
      }).join('');
    }
  }catch(e){
    $('#doc-list').innerHTML = '<div class="empty">Error loading documents</div>';
  }
}

// ── Notifications ──
async function loadNotifications(){
  if(!PORTAL.token) return;
  try{
    const r = await fetch('/api/portal/'+encodeURIComponent(PORTAL.token)+'/notifications');
    if(!r.ok) return;
    const d = await r.json();
    if(!d || d.error) return;
    PORTAL.notifications = d.notifications || [];
    PORTAL.unreadCount = d.unreadCount || 0;
    renderBell();
  }catch(e){ /* silent */ }
}

function renderBell(){
  if(!bellEl) return;
  const count = PORTAL.unreadCount || 0;
  bellEl.innerHTML = `<div class="bell-icon" onclick="toggleBellDrop()">🔔
    ${count > 0 ? `<span class="bell-badge">${count > 9 ? '9+' : count}</span>` : ''}
  </div>`;
  const drop = $('#bell-drop');
  if(drop && drop.classList.contains('open')){
    renderBellDrop();
  }
}

function toggleBellDrop(){
  let drop = $('#bell-drop');
  if(!drop){
    drop = document.createElement('div');
    drop.id = 'bell-drop';
    drop.className = 'bell-drop';
    bellEl.appendChild(drop);
    drop.onclick = (e)=>e.stopPropagation();
  }
  drop.classList.toggle('open');
  if(drop.classList.contains('open')){
    renderBellDrop();
  }
}

function renderBellDrop(){
  const drop = $('#bell-drop');
  if(!drop) return;
  const notifs = PORTAL.notifications || [];
  if(!notifs.length){
    drop.innerHTML = '<div class="bell-empty">No notifications</div>';
    return;
  }
  drop.innerHTML = notifs.slice(0, 20).map(n=>`<div class="bell-item ${n.read?'read':''}" onclick="clickNotif('${esc(n.id)}','${esc(n.type)}')">
    <div class="bell-item-text">${esc(n.text)}</div>
    <div class="bell-item-time">${esc(n.timestamp)}</div>
  </div>`).join('');
}

async function clickNotif(id, type){
  // Mark as read
  try{
    await fetch('/api/portal/'+encodeURIComponent(PORTAL.token)+'/notifications/'+encodeURIComponent(id)+'/read', {method:'POST'});
  }catch(e){}
  // Close dropdown
  const drop = $('#bell-drop');
  if(drop) drop.classList.remove('open');
  // Navigate to relevant tab
  if(type==='message' || type==='escalation'){
    goPortal('messages');
  } else if(type==='decision'){
    goPortal('decisions');
  }
  // Refresh notifications
  await loadNotifications();
}

// Click outside to close bell dropdown
document.addEventListener('click', (e)=>{
  const drop = $('#bell-drop');
  if(drop && drop.classList.contains('open') && !bellEl.contains(e.target)){
    drop.classList.remove('open');
  }
});

// ── Subcontractor Directory ──
async function loadSubs(){
  app.innerHTML = '<div class="loading">Loading subcontractor directory...</div>';
  try{
    const r = await fetch('/api/subs');
    if(!r.ok) throw new Error('Server error');
    const d = await r.json();
    const subs = d.subs || [];
    renderTabs('subs');

    if(!subs.length){
      app.innerHTML = `
        <h2 class="section">Subcontractor Directory</h2>
        <div class="sub">No subcontractors yet. Use the Telegram bot to search for subs:</div>
        <div class="card" style="margin-top:16px;padding:16px;">
          <div style="font-size:14px;color:var(--muted);margin-bottom:8px;">In Telegram → @ConstructionProbot:</div>
          <div style="font-family:monospace;background:var(--surface2);padding:8px 12px;border-radius:8px;font-size:13px;">
            /findsub plumber Manassas VA<br>
            /findsub hvac Arlington VA<br>
            /addsub ABC_Plumbing plumbing Manassas 703-555-0100
          </div>
        </div>`;
      return;
    }

    // Group by trade
    const byTrade = {};
    subs.forEach(s=>{
      const t = s.trade || 'Other';
      if(!byTrade[t]) byTrade[t] = [];
      byTrade[t].push(s);
    });

    let html = `<h2 class="section">Subcontractor Directory</h2>`;
    html += `<div class="sub">${subs.length} subcontractors · synced from Telegram bot · ${Object.keys(byTrade).length} trades</div>`;

    // Summary stats
    const graded = subs.filter(s=>s.grade).length;
    const accredited = subs.filter(s=>s.bbb_accredited).length;
    const withPhone = subs.filter(s=>s.phone).length;
    html += `<div style="display:flex;gap:12px;flex-wrap:wrap;margin:12px 0;">`;
    html += `<div class="stat"><div class="n">${subs.length}</div><div class="l">Total Subs</div></div>`;
    html += `<div class="stat"><div class="n">${graded}</div><div class="l">Vetted</div></div>`;
    html += `<div class="stat"><div class="n">${accredited}</div><div class="l">BBB Accredited</div></div>`;
    html += `<div class="stat"><div class="n">${withPhone}</div><div class="l">With Phone</div></div>`;
    html += `</div>`;

    // Sub cards
    html += `<div class="grid">`;
    // Sort by grade A→D then by name
    const gradeOrder = {A:0, B:1, C:2, D:3};
    subs.sort((a,b)=>(gradeOrder[a.grade]??4) - (gradeOrder[b.grade]??4) || (a.name||'').localeCompare(b.name||''));
    for(const s of subs){
      const grade = s.grade || '?';
      const emoji = {A:'🟢',B:'🟢',C:'🟡',D:'🔴'}[grade] || '⚪';
      const stars = s.rating ? '⭐'.repeat(Math.round(parseFloat(s.rating)||0)) : '';
      const reviews = s.reviews ? ` (${s.reviews} reviews)` : '';
      const bbb = s.bbb_accredited ? ' ✅BBB' : '';
      const phone = s.phone ? `📞 ${esc(s.phone)}` : '';
      const url = s.url && s.url.startsWith('http') ? `<a href="${esc(s.url)}" target="_blank" style="color:var(--blue);text-decoration:none;">🔗 Website</a>` : '';
      const email = s.email ? `✉️ ${esc(s.email)}` : '';
      const loc = s.location ? esc(s.location) : '';

      html += `<div class="card" style="padding:14px;">
        <div style="display:flex;justify-content:space-between;align-items:start;gap:8px;">
          <div style="flex:1;min-width:0;">
            <div style="font-weight:600;font-size:15px;word-break:break-word;">${emoji} ${esc(s.name)}</div>
            <div style="font-size:13px;color:var(--muted);margin-top:2px;">${esc(s.trade||'')} ${loc ? '· '+loc : ''}</div>
          </div>
          <span class="badge ${grade==='A'||grade==='B'?'b-green':grade==='C'?'b-amber':'b-red'}">${grade}</span>
        </div>
        ${stars ? `<div style="margin-top:6px;font-size:13px;">${stars} <strong>${esc(s.rating)}</strong>/5${reviews}</div>` : ''}
        ${bbb ? `<div style="font-size:12px;margin-top:2px;">${bbb}</div>` : ''}
        ${phone || email || url ? `<div style="margin-top:6px;font-size:13px;display:flex;flex-direction:column;gap:2px;">${phone?`<div>${phone}</div>`:''}${email?`<div>${email}</div>`:''}${url?`<div>${url}</div>`:''}</div>` : ''}
      </div>`;
    }
    html += `</div>`;

    app.innerHTML = html;
  }catch(e){
    app.innerHTML = `<div class="error">Error loading subs: ${esc(e.message)}</div>`;
  }
}

// ── Start ──
portalInit();

// ===== GTB PROPOSAL ENGINE — APP v2 (editable) =====
const $=(s,e=document)=>e.querySelector(s);
const app=$("#app"), tabsEl=$("#tabs");
const money=n=>"$"+n.toFixed(1)+"M";
const statusBadge=s=>{const m={WON:"b-green",Accepted:"b-green",Precon:"b-blue",Bidding:"b-amber",Submitted:"b-purple",Qualifying:"b-amber",Draft:"b-blue",Lost:"b-red"};return `<span class="badge ${m[s]||'b-blue'}">${s}</span>`};

GTB._editMode = false;

Object.defineProperty(GTB,'editMode',{
  get(){return GTB._editMode;},
  set(v){
    GTB._editMode=v;
    // Re-render current tab
    const active = tabsEl.querySelector('.tab.active');
    if(active) go(active.dataset.t);
  }
});

// ── Load saved data on startup ──
async function loadSaved(){
  try {
    const r = await fetch('/api/proposal-data');
    const d = await r.json();
    if(d.data && d.source==='saved'){
      if(d.data.company) GTB.company = d.data.company;
      if(d.data.team) GTB.team = d.data.team;
      if(d.data.projects) GTB.projects = d.data.projects;
      if(d.data.proposals) GTB.proposals = d.data.proposals;
      if(d.data.experience) GTB.experience = d.data.experience;
      if(d.data.templates) GTB.templates = d.data.templates;
      if(d.data.estimating) GTB.estimating = {...GTB.estimating, ...d.data.estimating};
    }
  } catch(e){ console.warn('Could not load saved data:', e); }
}

async function saveAll(){
  const payload = {
    company: GTB.company,
    team: GTB.team,
    projects: GTB.projects,
    proposals: GTB.proposals,
    experience: GTB.experience,
    templates: GTB.templates,
    estimating: GTB.estimating
  };
  try {
    const r = await fetch('/api/proposal-data', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify(payload)
    });
    const d = await r.json();
    if(d.ok) {
      GTB.editMode = false;
      alert('✅ Data saved! Changes will persist across restarts.');
    } else {
      alert('❌ Save failed: ' + (d.error||'unknown'));
    }
  } catch(e){ alert('❌ Save error: ' + e.message); }
}

// ── Edit helpers ──
function edInput(value, placeholder, cls=''){
  return `<input value="${esc(String(value||''))}" placeholder="${placeholder||''}" class="edit-input ${cls}" data-val="${placeholder||''}">`;
}
function edTextarea(value, placeholder, rows=3){
  return `<textarea class="edit-input" data-val="${placeholder||''}" rows="${rows}">${esc(String(value||''))}</textarea>`;
}
function esc(s){ return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }

// ── Collect all .edit-input values from a container ──
function collectEdit(container){
  const inputs = container.querySelectorAll('.edit-input');
  const vals = [];
  inputs.forEach(inp => {
    vals.push(inp.tagName==='TEXTAREA' ? inp.value : inp.value);
  });
  return vals;
}

// ── Render functions ──
const TABS=[
  {id:"dashboard",label:"Dashboard"},
  {id:"team",label:"Team"},
  {id:"projects",label:"Projects"},
  {id:"proposals",label:"Proposals"},
  {id:"workspaces",label:"Workspaces"},
  {id:"estimating",label:"📐 Estimating"},
  {id:"subs",label:"🔧 Subs"},
  {id:"experience",label:"Experience"},
  {id:"templates",label:"Template Pages"},
  {id:"builder",label:"＋ New Proposal"},
  {id:"howto",label:"📖 How-To"}
];

function renderTabs(active){
  tabsEl.innerHTML = TABS.map(t=>`<div class="tab ${t.id===active?'active':''}" data-t="${t.id}">${t.label}</div>`).join("");
  tabsEl.querySelectorAll(".tab").forEach(el=>el.onclick=()=>go(el.dataset.t));
}

function go(id){
  renderTabs(id);
  const fn={dashboard:vDashboard,team:vTeam,projects:vProjects,proposals:vProposals,workspaces:vWorkspaces,estimating:vEstimate,subs:vSubs,experience:vExperience,templates:vTemplates,builder:vBuilder,howto:vHowTo}[id];
  app.innerHTML=`<div class="view active">
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-bottom:12px">
      ${id==='builder'?'':`<button class="edit-toggle" onclick="GTB.editMode=!GTB.editMode">${GTB.editMode?'✅ Done Editing':'✏️ Edit'}</button>`}
      ${GTB.editMode&&id!=='builder'?`<button class="save-btn" onclick="saveFromView('${id}')">💾 Save Changes</button>`:''}
      ${id==='templates'&&GTB.editMode?`<button class="save-btn" style="background:linear-gradient(135deg,var(--blue),#1d4ed8)" onclick="addTemplate()">＋ Add Template</button>`:''}
    </div>
    ${fn()}
  </div>`;
  if(id==="builder")wireBuilder();
  if(id==="workspaces")loadWorkspaces();
  if(id==="estimating")wireEstimating();
  window.scrollTo(0,0);
}

// ── Save from current view ──
function saveFromView(viewId){
  switch(viewId){
    case 'team': saveTeamEdits(); break;
    case 'projects': saveProjectEdits(); break;
    case 'proposals': saveProposalEdits(); break;
    case 'experience': saveExpEdits(); break;
    case 'dashboard': saveDashboardEdits(); break;
    case 'templates': saveTemplateEdits(); break;
  }
  saveAll();
}

function saveDashboardEdits(){
  const cs = collectEdit(document.getElementById('edit-company-services'));
  const se = collectEdit(document.getElementById('edit-company-sectors'));
  const cl = collectEdit(document.getElementById('edit-company-clients'));
  if(cs.length) GTB.company.services = cs;
  if(se.length) GTB.company.sectors = se;
  if(cl.length) GTB.company.clients = cl;
}
function saveTeamEdits(){
  const cards = document.querySelectorAll('.team-card');
  cards.forEach((card,i)=>{
    const v = collectEdit(card);
    // Order: name, role, yrs, edu, bio, certs, spec, projects, cap
    if(v.length>=9){
      GTB.team[i] = {
        ...GTB.team[i],
        name: v[0], role: v[1], yrs: parseInt(v[2])||GTB.team[i].yrs,
        edu: v[3], bio: v[4],
        certs: v[5].split('|').map(s=>s.trim()).filter(Boolean),
        spec: v[6].split('|').map(s=>s.trim()).filter(Boolean),
        projects: v[7].split('|').map(s=>s.trim()).filter(Boolean),
        cap: v[8]
      };
    }
  });
}
function saveProjectEdits(){
  const rows = document.querySelectorAll('.proj-row');
  rows.forEach((row,i)=>{
    const v = collectEdit(row); // name,client,type,budget,sqft,status,pct,score,due
    if(v.length>=9 && GTB.projects[i]){
      GTB.projects[i] = {
        ...GTB.projects[i],
        name: v[0], client: v[1], type: v[2],
        budget: parseFloat(v[3])||GTB.projects[i].budget,
        sqft: parseInt(v[4])||GTB.projects[i].sqft,
        status: v[5], pct: parseInt(v[6])||GTB.projects[i].pct,
        score: parseInt(v[7])||GTB.projects[i].score,
        due: v[8]
      };
    }
  });
}
function saveProposalEdits(){
  const cards = document.querySelectorAll('.prop-card');
  cards.forEach((card,i)=>{
    const v = collectEdit(card); // project,no,amount,preset,status,exp
    if(v.length>=6 && GTB.proposals[i]){
      GTB.proposals[i] = {
        ...GTB.proposals[i],
        project: v[0], no: v[1], amount: parseFloat(v[2])||GTB.proposals[i].amount,
        preset: v[3], status: v[4],
        exp: v[5].split('|').map(s=>s.trim()).filter(Boolean)
      };
    }
  });
}
function saveExpEdits(){
  const rows = document.querySelectorAll('.exp-row');
  rows.forEach((row,i)=>{
    const v = collectEdit(row); // name,client,value,type,year
    if(v.length>=5 && GTB.experience[i]){
      GTB.experience[i] = {
        ...GTB.experience[i],
        name: v[0], client: v[1], value: v[2], type: v[3], year: v[4]
      };
    }
  });
}

// ═══ VIEWS ═══


function vDashboard(){
  const C = GTB.company, e=GTB.editMode;
  return `<h2 class="section">Pipeline Overview</h2>
  <div class="sub">Green Touch Builders · ${GTB.team.length} team members · ${C.license}</div>
  <div class="stats">
    <div class="stat"><div class="n">${money(GTB.projects.reduce((a,x)=>a+x.budget,0))}</div><div class="l">Total Pipeline (${GTB.projects.length} projects)</div></div>
    <div class="stat"><div class="n" style="color:var(--green)">${money(GTB.projects.filter(x=>x.status==="WON").reduce((a,x)=>a+x.budget,0))}</div><div class="l">Won</div></div>
    <div class="stat"><div class="n" style="color:var(--amber)">${money(GTB.projects.filter(x=>["Bidding","Precon","Submitted"].includes(x.status)).reduce((a,x)=>a+x.budget,0))}</div><div class="l">In Bidding / Precon</div></div>
    <div class="stat"><div class="n" style="color:var(--blue)">${money(GTB.projects.reduce((a,x)=>a+x.budget*(x.score/100),0))}</div><div class="l">Score-Weighted Value</div></div>
    <div class="stat"><div class="n">${GTB.projects.filter(x=>!["WON","Lost"].includes(x.status)).length}</div><div class="l">Active Pursuits</div></div>
  </div>
  <h2 class="section">Company Info</h2>
  <div id="edit-company-services">
    <h3 style="font-size:13px;color:var(--muted);margin:8px 0">Services</h3>
    <div class="chips" style="margin-bottom:16px">${e?C.services.map((s,i)=>edInput(s,'service')).join(' · '):C.services.map(s=>`<span class="chip g">${s}</span>`).join("")}</div>
  </div>
  <div id="edit-company-sectors">
    <h3 style="font-size:13px;color:var(--muted);margin:8px 0">Market Sectors</h3>
    <div class="chips" style="margin-bottom:16px">${e?C.sectors.map((s,i)=>edInput(s,'sector')).join(' · '):C.sectors.map(s=>`<span class="chip b">${s}</span>`).join("")}</div>
  </div>
  <div id="edit-company-clients">
    <h3 style="font-size:13px;color:var(--muted);margin:8px 0">Key Clients</h3>
    <div class="chips">${e?C.clients.map((s,i)=>edInput(s,'client')).join(' · '):C.clients.map(s=>`<span class="chip">${s}</span>`).join("")}</div>
  </div>
  <h2 class="section">📤 Uploads</h2>
  <div class="sub">Drop photos or documents to use in proposals — letterheads, site photos, references</div>
  <div id="upload-drop" class="upload-drop" ondragover="event.preventDefault();this.classList.add('drag')" ondragleave="this.classList.remove('drag')" ondrop="handleDrop(event)">
    <div class="upload-drop-inner">📁 Drop files here or <span style="color:var(--green);cursor:pointer" onclick="document.getElementById('upload-file-input').click()">click to browse</span></div>
    <input type="file" id="upload-file-input" multiple style="display:none" onchange="handleFiles(this.files)">
  </div>
  <div id="upload-status" style="margin:8px 0;font-size:13px"></div>
  <div class="chips" id="upload-gallery" style="margin-top:12px"></div>
  <script>
    function handleDrop(e){ e.preventDefault(); e.currentTarget.classList.remove('drag'); handleFiles(e.dataTransfer.files); }
    async function handleFiles(files){
      const st=document.getElementById('upload-status'); st.textContent='Uploading...';
      for(const f of files){
        const fd=new FormData(); fd.append('file',f);
        try { const r=await fetch('/api/upload',{method:'POST',body:fd}); const d=await r.json();
          st.textContent=d.ok?'✅ '+d.saved.join(', ')+' uploaded':'❌ '+(d.error||'failed');
        }catch(e){ st.textContent='❌ '+e.message; }
      }
      loadUploadGallery();
    }
    async function loadUploadGallery(){
      try { const r=await fetch('/api/uploads'); const d=await r.json();
        document.getElementById('upload-gallery').innerHTML=d.files.map(f=>'<span class="chip g" style="cursor:pointer" onclick="window.open('/uploads/'+encodeURIComponent(f)+'','_blank')">📎 '+f+'</span>').join('')||'<span style="color:var(--muted);font-size:12px">No files yet</span>';
      }catch(e){}
    }
    document.getElementById('upload-file-input').addEventListener('change',function(){handleFiles(this.files)});
    loadUploadGallery();
  </script>`;
}


function vTeam(){
  const e=GTB.editMode;
  return `<h2 class="section">The Team</h2><div class="sub">${GTB.team.length} members · Card-ready bios for proposal pages${e?' — editing':''}</div>
  <div class="grid g3">${GTB.team.map((m,i)=>`
    <div class="card team-card">
      ${e
      ? `<div style="display:flex;flex-direction:column;gap:6px">
        <label style="font-size:11px;color:var(--muted)">Name</label>${edInput(m.name,'')}
        <label style="font-size:11px;color:var(--muted)">Role</label>${edInput(m.role,'')}
        <label style="font-size:11px;color:var(--muted)">Years</label>${edInput(String(m.yrs),'')}
        <label style="font-size:11px;color:var(--muted)">Education</label>${edInput(m.edu,'')}
        <label style="font-size:11px;color:var(--muted)">Bio</label>${edTextarea(m.bio,'',3)}
        <label style="font-size:11px;color:var(--muted)">Certs (pipe-separated: | )</label>${edInput(m.certs.join(' | '),'')}
        <label style="font-size:11px;color:var(--muted)">Specialties (pipe-separated: | )</label>${edInput(m.spec.join(' | '),'')}
        <label style="font-size:11px;color:var(--muted)">Projects (pipe-separated: | )</label>${edInput(m.projects.join(' | '),'')}
        <label style="font-size:11px;color:var(--muted)">Capability Statement</label>${edTextarea(m.cap,'',2)}
      </div>`
      : `<h3>${m.name}</h3><div class="role">${m.role}</div>
      <p>${m.bio}</p>
      <div class="meta"><span><b>${m.yrs}</b> yrs</span><span>🎓 ${m.edu}</span></div>
      <div class="chips">${m.certs.map(c=>`<span class="chip a">${c}</span>`).join("")}</div>
      <div class="chips">${m.spec.map(c=>`<span class="chip b">${c}</span>`).join("")}</div>
      <div class="meta" style="margin-top:10px"><span style="color:var(--green)"><b>Current:</b> ${m.projects.join(" · ")}</span></div>
      <p style="margin-top:10px;font-style:italic;color:var(--text);opacity:0.8">"${m.cap}"</p>`
      }
    </div>`).join("")}</div>`;
}

function vProjects(){
  const e=GTB.editMode;
  return `<h2 class="section">Active Projects</h2><div class="sub">${GTB.projects.length} projects${e?' — edit fields or add new projects below':''}</div>
  <div class="tablewrap"><table>
    <thead><tr><th>Project</th><th>Client</th><th>Type</th><th>Budget</th><th>SqFt</th><th>Status</th><th>%</th><th>Score</th><th>Due</th></tr></thead>
    <tbody>${GTB.projects.map((p,i)=>`<tr class="proj-row">
      ${e
      ? `<td>${edInput(p.name,'')}</td><td>${edInput(p.client,'')}</td><td>${edInput(p.type,'')}</td><td>${edInput(String(p.budget),'')}</td><td>${edInput(String(p.sqft),'')}</td><td>${edInput(p.status,'')}</td><td>${edInput(String(p.pct),'')}</td><td>${edInput(String(p.score),'')}</td><td>${edInput(p.due,'')}</td>`
      : `<td><b>${p.name}</b></td><td>${p.client}</td><td>${p.type}</td><td>${money(p.budget)}</td><td>${p.sqft.toLocaleString()}</td><td>${statusBadge(p.status)}</td><td><div class="bar"><span style="width:${p.pct}%"></span></div></td><td><b style="color:${p.score>=85?'var(--green)':p.score>=70?'var(--amber)':'var(--red)'}">${p.score}</b></td><td class="pill">${p.due}</td>`
      }
    </tr>`).join("")}</tbody>
  </table></div>${e?`<button class="save-btn" style="margin-top:14px" onclick="addProject()">＋ Add New Project</button>`:''}`;
}

function vProposals(){
  const e=GTB.editMode;
  return `<h2 class="section">Proposals</h2><div class="sub">${GTB.proposals.length} proposals</div>
  <div class="grid g2">${GTB.proposals.map((p,i)=>`
    <div class="card prop-card">
      ${e
      ? `<div style="display:flex;flex-direction:column;gap:4px">
        <label style="font-size:11px;color:var(--muted)">Project Name</label>${edInput(p.project,'')}
        <label style="font-size:11px;color:var(--muted)">Proposal No</label>${edInput(p.no,'')}
        <label style="font-size:11px;color:var(--muted)">Amount (M)</label>${edInput(String(p.amount),'')}
        <label style="font-size:11px;color:var(--muted)">Preset</label>${edInput(p.preset,'')}
        <label style="font-size:11px;color:var(--muted)">Status</label>${edInput(p.status,'')}
        <label style="font-size:11px;color:var(--muted)">Experience (pipe-sep: | )</label>${edInput(p.exp.join(' | '),'')}
      </div>`
      : `<div style="display:flex;justify-content:space-between;align-items:center">
        <h3>${p.project}</h3>${statusBadge(p.status)}</div>
      <div class="role">${p.no}</div>
      <div class="meta"><span><b>${money(p.amount)}</b></span><span class="chip b">${p.preset}</span></div>
      <p style="margin-top:10px"><b style="color:var(--green)">Experience used:</b> ${p.exp.join(" · ")}</p>
      ${(p.status==='Accepted'||p.status==='WON')?`<button class="save-btn" style="margin-top:12px;width:100%" onclick="createWorkspace(${i})">🏗️ Create Project Workspace</button>`:''}`
      }
    </div>`).join("")}</div>${e?`<button class="save-btn" style="margin-top:14px" onclick="addProposal()">＋ Add New Proposal</button>`:''}`;
}

function vExperience(){
  const e=GTB.editMode;
  return `<h2 class="section">Project Experience Portfolio</h2><div class="sub">${GTB.experience.length} completed projects</div>
  <div class="tablewrap"><table>
    <thead><tr><th>Project</th><th>Client</th><th>Value</th><th>Type</th><th>Year</th></tr></thead>
    <tbody>${GTB.experience.map((ex,i)=>`<tr class="exp-row">
      ${e
      ? `<td>${edInput(ex.name,'')}</td><td>${edInput(ex.client,'')}</td><td>${edInput(ex.value,'')}</td><td>${edInput(ex.type,'')}</td><td>${edInput(ex.year,'')}</td>`
      : `<td><b>${ex.name}</b></td><td>${ex.client}</td><td style="color:var(--green)"><b>${ex.value}</b></td><td>${ex.type}</td><td class="pill">${ex.year}</td>`
      }
    </tr>`).join("")}</tbody>
  </table></div>`;
}

function vTemplates(){
  const e=GTB.editMode;
  const cats=[...new Set(GTB.templates.map(t=>t.cat))];
  let html=`<h2 class="section">Proposal Template Pages</h2><div class="sub">${GTB.templates.length} pages · ${GTB.templates.filter(t=>t.req).length} required</div>`;
  cats.forEach(c=>{
    html+=`<h3 style="margin:18px 0 8px;font-size:14px;color:var(--muted);text-transform:uppercase;letter-spacing:0.05em">${c}</h3>`;
    html+=`<div class="grid g3">`;
    GTB.templates.forEach((t,i)=>{
      if(t.cat!==c) return;
      if(e){
        html+=`<div class="card" style="padding:14px 16px;position:relative">
          <div style="display:flex;flex-direction:column;gap:4px">
            <label style="font-size:10px;color:var(--muted)">Page #</label>${edInput(String(t.n),'')}
            <label style="font-size:10px;color:var(--muted)">Page Name</label>${edInput(t.page,'')}
            <label style="font-size:10px;color:var(--muted)">Category</label>${edInput(t.cat,'')}
            <label style="display:flex;align-items:center;gap:6px;font-size:12px"><input type="checkbox" ${t.req?'checked':''} onchange="this.closest('.card').querySelector('.tmpl-req-val').value=this.checked?'true':'false'"> Required</label>
            <input type="hidden" class="tmpl-req-val" value="${t.req?'true':'false'}">
            <button style="margin-top:4px;padding:4px 8px;font-size:11px;background:var(--red);color:#fff;border:none;border-radius:4px;cursor:pointer" onclick="removeTemplate(${i})">✕ Remove</button>
          </div>
        </div>`;
      } else {
        html+=`<div class="card" style="padding:14px 16px">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <span><b>${t.n}.</b> ${t.page}</span>
            ${t.req?'<span class="badge b-green">Required</span>':'<span class="badge b-blue">Optional</span>'}</div>
        </div>`;
      }
    });
    html+=`</div>`;
  });
  return html;
}

function saveTemplateEdits(){
  const cards = document.querySelectorAll('#app .grid.g3 .card');
  let idx=0;
  GTB.templates.forEach((t,i)=>{
    if(!cards[idx]) return;
    const v=collectEdit(cards[idx]);
    const reqVal=cards[idx].querySelector('.tmpl-req-val');
    if(v.length>=3){
      GTB.templates[i]={...t, n:parseInt(v[0])||t.n, page:v[1], cat:v[2], req:reqVal?(reqVal.value==='true'):t.req};
    }
    idx++;
  });
}

function addTemplate(){
  const n=GTB.templates.length+1;
  GTB.templates.push({n:n,page:'New Page',cat:'Front Matter',req:false});
  go('templates');
}

function removeTemplate(i){
  if(!confirm('Remove template "'+GTB.templates[i].page+'"? This cannot be undone.')) return;
  GTB.templates.splice(i,1);
  go('templates');
}

function addProject(){
  GTB.projects.push({id:'p'+(GTB.projects.length+1),name:'New Project',client:'New Client',type:'Ground-Up',budget:1.0,sqft:10000,status:'Qualifying',pct:0,score:50,due:'TBD'});
  go('projects');
}

function addProposal(){
  const n=GTB.proposals.length+1;
  GTB.proposals.push({no:'GTB-2026-'+String(53+n).padStart(3,'0'),project:'New Project',amount:1.0,preset:'Full Proposal',status:'Draft',exp:[]});
  go('proposals');
}

function vBuilder(){
  return `<h2 class="section">Build a New Proposal</h2><div class="sub">Pick a project, configure team, and generate</div>
  <div class="grid g2">
    <div class="card">
      <h3 style="margin-bottom:14px">1 · Configure</h3>
      <label style="font-size:12px;color:var(--muted)">Project</label>
      <select id="b-proj" style="width:100%;margin:6px 0 14px;padding:10px;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:8px;font-family:var(--font)">
        ${GTB.projects.filter(p=>!["WON","Lost"].includes(p.status)).map(p=>`<option value="${p.id}">${p.name} — ${money(p.budget)}</option>`).join("")}</select>
      <label style="font-size:12px;color:var(--muted)">Preset</label>
      <select id="b-preset" style="width:100%;margin:6px 0 14px;padding:10px;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:8px;font-family:var(--font)">
        <option value="full">Full Proposal — all pages</option>
        <option value="quick">Quick Bid — required pages only</option></select>
      <button id="b-gen" style="width:100%;padding:12px;background:linear-gradient(135deg,var(--green),#15803d);color:#fff;border:none;border-radius:8px;font-weight:700;font-size:14px;cursor:pointer">Generate Proposal →</button>
    </div>
    <div class="card" id="b-team-builder">
      <h3 style="margin-bottom:10px">👥 Project Team</h3>
      <div class="sub" style="font-size:12px">Assign staff to roles — appears in the "Your Team" page of the proposal</div>
      <div id="team-roles" style="display:flex;flex-direction:column;gap:6px;margin-top:10px"></div>
      <button id="b-auto-team" style="margin-top:10px;padding:6px 12px;font-size:11px;background:var(--surface2);color:var(--text);border:1px solid var(--border);border-radius:6px;cursor:pointer;width:100%">🔄 Auto-Assign Best Fit</button>
    </div>
    <div class="card" id="b-out" style="grid-column:1/-1"><h3>2 · Preview</h3><p style="margin-top:10px">Configure a proposal and click generate.</p></div>
  </div>`;
}

function wireBuilder(){
  // Render team role selectors
  var teamRoles = GTB.defaultTeam();
  var members = GTB.team;
  window._projectTeam = teamRoles;
  
  function renderTeamSelectors(){
    var html = '';
    teamRoles.forEach(function(r){
      var opts = members.map(function(m){return '<option value="'+m.name+'"'+(r.teamMember===m.name?' selected':'')+'>'+m.name+' — '+m.role+'</option>';}).join('');
      html += '<div style="display:flex;align-items:center;gap:8px"><span style="font-size:11px;color:var(--muted);min-width:110px">'+r.label+'</span><select class="team-role-select" data-role="'+r.id+'" style="flex:1;padding:4px 8px;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:5px;font-size:12px;font-family:var(--font)"><option value="">— Unassigned —</option>'+opts+'</select></div>';
    });
    document.getElementById('team-roles').innerHTML = html;
  }
  renderTeamSelectors();
  
  document.getElementById('b-auto-team').onclick = function(){
    teamRoles = GTB.defaultTeam();
    window._projectTeam = teamRoles;
    renderTeamSelectors();
  };
  
  $("#b-gen").onclick=()=>{
    const p=GTB.projects.find(x=>x.id===$("#b-proj").value);
    const preset=$("#b-preset").value;
    const pages=preset==="quick"?GTB.templates.filter(t=>t.req):GTB.templates;
    const gc=p.budget*0.09;
    const total=p.budget+gc/1;
    const matchExp=GTB.experience.filter(e=>e.type===p.type).slice(0,3);
    const exp=matchExp.length?matchExp:GTB.experience.slice(0,3);
    const no="GTB-2026-0"+(Math.floor(Math.random()*40)+53);
    
    var selTeam = [];
    document.querySelectorAll('.team-role-select').forEach(function(sel){
      var r = teamRoles.find(function(x){return x.id===sel.dataset.role;});
      if(r && sel.value){ selTeam.push({id:r.id, label:r.label, level:r.level, teamMember:sel.value}); }
    });
    window._projectTeam = selTeam.length ? selTeam : teamRoles;
    
    const doc=gtbBuildDoc(p,preset,window._projectTeam);
    $("#b-out").innerHTML=`<h3>2 · Preview</h3>
      <div class="role">${no} · ${preset==="quick"?"Quick Bid":"Full Proposal"}</div>
      <div class="meta"><span><b>${p.name}</b></span>${statusBadge(p.status)}</div>
      <div class="meta"><span>Client: <b>${p.client}</b></span><span>Budget: <b>${money(p.budget)}</b></span><span>${p.sqft.toLocaleString()} sqft</span></div>
      <p style="margin-top:12px"><b style="color:var(--green)">📄 ${pages.length} pages assembled</b></p>
      <div class="chips">${pages.map(t=>`<span class="chip ${t.req?'g':''}">${t.n}. ${t.page}</span>`).join("")}</div>
      <p style="margin-top:14px"><b style="color:var(--green)">👥 Team assigned</b></p>
      <div class="chips">${window._projectTeam.map(r=>`<span class="chip b">${r.label}: ${r.teamMember}</span>`).join("")}</div>
      <p style="margin-top:14px"><b style="color:var(--green)">🏆 Matching experience</b></p>
      <div class="chips">${exp.map(e=>`<span class="chip a">${e.name} (${e.value})</span>`).join("")}</div>
      <div class="meta" style="margin-top:16px;padding-top:14px;border-top:1px solid var(--border)">
        <span>Est. General Conditions: <b>${money(gc)}</b></span>
        <span>Proposal Total: <b style="color:var(--green)">${money(total)}</b></span></div>
      <div style="display:flex;gap:10px;margin-top:16px">
        <button id="b-view" style="flex:1;padding:11px;background:linear-gradient(135deg,var(--blue),#1d4ed8);color:#fff;border:none;border-radius:8px;font-weight:700;font-size:13px;cursor:pointer">📖 View Full Document</button>
        <button id="b-pdf" style="flex:1;padding:11px;background:linear-gradient(135deg,var(--green),#15803d);color:#fff;border:none;border-radius:8px;font-weight:700;font-size:13px;cursor:pointer">⬇ PDF</button>
        <button id="b-docx" style="flex:1;padding:11px;background:linear-gradient(135deg,#7c3aed,#5b21b6);color:#fff;border:none;border-radius:8px;font-weight:700;font-size:13px;cursor:pointer">📄 Word</button>
        <button id="b-xlsx" style="flex:1;padding:11px;background:linear-gradient(135deg,#0891b2,#0e7490);color:#fff;border:none;border-radius:8px;font-weight:700;font-size:13px;cursor:pointer">📊 Excel</button>
      </div>
      <div id="b-doc" style="margin-top:18px;display:none">${doc.html}</div>`;
    $("#b-view").onclick=()=>{ const d=document.getElementById("b-doc"); d.style.display = d.style.display=="none"?"block":"none"; d.scrollIntoView({behavior:"smooth"}); };
    $("#b-pdf").onclick=()=>gtbOpenPrint(p,preset);
    $("#b-docx").onclick=()=>exportDocx(p,doc);
    $("#b-xlsx").onclick=()=>exportXlsx(p,doc);
  };
}

// ── Startup ──
(async function init(){
  await loadSaved();
  renderTabs("dashboard");
  go("dashboard");
})();

// ── OfficeCLI Export Functions ──
async function exportDocx(p, doc){
  try{
    const sections = GTB.templates.map(t => ({
      heading: t.page,
      content: (function(){ try{ return gtbPageHTML(t, p, {no:doc.no, gc:doc.gc, total:doc.total, today:new Date().toLocaleDateString('en-US',{year:'numeric',month:'long',day:'numeric'}), projectTeam:doc.projectTeam}).replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim().substring(0,8000); }catch(e){ return ''; } })()
    })).filter(s=>s.content);
    const r = await fetch('/api/export/docx', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({title:'Green Touch Builders — '+p.name, sections, no:doc.no})
    });
    if(!r.ok) throw new Error('Export failed');
    const blob = await r.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = 'GTB-Proposal-'+doc.no+'.docx';
    a.click(); URL.revokeObjectURL(url);
  }catch(e){ alert('❌ Word export failed: '+e.message); }
}

async function exportXlsx(p, doc){
  try{
    const divisions = GTB_CSI.map(d => ({
      code: d.code, name: d.name,
      amount: +(p.budget * d.pct).toFixed(2),
      pct: Math.round(d.pct*100)
    }));
    const r = await fetch('/api/export/xlsx', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({divisions, no:doc.no})
    });
    if(!r.ok) throw new Error('Export failed');
    const blob = await r.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = 'GTB-Cost-Summary-'+doc.no+'.xlsx';
    a.click(); URL.revokeObjectURL(url);
  }catch(e){ alert('❌ Excel export failed: '+e.message); }
}

// ═════════════════════════════════════════════════════════════
// HOW-TO GUIDE
// ═════════════════════════════════════════════════════════════

// ── Subcontractor Directory (synced from Telegram bot) ──
let SUBS_DATA = [];
function vSubs(){
  // Return loading state immediately, then fetch and render
  setTimeout(async ()=>{
    try{
      const r = await fetch('/api/subs');
      if(!r.ok) throw new Error('Server error');
      const d = await r.json();
      SUBS_DATA = d.subs || [];
    }catch(e){
      SUBS_DATA = [];
    }
    const el = document.getElementById('subs-container');
    if(el) el.innerHTML = renderSubsHTML();
  }, 10);
  return `<div id="subs-container"><div style="padding:20px;color:var(--muted);">Loading subcontractor directory...</div></div>`;
}

function renderSubsHTML(){
  if(!SUBS_DATA.length){
    return `<h2 class="section">Subcontractor Directory</h2>
    <div class="sub">No subcontractors yet</div>
    <div class="card" style="margin-top:16px;padding:16px;">
      <div style="font-size:14px;color:var(--muted);margin-bottom:8px;">Add subs via Telegram → @ConstructionProbot:</div>
      <div style="font-family:monospace;background:var(--surface2);padding:8px 12px;border-radius:8px;font-size:13px;">
        /findsub plumber Manassas VA<br>
        /findsub hvac Arlington VA<br>
        /addsub ABC_Plumbing plumbing Manassas 703-555-0100
      </div>
    </div>`;
  }

  const graded = SUBS_DATA.filter(s=>s.grade).length;
  const accredited = SUBS_DATA.filter(s=>s.bbb_accredited).length;
  const withPhone = SUBS_DATA.filter(s=>s.phone).length;
  const trades = [...new Set(SUBS_DATA.map(s=>s.trade||'Other'))];
  const gradeOrder = {A:0,B:1,C:2,D:3};
  const sorted = [...SUBS_DATA].sort((a,b)=>(gradeOrder[a.grade]??4)-(gradeOrder[b.grade]??4)||(a.name||'').localeCompare(b.name||''));

  const cards = sorted.map(s=>{
    const grade = s.grade || '?';
    const emoji = {A:'🟢',B:'🟢',C:'🟡',D:'🔴'}[grade] || '⚪';
    const badgeClass = grade==='A'||grade==='B' ? 'b-green' : grade==='C' ? 'b-amber' : 'b-red';
    const stars = s.rating ? '⭐'.repeat(Math.round(parseFloat(s.rating)||0)) : '';
    const reviews = s.reviews ? ` (${s.reviews} reviews)` : '';
    const bbb = s.bbb_accredited ? ' ✅BBB' : '';
    const phone = s.phone ? `📞 ${s.phone}` : '';
    const url = s.url && s.url.startsWith('http') ? `<a href="${s.url}" target="_blank" style="color:var(--blue);text-decoration:none;">🔗 Website</a>` : '';
    const email = s.email ? `✉️ ${s.email}` : '';
    const loc = s.location || '';
    return `<div class="card" style="padding:14px;">
      <div style="display:flex;justify-content:space-between;align-items:start;gap:8px;">
        <div style="flex:1;min-width:0;">
          <div style="font-weight:600;font-size:15px;word-break:break-word;">${emoji} ${s.name}</div>
          <div style="font-size:13px;color:var(--muted);margin-top:2px;">${s.trade||''} ${loc?'· '+loc:''}</div>
        </div>
        <span class="badge ${badgeClass}">${grade}</span>
      </div>
      ${stars?`<div style="margin-top:6px;font-size:13px;">${stars} <strong>${s.rating}</strong>/5${reviews}</div>`:''}
      ${bbb?`<div style="font-size:12px;margin-top:2px;">${bbb}</div>`:''}
      ${phone||email||url?`<div style="margin-top:6px;font-size:13px;display:flex;flex-direction:column;gap:2px;">${phone?`<div>${phone}</div>`:''}${email?`<div>${email}</div>`:''}${url?`<div>${url}</div>`:''}</div>`:''}
    </div>`;
  }).join('');

  return `<h2 class="section">Subcontractor Directory</h2>
  <div class="sub">${SUBS_DATA.length} subcontractors · ${trades.length} trades · synced from Telegram bot</div>
  <div style="display:flex;gap:12px;flex-wrap:wrap;margin:12px 0;">
    <div class="stat"><div class="n">${SUBS_DATA.length}</div><div class="l">Total Subs</div></div>
    <div class="stat"><div class="n">${graded}</div><div class="l">Vetted</div></div>
    <div class="stat"><div class="n">${accredited}</div><div class="l">BBB Accredited</div></div>
    <div class="stat"><div class="n">${withPhone}</div><div class="l">With Phone</div></div>
  </div>
  <div class="grid">${cards}</div>`;
}

function vHowTo(){
  return `
  <style>
    .ht-section{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:20px;margin-bottom:16px}
    .ht-section h3{font-size:18px;font-weight:800;margin-bottom:6px;color:var(--green)}
    .ht-section .ht-sub{color:var(--muted);font-size:13px;margin-bottom:14px}
    .ht-steps{display:flex;flex-direction:column;gap:10px}
    .ht-step{display:flex;gap:12px;align-items:flex-start;padding:10px 14px;background:var(--surface2);border:1px solid var(--border);border-radius:8px}
    .ht-step .ht-num{flex-shrink:0;width:28px;height:28px;border-radius:50%;background:linear-gradient(135deg,var(--green),#15803d);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:13px}
    .ht-step .ht-body{flex:1}
    .ht-step .ht-body b{color:var(--text)}
    .ht-step .ht-body .ht-detail{color:var(--muted);font-size:12px;margin-top:3px}
    .ht-tip{background:rgba(34,197,94,0.06);border:1px solid rgba(34,197,94,0.2);border-radius:8px;padding:12px 14px;margin-top:8px;font-size:13px;color:var(--text)}
    .ht-tip b{color:var(--green)}
    .ht-feat{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px;margin-top:8px}
    .ht-feat .card{padding:16px}
    .ht-feat .card h4{font-size:14px;font-weight:700;margin-bottom:6px;color:var(--green)}
    .ht-feat .card p{font-size:12px;color:var(--muted);line-height:1.5}
  </style>

  <h2 class="section">📖 How-To Guide</h2>
  <div class="sub">Everything you need to know about the Green Touch Proposal Engine & Portal System</div>

  <div class="ht-section">
    <h3>📋 1. Add a New Client & Project</h3>
    <div class="ht-sub">Input new client info and create a project for them</div>
    <div class="ht-steps">
      <div class="ht-step">
        <div class="ht-num">1</div>
        <div class="ht-body"><b>Go to the Projects tab → Click "✏️ Edit"</b>
          <div class="ht-detail">The Edit button is in the top-right corner. This unlocks all fields for editing across the entire app.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">2</div>
        <div class="ht-body"><b>Click "＋ Add New Project"</b>
          <div class="ht-detail">A new row appears at the bottom of the projects table with default values. Edit each field: Project Name, Client, Type, Budget, SqFt, Status, %, Score, Due date.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">3</div>
        <div class="ht-body"><b>Fill in the client info</b>
          <div class="ht-detail">Type the client name in the "Client" column. Set the project Type (Ground-Up, Tenant Impr, Occupied Reno, Design-Build). Enter the Budget in millions (e.g. 2.5 = $2.5M).</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">4</div>
        <div class="ht-body"><b>Click "💾 Save Changes"</b>
          <div class="ht-detail">The Save button appears in the top-right when editing. This persists your changes to the server — they survive restarts.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">5</div>
        <div class="ht-body"><b>Set Status to "Qualifying" or "Bidding"</b>
          <div class="ht-detail">Only active projects (not WON or Lost) appear in the proposal builder dropdown. Use Qualifying, Bidding, Precon, or Submitted.</div>
        </div>
      </div>
    </div>
    <div class="ht-tip"><b>💡 Tip:</b> You can also edit existing projects the same way — just click any field and type. Don't forget to Save!</div>
  </div>

  <div class="ht-section">
    <h3>📄 2. Create a New Proposal</h3>
    <div class="ht-sub">Generate a 22-page proposal document with team assignments</div>
    <div class="ht-steps">
      <div class="ht-step">
        <div class="ht-num">1</div>
        <div class="ht-body"><b>Go to "＋ New Proposal" tab</b>
          <div class="ht-detail">This is the proposal builder. You'll see two panels: Configure (left) and Team (right).</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">2</div>
        <div class="ht-body"><b>Select a Project from the dropdown</b>
          <div class="ht-detail">Only active projects appear here. If you don't see your project, make sure its status isn't "WON" or "Lost" in the Projects tab.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">3</div>
        <div class="ht-body"><b>Choose a Preset: Full Proposal or Quick Bid</b>
          <div class="ht-detail">Full Proposal = all 22 pages. Quick Bid = only required pages (cover, TOC, cover letter, company overview, etc.).</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">4</div>
        <div class="ht-body"><b>Assign Team Members to Roles</b>
          <div class="ht-detail">On the right panel, assign each role (Executive Sponsor, Construction Manager, PM, Superintendent, etc.) to a team member from the dropdown. Click "🔄 Auto-Assign Best Fit" to auto-fill based on each person's specialty.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">5</div>
        <div class="ht-body"><b>Click "Generate Proposal →"</b>
          <div class="ht-detail">The preview appears below showing: proposal number, page count, assigned team, matching experience, and cost breakdown (General Conditions + Total).</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">6</div>
        <div class="ht-body"><b>Click "📖 View Full Document" or "⬇ Download PDF"</b>
          <div class="ht-detail">View opens the full 22-page document inline. Download opens a print-optimized view — use your browser's "Save as PDF" to download.</div>
        </div>
      </div>
    </div>
    <div class="ht-tip"><b>💡 Tip:</b> To add a proposal record to the Proposals tab (for tracking), go to Proposals → Edit → "＋ Add New Proposal" → fill in project name, amount, preset, status.</div>
  </div>

  <div class="ht-section">
    <h3>🏗️ 3. Create a Project Workspace</h3>
    <div class="ht-sub">Turn an accepted proposal into a live project with team, brain files, and client portal</div>
    <div class="ht-steps">
      <div class="ht-step">
        <div class="ht-num">1</div>
        <div class="ht-body"><b>Go to Proposals tab → Find an "Accepted" or "WON" proposal</b>
          <div class="ht-detail">Only proposals with status "Accepted" or "WON" show the workspace button.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">2</div>
        <div class="ht-body"><b>Click "🏗️ Create Project Workspace"</b>
          <div class="ht-detail">This auto-generates: project.json, team.json (from proposal team), brain/ folder with project overview, and portal storage.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">3</div>
        <div class="ht-body"><b>Go to Workspaces tab → Click the workspace card</b>
          <div class="ht-detail">See the full workspace: team hierarchy (editable dropdowns), brain files, proposal info.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">4</div>
        <div class="ht-body"><b>Edit team assignments in the workspace</b>
          <div class="ht-detail">Each role has a dropdown — change the team member and it saves automatically.</div>
        </div>
      </div>
    </div>
  </div>

  <div class="ht-section">
    <h3>🤝 4. Invite a Client to the Portal</h3>
    <div class="ht-sub">Give your client a private link to see their project, send messages, and approve decisions</div>
    <div class="ht-steps">
      <div class="ht-step">
        <div class="ht-num">1</div>
        <div class="ht-body"><b>Open a workspace → Click "📧 Invite Client"</b>
          <div class="ht-detail">This is at the top-right of the workspace detail page.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">2</div>
        <div class="ht-body"><b>Enter client name and email</b>
          <div class="ht-detail">A unique portal token is generated. The portal URL is shown — copy and share it with the client.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">3</div>
        <div class="ht-body"><b>Client opens the link → Sees their dashboard</b>
          <div class="ht-detail">Client sees: project stats, their Green Touch team, recent activity, and tabs for Messages, Decisions, Photos, Documents.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">4</div>
        <div class="ht-body"><b>Client sends a message → Auto-routed to the right team member</b>
          <div class="ht-detail">Schedule → Superintendent, Budget → PM, Safety → Safety Officer, Quality → Superintendent. The routed person gets a notification.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">5</div>
        <div class="ht-body"><b>Client approves/rejects decisions</b>
          <div class="ht-detail">Pending decisions appear on the Decisions tab. Client clicks Approve or Reject → PM gets notified.</div>
        </div>
      </div>
    </div>
  </div>

  <div class="ht-section">
    <h3>👤 5. Invite Staff to the Portal</h3>
    <div class="ht-sub">Give team members their own portal with role-based views and notifications</div>
    <div class="ht-steps">
      <div class="ht-step">
        <div class="ht-num">1</div>
        <div class="ht-body"><b>Open a workspace → Click "👤 Invite Staff" (blue button)</b>
          <div class="ht-detail">Next to the Invite Client button at the top-right.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">2</div>
        <div class="ht-body"><b>Type the role label (e.g. "Superintendent" or "Project Manager")</b>
          <div class="ht-detail">The prompt shows all available roles. Type the exact label name.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">3</div>
        <div class="ht-body"><b>Enter staff name and email → Get portal URL</b>
          <div class="ht-detail">Share the URL with the staff member. They'll see a staff dashboard (not client view).</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">4</div>
        <div class="ht-body"><b>Staff sees only what's relevant to their role</b>
          <div class="ht-detail">Superintendents see Schedule/Safety/Quality messages. PMs and Execs see everything. The bell icon shows unread notifications.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">5</div>
        <div class="ht-body"><b>Staff marks messages resolved to stop escalations</b>
          <div class="ht-detail">Unresolved messages escalate after 24h (4h for Safety) up the chain: Foreman → Super → PM → Construction Mgr → Executive.</div>
        </div>
      </div>
    </div>
  </div>

  <div class="ht-section">
    <h3>✏️ 6. Edit All Data (Company, Team, Experience, Templates)</h3>
    <div class="ht-sub">Everything is editable — no code needed</div>
    <div class="ht-steps">
      <div class="ht-step">
        <div class="ht-num">1</div>
        <div class="ht-body"><b>Click "✏️ Edit" (top-right, any tab)</b>
          <div class="ht-detail">All fields become editable inputs. A "💾 Save Changes" button appears.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">2</div>
        <div class="ht-body"><b>Edit any field → Click "💾 Save Changes"</b>
          <div class="ht-detail">Changes persist to the server. You can edit: company info (Dashboard), team bios (Team), projects (Projects), proposals (Proposals), experience portfolio (Experience), and template pages (Templates).</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">3</div>
        <div class="ht-body"><b>Click "✅ Done Editing" to exit edit mode</b>
          <div class="ht-detail">The view returns to read-only display mode.</div>
        </div>
      </div>
    </div>
  </div>

  <div class="ht-section">
    <h3>📤 7. Upload Files (Letterhead, Photos, Documents)</h3>
    <div class="ht-sub">Upload files to use in proposals and share via portal</div>
    <div class="ht-steps">
      <div class="ht-step">
        <div class="ht-num">1</div>
        <div class="ht-body"><b>Go to Dashboard tab → Scroll to "📤 Uploads" section</b>
          <div class="ht-detail">Drag files into the drop zone or click to browse.</div>
        </div>
      </div>
      <div class="ht-step">
        <div class="ht-num">2</div>
        <div class="ht-body"><b>Files are available in proposals and portal</b>
          <div class="ht-detail">Images appear in the Photos tab of client portals. Documents appear in the Documents tab. Your uploaded logo appears in the proposal engine header.</div>
        </div>
      </div>
    </div>
  </div>

  <div class="ht-section">
    <h3>🔧 Full Feature Reference</h3>
    <div class="ht-sub">All capabilities of the Green Touch platform</div>
    <div class="ht-feat">
      <div class="card"><h4>📊 Pipeline Dashboard</h4><p>Total pipeline value, won deals, active pursuits, score-weighted value. Edit company services, sectors, and key clients.</p></div>
      <div class="card"><h4>👥 Team Management</h4><p>Full team bios with roles, years, education, certifications, specialties, and capability statements. All editable. Used in proposals automatically.</p></div>
      <div class="card"><h4>📋 Project Tracking</h4><p>Track all projects by status (Qualifying, Bidding, Precon, Submitted, WON, Lost), budget, sqft, win probability score, and due date. Add new projects anytime.</p></div>
      <div class="card"><h4>📄 Proposal Builder</h4><p>Generate 22-page proposals (or quick bids) with cover page, company overview, team bios, experience matching, budget breakdown, and legal forms. Assign team per proposal. Download as PDF.</p></div>
      <div class="card"><h4>🏗️ Project Workspaces</h4><p>Convert accepted proposals into workspaces with auto-generated team hierarchy, brain files, and project structure. Edit team assignments on the fly.</p></div>
      <div class="card"><h4>🤝 Client Portal</h4><p>Token-based client access (no passwords). Clients see their project dashboard, send messages (auto-routed by category), approve/reject decisions, view photos and documents.</p></div>
      <div class="card"><h4>👤 Staff Portal</h4><p>Role-based staff access. Superintendents see Schedule/Safety/Quality. PMs see everything. Inbox with mark-resolved. Different from client view.</p></div>
      <div class="card"><h4>🔔 Smart Notifications</h4><p>Bell icon with unread count. New message → routed team member notified. Decision resolved → PM notified. Click notification to mark read and navigate.</p></div>
      <div class="card"><h4>⬆️ Hierarchy Escalation</h4><p>Unresolved messages escalate automatically: 24h standard, 4h for Safety. Chain: Foreman → Superintendent → PM → Construction Mgr → Executive. Safety always CCs the Executive.</p></div>
      <div class="card"><h4>🏆 Experience Portfolio</h4><p>30+ completed projects with values, types, and years. Auto-matched to proposals by project type. All editable.</p></div>
      <div class="card"><h4>📑 Template Pages</h4><p>22 proposal page templates organized by category (Front Matter, Company, Team, Approach, Experience, Budget, Legal, Forms). Mark pages as required or optional. Add custom pages.</p></div>
      <div class="card"><h4>📤 File Uploads</h4><p>Upload letterheads, site photos, reference documents. Available in proposals and portal. Drag-and-drop or browse.</p></div>
    </div>
  </div>

  <div class="ht-section" style="border-color:rgba(34,197,94,0.3);background:rgba(34,197,94,0.04)">
    <h3>⚡ Quick Reference</h3>
    <div class="ht-sub">Most common actions at a glance</div>
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px;margin-top:8px">
      <div style="padding:12px 14px;background:var(--surface2);border-radius:8px;border:1px solid var(--border)"><b style="color:var(--green)">Add a client:</b> Projects → Edit → Add New Project → fill in → Save</div>
      <div style="padding:12px 14px;background:var(--surface2);border-radius:8px;border:1px solid var(--border)"><b style="color:var(--green)">Build a proposal:</b> ＋ New Proposal → pick project → assign team → Generate</div>
      <div style="padding:12px 14px;background:var(--surface2);border-radius:8px;border:1px solid var(--border)"><b style="color:var(--green)">Create workspace:</b> Proposals → Accepted → Create Project Workspace</div>
      <div style="padding:12px 14px;background:var(--surface2);border-radius:8px;border:1px solid var(--border)"><b style="color:var(--green)">Invite client:</b> Workspace → Invite Client → share URL</div>
      <div style="padding:12px 14px;background:var(--surface2);border-radius:8px;border:1px solid var(--border)"><b style="color:var(--green)">Invite staff:</b> Workspace → Invite Staff → pick role → share URL</div>
      <div style="padding:12px 14px;background:var(--surface2);border-radius:8px;border:1px solid var(--border)"><b style="color:var(--green)">Edit anything:</b> Click ✏️ Edit → change fields → 💾 Save</div>
      <div style="padding:12px 14px;background:var(--surface2);border-radius:8px;border:1px solid var(--border)"><b style="color:var(--green)">Upload logo:</b> Dashboard → Uploads → drag image file</div>
      <div style="padding:12px 14px;background:var(--surface2);border-radius:8px;border:1px solid var(--border)"><b style="color:var(--green)">Download PDF:</b> New Proposal → Generate → Download PDF</div>
    </div>
  </div>
  `;
}

// ═════════════════════════════════════════════════════════════
// PHASE 2: PROJECT WORKSPACES
// ═════════════════════════════════════════════════════════════

async function createWorkspace(propIdx){
  const p = GTB.proposals[propIdx];
  if(!p) return;
  // Find matching project
  const proj = GTB.projects.find(x=>x.name.includes(p.project.split(' ')[0])) || {};
  // Build default team
  const team = GTB.defaultTeam ? GTB.defaultTeam() : JSON.parse(JSON.stringify(GTB.roles));
  if(!confirm(`Create a project workspace for "${p.project}"?\nThis will auto-generate the team, brain, and project structure from the proposal.`)) return;
  try{
    const r = await fetch('/api/workspace/create', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({proposal:p, project:proj, team:team})
    });
    const d = await r.json();
    if(d.ok){
      alert(`✅ Workspace created!\nID: ${d.id}\nTeam assigned, brain seeded.`);
      go('workspaces');
    } else {
      alert('❌ '+(d.error||'Failed to create workspace'));
    }
  }catch(e){
    alert('❌ '+e.message);
  }
}

function vWorkspaces(){
  return `<h2 class="section">Project Workspaces</h2>
  <div class="sub">Active project workspaces created from won proposals</div>
  <div id="workspaces-list" class="grid g2">
    <div class="card" style="text-align:center;color:var(--muted);padding:40px">
      <div style="font-size:24px;margin-bottom:8px">🏗️</div>
      Loading workspaces...
    </div>
  </div>`;
}

let _workspaces = [];

async function loadWorkspaces(){
  try{
    const r = await fetch('/api/workspaces');
    const d = await r.json();
    _workspaces = d.workspaces || [];
    renderWorkspacesList();
  }catch(e){
    document.getElementById('workspaces-list').innerHTML = '<div class="card" style="color:var(--red)">Error loading workspaces</div>';
  }
}

function renderWorkspacesList(){
  const el = document.getElementById('workspaces-list');
  if(!el) return;
  if(!_workspaces.length){
    el.innerHTML = `<div class="card" style="text-align:center;color:var(--muted);padding:40px;grid-column:1/-1">
      <div style="font-size:24px;margin-bottom:8px">📋</div>
      No workspaces yet. Create one from an <b style="color:var(--green)">Accepted</b> proposal on the Proposals tab.
    </div>`;
    return;
  }
  el.innerHTML = _workspaces.map((w,i)=>`
    <div class="card" style="cursor:pointer" onclick="openWorkspace('${w.id}')">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <h3>${w.name}</h3>
        <span class="badge b-green">${w.status}</span>
      </div>
      <div class="role">${w.client || '—'}</div>
      <div class="meta">
        <span>💰 <b>${money(w.budget)}</b></span>
        <span>📐 ${w.sqft?w.sqft.toLocaleString()+' sqft':'—'}</span>
        <span>📅 ${w.created||'—'}</span>
      </div>
      <div class="chips" style="margin-top:10px">
        ${(w.team||[]).filter(r=>r.teamMember).map(r=>`<span class="chip b">${r.label}: ${r.teamMember}</span>`).join('')}
      </div>
      <div style="margin-top:10px;font-size:12px;color:var(--muted)">
        📄 ${w.proposal_no||'—'} · ${w.proposal_preset||'—'}
      </div>
    </div>`).join('');
}

async function openWorkspace(wid){
  try{
    const r = await fetch('/api/workspace/'+wid);
    const d = await r.json();
    if(d.error){ alert(d.error); return; }
    const w = d.project, team = d.team||[], brain = d.brain_files||[];
    const app = document.getElementById('app');
    const levelColors = {1:'#f59e0b',2:'#3b82f6',3:'#22c55e',4:'#8b5cf6',5:'#6b7280'};
    app.innerHTML = `<div class="view active">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
        <button class="edit-toggle" onclick="go('workspaces')">← Back to Workspaces</button>
        <button class="save-btn" onclick="inviteClient('${w.id}')">📧 Invite Client</button>
        <button class="save-btn" style="background:linear-gradient(135deg,var(--blue),#2563eb)" onclick="inviteStaff('${w.id}','${wid}')">👤 Invite Staff</button>
      </div>
      <h2 class="section">${w.name}</h2>
      <div class="sub">${w.client} · ${money(w.budget)} · ${w.type} · ${w.status}</div>

      <div class="stats">
        <div class="stat"><div class="n">${money(w.budget)}</div><div class="l">Budget</div></div>
        <div class="stat"><div class="n">${w.sqft?w.sqft.toLocaleString():'—'}</div><div class="l">Sq Ft</div></div>
        <div class="stat"><div class="n">${team.filter(r=>r.teamMember).length}</div><div class="l">Team Members</div></div>
        <div class="stat"><div class="n">${brain.length}</div><div class="l">Brain Files</div></div>
      </div>

      <h2 class="section" style="margin-top:28px">👥 Project Team Hierarchy</h2>
      <div class="sub">Roles assigned from proposal — click to edit</div>
      <div class="grid g2" id="ws-team">
        ${team.map((r,i)=>{
          const c = levelColors[r.level]||'#666';
          const member = GTB.team.find(x=>x.name===r.teamMember);
          return `<div class="card" style="border-left:3px solid ${c}">
            <div style="display:flex;justify-content:space-between;align-items:center">
              <div>
                <h3 style="font-size:14px">${r.label}</h3>
                <div class="role" style="color:${c}">Level ${r.level}</div>
              </div>
              <select class="edit-input" style="width:auto;min-width:160px" onchange="updateWsRole('${wid}',${i},this.value)">
                <option value="">— Unassigned —</option>
                ${GTB.team.map(t=>`<option value="${t.name}" ${r.teamMember===t.name?'selected':''}>${t.name} (${t.role})</option>`).join('')}
              </select>
            </div>
            ${member?`<p style="margin-top:8px;font-size:12px;color:var(--muted)">${member.bio.substring(0,120)}...</p>`:''}
          </div>`;
        }).join('')}
      </div>

      <h2 class="section" style="margin-top:28px">🧠 Project Brain</h2>
      <div class="sub">Knowledge base files for this project</div>
      <div class="grid g3" id="ws-brain">
        ${brain.length ? brain.map(f=>`
          <div class="card" style="padding:14px 16px">
            <div style="display:flex;justify-content:space-between;align-items:center">
              <span><b>📄 ${f.name}</b></span>
              <span class="pill">${f.size>1024?Math.round(f.size/1024)+'KB':f.size+'B'}</span>
            </div>
          </div>`).join('') : '<div class="card" style="color:var(--muted)">No brain files yet</div>'}
      </div>

      <h2 class="section" style="margin-top:28px">📋 Proposal Info</h2>
      <div class="card">
        <div class="meta" style="margin:0">
          <span>Proposal #: <b>${w.proposal_no||'—'}</b></span>
          <span>Preset: <b>${w.proposal_preset||'—'}</b></span>
          <span>Created: <b>${w.created||'—'}</b></span>
        </div>
        ${w.proposal_exp&&w.proposal_exp.length?`<div class="chips" style="margin-top:12px">${w.proposal_exp.map(e=>`<span class="chip a">${e}</span>`).join('')}</div>`:''}
      </div>
    </div>`;
  }catch(e){
    alert('Error loading workspace: '+e.message);
  }
}

async function updateWsRole(wid, idx, name){
  // Find workspace in _workspaces
  const ws = _workspaces.find(w=>w.id===wid);
  if(!ws) return;
  // Fetch full team
  const r = await fetch('/api/workspace/'+wid);
  const d = await r.json();
  const team = d.team||[];
  if(team[idx]) team[idx].teamMember = name;
  await fetch('/api/workspace/'+wid+'/team', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({team:team})
  });
  // Refresh _workspaces
  await loadWorkspaces();
}

async function inviteClient(wid){
  const name = prompt('Client name:');
  if(!name) return;
  const email = prompt('Client email (optional):') || '';
  try{
    const r = await fetch('/api/workspace/'+wid+'/invite-client', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({name:name, email:email})
    });
    const d = await r.json();
    if(d.ok){
      const url = window.location.origin + d.portalUrl;
      alert('✅ Portal created!\n\nShare this link with '+name+':\n\n'+url);
    } else {
      alert('❌ '+(d.error||'Failed to create portal'));
    }
  }catch(e){
    alert('❌ '+e.message);
  }
}

async function inviteStaff(wid){
  // Get workspace team to build role dropdown
  try{
    const r = await fetch('/api/workspace/'+wid);
    const d = await r.json();
    if(d.error){ alert(d.error); return; }
    const team = d.team || [];
    const roles = team.filter(r=>!r.teamMember); // unassigned roles
    const roleOptions = team.map(r=>`${r.id}:${r.label}`).join('\n');
    const roleChoice = prompt('Choose a role (enter the role label):\n\n'+team.map(r=>`- ${r.label}${r.teamMember?' (assigned to '+r.teamMember+')':''}`).join('\n')+'\n\nType a role label:');
    if(!roleChoice) return;
    const role = team.find(r=>r.label.toLowerCase()===roleChoice.toLowerCase() || r.id===roleChoice);
    if(!role){ alert('Role not found. Please type the exact role label.'); return; }
    const name = prompt('Staff member name:');
    if(!name) return;
    const email = prompt('Staff email (optional):') || '';
    const r2 = await fetch('/api/workspace/'+wid+'/invite-staff', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({roleId:role.id, name:name, email:email})
    });
    const d2 = await r2.json();
    if(d2.ok){
      const url = window.location.origin + d2.portalUrl;
      alert('✅ Staff portal created!\n\nShare this link with '+name+' ('+role.label+'):\n\n'+url);
    } else {
      alert('❌ '+(d2.error||'Failed to create staff portal'));
    }
  }catch(e){
    alert('❌ '+e.message);
  }
}

// ═════════════════════════════════════════════════════════════
// PHASE 3: ESTIMATING (📐 Estimating tab)
// ═════════════════════════════════════════════════════════════

// Sub-section definitions (11 sections per spec)
const EST_SUBS = [
  {id:'qualification', label:'Qualification'},
  {id:'documents',    label:'Documents'},
  {id:'takeoff',       label:'Takeoff'},
  {id:'vendor-bids',   label:'Vendor Bids'},
  {id:'sub-bids',      label:'Sub Bids'},
  {id:'labor-equip',   label:'Labor & Equip'},
  {id:'gc',            label:'GC'},
  {id:'risk',          label:'Risk'},
  {id:'schedule',      label:'Schedule'},
  {id:'cost-summary',  label:'Cost Summary'},
  {id:'review',        label:'Review'}
];

// Default estimating data bucket (lazily seeded on first use)
function ensureEstData(){
  if(!GTB.estimating) GTB.estimating = {};
  const e = GTB.estimating;
  if(!e.qualification){
    e.qualification = {
      deliveryMethod: 'Hard Bid',
      decisionMakers: '',
      fundingStatus: 'Pending',
      competitors: '',
      winProbability: 50
    };
  }
  if(!e.documents){
    e.documents = EST_DOC_TYPES.map(t=>({name:t, received:false, date:''}));
  }
  if(!e.takeoff){
    e.takeoff = {};
    (GTB.csiDivisions||[]).forEach(d=>{
      e.takeoff[d.id] = {};
      (d.quantities||[]).forEach(q=>{
        e.takeoff[d.id][q] = '';
      });
    });
  }
  if(!e.vendorBids){ e.vendorBids = []; }
  if(!e.subBids){ e.subBids = []; }
  if(!e.labor){
    e.labor = { crewSize: 0, laborHours: 0, productionRate: 0, union: false };
  }
  if(!e.equipment){ e.equipment = []; }
  if(!e.gc){
    // 15 standard General Conditions line items
    const gcItems = ['Superintendent','Project Manager','Safety Manager','Site Office',
      'Internet','Temp Power','Temp Water','Cleaning','Security','Fuel',
      'Permits','Testing','Survey','Photography','Inspections'];
    e.gc = gcItems.map(name => ({ name, monthlyRate: 0, duration: 0 }));
  }
  if(!e.risk){
    e.risk = EST_RISK_TYPES.map(name=>({name, probability:1, impact:1, mitigation:''}));
  }
  if(!e.schedule){
    e.schedule = EST_SCHEDULE_PHASES.map((name,i)=>({name, start:'', weeks:0, end:''}));
  }
  if(!e.costSummary){
    e.costSummary = { divisions:{}, generalConditions:0, insurancePct:1, bondPct:1, permits:0, contingencyPct:5, overheadPct:5, profitPct:10, taxPct:0 };
    (GTB.csiDivisions||[]).forEach(d=>{ e.costSummary.divisions[d.id] = 0; });
  }
  if(!e.review){
    e.review = { items: EST_REVIEW_ITEMS.map(name=>({name, checked:false, signoff:'', date:''})), approvedBy:'', approveDate:'', status:'Pending' };
  }
  if(!e.submission){
    e.submission = { platform:'', date:'', confirmation:'', status:'Pending' };
  }
  return e;
}

// ── Per-workspace estimating data load/save ──
// The estimating tab binds to a single workspace at a time. These functions
// sync GTB.estimating with /api/workspace/{wid}/estimate (sections stored as
// individual JSON files server-side).

// Currently selected workspace ID for estimating (null = none/global)
let _estWorkspaceId = null;
let _estWorkspaceName = '';
// Cached workspace list for the selector dropdown
let _estWorkspaces = [];

async function estLoadWorkspacesList(){
  try {
    const r = await fetch('/api/workspaces');
    const d = await r.json();
    _estWorkspaces = d.workspaces || [];
  } catch(e){ console.warn('estLoadWorkspacesList failed:', e); _estWorkspaces = []; }
  // Refresh the dropdown if it's on screen
  const sel = document.getElementById('est-workspace-select');
  if(sel){
    const prev = _estWorkspaceId;
    sel.innerHTML = `<option value="">— Select workspace —</option>` +
      _estWorkspaces.map(w=>`<option value="${esc(w.id)}" ${w.id===prev?'selected':''}>${esc(w.name)} (${esc(w.client||'—')})</option>`).join('');
  }
}

async function estLoadWorkspace(wid){
  if(!wid){
    // Reset to defaults — no workspace bound
    _estWorkspaceId = null;
    _estWorkspaceName = '';
    GTB.estimating = {};
    ensureEstData();
    estSub(_estActive);
    estRefreshWsBanner();
    return;
  }
  try {
    const r = await fetch('/api/workspace/'+encodeURIComponent(wid)+'/estimate');
    const d = await r.json();
    if(d.error){ alert('Load failed: '+d.error); return; }
    const remote = d.estimate || {};
    // Merge each section file into a fresh GTB.estimating bucket, then seed
    // any missing sections with defaults so the UI never breaks.
    GTB.estimating = {};
    Object.keys(remote).forEach(sec=>{
      GTB.estimating[sec] = remote[sec];
    });
    ensureEstData();
    _estWorkspaceId = wid;
    const ws = _estWorkspaces.find(w=>w.id===wid);
    _estWorkspaceName = ws ? ws.name : wid;
    estRefreshWsBanner();
    estSub(_estActive);
  } catch(e){
    alert('Load error: '+e.message);
  }
}

async function estSaveWorkspace(wid){
  if(!wid){
    alert('Select a workspace first.');
    return;
  }
  ensureEstData();
  // POST the whole estimating object as {section: data} — server writes one
  // JSON file per section.
  try {
    const r = await fetch('/api/workspace/'+encodeURIComponent(wid)+'/estimate', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify(GTB.estimating)
    });
    const d = await r.json();
    if(d.ok){
      estRefreshWsBanner();
      // Non-blocking confirmation — flash the save button
      const btn = document.getElementById('est-save-btn');
      if(btn){ const t=btn.textContent; btn.textContent='✅ Saved!'; btn.disabled=true; setTimeout(()=>{btn.textContent=t;btn.disabled=false;},1500); }
    } else {
      alert('❌ Save failed: '+(d.error||'unknown'));
    }
  } catch(e){
    alert('❌ Save error: '+e.message);
  }
}

// Switch workspace from the dropdown
function estSwitchWorkspace(wid){
  if(wid && wid===_estWorkspaceId) return;
  if(wid){
    estLoadWorkspace(wid);
  } else {
    estLoadWorkspace('');
  }
}

// Refresh the "bound to workspace X" banner + save button state
function estRefreshWsBanner(){
  const el = document.getElementById('est-ws-banner');
  if(!el) return;
  if(_estWorkspaceId){
    el.innerHTML = `<span class="badge b-green">📌 Workspace: ${esc(_estWorkspaceName||_estWorkspaceId)}</span>`;
  } else {
    el.innerHTML = `<span class="badge b-amber">⚠ Not bound to a workspace — changes save globally only</span>`;
  }
}

// ── Auto-submission on review approval ──
// When all review checklist items are checked AND status flips to "Approved",
// stamp the submission record and persist it to the bound workspace.
async function estCheckAutoSubmit(){
  ensureEstData();
  const rv = GTB.estimating.review || {};
  const items = rv.items || [];
  if(!items.length) return;
  const allChecked = items.every(i=>i.checked);
  if(!allChecked) return;
  if(rv.status !== 'Approved') return;
  // Already submitted?
  const sub = GTB.estimating.submission || {};
  if(sub.status === 'Submitted' && sub.confirmation) return;
  // Stamp the submission record locally
  const now = new Date();
  const today = now.toISOString().slice(0,10);
  const conf = 'SUB-'+now.getTime().toString(36).toUpperCase();
  GTB.estimating.submission = {
    platform: sub.platform || 'GTB Proposal Engine',
    date: today,
    confirmation: conf,
    status: 'Submitted'
  };
  // Persist to bound workspace (if any)
  if(_estWorkspaceId){
    try {
      await fetch('/api/workspace/'+encodeURIComponent(_estWorkspaceId)+'/estimate/submission', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify(GTB.estimating.submission)
      });
    } catch(e){ console.warn('Auto-submit persist failed:', e); }
  }
  // Refresh the in-page submission status block (if present) and re-render
  const ss = document.getElementById('est-submission-status');
  if(ss) ss.innerHTML = estSubmissionBlock();
  if(_estActive === 'review') estSub('review');
}

// The 17 document types for the Documents checklist
const EST_DOC_TYPES = [
  'Drawings — Architectural',
  'Drawings — Structural',
  'Drawings — MEP',
  'Drawings — Civil',
  'Drawings — Landscape',
  'Specifications — Full Set',
  'Geotechnical Report',
  'Environmental Report',
  'ALTA Survey',
  'Topographic Survey',
  'Existing Conditions Report',
  'Zoning/Code Analysis',
  'Owner Program',
  'Budget/Schedule Constraints',
  'Site Photos',
  'Owner Standards Manual',
  'Insurance / Bonding Requirements'
];

// The 9 standard risk register entries
const EST_RISK_TYPES = [
  'Material Escalation',
  'Labor Shortage',
  'Weather',
  'Unknown Conditions',
  'Long Lead Equipment',
  'Schedule Risk',
  'Permit Risk',
  'Supply Chain',
  'Owner Changes'
];

// The 6 standard schedule phases
const EST_SCHEDULE_PHASES = [
  'Site Work',
  'Foundation',
  'Framing',
  'MEP',
  'Finishes',
  'Closeout'
];

// The 10 standard internal review checklist items
const EST_REVIEW_ITEMS = [
  'Math errors verified',
  'Missing scope checked',
  'Duplicate scope checked',
  'Quantities verified',
  'Exclusions listed',
  'Assumptions listed',
  'Margin accuracy confirmed',
  'Insurance compliance verified',
  'Bonding requirements met',
  'Schedule reviewed'
];

// Active sub-section state (defaults to qualification)
let _estActive = 'qualification';

function vEstimate(){
  // Make sure the data bucket exists before rendering
  ensureEstData();
  const subNav = EST_SUBS.map(s=>{
    const active = s.id===_estActive ? 'active' : '';
    return `<div class="tab ${active}" data-sub="${s.id}" onclick="estSub('${s.id}')">${s.label}</div>`;
  }).join('');
  const body = estSubContent(_estActive);
  // Workspace selector + save button bar (per-workspace estimating data)
  const wsOptions = _estWorkspaces.length
    ? _estWorkspaces.map(w=>`<option value="${esc(w.id)}" ${w.id===_estWorkspaceId?'selected':''}>${esc(w.name)} (${esc(w.client||'—')})</option>`).join('')
    : '';
  const wsBanner = _estWorkspaceId
    ? `<span class="badge b-green">📌 Workspace: ${esc(_estWorkspaceName||_estWorkspaceId)}</span>`
    : `<span class="badge b-amber">⚠ Not bound to a workspace — changes save globally only</span>`;
  return `<h2 class="section">📐 Estimating</h2>
  <div class="sub">Bid qualification, document collection, quantity takeoff, and cost assembly</div>
  <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:14px;padding:10px 14px;background:var(--surface2);border:1px solid var(--border);border-radius:8px">
    <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
      <label style="font-size:11px;color:var(--muted);font-weight:700">WORKSPACE</label>
      <select id="est-workspace-select" class="edit-input" style="width:auto;min-width:260px" onchange="estSwitchWorkspace(this.value)">
        <option value="">— Select workspace —</option>
        ${wsOptions}
      </select>
      <span id="est-ws-banner">${wsBanner}</span>
    </div>
    <button id="est-save-btn" class="save-btn" onclick="estSaveWorkspace(_estWorkspaceId)">💾 Save Estimate</button>
  </div>
  <div id="est-subnav" class="tabs" style="overflow-x:auto;white-space:nowrap;padding:6px 0;border-bottom:1px solid var(--border);margin-bottom:18px">${subNav}</div>
  <div id="est-body">${body}</div>`;
}

function wireEstimating(){
  // Load the workspaces list for the selector dropdown, then refresh the
  // dropdown options (the select is rendered in vEstimate before this runs).
  estLoadWorkspacesList();
}

function estSub(subId){
  _estActive = subId;
  // Update active class on sub-nav
  const nav = document.getElementById('est-subnav');
  if(nav){
    nav.querySelectorAll('.tab').forEach(t=>{
      t.classList.toggle('active', t.dataset.sub===subId);
    });
  }
  // Render the sub-section body
  const body = document.getElementById('est-body');
  if(body){
    body.innerHTML = estSubContent(subId);
  }
}

function estSubContent(subId){
  const e = GTB.editMode;
  switch(subId){
    case 'qualification':  return estQualification(e);
    case 'documents':      return estDocuments(e);
    case 'takeoff':        return estTakeoff(e);
    case 'vendor-bids':    return estVendorBids(e);
    case 'sub-bids':       return estSubBids(e);
    case 'labor-equip':    return estLaborEquip(e);
    case 'gc':             return estGC(e);
    case 'risk':           return estRisk(e);
    case 'schedule':       return estSchedule(e);
    case 'cost-summary':   return estCostSummary(e);
    case 'review':         return estReview(e);
    default:              return estPlaceholder('Unknown', 'Select a sub-section');
  }
}

function estPlaceholder(title, msg){
  return `<div class="card" style="text-align:center;color:var(--muted);padding:40px">
    <div style="font-size:24px;margin-bottom:8px">🚧</div>
    <h3 style="color:var(--text);margin-bottom:6px">${esc(title)}</h3>
    <p>${esc(msg)}</p>
  </div>`;
}

// ── Qualification View ──
function estQualification(e){
  const q = GTB.estimating.qualification;
  const deliveryOptions = ['Hard Bid','Negotiated','Design-Build','CMAR'];
  const fundingOptions = ['Pending','Secured','Conditional','In-Progress'];
  if(e){
    return `<div class="card">
      <h3 style="margin-bottom:14px">Project Qualification</h3>
      <div style="display:flex;flex-direction:column;gap:14px">
        <div>
          <label style="font-size:11px;color:var(--muted)">Delivery Method</label>
          <select class="edit-input" style="width:100%;margin-top:4px" onchange="GTB.estimating.qualification.deliveryMethod=this.value">
            ${deliveryOptions.map(o=>`<option value="${o}" ${q.deliveryMethod===o?'selected':''}>${o}</option>`).join('')}
          </select>
        </div>
        <div>
          <label style="font-size:11px;color:var(--muted)">Decision Makers (pipe-separated: | )</label>
          ${edInput(q.decisionMakers,'Owner Name | Architect | etc')}
        </div>
        <div>
          <label style="font-size:11px;color:var(--muted)">Funding Status</label>
          <select class="edit-input" style="width:100%;margin-top:4px" onchange="GTB.estimating.qualification.fundingStatus=this.value">
            ${fundingOptions.map(o=>`<option value="${o}" ${q.fundingStatus===o?'selected':''}>${o}</option>`).join('')}
          </select>
        </div>
        <div>
          <label style="font-size:11px;color:var(--muted)">Competitors (pipe-separated: | )</label>
          ${edInput(q.competitors,'Competitor A | Competitor B | etc')}
        </div>
        <div>
          <label style="font-size:11px;color:var(--muted)">Win Probability (0–100)</label>
          <input type="number" min="0" max="100" value="${parseInt(q.winProbability)||0}" class="edit-input" style="width:100%;margin-top:4px" oninput="GTB.estimating.qualification.winProbability=parseInt(this.value)||0">
        </div>
      </div>
    </div>`;
  }
  const prob = parseInt(q.winProbability)||0;
  const probColor = prob>=75 ? 'var(--green)' : prob>=50 ? 'var(--amber)' : 'var(--red)';
  const dm = q.decisionMakers ? q.decisionMakers.split('|').map(s=>s.trim()).filter(Boolean) : [];
  const comp = q.competitors ? q.competitors.split('|').map(s=>s.trim()).filter(Boolean) : [];
  return `<div class="card">
    <h3 style="margin-bottom:14px">Project Qualification</h3>
    <div class="grid g2" style="gap:14px">
      <div><div style="font-size:11px;color:var(--muted);margin-bottom:4px">Delivery Method</div><b>${esc(q.deliveryMethod)}</b></div>
      <div><div style="font-size:11px;color:var(--muted);margin-bottom:4px">Funding Status</div><b>${esc(q.fundingStatus)}</b></div>
      <div><div style="font-size:11px;color:var(--muted);margin-bottom:4px">Win Probability</div>
        <div style="display:flex;align-items:center;gap:10px">
          <b style="color:${probColor};font-variant-numeric:tabular-nums">${prob}%</b>
          <div class="bar" style="flex:1"><span style="width:${prob}%;background:${probColor}"></span></div>
        </div>
      </div>
      <div><div style="font-size:11px;color:var(--muted);margin-bottom:4px">Decision Makers</div>
        ${dm.length ? dm.map(m=>`<span class="chip b">${esc(m)}</span>`).join(' ') : '<span style="color:var(--muted);font-size:12px">—</span>'}
      </div>
      <div style="grid-column:1/-1"><div style="font-size:11px;color:var(--muted);margin-bottom:4px">Competitors</div>
        ${comp.length ? comp.map(c=>`<span class="chip a">${esc(c)}</span>`).join(' ') : '<span style="color:var(--muted);font-size:12px">—</span>'}
      </div>
    </div>
  </div>`;
}

// ── Document Collection View ──
function estDocuments(e){
  const docs = GTB.estimating.documents;
  const receivedCount = docs.filter(d=>d.received).length;
  const totalCount = docs.length;
  if(e){
    return `<div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
        <h3>Document Collection</h3>
        <span class="badge ${receivedCount===totalCount?'b-green':'b-amber'}"><span style="font-variant-numeric:tabular-nums">${receivedCount}</span> / <span style="font-variant-numeric:tabular-nums">${totalCount}</span> received</span>
      </div>
      <div class="tablewrap"><table>
        <thead><tr><th>Document</th><th>Status</th><th>Date Received</th></tr></thead>
        <tbody>${docs.map((d,i)=>`<tr>
          <td><b>${esc(d.name)}</b></td>
          <td>
            <select class="edit-input" style="width:auto" onchange="GTB.estimating.documents[${i}].received=this.value==='Received'">
              <option value="Missing" ${!d.received?'selected':''}>Missing</option>
              <option value="Received" ${d.received?'selected':''}>Received</option>
            </select>
          </td>
          <td>${edInput(d.date||'','YYYY-MM-DD')}</td>
        </tr>`).join('')}</tbody>
      </table></div>
    </div>`;
  }
  return `<div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
      <h3>Document Collection</h3>
      <span class="badge ${receivedCount===totalCount?'b-green':'b-amber'}"><span style="font-variant-numeric:tabular-nums">${receivedCount}</span> / <span style="font-variant-numeric:tabular-nums">${totalCount}</span> received</span>
    </div>
    <div class="tablewrap"><table>
      <thead><tr><th>Document</th><th>Status</th><th>Date</th></tr></thead>
      <tbody>${docs.map(d=>`<tr>
        <td><b>${esc(d.name)}</b></td>
        <td>${d.received ? '<span class="badge b-green">✓ Received</span>' : '<span class="badge b-red">✗ Missing</span>'}</td>
        <td class="pill">${d.date || '—'}</td>
      </tr>`).join('')}</tbody>
    </table></div>
  </div>`;
}

// ── Takeoff View ──
function estTakeoff(e){
  const divs = GTB.csiDivisions || [];
  const takeoff = GTB.estimating.takeoff;
  if(e){
    return `<div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
        <h3>Quantity Takeoff by CSI Division</h3>
        <button class="save-btn" style="background:linear-gradient(135deg,var(--blue),#2563eb)" onclick="aiTakeoffSuggest()">🤖 AI Suggest</button>
      </div>
      <div id="ai-takeoff-status" style="margin-bottom:10px"></div>
      <div style="overflow-x:auto">${divs.map(d=>{
        const rows = (d.quantities||[]).map(q=>{
          const val = (takeoff[d.id] && takeoff[d.id][q]) ? String(takeoff[d.id][q]) : '';
          return `<tr>
            <td style="color:var(--muted)">${esc(q)}</td>
            <td><input type="number" min="0" step="any" value="${val}" class="edit-input" style="width:100%" oninput="GTB.estimating.takeoff['${d.id}']['${q}']=this.value"></td>
          </tr>`;
        }).join('');
        return `<div style="margin-bottom:16px">
          <h4 style="font-size:13px;margin-bottom:6px">CSI <span style="font-variant-numeric:tabular-nums">${d.number}</span> — ${esc(d.name)}</h4>
          <table style="width:100%"><tbody>${rows}</tbody></table>
        </div>`;
      }).join('')}</div>
    </div>`;
  }
  // Read-only: summarize filled quantities
  const filledCount = Object.keys(takeoff).reduce((acc,divId)=>{
    const dv = takeoff[divId]||{};
    Object.keys(dv).forEach(q=>{ if(dv[q] && String(dv[q]).trim()!=='' && parseFloat(dv[q])>0) acc++; });
    return acc;
  },0);
  return `<div class="card">
    <h3 style="margin-bottom:14px">Quantity Takeoff by CSI Division</h3>
    <div class="sub" style="margin-bottom:14px"><span style="font-variant-numeric:tabular-nums">${filledCount}</span> line items entered</div>
    <div style="overflow-x:auto">${divs.map(d=>{
      const dv = takeoff[d.id]||{};
      const filled = (d.quantities||[]).filter(q=>dv[q] && String(dv[q]).trim()!=='' && parseFloat(dv[q])>0);
      const subtotal = filled.length;
      return `<div style="margin-bottom:14px;padding:10px 12px;background:var(--surface2);border:1px solid var(--border);border-radius:8px">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <h4 style="font-size:13px">CSI <span style="font-variant-numeric:tabular-nums">${d.number}</span> — ${esc(d.name)}</h4>
          <span class="badge ${subtotal>0?'b-green':'b-blue'}"><span style="font-variant-numeric:tabular-nums">${subtotal}</span> items</span>
        </div>
        ${subtotal>0 ? `<table style="width:100%;margin-top:8px"><tbody>${(d.quantities||[]).filter(q=>dv[q] && String(dv[q]).trim()!=='' && parseFloat(dv[q])>0).map(q=>`<tr><td style="color:var(--muted)">${esc(q)}</td><td style="text-align:right;font-variant-numeric:tabular-nums"><b>${esc(String(dv[q]))}</b></td></tr>`).join('')}</tbody></table>` : '<div style="color:var(--muted);font-size:12px;margin-top:4px">No quantities entered</div>'}
      </div>`;
    }).join('')}</div>
  </div>`;
}

// ── AI Takeoff / Cost helpers ──
// Resolves the workspace id to use for the /estimate/ai-takeoff endpoint.
// Falls back to the first available workspace, or 'default' if none exist yet.
async function _resolveEstimateWid(){
  if(_workspaces && _workspaces.length){
    return _workspaces[0].id;
  }
  try{
    const r = await fetch('/api/workspaces');
    const d = await r.json();
    _workspaces = d.workspaces || [];
    if(_workspaces.length) return _workspaces[0].id;
  }catch(e){ /* fall through */ }
  return 'default';
}

// Build request context from GTB.projects + GTB.company
function _aiProjectContext(){
  // Use the first active (non-WON/Lost) project as the estimating context
  const active = (GTB.projects||[]).find(p=>!['WON','Lost'].includes(p.status));
  const p = active || (GTB.projects||[])[0] || {};
  return {
    projectType: esc(String(p.type||'Commercial')),
    sqft: parseInt(p.sqft)||10000,
    projectLocation: 'Washington, DC'
  };
}

async function aiTakeoffSuggest(){
  const statusEl = document.getElementById('ai-takeoff-status');
  if(statusEl) statusEl.innerHTML = '<span class="badge b-blue">⏳ Asking AI for quantity estimates…</span>';
  try{
    const wid = await _resolveEstimateWid();
    const ctx = _aiProjectContext();
    const r = await fetch('/api/workspace/'+encodeURIComponent(wid)+'/estimate/ai-takeoff', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({...ctx, mode:'quantities', divisions: GTB.csiDivisions||[]})
    });
    const d = await r.json();
    if(!d.ok){
      throw new Error(d.error || 'AI request failed');
    }
    const estimates = d.estimates || {};
    const divs = GTB.csiDivisions || [];
    ensureEstData();
    if(!GTB.estimating.takeoff) GTB.estimating.takeoff = {};
    let filled = 0;
    divs.forEach(div=>{
      const aiDiv = estimates[div.id];
      if(aiDiv && typeof aiDiv === 'object'){
        if(!GTB.estimating.takeoff[div.id]) GTB.estimating.takeoff[div.id] = {};
        (div.quantities||[]).forEach(q=>{
          if(aiDiv[q]!==undefined && aiDiv[q]!==null && !isNaN(parseFloat(aiDiv[q]))){
            GTB.estimating.takeoff[div.id][q] = String(aiDiv[q]);
            filled++;
          }
        });
      }
    });
    if(statusEl) statusEl.innerHTML = `<span class="badge b-green">✅ AI filled ${filled} quantity fields</span>`;
    // Re-render the takeoff sub-section
    estSub('takeoff');
  }catch(e){
    if(statusEl) statusEl.innerHTML = `<span class="badge b-red">❌ ${esc(String(e.message))}</span>`;
    alert('AI Suggest failed: '+e.message);
  }
}

async function aiFillCosts(){
  const statusEl = document.getElementById('ai-cost-status');
  if(statusEl) statusEl.innerHTML = '<span class="badge b-blue">⏳ Asking AI for cost estimates…</span>';
  try{
    const wid = await _resolveEstimateWid();
    const ctx = _aiProjectContext();
    const r = await fetch('/api/workspace/'+encodeURIComponent(wid)+'/estimate/ai-takeoff', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({...ctx, mode:'costs', divisions: GTB.csiDivisions||[]})
    });
    const d = await r.json();
    if(!d.ok){
      throw new Error(d.error || 'AI request failed');
    }
    const estimates = d.estimates || {};
    const divs = GTB.csiDivisions || [];
    ensureEstData();
    if(!GTB.estimating.costSummary) GTB.estimating.costSummary = { divisions:{}, generalConditions:0, insurancePct:1, bondPct:1, permits:0, contingencyPct:5, overheadPct:5, profitPct:10, taxPct:0 };
    if(!GTB.estimating.costSummary.divisions) GTB.estimating.costSummary.divisions = {};
    let filled = 0;
    divs.forEach(div=>{
      const val = estimates[div.id];
      if(val!==undefined && val!==null && !isNaN(parseFloat(val))){
        GTB.estimating.costSummary.divisions[div.id] = parseFloat(val);
        filled++;
      }
    });
    if(statusEl) statusEl.innerHTML = `<span class="badge b-green">✅ AI filled ${filled} division costs</span>`;
    // Re-render the cost-summary sub-section
    estSub('cost-summary');
  }catch(e){
    if(statusEl) statusEl.innerHTML = `<span class="badge b-red">❌ ${esc(String(e.message))}</span>`;
    alert('AI Fill Costs failed: '+e.message);
  }
}

// ── Risk Register View ──
function estRisk(e){
  const risks = GTB.estimating.risk || [];
  const scores = risks.map(r => (parseInt(r.probability)||1) * (parseInt(r.impact)||1));
  const avgScore = scores.length ? scores.reduce((a,b)=>a+b,0) / scores.length : 0;
  const contingency = avgScore > 3 ? 10 : avgScore > 2 ? 7 : avgScore > 1 ? 5 : 3;
  function riskBadge(score){
    if(score <= 4) return '<span class="badge b-green">Low</span>';
    if(score <= 12) return '<span class="badge b-amber">Medium</span>';
    return '<span class="badge b-red">High</span>';
  }
  if(e){
    return `<div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
        <h3>Risk Register</h3>
        <span class="badge b-blue">Suggested Contingency: <span style="font-variant-numeric:tabular-nums">${contingency}%</span></span>
      </div>
      <div class="tablewrap"><table>
        <thead><tr><th>Risk</th><th>Probability (1–5)</th><th>Impact (1–5)</th><th>Score</th><th>Mitigation</th></tr></thead>
        <tbody>${risks.map((r,i)=>`<tr>
          <td><b>${esc(r.name)}</b></td>
          <td>
            <select class="edit-input" style="width:auto" onchange="GTB.estimating.risk[${i}].probability=parseInt(this.value)||1">
              ${[1,2,3,4,5].map(n=>`<option value="${n}" ${r.probability===n?'selected':''}>${n}</option>`).join('')}
            </select>
          </td>
          <td>
            <select class="edit-input" style="width:auto" onchange="GTB.estimating.risk[${i}].impact=parseInt(this.value)||1">
              ${[1,2,3,4,5].map(n=>`<option value="${n}" ${r.impact===n?'selected':''}>${n}</option>`).join('')}
            </select>
          </td>
          <td style="text-align:center;font-variant-numeric:tabular-nums"><b>${(parseInt(r.probability)||1)*(parseInt(r.impact)||1)}</b></td>
          <td><input type="text" value="${esc(String(r.mitigation||''))}" placeholder="Mitigation strategy" class="edit-input" style="width:100%" oninput="GTB.estimating.risk[${i}].mitigation=this.value"></td>
        </tr>`).join('')}</tbody>
      </table></div>
      <div style="margin-top:14px;font-size:13px;color:var(--muted)">Avg Risk Score: <span style="font-variant-numeric:tabular-nums;color:var(--text)">${avgScore.toFixed(1)}</span> → Suggested Contingency: <span style="font-variant-numeric:tabular-nums;color:var(--text)">${contingency}%</span></div>
    </div>`;
  }
  return `<div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
      <h3>Risk Register</h3>
      <span class="badge b-blue">Suggested Contingency: <span style="font-variant-numeric:tabular-nums">${contingency}%</span></span>
    </div>
    <div class="tablewrap"><table>
      <thead><tr><th>Risk</th><th>Probability</th><th>Impact</th><th>Score</th><th>Level</th><th>Mitigation</th></tr></thead>
      <tbody>${risks.map(r=>{
        const score = (parseInt(r.probability)||1)*(parseInt(r.impact)||1);
        return `<tr>
          <td><b>${esc(r.name)}</b></td>
          <td style="font-variant-numeric:tabular-nums">${parseInt(r.probability)||1}</td>
          <td style="font-variant-numeric:tabular-nums">${parseInt(r.impact)||1}</td>
          <td style="font-variant-numeric:tabular-nums"><b>${score}</b></td>
          <td>${riskBadge(score)}</td>
          <td>${r.mitigation ? esc(String(r.mitigation)) : '<span style="color:var(--muted)">—</span>'}</td>
        </tr>`;
      }).join('')}</tbody>
    </table></div>
    <div style="margin-top:14px;font-size:13px;color:var(--muted)">Avg Risk Score: <span style="font-variant-numeric:tabular-nums;color:var(--text)">${avgScore.toFixed(1)}</span> → Suggested Contingency: <span style="font-variant-numeric:tabular-nums;color:var(--text)">${contingency}%</span></div>
  </div>`;
}

// ── Schedule View ──
function estSchedule(e){
  const phases = GTB.estimating.schedule || [];
  function calcEnd(start, weeks){
    if(!start) return '';
    const d = new Date(start);
    if(isNaN(d.getTime())) return '';
    d.setDate(d.getDate() + (parseInt(weeks)||0) * 7);
    return d.toISOString().slice(0,10);
  }
  if(e){
    return `<div class="card">
      <h3 style="margin-bottom:14px">Phase Schedule</h3>
      <div class="tablewrap"><table>
        <thead><tr><th>Phase</th><th>Start Date</th><th>Duration (weeks)</th><th>End Date (calc.)</th></tr></thead>
        <tbody>${phases.map((p,i)=>`<tr>
          <td><b>${esc(p.name)}</b></td>
          <td><input type="date" value="${esc(String(p.start||''))}" class="edit-input" style="width:auto" oninput="GTB.estimating.schedule[${i}].start=this.value"></td>
          <td><input type="number" min="0" value="${parseInt(p.weeks)||0}" class="edit-input" style="width:80px" oninput="GTB.estimating.schedule[${i}].weeks=parseInt(this.value)||0"></td>
          <td style="font-variant-numeric:tabular-nums;color:var(--muted)">${calcEnd(p.start, p.weeks) || '—'}</td>
        </tr>`).join('')}</tbody>
      </table></div>
    </div>`;
  }
  return `<div class="card">
    <h3 style="margin-bottom:14px">Phase Schedule</h3>
    <div class="tablewrap"><table>
      <thead><tr><th>Phase</th><th>Start Date</th><th>Duration</th><th>End Date</th></tr></thead>
      <tbody>${phases.map(p=>`<tr>
        <td><b>${esc(p.name)}</b></td>
        <td>${p.start ? esc(String(p.start)) : '<span style="color:var(--muted)">—</span>'}</td>
        <td style="font-variant-numeric:tabular-nums">${parseInt(p.weeks)||0} weeks</td>
        <td style="font-variant-numeric:tabular-nums">${calcEnd(p.start, p.weeks) || '—'}</td>
      </tr>`).join('')}</tbody>
    </table></div>
  </div>`;
}

// ── Cost Summary View ──
function estCostSummary(e){
  const cs = GTB.estimating.costSummary || {};
  const divs = GTB.csiDivisions || [];
  const divisions = cs.divisions || {};
  const directCost = divs.reduce((sum,d) => sum + (parseFloat(divisions[d.id])||0), 0);
  const gcCost = parseFloat(cs.generalConditions)||0;
  const insurance = directCost * ((parseFloat(cs.insurancePct)||0)/100);
  const permits = parseFloat(cs.permits)||0;
  const contingency = directCost * ((parseFloat(cs.contingencyPct)||0)/100);
  const subtotal = directCost + gcCost + insurance + permits + contingency;
  const bond = subtotal * ((parseFloat(cs.bondPct)||0)/100);
  const overhead = subtotal * ((parseFloat(cs.overheadPct)||0)/100);
  const profit = subtotal * ((parseFloat(cs.profitPct)||0)/100);
  const tax = subtotal * ((parseFloat(cs.taxPct)||0)/100);
  const grandTotal = subtotal + bond + overhead + profit + tax;
  const marginPct = grandTotal > 0 ? (profit / grandTotal * 100) : 0;
  function fmt(n){ return '$' + (n||0).toLocaleString('en-US', {minimumFractionDigits:0, maximumFractionDigits:0}); }
  if(e){
    return `<div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
        <h3>Cost Summary — CSI Division Rollup</h3>
        <button class="save-btn" style="background:linear-gradient(135deg,var(--blue),#2563eb)" onclick="aiFillCosts()">🤖 AI Fill Costs</button>
      </div>
      <div id="ai-cost-status" style="margin-bottom:10px"></div>
      <div class="tablewrap"><table>
        <thead><tr><th>CSI</th><th>Division</th><th style="text-align:right">Cost</th></tr></thead>
        <tbody>${divs.map(d=>`<tr>
          <td style="font-variant-numeric:tabular-nums">${esc(d.number)}</td>
          <td>${esc(d.name)}</td>
          <td><input type="number" min="0" step="any" value="${parseFloat(divisions[d.id])||0}" class="edit-input" style="width:140px;text-align:right" oninput="GTB.estimating.costSummary.divisions['${d.id}']=parseFloat(this.value)||0"></td>
        </tr>`).join('')}</tbody>
      </table></div>
      <h4 style="font-size:13px;margin:18px 0 8px">Markups & Indirect Costs</h4>
      <div class="tablewrap"><table>
        <tbody>
          <tr><td>General Conditions</td><td style="text-align:right"><input type="number" min="0" step="any" value="${gcCost}" class="edit-input" style="width:140px;text-align:right" oninput="GTB.estimating.costSummary.generalConditions=parseFloat(this.value)||0"></td></tr>
          <tr><td>Insurance (<input type="number" min="0" step="any" value="${parseFloat(cs.insurancePct)||0}" class="edit-input" style="width:60px;display:inline" oninput="GTB.estimating.costSummary.insurancePct=parseFloat(this.value)||0">% of direct)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(insurance)}</td></tr>
          <tr><td>Permits (lump sum)</td><td style="text-align:right"><input type="number" min="0" step="any" value="${permits}" class="edit-input" style="width:140px;text-align:right" oninput="GTB.estimating.costSummary.permits=parseFloat(this.value)||0"></td></tr>
          <tr><td>Contingency (<input type="number" min="0" step="any" value="${parseFloat(cs.contingencyPct)||0}" class="edit-input" style="width:60px;display:inline" oninput="GTB.estimating.costSummary.contingencyPct=parseFloat(this.value)||0">% of direct)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(contingency)}</td></tr>
          <tr><td>Bond (<input type="number" min="0" step="any" value="${parseFloat(cs.bondPct)||0}" class="edit-input" style="width:60px;display:inline" oninput="GTB.estimating.costSummary.bondPct=parseFloat(this.value)||0">% of subtotal)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(bond)}</td></tr>
          <tr><td>Overhead (<input type="number" min="0" step="any" value="${parseFloat(cs.overheadPct)||0}" class="edit-input" style="width:60px;display:inline" oninput="GTB.estimating.costSummary.overheadPct=parseFloat(this.value)||0">% of subtotal)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(overhead)}</td></tr>
          <tr><td>Profit (<input type="number" min="0" step="any" value="${parseFloat(cs.profitPct)||0}" class="edit-input" style="width:60px;display:inline" oninput="GTB.estimating.costSummary.profitPct=parseFloat(this.value)||0">% of subtotal)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(profit)}</td></tr>
          <tr><td>Taxes (<input type="number" min="0" step="any" value="${parseFloat(cs.taxPct)||0}" class="edit-input" style="width:60px;display:inline" oninput="GTB.estimating.costSummary.taxPct=parseFloat(this.value)||0">% of subtotal)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(tax)}</td></tr>
        </tbody>
      </table></div>
      <div style="display:flex;justify-content:space-between;align-items:center;margin-top:16px;padding:12px 16px;background:var(--surface2);border:1px solid var(--border);border-radius:8px">
        <div><b>Grand Total</b></div>
        <div style="font-variant-numeric:tabular-nums;font-size:18px;font-weight:700;color:var(--green)">${fmt(grandTotal)}</div>
      </div>
      <div style="margin-top:8px;font-size:13px;color:var(--muted)">Margin: <span style="font-variant-numeric:tabular-nums;color:var(--text)">${marginPct.toFixed(1)}%</span> · Direct Cost: <span style="font-variant-numeric:tabular-nums;color:var(--text)">${fmt(directCost)}</span></div>
    </div>`;
  }
  return `<div class="card">
    <h3 style="margin-bottom:14px">Cost Summary — CSI Division Rollup</h3>
    <div class="tablewrap"><table>
      <thead><tr><th>CSI</th><th>Division</th><th style="text-align:right">Cost</th></tr></thead>
      <tbody>${divs.map(d=>`<tr>
        <td style="font-variant-numeric:tabular-nums">${esc(d.number)}</td>
        <td>${esc(d.name)}</td>
        <td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(parseFloat(divisions[d.id])||0)}</td>
      </tr>`).join('')}
      <tr style="border-top:2px solid var(--border)"><td colspan="2"><b>Direct Cost Subtotal</b></td><td style="text-align:right;font-variant-numeric:tabular-nums"><b>${fmt(directCost)}</b></td></tr>
      </tbody>
    </table></div>
    <h4 style="font-size:13px;margin:18px 0 8px">Markups & Indirect Costs</h4>
    <div class="tablewrap"><table>
      <tbody>
        <tr><td>General Conditions</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(gcCost)}</td></tr>
        <tr><td>Insurance (<span style="font-variant-numeric:tabular-nums">${parseFloat(cs.insurancePct)||0}%</span> of direct)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(insurance)}</td></tr>
        <tr><td>Permits</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(permits)}</td></tr>
        <tr><td>Contingency (<span style="font-variant-numeric:tabular-nums">${parseFloat(cs.contingencyPct)||0}%</span> of direct)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(contingency)}</td></tr>
        <tr><td>Bond (<span style="font-variant-numeric:tabular-nums">${parseFloat(cs.bondPct)||0}%</span> of subtotal)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(bond)}</td></tr>
        <tr><td>Overhead (<span style="font-variant-numeric:tabular-nums">${parseFloat(cs.overheadPct)||0}%</span> of subtotal)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(overhead)}</td></tr>
        <tr><td>Profit (<span style="font-variant-numeric:tabular-nums">${parseFloat(cs.profitPct)||0}%</span> of subtotal)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(profit)}</td></tr>
        <tr><td>Taxes (<span style="font-variant-numeric:tabular-nums">${parseFloat(cs.taxPct)||0}%</span> of subtotal)</td><td style="text-align:right;font-variant-numeric:tabular-nums">${fmt(tax)}</td></tr>
      </tbody>
    </table></div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:16px;padding:12px 16px;background:var(--surface2);border:1px solid var(--border);border-radius:8px">
      <div><b>Grand Total</b></div>
      <div style="font-variant-numeric:tabular-nums;font-size:18px;font-weight:700;color:var(--green)">${fmt(grandTotal)}</div>
    </div>
    <div style="margin-top:8px;font-size:13px;color:var(--muted)">Margin: <span style="font-variant-numeric:tabular-nums;color:var(--text)">${marginPct.toFixed(1)}%</span> · Direct Cost: <span style="font-variant-numeric:tabular-nums;color:var(--text)">${fmt(directCost)}</span></div>
  </div>`;
}

// ── Submission status block (shown inside estReview) ──
function estSubmissionBlock(){
  ensureEstData();
  const sub = GTB.estimating.submission || {};
  if(sub.status === 'Submitted' && sub.confirmation){
    return `<div style="padding:10px 14px;background:rgba(34,197,94,0.1);border:1px solid var(--green);border-radius:8px">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
        <div><b style="color:var(--green)">📝 Proposal Submitted</b></div>
        <div style="font-size:12px;color:var(--muted)">Confirmation: <b style="color:var(--text);font-variant-numeric:tabular-nums">${esc(sub.confirmation)}</b> · ${esc(sub.date||'—')} · ${esc(sub.platform||'—')}</div>
      </div>
    </div>`;
  }
  return `<div style="padding:10px 14px;background:var(--surface2);border:1px solid var(--border);border-radius:8px;font-size:12px;color:var(--muted)">
    📝 Auto-submission triggers when all review items are checked <b>and</b> status is set to <b>Approved</b>.
  </div>`;
}

// ── Review Checklist View ──
function estReview(e){
  const rv = GTB.estimating.review || { items:[], approvedBy:'', approveDate:'', status:'Pending' };
  const items = rv.items || [];
  const checkedCount = items.filter(i=>i.checked).length;
  if(e){
    return `<div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
        <h3>Internal Review Checklist</h3>
        <span class="badge ${checkedCount===items.length?'b-green':'b-amber'}"><span style="font-variant-numeric:tabular-nums">${checkedCount}</span> / <span style="font-variant-numeric:tabular-nums">${items.length}</span> complete</span>
      </div>
      <div class="tablewrap"><table>
        <thead><tr><th>✓</th><th>Checklist Item</th><th>Sign-off By</th><th>Date</th></tr></thead>
        <tbody>${items.map((it,i)=>`<tr>
          <td style="text-align:center"><input type="checkbox" ${it.checked?'checked':''} onchange="GTB.estimating.review.items[${i}].checked=this.checked; estCheckAutoSubmit()"></td>
          <td><b>${esc(it.name)}</b></td>
          <td><input type="text" value="${esc(String(it.signoff||''))}" placeholder="Name" class="edit-input" style="width:100%" oninput="GTB.estimating.review.items[${i}].signoff=this.value"></td>
          <td><input type="date" value="${esc(String(it.date||''))}" class="edit-input" style="width:auto" oninput="GTB.estimating.review.items[${i}].date=this.value"></td>
        </tr>`).join('')}</tbody>
      </table></div>
      <h4 style="font-size:13px;margin:18px 0 8px">Approval</h4>
      <div style="display:flex;gap:14px;flex-wrap:wrap;align-items:flex-end">
        <div>
          <label style="font-size:11px;color:var(--muted)">Approved By</label>
          <input type="text" value="${esc(String(rv.approvedBy||''))}" placeholder="Approver name" class="edit-input" style="width:220px;margin-top:4px" oninput="GTB.estimating.review.approvedBy=this.value">
        </div>
        <div>
          <label style="font-size:11px;color:var(--muted)">Date</label>
          <input type="date" value="${esc(String(rv.approveDate||''))}" class="edit-input" style="width:auto;margin-top:4px" oninput="GTB.estimating.review.approveDate=this.value">
        </div>
        <div>
          <label style="font-size:11px;color:var(--muted)">Status</label>
          <select class="edit-input" style="width:auto;margin-top:4px" onchange="GTB.estimating.review.status=this.value; estCheckAutoSubmit()">
            ${['Pending','Approved','Rejected','Revisions Needed'].map(s=>`<option value="${s}" ${rv.status===s?'selected':''}>${s}</option>`).join('')}
          </select>
        </div>
      </div>
      <div id="est-submission-status" style="margin-top:14px">${estSubmissionBlock()}</div>
    </div>`;
  }
  const statusBadge = rv.status==='Approved' ? 'b-green' : rv.status==='Rejected' ? 'b-red' : rv.status==='Revisions Needed' ? 'b-amber' : 'b-blue';
  return `<div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
      <h3>Internal Review Checklist</h3>
      <span class="badge ${checkedCount===items.length?'b-green':'b-amber'}"><span style="font-variant-numeric:tabular-nums">${checkedCount}</span> / <span style="font-variant-numeric:tabular-nums">${items.length}</span> complete</span>
    </div>
    <div class="tablewrap"><table>
      <thead><tr><th>✓</th><th>Checklist Item</th><th>Sign-off By</th><th>Date</th></tr></thead>
      <tbody>${items.map(it=>`<tr>
        <td style="text-align:center">${it.checked ? '<span class="badge b-green">✓</span>' : '<span class="badge b-red">✗</span>'}</td>
        <td><b>${esc(it.name)}</b></td>
        <td>${it.signoff ? esc(String(it.signoff)) : '<span style="color:var(--muted)">—</span>'}</td>
        <td>${it.date ? esc(String(it.date)) : '<span style="color:var(--muted)">—</span>'}</td>
      </tr>`).join('')}</tbody>
    </table></div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:16px;padding:12px 16px;background:var(--surface2);border:1px solid var(--border);border-radius:8px">
      <div>
        <div style="font-size:11px;color:var(--muted)">Approved By</div>
        <b>${rv.approvedBy ? esc(String(rv.approvedBy)) : '—'}</b>
      </div>
      <div>
        <div style="font-size:11px;color:var(--muted)">Date</div>
        <b style="font-variant-numeric:tabular-nums">${rv.approveDate ? esc(String(rv.approveDate)) : '—'}</b>
      </div>
      <div>
        <div style="font-size:11px;color:var(--muted)">Status</div>
        <span class="badge ${statusBadge}">${esc(rv.status||'Pending')}</span>
      </div>
    </div>
    <div style="margin-top:14px">${estSubmissionBlock()}</div>
  </div>`;
}

// ── Vendor Bids View ──
function estVendorBids(e){
  const bids = GTB.estimating.vendorBids;
  const fmt$ = n => '$' + (parseFloat(n)||0).toLocaleString(undefined,{minimumFractionDigits:0,maximumFractionDigits:0});
  if(e){
    return `<div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
        <h3>Vendor Bids</h3>
        <button class="btn" onclick="estAddVendorBid()">+ Add Vendor Bid</button>
      </div>
      <div class="tablewrap"><table>
        <thead><tr><th>Material</th><th>Vendor</th><th>Amount ($)</th><th>Date</th><th>Notes</th><th></th></tr></thead>
        <tbody>${bids.length ? bids.map((b,i)=>`<tr>
          <td><input class="edit-input" style="width:100%" value="${esc(b.material||'')}" placeholder="Material" oninput="GTB.estimating.vendorBids[${i}].material=this.value"></td>
          <td><input class="edit-input" style="width:100%" value="${esc(b.vendor||'')}" placeholder="Vendor" oninput="GTB.estimating.vendorBids[${i}].vendor=this.value"></td>
          <td><input type="number" min="0" step="any" class="edit-input" style="width:110px;font-variant-numeric:tabular-nums" value="${parseFloat(b.amount)||0}" oninput="GTB.estimating.vendorBids[${i}].amount=parseFloat(this.value)||0"></td>
          <td><input class="edit-input" style="width:130px" value="${esc(b.date||'')}" placeholder="YYYY-MM-DD" oninput="GTB.estimating.vendorBids[${i}].date=this.value"></td>
          <td><input class="edit-input" style="width:100%" value="${esc(b.notes||'')}" placeholder="Notes" oninput="GTB.estimating.vendorBids[${i}].notes=this.value"></td>
          <td><button class="btn sm" onclick="estDelVendorBid(${i})" style="color:var(--red)">✕</button></td>
        </tr>`).join('') : `<tr><td colspan="6" style="text-align:center;color:var(--muted);padding:20px">No vendor bids yet — click "Add Vendor Bid"</td></tr>`}
        </tbody>
      </table></div>
    </div>`;
  }
  const total = bids.reduce((a,b)=>a+(parseFloat(b.amount)||0),0);
  return `<div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
      <h3>Vendor Bids</h3>
      <span class="badge b-blue"><span style="font-variant-numeric:tabular-nums">${bids.length}</span> bid${bids.length===1?'':'s'} · <b style="font-variant-numeric:tabular-nums">${fmt$(total)}</b></span>
    </div>
    <div class="tablewrap"><table>
      <thead><tr><th>Material</th><th>Vendor</th><th>Amount ($)</th><th>Date</th><th>Notes</th></tr></thead>
      <tbody>${bids.length ? bids.map(b=>`<tr>
        <td><b>${esc(b.material||'—')}</b></td>
        <td>${esc(b.vendor||'—')}</td>
        <td style="text-align:right;font-variant-numeric:tabular-nums"><b>${fmt$(b.amount)}</b></td>
        <td class="pill">${esc(b.date||'—')}</td>
        <td>${esc(b.notes||'')}</td>
      </tr>`).join('') : `<tr><td colspan="5" style="text-align:center;color:var(--muted);padding:20px">No vendor bids collected</td></tr>`}
      </tbody>
      ${bids.length ? `<tfoot><tr><td colspan="2" style="text-align:right"><b>Total</b></td><td style="text-align:right;font-variant-numeric:tabular-nums"><b>${fmt$(total)}</b></td><td colspan="2"></td></tr></tfoot>` : ''}
    </table></div>
  </div>`;
}

function estAddVendorBid(){
  GTB.estimating.vendorBids.push({material:'',vendor:'',amount:0,date:'',notes:''});
  estSub('vendor-bids');
}
function estDelVendorBid(i){
  GTB.estimating.vendorBids.splice(i,1);
  estSub('vendor-bids');
}

// ── Subcontractor Bids View ──
function estSubBids(e){
  const bids = GTB.estimating.subBids;
  const fmt$ = n => '$' + (parseFloat(n)||0).toLocaleString(undefined,{minimumFractionDigits:0,maximumFractionDigits:0});
  if(e){
    return `<div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
        <h3>Subcontractor Bids</h3>
        <button class="btn" onclick="estAddSubBid()">+ Add Sub Bid</button>
      </div>
      <div class="tablewrap"><table>
        <thead><tr><th>Trade</th><th>Sub Name</th><th>Amount ($)</th><th>Includes</th><th>Excludes</th><th>Date</th><th></th></tr></thead>
        <tbody>${bids.length ? bids.map((b,i)=>`<tr>
          <td><input class="edit-input" style="width:100%" value="${esc(b.trade||'')}" placeholder="Trade" oninput="GTB.estimating.subBids[${i}].trade=this.value"></td>
          <td><input class="edit-input" style="width:100%" value="${esc(b.subName||'')}" placeholder="Sub Name" oninput="GTB.estimating.subBids[${i}].subName=this.value"></td>
          <td><input type="number" min="0" step="any" class="edit-input" style="width:110px;font-variant-numeric:tabular-nums" value="${parseFloat(b.amount)||0}" oninput="GTB.estimating.subBids[${i}].amount=parseFloat(this.value)||0"></td>
          <td><input class="edit-input" style="width:100%" value="${esc(b.includes||'')}" placeholder="Scope included" oninput="GTB.estimating.subBids[${i}].includes=this.value"></td>
          <td><input class="edit-input" style="width:100%" value="${esc(b.excludes||'')}" placeholder="Scope excluded" oninput="GTB.estimating.subBids[${i}].excludes=this.value"></td>
          <td><input class="edit-input" style="width:130px" value="${esc(b.date||'')}" placeholder="YYYY-MM-DD" oninput="GTB.estimating.subBids[${i}].date=this.value"></td>
          <td><button class="btn sm" onclick="estDelSubBid(${i})" style="color:var(--red)">✕</button></td>
        </tr>`).join('') : `<tr><td colspan="7" style="text-align:center;color:var(--muted);padding:20px">No sub bids yet — click "Add Sub Bid"</td></tr>`}
        </tbody>
      </table></div>
    </div>`;
  }
  // Read mode: sorted by trade then amount ascending
  const sorted = bids.slice().sort((a,b)=>{
    const t = (a.trade||'').localeCompare(b.trade||'');
    if(t!==0) return t;
    return (parseFloat(a.amount)||0) - (parseFloat(b.amount)||0);
  });
  const total = bids.reduce((a,b)=>a+(parseFloat(b.amount)||0),0);
  return `<div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
      <h3>Subcontractor Bids</h3>
      <span class="badge b-blue"><span style="font-variant-numeric:tabular-nums">${bids.length}</span> bid${bids.length===1?'':'s'} · <b style="font-variant-numeric:tabular-nums">${fmt$(total)}</b></span>
    </div>
    <div class="tablewrap"><table>
      <thead><tr><th>Trade</th><th>Sub Name</th><th>Amount ($)</th><th>Includes</th><th>Excludes</th><th>Date</th></tr></thead>
      <tbody>${sorted.length ? sorted.map(b=>`<tr>
        <td><b>${esc(b.trade||'—')}</b></td>
        <td>${esc(b.subName||'—')}</td>
        <td style="text-align:right;font-variant-numeric:tabular-nums"><b>${fmt$(b.amount)}</b></td>
        <td>${esc(b.includes||'')}</td>
        <td>${esc(b.excludes||'')}</td>
        <td class="pill">${esc(b.date||'—')}</td>
      </tr>`).join('') : `<tr><td colspan="6" style="text-align:center;color:var(--muted);padding:20px">No sub bids collected</td></tr>`}
      </tbody>
      ${sorted.length ? `<tfoot><tr><td colspan="2" style="text-align:right"><b>Total</b></td><td style="text-align:right;font-variant-numeric:tabular-nums"><b>${fmt$(total)}</b></td><td colspan="3"></td></tr></tfoot>` : ''}
    </table></div>
  </div>`;
}

function estAddSubBid(){
  GTB.estimating.subBids.push({trade:'',subName:'',amount:0,includes:'',excludes:'',date:''});
  estSub('sub-bids');
}
function estDelSubBid(i){
  GTB.estimating.subBids.splice(i,1);
  estSub('sub-bids');
}

// ── Labor & Equipment View ──
function estLaborEquip(e){
  const labor = GTB.estimating.labor;
  const equip = GTB.estimating.equipment;
  const fmt$ = n => '$' + (parseFloat(n)||0).toLocaleString(undefined,{minimumFractionDigits:0,maximumFractionDigits:0});
  if(e){
    return `<div class="card">
      <h3 style="margin-bottom:14px">Labor & Equipment</h3>
      <div style="margin-bottom:20px">
        <h4 style="font-size:13px;margin-bottom:10px;color:var(--muted)">LABOR</h4>
        <div class="grid g2" style="gap:14px">
          <div>
            <label style="font-size:11px;color:var(--muted)">Crew Size</label>
            <input type="number" min="0" class="edit-input" style="width:100%;margin-top:4px;font-variant-numeric:tabular-nums" value="${parseInt(labor.crewSize)||0}" oninput="GTB.estimating.labor.crewSize=parseInt(this.value)||0">
          </div>
          <div>
            <label style="font-size:11px;color:var(--muted)">Labor Hours</label>
            <input type="number" min="0" step="any" class="edit-input" style="width:100%;margin-top:4px;font-variant-numeric:tabular-nums" value="${parseFloat(labor.laborHours)||0}" oninput="GTB.estimating.labor.laborHours=parseFloat(this.value)||0">
          </div>
          <div>
            <label style="font-size:11px;color:var(--muted)">Production Rate (units/hr)</label>
            <input type="number" min="0" step="any" class="edit-input" style="width:100%;margin-top:4px;font-variant-numeric:tabular-nums" value="${parseFloat(labor.productionRate)||0}" oninput="GTB.estimating.labor.productionRate=parseFloat(this.value)||0">
          </div>
          <div>
            <label style="font-size:11px;color:var(--muted)">Union</label>
            <select class="edit-input" style="width:100%;margin-top:4px" onchange="GTB.estimating.labor.union=this.value==='Yes'">
              <option value="No" ${!labor.union?'selected':''}>No</option>
              <option value="Yes" ${labor.union?'selected':''}>Yes</option>
            </select>
          </div>
        </div>
      </div>
      <div>
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
          <h4 style="font-size:13px;color:var(--muted)">EQUIPMENT</h4>
          <button class="btn sm" onclick="estAddEquip()">+ Add Equipment</button>
        </div>
        <div class="tablewrap"><table>
          <thead><tr><th>Equipment</th><th>Daily Rate ($)</th><th>Days</th><th>Total ($)</th><th></th></tr></thead>
          <tbody>${equip.length ? equip.map((eq,i)=>`<tr>
            <td><input class="edit-input" style="width:100%" value="${esc(eq.name||'')}" placeholder="Equipment name" oninput="GTB.estimating.equipment[${i}].name=this.value"></td>
            <td><input type="number" min="0" step="any" class="edit-input" style="width:120px;font-variant-numeric:tabular-nums" value="${parseFloat(eq.dailyRate)||0}" oninput="GTB.estimating.equipment[${i}].dailyRate=parseFloat(this.value)||0"></td>
            <td><input type="number" min="0" step="any" class="edit-input" style="width:90px;font-variant-numeric:tabular-nums" value="${parseFloat(eq.days)||0}" oninput="GTB.estimating.equipment[${i}].days=parseFloat(this.value)||0"></td>
            <td style="text-align:right;font-variant-numeric:tabular-nums"><b>${fmt$((parseFloat(eq.dailyRate)||0)*(parseFloat(eq.days)||0))}</b></td>
            <td><button class="btn sm" onclick="estDelEquip(${i})" style="color:var(--red)">✕</button></td>
          </tr>`).join('') : `<tr><td colspan="5" style="text-align:center;color:var(--muted);padding:20px">No equipment added</td></tr>`}
          </tbody>
        </table></div>
      </div>
    </div>`;
  }
  // Read mode: stat cards + table
  const equipTotal = equip.reduce((a,eq)=>a + (parseFloat(eq.dailyRate)||0)*(parseFloat(eq.days)||0), 0);
  return `<div class="card">
    <h3 style="margin-bottom:14px">Labor & Equipment</h3>
    <div class="grid g4" style="gap:14px;margin-bottom:20px">
      <div class="stat"><div class="n" style="font-variant-numeric:tabular-nums">${parseInt(labor.crewSize)||0}</div><div class="l">Crew Size</div></div>
      <div class="stat"><div class="n" style="font-variant-numeric:tabular-nums">${parseFloat(labor.laborHours)||0}</div><div class="l">Labor Hours</div></div>
      <div class="stat"><div class="n" style="font-variant-numeric:tabular-nums">${parseFloat(labor.productionRate)||0}</div><div class="l">Prod Rate (u/hr)</div></div>
      <div class="stat"><div class="n">${labor.union ? '<span class="badge b-green">Union</span>' : '<span class="badge b-blue">Open</span>'}</div><div class="l">Labor Type</div></div>
    </div>
    <h4 style="font-size:13px;margin-bottom:10px;color:var(--muted)">EQUIPMENT</h4>
    <div class="tablewrap"><table>
      <thead><tr><th>Equipment</th><th>Daily Rate ($)</th><th>Days</th><th>Total ($)</th></tr></thead>
      <tbody>${equip.length ? equip.map(eq=>`<tr>
        <td><b>${esc(eq.name||'—')}</b></td>
        <td style="text-align:right;font-variant-numeric:tabular-nums">${fmt$(eq.dailyRate)}</td>
        <td style="text-align:right;font-variant-numeric:tabular-nums">${parseFloat(eq.days)||0}</td>
        <td style="text-align:right;font-variant-numeric:tabular-nums"><b>${fmt$((parseFloat(eq.dailyRate)||0)*(parseFloat(eq.days)||0))}</b></td>
      </tr>`).join('') : `<tr><td colspan="4" style="text-align:center;color:var(--muted);padding:20px">No equipment entered</td></tr>`}
      </tbody>
      ${equip.length ? `<tfoot><tr><td colspan="3" style="text-align:right"><b>Equipment Total</b></td><td style="text-align:right;font-variant-numeric:tabular-nums"><b>${fmt$(equipTotal)}</b></td></tr></tfoot>` : ''}
    </table></div>
  </div>`;
}

function estAddEquip(){
  GTB.estimating.equipment.push({name:'',dailyRate:0,days:0});
  estSub('labor-equip');
}
function estDelEquip(i){
  GTB.estimating.equipment.splice(i,1);
  estSub('labor-equip');
}

// ── General Conditions View ──
function estGC(e){
  const gc = GTB.estimating.gc;
  const fmt$ = n => '$' + (parseFloat(n)||0).toLocaleString(undefined,{minimumFractionDigits:0,maximumFractionDigits:0});
  const lineTotal = item => (parseFloat(item.monthlyRate)||0) * (parseFloat(item.duration)||0);
  const grandTotal = gc.reduce((a,it)=>a+lineTotal(it),0);
  if(e){
    return `<div class="card">
      <h3 style="margin-bottom:14px">General Conditions</h3>
      <div class="sub" style="margin-bottom:14px">Itemized GC checklist — total = monthly rate × duration</div>
      <div class="tablewrap"><table>
        <thead><tr><th>Item</th><th>Monthly Rate ($)</th><th>Duration (months)</th><th>Total ($)</th></tr></thead>
        <tbody>${gc.map((it,i)=>`<tr>
          <td><b>${esc(it.name)}</b></td>
          <td><input type="number" min="0" step="any" class="edit-input" style="width:140px;font-variant-numeric:tabular-nums" value="${parseFloat(it.monthlyRate)||0}" oninput="GTB.estimating.gc[${i}].monthlyRate=parseFloat(this.value)||0"></td>
          <td><input type="number" min="0" step="any" class="edit-input" style="width:110px;font-variant-numeric:tabular-nums" value="${parseFloat(it.duration)||0}" oninput="GTB.estimating.gc[${i}].duration=parseFloat(this.value)||0"></td>
          <td style="text-align:right;font-variant-numeric:tabular-nums"><b>${fmt$(lineTotal(it))}</b></td>
        </tr>`).join('')}</tbody>
        <tfoot><tr><td colspan="3" style="text-align:right"><b>Grand Total</b></td><td style="text-align:right;font-variant-numeric:tabular-nums"><b style="color:var(--green)">${fmt$(grandTotal)}</b></td></tr></tfoot>
      </table></div>
    </div>`;
  }
  const filledCount = gc.filter(it=>lineTotal(it)>0).length;
  return `<div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
      <h3>General Conditions</h3>
      <span class="badge b-blue"><span style="font-variant-numeric:tabular-nums">${filledCount}</span> / <span style="font-variant-numeric:tabular-nums">${gc.length}</span> items priced · <b style="font-variant-numeric:tabular-nums">${fmt$(grandTotal)}</b></span>
    </div>
    <div class="tablewrap"><table>
      <thead><tr><th>Item</th><th>Monthly Rate ($)</th><th>Duration (months)</th><th>Total ($)</th></tr></thead>
      <tbody>${gc.map(it=>`<tr>
        <td><b>${esc(it.name)}</b></td>
        <td style="text-align:right;font-variant-numeric:tabular-nums">${fmt$(it.monthlyRate)}</td>
        <td style="text-align:right;font-variant-numeric:tabular-nums">${parseFloat(it.duration)||0}</td>
        <td style="text-align:right;font-variant-numeric:tabular-nums"><b>${fmt$(lineTotal(it))}</b></td>
      </tr>`).join('')}</tbody>
      <tfoot><tr><td colspan="3" style="text-align:right"><b>Grand Total</b></td><td style="text-align:right;font-variant-numeric:tabular-nums"><b style="color:var(--green)">${fmt$(grandTotal)}</b></td></tr></tfoot>
    </table></div>
  </div>`;
}


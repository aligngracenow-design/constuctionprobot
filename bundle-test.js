// ===== GREEN TOUCH BUILDERS — PROPOSAL ENGINE DATA =====
const GTB = {};

GTB.company = {
  name:"Green Touch Builders",
  license:"Class A Contractor — VA, DC, MD",
  phone:"703.996.9178",
  website:"greentouchbuilders.com",founded:2011,years:"25+",projects_completed:"1,000+",approved_vendor:"CBRE, Peterson Companies",
  services:["General Contracting","Pre-Construction","Design-Build","Construction Management","Occupied Renovations","Repair & Facility Maintenance","Emergency Response"],
  clients:["Wells Fargo","EDENS","Troon Golf","VIDA Fitness","Lauer Commercial","National Theatre","District Winery","Peterson Companies","UA Companies"],
  sectors:["Commercial Office","Financial","Hospitality","Fitness","Restaurant/Brewery","Mixed-Use/Retail","Cultural/Historic","Industrial/Flex"]
};

GTB.team = [
  {name:"Graham Morris",role:"President / Owner",yrs:22,edu:"Business Administration, Radford University",
   certs:["Class A Contractor — VA, DC, MD","OSHA 30-Hour"],
   spec:["Pre-Construction Advisory","Occupied Renovations","Repair & Facility Maintenance","Emergency Response","Client Relationships"],
   projects:["National Theatre","Wells Fargo DC","EDENS Portfolio"],
   bio:"Founded Green Touch Builders to provide general contracting services rooted in trust, transparency, and technical excellence. Over 15 years, he has built a reputation for delivering complex commercial projects on time and under budget across the DMV. Graham's hands-on leadership and client relationships have made Green Touch the go-to contractor for repeat clients including Wells Fargo, EDENS, Troon Golf, VIDA Fitness, and Lauer Commercial.",
   cap:"Graham personally oversees every Green Touch proposal and pre-construction engagement. His commitment is to provide accurate, transparent cost guidance and a construction experience that exceeds expectations."},
  {name:"Jim",role:"Chief Estimator",yrs:18,edu:"Construction Management, Virginia Tech",
   certs:["Certified Professional Estimator (CPE)","OSHA 30-Hour"],
   spec:["Conceptual Budgeting","CSI Cost Breakdown","Subcontractor Outreach","Value Engineering"],
   projects:["National Theatre","EDENS Portfolio"],
   bio:"Jim leads Green Touch's estimating department, bringing precision and market intelligence to every proposal. He manages subcontractor outreach, develops detailed CSI-format budgets, and maintains Green Touch's cost database with current market rates. Jim's value engineering recommendations have helped clients save an average of 12% on construction costs.",
   cap:"Jim ensures every Green Touch estimate reflects current market conditions, realistic subcontractor pricing, and thorough understanding of project scope."},
  {name:"Patrick Kavros",role:"Director of Pre-Construction",yrs:22,edu:"Construction Engineering, University of Maryland",
   certs:["Class A Contractor License","OSHA 30-Hour"],
   spec:["Constructability Review","CPM Scheduling","Value Engineering","Logistics Planning"],
   projects:["National Theatre","Wells Fargo DC"],
   bio:"Patrick leads the pre-construction division with over 20 years of construction expertise. He oversees constructability reviews, value engineering analysis, scheduling, logistics planning, and procurement strategy. Patrick coordinates directly with project owners, architects, and engineers during design phase to identify conflicts and optimize building systems.",
   cap:"Patrick's pre-construction leadership ensures every project starts with a solid foundation of planning, realistic budgeting, and proactive risk management."},
  {name:"Marty",role:"Senior Project Manager",yrs:17,edu:"Construction Management",
   certs:["Class A Contractor License","OSHA 30-Hour","First Aid/CPR"],
   spec:["Occupied Renovations","Repair & Facility Maintenance","Emergency Response","Phased Construction","Subcontractor Management","Quality Control"],
   projects:["Wells Fargo DC Phase 2","Troon Golf Clubhouse"],
   bio:"Veteran project manager referenced by the team as a go-to PM for major projects. He manages all aspects of project delivery including subcontractor coordination, schedule adherence, quality control, safety compliance, and client communication. His experience with occupied renovations makes him particularly valuable for active commercial environments.",
   cap:"Marty delivers on-time, on-budget results with clear communication at every stage. His ability to manage complex phased projects while maintaining business operations sets him apart."},
  {name:"Paul Morris",role:"Partner / Project Manager",yrs:12,edu:"Construction Management, George Mason University",
   certs:["Class A Contractor License","OSHA 30-Hour"],
   spec:["Design-Build Delivery","Client Communication","Pre-construction Coordination"],
   projects:["National Theatre","Lauer Commercial Portfolio"],
   bio:"Paul is a partner at Green Touch Builders alongside Graham Morris, with Graham serving as President and head of the company. Paul manages projects with a focus on early-phase coordination and client-side communication. He specializes in design-build delivery, working alongside architects and engineers throughout pre-construction to align design intent with budget and schedule. As a key stakeholder in the firm, Paul is a primary liaison between Green Touch and project owners, ensuring every engagement reflects the partnership's commitment to quality.",
   cap:"Co-owner Paul ensures clients are never in the dark about project status. His proactive communication style and vested ownership deliver confidence at every stage."},
  {name:"Ryan Williams",role:"Director of Technology & Business Development",yrs:10,edu:"Computer Science + Construction Management",
   certs:["Class A Contractor License","OSHA 30-Hour"],
   spec:["AI-Driven Operations","Lead Generation & CRM","Proposal Automation","Business Acquisitions"],
   projects:["GTB Proposal Engine","GTB AI Platform","Allstate Baltimore Claims Program"],
   bio:"Drives Green Touch Builders' technology transformation while spearheading business development and strategic partnerships. Ryan is building the company's AI-powered lead generation system — leveraging a direct pipeline with Allstate claims to position Green Touch as the go-to contractor for insurance restoration work across Baltimore. He leads technology integration across all operations: automated proposal generation, AI-driven subcontractor vetting, voice-first field tools, and real-time project dashboards. On the business side, Ryan oversees sales strategy, client acquisitions, and market expansion initiatives that combine construction expertise with technology-driven efficiency.",
   cap:"Ryan bridges construction operations and next-generation technology — building the systems and connections that keep Green Touch ahead of the competition."},
  {name:"Sam Ricks",role:"Superintendent",yrs:22,edu:"Journeyman Carpenter",
   certs:["OSHA 30-Hour","First Aid/CPR","Scaffold Competent Person","Fall Protection"],
   spec:["Occupied Site Management","Quality Assurance","Trade Sequencing","Safety Compliance"],
   projects:["Troon Golf Clubhouse"],
   bio:"Sam brings two decades of field leadership. Starting as a carpenter, he worked through every trade before becoming a superintendent. His comprehensive understanding of construction methods, materials, and sequencing means he anticipates problems before they reach the field. Particularly skilled at managing occupied renovation sites.",
   cap:"Sam runs a tight, clean, safe site. When Sam is on the job, quality is never in question."},
  {name:"Mark Pulley",role:"Superintendent",yrs:16,edu:"Construction Technology",
   certs:["OSHA 30-Hour","First Aid/CPR","Equipment Operator Certified"],
   spec:["Fast-Track Scheduling","Commercial TI","Multi-Site Rollouts","Trade Coordination"],
   projects:["EDENS Retail Portfolio","Lauer Commercial TI"],
   bio:"Results-driven superintendent who specializes in fast-track commercial construction and tenant improvements. His expertise spans ground-up builds, complex tenant fit-outs, and multi-site rollout programs. Mark coordinates multiple trade crews simultaneously, ensuring seamless phase transitions.",
   cap:"Mark excels on projects with tight deadlines and multiple moving parts. His ability to sequence trades efficiently keeps projects on schedule."},
  {name:"Paul Rhodes",role:"General Superintendent",yrs:27,edu:"Journeyman Electrician",
   certs:["Master Electrician License","OSHA 30-Hour","OSHA 500 Trainer"],
   spec:["Field Operations Leadership","Safety Program Management","Quality Assurance Systems"],
   projects:["All Active Projects"],
   bio:"Serves as General Superintendent, overseeing all field operations and superintendent teams. With 25+ years across commercial, retail, hospitality, and institutional projects, Paul brings unmatched field expertise. He maintains quality standards, safety protocols, and trade partner relationships across all active job sites.",
   cap:"Paul Rhodes is the guardian of Green Touch quality in the field. His depth of experience across every trade and building type ensures every project meets exacting standards."}
];

GTB.projects = [
  {id:"p1",name:"National Theatre Precon",client:"National Theatre",type:"Occupied Reno",budget:5.8,sqft:45000,status:"Qualifying",pct:65,score:78,due:"Aug 15"},
  {id:"p2",name:"Wells Fargo DC Phase 2",client:"Wells Fargo",type:"Occupied Reno",budget:3.1,sqft:18000,status:"Bidding",pct:85,score:92,due:"Aug 1"},
  {id:"p3",name:"EDENS Mixed-Use Portfolio 2026",client:"EDENS",type:"Tenant Impr",budget:2.8,sqft:32000,status:"Precon",pct:90,score:95,due:"Sep 1"},
  {id:"p4",name:"Troon Golf Clubhouse",client:"Troon Golf",type:"Ground-Up",budget:4.2,sqft:12000,status:"Qualifying",pct:70,score:82,due:"Sep 15"},
  {id:"p5",name:"Lauer Commercial Office",client:"Lauer CRE",type:"Ground-Up",budget:12.5,sqft:52000,status:"Bidding",pct:55,score:68,due:"Aug 30"},
  {id:"p6",name:"UA Companies Fitness Center 2",client:"UA Companies",type:"Tenant Impr",budget:3.8,sqft:15000,status:"Qualifying",pct:60,score:75,due:"Oct 1"},
  {id:"p7",name:"Peterson Restaurant Concept",client:"Peterson Cos",type:"Ground-Up",budget:2.1,sqft:5500,status:"WON",pct:100,score:88,due:"Aug 1 start"},
  {id:"p8",name:"District Winery Expansion",client:"District Winery",type:"Tenant Impr",budget:1.8,sqft:7500,status:"Submitted",pct:75,score:84,due:"Jul 25"},
  {id:"p9",name:"Merritt Flex Industrial",client:"Merritt Props",type:"Ground-Up",budget:6.5,sqft:40000,status:"Lost",pct:0,score:55,due:"—"}
];

GTB.proposals = [
  {no:"GTB-2026-047",project:"Peterson Restaurant",amount:2.1,preset:"Full Proposal",status:"Accepted",exp:["VIDA Fitness","Capitol City Brewing","Pleasant Pops"]},
  {no:"GTB-2026-048",project:"Wells Fargo DC Phase 2",amount:3.1,preset:"Full Proposal",status:"Draft",exp:["Wells Fargo DC","Troon Golf HQ"]},
  {no:"GTB-2026-050",project:"EDENS Mixed-Use Portfolio",amount:2.8,preset:"Quick Bid",status:"Draft",exp:["EDENS Portfolio","Lauer Portfolio"]},
  {no:"GTB-2026-052",project:"District Winery",amount:1.8,preset:"Full Proposal",status:"Submitted",exp:["Capitol City Brewing","Pleasant Pops","Origins Thai Spa"]}
];

GTB.experience = [
  {name:"Wells Fargo DC",client:"Wells Fargo",value:"$2.3M",type:"Occupied Reno",year:"2023"},
  {name:"VIDA Fitness + Bang Salon + Aura Spa",client:"UA Companies",value:"$4.1M",type:"Ground-Up",year:"2024"},
  {name:"Capitol City Brewing",client:"Capitol City Brewing Co",value:"$3.5M",type:"Tenant Impr",year:"2024"},
  {name:"Troon Golf Corporate HQ",client:"Troon Golf",value:"$1.2M",type:"Occupied Reno",year:"2023"},
  {name:"Pleasant Pops Farmhouse & Cafe",client:"Pleasant Pops",value:"$850K",type:"Ground-Up",year:"2022"},
  {name:"Origins Thai Spa (3 Locations)",client:"Origins Thai Spa",value:"$2.8M",type:"Design-Build",year:"2023"},
  {name:"EDENS Mixed-Use Portfolio",client:"EDENS",value:"$4.2M",type:"Tenant Impr",year:"2020-24"},
  {name:"Lauer Commercial Portfolio",client:"Lauer CRE",value:"$3.1M",type:"Tenant Impr",year:"2019-24"},

  {name:"Woodhouse Day Spa",client:"Woodhouse Day Spa",value:"$1.2M",type:"Ground-Up",year:"2024"},
  {name:"Pure Barre Ashburn",client:"Pure Barre",value:"$350K",type:"Tenant Impr",year:"2023"},
  {name:"Pure Barre Rockville",client:"Pure Barre",value:"$340K",type:"Tenant Impr",year:"2023"},
  {name:"Barre3 Old Town",client:"Barre3 Fitness",value:"$480K",type:"Tenant Impr",year:"2024"},
  {name:"Alloy Personal Training",client:"Alloy PT",value:"$320K",type:"Tenant Impr",year:"2025"},
  {name:"The Black Squirrel",client:"Black Squirrel",value:"$950K",type:"Tenant Impr",year:"2024"},
  {name:"Sonic Drive-In Leesburg",client:"Sonic Drive-In",value:"$1.8M",type:"Ground-Up",year:"2023"},
  {name:"Citizen Burger Bar",client:"Citizen Burger",value:"$1.1M",type:"Tenant Impr",year:"2023"},
  {name:"Ben & Jerry's Oxon Hill",client:"Ben & Jerry's",value:"$220K",type:"Tenant Impr",year:"2022"},
  {name:"Penthouse Pool & Lounge",client:"Penthouse DC",value:"$2.3M",type:"Design-Build",year:"2024"},
  {name:"Waxing the City",client:"Waxing the City",value:"$280K",type:"Tenant Impr",year:"2023"},
  {name:"ARK Solutions Reston",client:"ARK Solutions",value:"$850K",type:"Tenant Impr",year:"2024"},
  {name:"Dexter Systems LC",client:"Dexter Systems",value:"$620K",type:"Tenant Impr",year:"2023"},
  {name:"The Pond Building",client:"The Pond Building",value:"$3.5M",type:"Design-Build",year:"2022"},
  {name:"Higher Ground Education",client:"Higher Ground Ed",value:"$1.4M",type:"Tenant Impr",year:"2024"},
  {name:"Waldorf School Alexandria",client:"Waldorf School",value:"$2.1M",type:"Tenant Impr",year:"2023"},
  {name:"Salon Lofts Columbia",client:"Salon Lofts",value:"$780K",type:"Tenant Impr",year:"2024"},
  {name:"Serotonin Anti-Aging",client:"Serotonin",value:"$560K",type:"Tenant Impr",year:"2024"},
  {name:"Pure Sweat Georgetown",client:"Pure Sweat",value:"$380K",type:"Tenant Impr",year:"2023"},
  {name:"Deli Italiano Herndon",client:"Deli Italiano",value:"$180K",type:"Tenant Impr",year:"2025"},
  {name:"Avenue Jack DC",client:"Avenue Jack",value:"$420K",type:"Design-Build",year:"2024"}
];

GTB.templates = [
  {n:1,page:"Cover Page",cat:"Front Matter",req:true},
  {n:2,page:"Team Photo",cat:"Front Matter",req:false},
  {n:3,page:"Table of Contents",cat:"Front Matter",req:true},
  {n:4,page:"Cover Letter",cat:"Front Matter",req:true},
  {n:5,page:"Company Overview",cat:"Company",req:true},
  {n:6,page:"Organizational Chart",cat:"Team",req:false},
  {n:7,page:"Low Risk Approach",cat:"Approach",req:true},
  {n:8,page:"Technical Competence",cat:"Approach",req:true},
  {n:9,page:"Pre-Construction Approach",cat:"Approach",req:true},
  {n:10,page:"Team Bio Pages",cat:"Team",req:true},
  {n:11,page:"Client List",cat:"Company",req:false},
  {n:12,page:"Project Experience Portfolio",cat:"Experience",req:true},
  {n:13,page:"References",cat:"Experience",req:false},
  {n:14,page:"Proposal Letter",cat:"Budget",req:true},
  {n:15,page:"Budget / Estimate",cat:"Budget",req:true},
  {n:16,page:"Project Schedule",cat:"Budget",req:false},
  {n:17,page:"General Conditions",cat:"Legal",req:true},
  {n:18,page:"Contract Summary",cat:"Legal",req:true},
  {n:19,page:"Qualified Subcontractors",cat:"Forms",req:false},
  {n:20,page:"Certificate of Insurance",cat:"Forms",req:true},
  {n:21,page:"Client Bid Forms",cat:"Forms",req:false},
  {n:22,page:"Your GreenTouch Team",cat:"Team",req:true}
];

// ── Project Team Roles & Hierarchy ──
GTB.roles = [
  {id:"exec-sponsor", label:"Executive Sponsor", level:1, teamMember:""},
  {id:"construction-mgr", label:"Construction Manager", level:2, teamMember:""},
  {id:"project-mgr", label:"Project Manager", level:2, teamMember:""},
  {id:"assistant-pm", label:"Assistant PM", level:3, teamMember:""},
  {id:"superintendent", label:"Superintendent", level:3, teamMember:""},
  {id:"safety-officer", label:"Safety Officer", level:4, teamMember:""},
  {id:"accounting", label:"Accounting", level:4, teamMember:""},
  {id:"estimator", label:"Estimator", level:4, teamMember:""},
  {id:"design-coord", label:"Design Coordinator", level:4, teamMember:""},
  {id:"foreman", label:"Foreman", level:5, teamMember:""}
];

// Default team assignments for a new project
GTB.defaultTeam = function(){
  var t = GTB.team;
  var roles = JSON.parse(JSON.stringify(GTB.roles));
  // Auto-assign: first match by specialty
  var assign = function(roleId, name){
    var r = roles.find(function(x){return x.id===roleId;});
    if(r) r.teamMember = name;
  };
  // Executive Sponsor → Graham or Pat Kavros
  var exec = t.find(function(x){return x.name.indexOf('Graham')>=0;}) || t.find(function(x){return x.role.indexOf('President')>=0;});
  if(exec) assign('exec-sponsor', exec.name);
  // Construction Manager → Paul Morris
  var cm = t.find(function(x){return x.name.indexOf('Paul Morris')>=0;});
  if(cm) assign('construction-mgr', cm.name);
  // Project Manager → Ryan
  var pm = t.find(function(x){return x.name.indexOf('Ryan')>=0;});
  if(pm) assign('project-mgr', pm.name);
  // Estimator → Jim
  var est = t.find(function(x){return x.name.indexOf('Jim')>=0;});
  if(est) assign('estimator', est.name);
  // Superintendent → Sam or Mark
  var sup = t.find(function(x){return x.role.indexOf('Superintendent')>=0&&x.name.indexOf('Paul')<0;});
  if(sup) assign('superintendent', sup.name);
  return roles;
};


// ===== GTB PROPOSAL ENGINE — FULL DOCUMENT RENDERER + PDF =====
// Generates a complete, client-ready proposal document with real written
// content for every page, plus a print-to-PDF export. No external deps.

function gtbMoney(n){ return '$' + n.toFixed(2) + 'M'; }
function gtbMoneyK(n){ return '$' + Math.round(n*1000).toLocaleString(); }

// CSI MasterFormat divisions — construction cost allocation
const GTB_CSI = [
  { code:'01', name:'General Requirements',            pct:0.09 },
  { code:'03', name:'Concrete',                         pct:0.11 },
  { code:'04', name:'Masonry',                          pct:0.05 },
  { code:'05', name:'Metals',                           pct:0.07 },
  { code:'06', name:'Wood, Plastics & Composites',      pct:0.04 },
  { code:'07', name:'Thermal & Moisture Protection',    pct:0.06 },
  { code:'08', name:'Openings (Doors/Windows/Glass)',   pct:0.08 },
  { code:'09', name:'Finishes',                         pct:0.14 },
  { code:'21', name:'Fire Suppression',                 pct:0.03 },
  { code:'22', name:'Plumbing',                         pct:0.07 },
  { code:'23', name:'Heating, Ventilating & AC',        pct:0.11 },
  { code:'26', name:'Electrical',                       pct:0.09 },
  { code:'27', name:'Communications',                   pct:0.03 },
  { code:'28', name:'Electronic Safety & Security',     pct:0.03 },
];

// CPM-style phase schedule (weeks)
const GTB_PHASES = [
  { name:'Pre-Construction & Mobilization', wks:4 },
  { name:'Demolition & Site Preparation',   wks:3 },
  { name:'Foundations & Structural',         wks:6 },
  { name:'Building Envelope / Shell',        wks:8 },
  { name:'MEP Rough-In',                     wks:10 },
  { name:'Interior Finishes',                wks:8 },
  { name:'Commissioning & Closeout',         wks:4 },
];

// ─── Build the full document object ───
function gtbLetterheadHTML(){
  // Uses the uploaded company photo for letterhead on cover + cover letter
  return `<div class="pd-letterhead"><img src="/uploads/IMG_3096.jpg" alt="Green Touch Builders" style="width:84px;height:84px;border-radius:12px;object-fit:cover;border:2px solid #fff;box-shadow:0 4px 16px rgba(0,0,0,.25)" onerror="this.style.display='none'"><div class="pd-lh-meta"><div class="pd-lh-name">Green Touch Builders</div><div class="pd-lh-role">Class A Contractor · VA · DC · MD · 25+ Years</div></div></div>`;
}
function gtbBuildDoc(project, preset, projectTeam){
  const full = preset !== 'quick';
  const pages = GTB.templates.filter(t => full || t.req);
  const no = 'GTB-2026-0' + (Math.floor(Math.random()*40)+53);
  const gc = +(project.budget * 0.09).toFixed(2);
  const total = +(project.budget + gc).toFixed(2);
  const today = new Date().toLocaleDateString('en-US',{year:'numeric',month:'long',day:'numeric'});
  const ctx = { no, gc, total, today };
  const sections = pages.map(t => gtbPageHTML(t, project, ctx)).join('\n');
  const html = `
  <div class="pd-cover">
    <div class="pd-cover-logo"><img src="/uploads/IMG_3096.jpg" alt="Green Touch Builders" style="max-height:80px;width:auto;display:block;margin:0 auto" onerror="this.style.display='none'"></div>
    <div class="pd-cover-company">Green Touch Builders</div>
    <div class="pd-cover-divider"></div>
    <div class="pd-cover-kicker">CONSTRUCTION PROPOSAL</div>
    <h1 class="pd-cover-title">${project.name}</h1>
    <div class="pd-cover-sub">Prepared exclusively for <b>${project.client}</b></div>
    <div class="pd-cover-meta">
      <div><span>Proposal No.</span><b>${no}</b></div>
      <div><span>Date</span><b>${today}</b></div>
      <div><span>Project Value</span><b>${gtbMoney(total)}</b></div>
      <div><span>Delivery</span><b>${project.type}</b></div>
    </div>
    <div class="pd-cover-foot">Green Touch Builders · Class A Contractor (VA · DC · MD) · 703.996.9178 · greentouchbuilders.com</div>
  </div>
  ${sections}
  <div class="pd-end">— End of Proposal ${no} —</div>`;
  return { no, gc, total, html, pageCount: pages.length };
}

// ─── Per-page content ───
function gtbPageHTML(t, p, ctx){
  const C = GTB.company;
  const totalWeeks = GTB_PHASES.reduce((a,ph)=>a+ph.wks,0);
  switch(t.n){
    case 1: // Cover Page
      return `<section class="pd-page"><h2 class="pd-h">Cover</h2><p class="pd-muted">See title page.</p></section>`;
    case 2: // Team Photo
      return `<section class="pd-page"><h2 class="pd-h">Our Team</h2>
        <div class="pd-photos">${GTB.team.map(m=>`<div class="pd-photo"><div class="pd-photo-box">${m.name.split(' ').map(x=>x[0]).join('')}</div><div class="pd-photo-name">${m.name}</div><div class="pd-photo-role">${m.role}</div></div>`).join('')}</div></section>`;
    case 3: // TOC
      return `<section class="pd-page"><h2 class="pd-h">Table of Contents</h2><ol class="pd-toc">${GTB.templates.map(x=>`<li>${x.page}</li>`).join('')}</ol></section>`;
    case 4: // Cover Letter
      return `<section class="pd-page"><h2 class="pd-h">Cover Letter</h2>
        <p>${ctx.today}</p>
        <p><b>${p.client}</b><br>Attn: Project Leadership</p>
        <p>Dear ${p.client} Team,</p>
        <p>Thank you for the opportunity to present this proposal for <b>${p.name}</b>. Green Touch Builders is a Class A general contractor serving Virginia, Washington DC, and Maryland, with deep experience in ${p.type.toLowerCase()} delivery across the commercial, financial, hospitality, and cultural sectors.</p>
        <p>We have assembled a dedicated team and structured this proposal to give you a clear, transparent view of scope, cost, schedule, and the risk controls that protect your investment.</p>
        <p>We would welcome the chance to walk your team through this proposal in person.</p>
        <p>Respectfully,<br><b>Graham Morris</b><br>President & Owner, Green Touch Builders</p></section>`;
    case 5: // Company Overview
      return `<section class="pd-page"><h2 class="pd-h">Company Overview</h2>
        <p>${C.name} is a Class A general contractor (${C.license}) delivering complex commercial construction across the DMV. We specialize in ${C.services.join(', ').toLowerCase()}, with particular strength in occupied and phased environments where business continuity is non-negotiable.</p>
        <p>Our model is built on three commitments: <b>transparent pricing</b>, <b>proactive risk management</b>, and <b>hands-on ownership involvement</b> on every engagement. Repeat clients — including ${C.clients.slice(0,5).join(', ')} — return to Green Touch because we deliver on time and under budget without surprises.</p>
        <p><b>Differentiators:</b></p>
        <ul><li>Ownership personally oversees every proposal and pre-construction engagement.</li>
        <li>Value engineering averages 12% in documented client savings.</li>
        <li>Real-time project dashboards keep owners informed at every stage.</li>
        <li>Occupied-renovation expertise minimizes disruption to active operations.</li></ul></section>`;
    case 6: // Org Chart
      return `<section class="pd-page"><h2 class="pd-h">Organizational Chart</h2>
        <div class="pd-org">
          <div class="pd-org-node owner">Graham Morris — President / Owner</div>
          <div class="pd-org-row">
            <div class="pd-org-node">Patrick Kavros — Dir. Pre-Construction</div>
            <div class="pd-org-node">Jim — Chief Estimator</div>
            <div class="pd-org-node">Paul Rhodes — General Superintendent</div>
          </div>
          <div class="pd-org-row">
            <div class="pd-org-node">Marty — Sr. PM</div>
            <div class="pd-org-node">Paul Morris — Partner / PM</div>
            <div class="pd-org-node">Sam Ricks / Mark Pulley — Supers</div>
            <div class="pd-org-node">Ryan Williams — Dir. Technology & Business Dev</div>
          </div>
        </div></section>`;
    case 7: // Low Risk Approach
      return `<section class="pd-page"><h2 class="pd-h">Low-Risk Delivery Approach</h2>
        <p>We earn the lowest-risk path to completion through disciplined pre-construction. Before a dollar is committed, our team performs:</p>
        <ul>
          <li><b>Constructability review</b> — identify conflicts and optimize systems during design, not in the field.</li>
          <li><b>Value engineering</b> — validate every line item against current subcontractor pricing.</li>
          <li><b>Logistics & phasing plan</b> — protect occupied operations and maintain access.</li>
          <li><b>Contingency discipline</b> — a transparent, disclosed contingency, not padded line items.</li>
        </ul>
        <p>During delivery, daily field reporting and a real-time owner dashboard mean issues surface in hours, not at month-end. Our safety program, led by a Master Electrician General Superintendent, targets zero recordables.</p></section>`;
    case 8: // Technical Competence
      return `<section class="pd-page"><h2 class="pd-h">Technical Competence</h2>
        <p>Green Touch is fluent across the full CSI MasterFormat spectrum. Representative divisions we self-perform and manage:</p>
        <div class="pd-chips">${GTB_CSI.map(d=>`<span>${d.code} · ${d.name}</span>`).join('')}</div>
        <p style="margin-top:14px">Our pre-construction and field leadership hold Class A contractor licenses (VA/DC/MD), OSHA 30-Hour, CPE (Certified Professional Estimator), and Master Electrician credentials. We coordinate architects, engineers, and specialty consultants through a single accountable point of contact.</p></section>`;
    case 9: // Pre-Construction Approach
      return `<section class="pd-page"><h2 class="pd-h">Pre-Construction Approach</h2>
        <ol class="pd-steps">
          <li><b>Discovery</b> — understand program, budget targets, and success criteria.</li>
          <li><b>Constructability & Design Coordination</b> — resolve conflicts before pricing.</li>
          <li><b>Estimating & Subcontractor Outreach</b> — market-true CSI budget.</li>
          <li><b>Value Engineering</b> — identify savings without sacrificing intent.</li>
          <li><b>Scheduling & Logistics</b> — CPM schedule and phasing plan.</li>
          <li><b>Proposal & Mobilization</b> — transparent proposal, clean handoff to field.</li>
        </ol></section>`;
    case 10: // Team Bio Pages
      return `<section class="pd-page"><h2 class="pd-h">Team Bios</h2>
        ${GTB.team.map(m=>`<div class="pd-bio"><div class="pd-bio-head"><b>${m.name}</b> — ${m.role} <span class="pd-bio-yrs">${m.yrs} yrs</span></div>
          <p>${m.bio}</p>
          <div class="pd-bio-certs">${m.certs.concat(m.spec).map(c=>`<span>${c}</span>`).join('')}</div>
          <p class="pd-bio-cap">"${m.cap}"</p></div>`).join('')}</section>`;
    case 11: // Client List
      return `<section class="pd-page"><h2 class="pd-h">Client List</h2>
        <div class="pd-chips">${C.clients.map(c=>`<span>${c}</span>`).join('')}</div>
        <p style="margin-top:14px">Sectors: ${C.sectors.join(' · ')}</p></section>`;
    case 12: // Experience Portfolio
      return `<section class="pd-page"><h2 class="pd-h">Project Experience Portfolio</h2>
        <div class="pd-exp">${GTB.experience.map(e=>`<div class="pd-exp-card"><div class="pd-exp-name">${e.name}</div><div class="pd-exp-client">${e.client}</div><div class="pd-exp-row"><span>${e.type}</span><span>${e.year}</span><span class="pd-exp-val">${e.value}</span></div></div>`).join('')}</div></section>`;
    case 13: // References
      return `<section class="pd-page"><h2 class="pd-h">References</h2>
        <p>Provided upon request for short-listed clients. Representative past owners include Wells Fargo, EDENS, Troon Golf, UA Companies, and Lauer Commercial. Contact details available through your Green Touch pre-construction lead.</p></section>`;
    case 14: // Proposal Letter
      return `<section class="pd-page"><h2 class="pd-h">Proposal Letter</h2>
        <p>Green Touch Builders hereby proposes to furnish all labor, materials, equipment, and coordination necessary to complete <b>${p.name}</b> for <b>${p.client}</b> in accordance with the contract documents, for a total proposed price of <b>${gtbMoney(ctx.total)}</b> (${p.type} delivery).</p>
        <p>This proposal is valid for 30 days from ${ctx.today}. Pricing excludes owner-furnished items, permits, and utility connections unless noted. A detailed CSI budget, schedule, and contract summary follow in this document.</p></section>`;
    case 15: // Budget / Estimate
      const rows = GTB_CSI.map(d=>{ const amt=+(p.budget*d.pct).toFixed(2); return `<tr><td>${d.code}</td><td>${d.name}</td><td class="pd-num">${gtbMoney(amt)}</td><td class="pd-num">${Math.round(d.pct*100)}%</td></tr>`; }).join('');
      return `<section class="pd-page"><h2 class="pd-h">Budget / Estimate (CSI)</h2>
        <table class="pd-table"><thead><tr><th>Div</th><th>Description</th><th class="pd-num">Amount</th><th class="pd-num">%</th></tr></thead>
        <tbody>${rows}
        <tr class="pd-total"><td></td><td>Construction Subtotal</td><td class="pd-num">${gtbMoney(p.budget)}</td><td class="pd-num">100%</td></tr>
        <tr><td>01</td><td>General Conditions (Overhead & Site)</td><td class="pd-num">${gtbMoney(ctx.gc)}</td><td class="pd-num">9%</td></tr>
        <tr class="pd-grand"><td></td><td><b>Proposal Total</b></td><td class="pd-num"><b>${gtbMoney(ctx.total)}</b></td><td class="pd-num"></td></tr>
        </tbody></table>
        <p class="pd-note">Estimate based on current market conditions and green-touch cost database. Final pricing confirmed at subcontractor buy-out.</p></section>`;
    case 16: // Schedule
      let wk=0; const srows = GTB_PHASES.map(ph=>{ const start=wk+1; wk+=ph.wks; return `<tr><td>${ph.name}</td><td class="pd-num">Wk ${start}–${wk}</td><td class="pd-num">${ph.wks} wks</td></tr>`; }).join('');
      return `<section class="pd-page"><h2 class="pd-h">Project Schedule</h2>
        <table class="pd-table"><thead><tr><th>Phase</th><th class="pd-num">Window</th><th class="pd-num">Duration</th></tr></thead>
        <tbody>${srows}<tr class="pd-grand"><td><b>Total</b></td><td class="pd-num"></td><td class="pd-num"><b>${totalWeeks} wks</b></td></tr></tbody></table></section>`;
    case 17: // General Conditions
      return `<section class="pd-page"><h2 class="pd-h">General Conditions</h2>
        <ul>
          <li>Project meetings weekly; minutes distributed to owner.</li>
          <li>Subcontractor default insurance, bonds, and licensing verified prior to mobilization.</li>
          <li>RFIs responded to within 2 business days.</li>
          <li>Daily reports and photo documentation uploaded to owner dashboard.</li>
          <li>Quality control inspections at each milestone.</li>
          <li>Safety program per OSHA 30-Hour and site-specific plan.</li>
          <li>Change orders documented, priced, and approved before execution.</li>
        </ul></section>`;
    case 18: // Contract Summary
      return `<section class="pd-page"><h2 class="pd-h">Contract Summary</h2>
        <table class="pd-table"><tbody>
          <tr><td>Contractor</td><td>${C.name}</td></tr>
          <tr><td>License</td><td>${C.license}</td></tr>
          <tr><td>Project</td><td>${p.name}</td></tr>
          <tr><td>Client</td><td>${p.client}</td></tr>
          <tr><td>Delivery Method</td><td>${p.type}</td></tr>
          <tr><td>Proposed Price</td><td><b>${gtbMoney(ctx.total)}</b></td></tr>
          <tr><td>Term</td><td>${totalWeeks} weeks est. (see schedule)</td></tr>
          <tr><td>Payment Terms</td><td>Monthly AIA G702/703, net 30</td></tr>
        </tbody></table></section>`;
    case 19: // Qualified Subcontractors
      return `<section class="pd-page"><h2 class="pd-h">Qualified Subcontractors</h2>
        <p>Trade partners are pre-vetted for license, insurance, and performance history. Representative categories:</p>
        <div class="pd-chips"><span>Concrete</span><span>Steel / Metals</span><span>Carpentry</span><span>Roofing & Waterproofing</span><span>Glazing</span><span>Drywall & Finishes</span><span>Plumbing</span><span>HVAC</span><span>Electrical</span><span>Fire Protection</span><span>Security</span><span>Low Voltage</span></div>
        <p class="pd-note">Final subcontractor roster confirmed at buy-out; all carry equivalent or greater insurance limits to Green Touch.</p></section>`;
    case 20: // COI
      return `<section class="pd-page"><h2 class="pd-h">Certificate of Insurance</h2>
        <table class="pd-table"><thead><tr><th>Coverage</th><th class="pd-num">Limit</th></tr></thead><tbody>
          <tr><td>Commercial General Liability</td><td class="pd-num">$2,000,000 / $4,000,000</td></tr>
          <tr><td>Automobile Liability</td><td class="pd-num">$1,000,000</td></tr>
          <tr><td>Workers Compensation</td><td class="pd-num">Statutory</td></tr>
          <tr><td>Umbrella / Excess</td><td class="pd-num">$5,000,000</td></tr>
        </tbody></table>
        <p class="pd-note">Certificates issued naming ${p.client} as additional insured upon award. COI available on request.</p></section>`;
    case 21: // Client Bid Forms
      return `<section class="pd-page"><h2 class="pd-h">Acceptance & Signature</h2>
        <p>By signing below, ${p.client} accepts Proposal ${ctx.no} for ${gtbMoney(ctx.total)} and authorizes Green Touch Builders to proceed per the contract documents.</p>
        <div class="pd-sign">
          <div class="pd-sign-box"><div class="pd-sign-line"></div><div>Client — Authorized Signature</div></div>
          <div class="pd-sign-box"><div class="pd-sign-line"></div><div>Date</div></div>
          <div class="pd-sign-box"><div class="pd-sign-line"></div><div>Green Touch Builders — Graham Morris</div></div>
        </div></section>`;
    case 22: // Your GreenTouch Team
      var team = projectTeam && projectTeam.length ? projectTeam : GTB.defaultTeam();
      var photos = team.map(function(r){
        var m = GTB.team.find(function(t){return t.name===r.teamMember;});
        var initials = m ? m.name.split(' ').map(function(x){return x[0];}).join('') : '?';
        return '<div class="pd-photo"><div class="pd-photo-box">'+initials+'</div><div class="pd-photo-name">'+(r.teamMember||'TBD')+'</div><div class="pd-photo-role">'+r.label+'</div></div>';
      }).join('');
      return '<section class="pd-page"><h2 class="pd-h">Your GreenTouch Team</h2>'+
        '<p class="pd-muted">The dedicated team assigned to your project. Each member knows their role and your project inside and out.</p>'+
        '<div class="pd-photos">'+photos+'</div>'+
        '<p style="margin-top:16px;font-size:12px;color:#555"><b>📞 Emergency Contact:</b> 24/7 Hotline | <b>📧 General:</b> contact@greentouch.pro</p>'+
        '<p style="font-size:11px;color:#888;margin-top:8px">Your primary point of contact is the <b>Project Manager</b>. For billing questions, contact <b>Accounting</b>. For schedule, contact the <b>Superintendent</b>.</p></section>';
    default:
      return `<section class="pd-page"><h2 class="pd-h">${t.page}</h2></section>`;
  }
}

// ─── Print-to-PDF ───
function gtbOpenPrint(project, preset){
  const doc = gtbBuildDoc(project, preset);
  const w = window.open('', '_blank');
  if(!w){ alert('Pop-up blocked. Allow pop-ups to download the PDF.'); return; }
  w.document.write(`<!DOCTYPE html><html><head><meta charset="UTF-8"><title>GTB Proposal ${doc.no}</title>
  <style>${GTB_PRINT_CSS}</style></head><body class="pd-body">${doc.html}
  <script>window.onload=function(){setTimeout(function(){window.print();},400);};<\/script>
  </body></html>`);
  w.document.close();
}

const GTB_PRINT_CSS = `
*{margin:0;padding:0;box-sizing:border-box}
body.pd-body{font-family:'Inter',Arial,sans-serif;color:#111;background:#fff;line-height:1.55;font-size:13px}
.pd-page,.pd-cover{padding:48px 56px;border-bottom:1px solid #e5e7eb;page-break-after:always;min-height:100vh}
.pd-cover{display:flex;flex-direction:column;justify-content:center;background:linear-gradient(135deg,#063b1f,#0a5c30);color:#fff}
.pd-logo{font-size:22px;font-weight:800;margin-bottom:40px}
.pd-cover-kicker{letter-spacing:.3em;font-size:11px;opacity:.8}
.pd-cover-title{font-size:42px;font-weight:800;margin:10px 0}
.pd-cover-sub{font-size:16px;opacity:.92}
.pd-cover-meta{display:flex;gap:40px;margin-top:32px;flex-wrap:wrap}
.pd-cover-meta div{display:flex;flex-direction:column}
.pd-cover-meta span{font-size:10px;text-transform:uppercase;letter-spacing:.08em;opacity:.7}
.pd-cover-meta b{font-size:18px}
.pd-cover-foot{margin-top:auto;font-size:10px;opacity:.7}
.pd-letterhead{display:flex;align-items:center;gap:16px;margin-bottom:18px}
.pd-letterhead img{width:84px;height:84px;border-radius:12px;object-fit:cover;border:2px solid #fff;box-shadow:0 4px 16px rgba(0,0,0,.25)}
.pd-letterhead .pd-lh-meta{display:flex;flex-direction:column}
.pd-letterhead .pd-lh-name{font-weight:800;font-size:16px;color:#fff}
.pd-letterhead .pd-lh-role{font-size:11px;opacity:.85}
.pd-h{font-size:20px;font-weight:800;color:#0a5c30;margin-bottom:14px;border-bottom:2px solid #0a5c30;padding-bottom:6px}
.pd-muted{color:#666}
.pd-toc li{margin:4px 0 4px 20px}
.pd-steps li{margin:6px 0 6px 20px}
.pd-bio{border-top:1px solid #eee;padding:14px 0}
.pd-bio-head{font-size:15px;font-weight:700}
.pd-bio-yrs{color:#0a5c30;font-size:11px;margin-left:6px}
.pd-bio-certs{display:flex;flex-wrap:wrap;gap:5px;margin:8px 0}
.pd-bio-certs span{font-size:10px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:2px 7px;border-radius:10px}
.pd-bio-cap{font-style:italic;color:#444;margin-top:6px}
.pd-table{width:100%;border-collapse:collapse;margin:10px 0;font-size:12px}
.pd-table th{text-align:left;background:#0a5c30;color:#fff;padding:8px 10px;font-size:11px}
.pd-table td{padding:7px 10px;border-bottom:1px solid #eee}
.pd-num{text-align:right}
.pd-total{font-weight:700;background:#f3faf5}
.pd-grand{font-weight:800;background:#eafaf0}
.pd-note{font-size:10px;color:#888;margin-top:8px;font-style:italic}
.pd-chips{display:flex;flex-wrap:wrap;gap:6px}
.pd-chips span{font-size:11px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:3px 9px;border-radius:10px}
.pd-exp{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.pd-exp-card{border:1px solid #ddd;border-radius:8px;padding:12px}
.pd-exp-name{font-weight:700}
.pd-exp-client{color:#0a5c30;font-size:12px}
.pd-exp-row{display:flex;justify-content:space-between;font-size:11px;color:#555;margin-top:6px}
.pd-exp-val{font-weight:700;color:#0a5c30}
.pd-org{display:flex;flex-direction:column;gap:10px;align-items:center}
.pd-org-node{background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px;text-align:center}
.pd-org-node.owner{background:#0a5c30;color:#fff;border:none}
.pd-org-row{display:flex;gap:10px;flex-wrap:wrap;justify-content:center}
.pd-photos{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.pd-photo{text-align:center}
.pd-photo-box{width:80px;height:80px;border-radius:50%;background:#0a5c30;color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:800;margin:0 auto 6px}
.pd-photo-name{font-weight:700;font-size:12px}
.pd-photo-role{font-size:10px;color:#666}
.pd-sign{display:flex;gap:30px;margin-top:40px;flex-wrap:wrap}
.pd-sign-box{flex:1;min-width:180px}
.pd-sign-line{border-bottom:1px solid #333;height:34px;margin-bottom:6px}
.pd-end{text-align:center;color:#aaa;font-size:11px;padding:30px}
@media print{.pd-page,.pd-cover{page-break-after:always}}
`;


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
    templates: GTB.templates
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
  {id:"experience",label:"Experience"},
  {id:"templates",label:"Template Pages"},
  {id:"builder",label:"＋ New Proposal"}
];

function renderTabs(active){
  tabsEl.innerHTML = TABS.map(t=>`<div class="tab ${t.id===active?'active':''}" data-t="${t.id}">${t.label}</div>`).join("");
  tabsEl.querySelectorAll(".tab").forEach(el=>el.onclick=()=>go(el.dataset.t));
}

function go(id){
  renderTabs(id);
  const fn={dashboard:vDashboard,team:vTeam,projects:vProjects,proposals:vProposals,experience:vExperience,templates:vTemplates,builder:vBuilder}[id];
  app.innerHTML=`<div class="view active">
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-bottom:12px">
      ${id==='builder'?'':`<button class="edit-toggle" onclick="GTB.editMode=!GTB.editMode">${GTB.editMode?'✅ Done Editing':'✏️ Edit'}</button>`}
      ${GTB.editMode&&id!=='builder'?`<button class="save-btn" onclick="saveFromView('${id}')">💾 Save Changes</button>`:''}
      ${id==='templates'&&GTB.editMode?`<button class="save-btn" style="background:linear-gradient(135deg,var(--blue),#1d4ed8)" onclick="addTemplate()">＋ Add Template</button>`:''}
    </div>
    ${fn()}
  </div>`;
  if(id==="builder")wireBuilder();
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
  return `<h2 class="section">Active Projects</h2><div class="sub">${GTB.projects.length} projects</div>
  <div class="tablewrap"><table>
    <thead><tr><th>Project</th><th>Client</th><th>Type</th><th>Budget</th><th>SqFt</th><th>Status</th><th>%</th><th>Score</th><th>Due</th></tr></thead>
    <tbody>${GTB.projects.map((p,i)=>`<tr class="proj-row">
      ${e
      ? `<td>${edInput(p.name,'')}</td><td>${edInput(p.client,'')}</td><td>${edInput(p.type,'')}</td><td>${edInput(String(p.budget),'')}</td><td>${edInput(String(p.sqft),'')}</td><td>${edInput(p.status,'')}</td><td>${edInput(String(p.pct),'')}</td><td>${edInput(String(p.score),'')}</td><td>${edInput(p.due,'')}</td>`
      : `<td><b>${p.name}</b></td><td>${p.client}</td><td>${p.type}</td><td>${money(p.budget)}</td><td>${p.sqft.toLocaleString()}</td><td>${statusBadge(p.status)}</td><td><div class="bar"><span style="width:${p.pct}%"></span></div></td><td><b style="color:${p.score>=85?'var(--green)':p.score>=70?'var(--amber)':'var(--red)'}">${p.score}</b></td><td class="pill">${p.due}</td>`
      }
    </tr>`).join("")}</tbody>
  </table></div>`;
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
      <p style="margin-top:10px"><b style="color:var(--green)">Experience used:</b> ${p.exp.join(" · ")}</p>`
      }
    </div>`).join("")}</div>`;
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
        <option value="full">Full Proposal — all 22 pages</option>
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
        <button id="b-pdf" style="flex:1;padding:11px;background:linear-gradient(135deg,var(--green),#15803d);color:#fff;border:none;border-radius:8px;font-weight:700;font-size:13px;cursor:pointer">⬇ Download PDF</button>
      </div>
      <div id="b-doc" style="margin-top:18px;display:none">${doc.html}</div>`;
    $("#b-view").onclick=()=>{ const d=document.getElementById("b-doc"); d.style.display = d.style.display==="none"?"block":"none"; d.scrollIntoView({behavior:"smooth"}); };
    $("#b-pdf").onclick=()=>gtbOpenPrint(p,preset);
  };
}

// ── Startup ──
(async function init(){
  await loadSaved();
  renderTabs("dashboard");
  go("dashboard");
})();

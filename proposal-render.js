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
  return `<div class="pd-letterhead"><img src="/uploads/IMG_3096.jpg" alt="Green Touch Builders" style="height:48px;width:auto;max-width:200px;object-fit:contain;border-radius:6px" onerror="this.style.display='none'"><div class="pd-lh-meta" style="margin-left:12px"><div class="pd-lh-name">Green Touch Builders</div><div class="pd-lh-role">Class A Contractor · VA · DC · MD · 25+ Years</div></div></div>`;
}
function gtbBuildDoc(project, preset, projectTeam){
  const full = preset !== 'quick';
  const pages = GTB.templates.filter(t => full || t.req);
  const no = 'GTB-2026-0' + (Math.floor(Math.random()*40)+53);
  const gc = +(project.budget * 0.09).toFixed(2);
  const total = +(project.budget + gc).toFixed(2);
  const today = new Date().toLocaleDateString('en-US',{year:'numeric',month:'long',day:'numeric'});
  const ctx = { no, gc, total, today, projectTeam };
  const sections = pages.map(t => gtbPageHTML(t, project, ctx)).join('\n');
  const html = `
  <div class="pd-cover">
    <div class="pd-cover-logo"><img src="/uploads/IMG_3096.jpg" alt="Green Touch Builders" style="max-height:100px;max-width:280px;width:auto;height:auto;display:block;margin:0 auto;border-radius:8px" onerror="this.style.display='none'"></div>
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
      var team = ctx.projectTeam && ctx.projectTeam.length ? ctx.projectTeam : GTB.defaultTeam();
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
    case 23: // Executive Summary
      return `<section class="pd-page">${gtbLetterheadHTML()}<h2 class="pd-h">Executive Summary</h2>
        <div class="pd-table" style="margin-bottom:14px"><tbody>
          <tr><td><b>Project</b></td><td>${p.name}</td></tr>
          <tr><td><b>Client</b></td><td>${p.client}</td></tr>
          <tr><td><b>Proposed Cost</b></td><td><b>${gtbMoney(ctx.total)}</b></td></tr>
          <tr><td><b>Delivery Method</b></td><td>${p.type}</td></tr>
          <tr><td><b>Schedule</b></td><td>${totalWeeks} weeks (see Project Schedule, page 16)</td></tr>
        </tbody></table>
        <p>Green Touch Builders is pleased to present this proposal for <b>${p.name}</b>, a ${p.type.toLowerCase()} project for <b>${p.client}</b>. Our team has completed a thorough review of the project requirements and assembled a dedicated team with deep experience in ${p.type.toLowerCase()} delivery across the commercial, financial, and hospitality sectors. This proposal provides a transparent, detailed roadmap from pre-construction through closeout — backed by 25+ years of DMV construction leadership and a track record of on-time, on-budget delivery.</p>
        <p><b>Key Differentiators:</b></p>
        <ul>
          <li><b>Hands-On Ownership:</b> President Graham Morris personally oversees every proposal and pre-construction engagement, ensuring executive accountability from day one.</li>
          <li><b>Proven Value Engineering:</b> Our estimating team averages 12% in documented client savings through rigorous subcontractor outreach and market-true pricing — not padded line items.</li>
          <li><b>Occupied-Environment Expertise:</b> Specialized in phased construction and occupied renovations that protect ongoing business operations with zero disruption to revenue-generating activities.</li>
        </ul>
        <p><b>Schedule Overview:</b> The ${totalWeeks}-week CPM schedule is structured across 7 major phases — Pre-Construction & Mobilization (4 wks), Demolition & Site Preparation (3 wks), Foundations & Structural (6 wks), Building Envelope/Shell (8 wks), MEP Rough-In (10 wks), Interior Finishes (8 wks), and Commissioning & Closeout (4 wks). Weekly progress meetings and daily field reports keep all stakeholders aligned.</p>
        <div class="pd-note" style="margin-top:18px;font-size:12px;color:#0a5c30;font-style:normal"><b>Next Steps:</b> We welcome the opportunity to walk your team through this proposal in person. To schedule a review meeting or discuss any aspect of this submission, please contact Graham Morris at 703.996.9178 or your dedicated pre-construction lead. We are prepared to mobilize within 30 days of authorization.</div></section>`;
    case 24: // Project Understanding
      const scope = (function(){ try{ return GTB.estimating[p.name] || GTB.estimating[p.client]; }catch(e){ return null; } })();
      const scopeSummary = scope ? scope.scopeSummary : `Green Touch Builders has conducted a comprehensive review of the ${p.name} project scope, contract documents, and site conditions. The project involves ${p.type.toLowerCase()} delivery for ${p.client}, encompassing all CSI MasterFormat divisions relevant to the program. Our team has identified the following scope parameters and execution strategies.`;
      const challenges = scope ? scope.challenges : ['Coordination of MEP systems within existing structural constraints','Phased construction sequencing to maintain client operations','Material lead times for specialized finishes and equipment','Utility tie-in coordination with local authorities'];
      const longLead = scope ? scope.longLead : ['Custom millwork and architectural casework (12-16 week lead)','HVAC equipment — air handlers and rooftop units (10-14 week lead)','Electrical switchgear and panelboards (8-12 week lead)','Specialty glazing and storefront systems (8-10 week lead)'];
      return `<section class="pd-page"><h2 class="pd-h">Project Understanding</h2>
        <p><b>Existing Conditions:</b> Our pre-construction team has reviewed the provided drawings, specifications, and site documentation. ${p.type.toLowerCase().indexOf('occupied')>=0 ? 'As an occupied-environment project, we recognize the critical importance of maintaining safe, uninterrupted operations throughout construction. Our phasing and logistics plan prioritizes business continuity while achieving construction milestones.' : 'Site conditions will be verified during the pre-construction walkthrough, with logistics planning addressing access, staging, and trade sequencing.'}</p>
        <p><b>Scope Overview:</b> ${scopeSummary}</p>
        <p><b>Key Challenges Identified:</b></p>
        <ul>${challenges.map(function(c){ return '<li>'+c+'</li>'; }).join('')}</ul>
        <p><b>Long Lead Items to Watch:</b></p>
        <ul>${longLead.map(function(i){ return '<li>'+i+'</li>'; }).join('')}</ul>
        <p class="pd-note">Early release of long-lead procurement packages is recommended to protect the schedule critical path.</p></section>`;
    case 25: // Scope Matrix
      const scopeRows = GTB_CSI.map(function(d){ const amt=+(p.budget*d.pct).toFixed(2); const included=amt>0; return '<tr><td>'+d.code+'</td><td>'+d.name+'</td><td>'+(included?'<b style=\"color:#0a5c30\">Included</b>':'Not in Scope')+'</td><td>'+(included?'Subcontract':'—')+'</td><td class=\"pd-num\">'+gtbMoney(amt)+'</td></tr>'; }).join('');
      return `<section class="pd-page"><h2 class="pd-h">Scope Matrix</h2>
        <p>Below is the complete CSI MasterFormat scope allocation for <b>${p.name}</b>. Divisions with allocated budget are marked <b>Included</b> and represent work managed and coordinated by Green Touch Builders through our qualified subcontractor network.</p>
        <table class="pd-table"><thead><tr><th>CSI Div</th><th>Division Description</th><th>Scope Included</th><th>Delivery</th><th class="pd-num">Budget</th></tr></thead>
        <tbody>${scopeRows}
        <tr class="pd-grand"><td></td><td><b>Total Construction Budget</b></td><td></td><td></td><td class="pd-num"><b>${gtbMoney(p.budget)}</b></td></tr>
        </tbody></table>
        <p class="pd-note">Green Touch self-performs general requirements, site supervision, and rough carpentry. All other divisions are executed by pre-qualified subcontractors under Green Touch management. Final scope confirmed at contract execution.</p></section>`;
    case 26: // Exclusions
      return `<section class="pd-page">${gtbLetterheadHTML()}<h2 class="pd-h">Exclusions</h2>
        <p>The following items are expressly <b>excluded</b> from this proposal unless otherwise noted in the contract documents or specifically added via change order:</p>
        <div style="border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:18px 24px;margin:14px 0">
          <ul style="columns:2;column-gap:30px;margin:0;padding-left:20px">
            <li>Owner-furnished items and equipment</li>
            <li>Permits and municipal fees (owner-obtained)</li>
            <li>Utility connection fees and off-site utility work</li>
            <li>Hazardous material abatement or remediation</li>
            <li>Furniture, fixtures & equipment (FF&E)</li>
            <li>IT/AV equipment and low-voltage infrastructure</li>
            <li>Security systems (unless noted in scope)</li>
            <li>Landscaping and irrigation (unless noted in scope)</li>
            <li>Signage and wayfinding systems</li>
          </ul>
        </div>
        <p class="pd-note">Any work outside the defined scope will be addressed via the formal change order process outlined in Section 31 of this proposal. If you require any excluded items to be added to scope, please notify your Green Touch project lead during the pre-construction phase.</p></section>`;
    case 27: // Assumptions
      return `<section class="pd-page"><h2 class="pd-h">Assumptions</h2>
        <p>This proposal is based on the following assumptions. Any deviation may impact pricing, schedule, or both and will be addressed through the change order process.</p>
        <ol style="margin-left:20px;line-height:1.8;font-size:13px">
          <li><b>Pricing Validity:</b> This proposal is valid for <b>30 days</b> from ${ctx.today}. Pricing beyond this window is subject to market adjustment.</li>
          <li><b>Work Hours:</b> All work is assumed to be performed during <b>normal business hours</b> (Monday–Friday, 7:00 AM – 4:00 PM), unless otherwise specified for phased or occupied work.</li>
          <li><b>Site Access:</b> Owner will provide <b>unrestricted access</b> to the work area during construction hours, including adequate staging and material laydown areas.</li>
          <li><b>Existing Conditions:</b> Existing conditions are as represented in the <b>provided documents</b> and verified during pre-construction site walk. Latent conditions discovered during construction will be addressed per the contract.</li>
          <li><b>Weather:</b> Schedule is based on weather-appropriate sequencing. Weather delays beyond seasonal norms will be addressed through time extension provisions.</li>
          <li><b>Material Availability:</b> Pricing is based on current material lead times. Extended lead times or supply chain disruptions may require early procurement authorization to protect the schedule.</li>
          <li><b>Owner Decisions:</b> Timely owner decisions on submittals, finishes, and change orders are assumed to occur within <b>5 business days</b> of submission to maintain schedule.</li>
          <li><b>Utilities:</b> Existing utility services are assumed adequate for construction and final building operation. Temporary power and water are owner-provided unless otherwise noted.</li>
        </ol></section>`;
    case 28: // Safety Program
      return `<section class="pd-page"><h2 class="pd-h">Safety Program</h2>
        <p>Green Touch Builders maintains a rigorous safety program led by General Superintendent <b>Paul Rhodes</b>, a Master Electrician and OSHA 500 Authorized Trainer with 27 years of field leadership. Safety is not a compliance checkbox — it is a core operational value embedded in every project from pre-construction through closeout.</p>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:14px 0">
          <div style="border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:14px"><b>OSHA Compliance</b><br><span style="font-size:12px">All supervisors hold OSHA 30-Hour certification. Site-specific safety plans meet or exceed OSHA 1926 standards. Paul Rhodes (OSHA 500 Trainer) conducts mandatory safety orientations for every worker before site access.</span></div>
          <div style="border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:14px"><b>Site-Specific Safety Plan</b><br><span style="font-size:12px">A comprehensive safety plan is developed for each project during pre-construction, addressing site-specific hazards, emergency procedures, evacuation routes, and muster points.</span></div>
          <div style="border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:14px"><b>Daily Safety Inspections</b><br><span style="font-size:12px">Superintendents conduct documented daily safety walks. Findings are logged, photographed, and corrected same-day. Weekly summary reports are shared with the project team.</span></div>
          <div style="border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:14px"><b>Weekly Toolbox Talks</b><br><span style="font-size:12px">Trade-specific safety topics are delivered weekly to all on-site personnel. Attendance is documented and filed. Topics rotate to cover fall protection, electrical safety, LOTO, confined space, and more.</span></div>
          <div style="border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:14px"><b>Subcontractor Pre-Qualification</b><br><span style="font-size:12px">Every subcontractor is pre-qualified for safety performance. We verify EMR ratings, OSHA citation history, and written safety programs before mobilization.</span></div>
          <div style="border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:14px"><b>Incident Reporting</b><br><span style="font-size:12px">All incidents — including near-misses — are reported within 2 hours to the General Superintendent. Root-cause analysis is completed within 48 hours. Corrective actions are implemented and tracked to closure.</span></div>
        </div>
        <table class="pd-table"><thead><tr><th>Safety Metric</th><th class="pd-num">Green Touch Target</th><th class="pd-num">Industry Average</th></tr></thead>
        <tbody><tr><td>EMR (Experience Modifier Rate)</td><td class="pd-num">0.80 or below</td><td class="pd-num">1.00</td></tr>
        <tr><td>TRIR (Total Recordable Incident Rate)</td><td class="pd-num">0.0</td><td class="pd-num">3.1</td></tr>
        <tr><td>Lost Time Incident Rate</td><td class="pd-num">0.0</td><td class="pd-num">1.4</td></tr></tbody></table>
        <p class="pd-note">Green Touch Builders is committed to a zero-incident jobsite. Every worker has stop-work authority for unsafe conditions — no exceptions, no retaliation.</p></section>`;
    case 29: // Quality Control Plan
      return `<section class="pd-page"><h2 class="pd-h">Quality Control Plan</h2>
        <p>Quality at Green Touch Builders is managed through a structured, milestone-driven QC program that spans the entire project lifecycle — from pre-construction document review through final warranty closeout. Our general superintendent and project management team share accountability for QC outcomes.</p>
        <ol class="pd-steps">
          <li><b>Pre-Construction Quality Review</b> — Constructability analysis of drawings and specifications to identify conflicts, missing details, and quality risks before a dollar is committed. Submittal register and inspection test plan (ITP) are established.</li>
          <li><b>Material Submittal Review</b> — All materials and products are reviewed against specifications before procurement. Submittals are logged, tracked, and approved by the design team per the submittal schedule. Non-conforming materials are rejected at the gate.</li>
          <li><b>In-Progress Inspections</b> — QC hold points are established at each major milestone: foundations pre-pour, structural steel erection, MEP rough-in (pre-cover), envelope water-tightness, and finishes. Inspections are documented with photos and filed in the project record.</li>
          <li><b>Punch List Management</b> — A zero-punch-target approach: deficiencies are identified and corrected in real time during construction, not accumulated for the end. Formal punch list walk is conducted at substantial completion with owner, architect, and GC. All items tracked to closure within 10 business days.</li>
          <li><b>Final Walkthrough & Closeout</b> — Joint walkthrough with owner and design team. Closeout documentation package delivered including as-builts, warranties, O&M manuals, attic stock, and training schedules.</li>
          <li><b>Warranty Follow-Up</b> — Green Touch schedules an 11-month warranty walkthrough to identify and correct any warranty items before the 12-month expiration. A dedicated warranty contact is assigned to every project.</li>
        </ol>
        <p class="pd-note">Green Touch Builders stands behind every project. Our post-occupancy follow-up program ensures your facility performs as designed long after turnover.</p></section>`;
    case 30: // Communication Plan
      return `<section class="pd-page"><h2 class="pd-h">Communication Plan</h2>
        <p>Clear, proactive communication is the foundation of successful project delivery. Green Touch Builders establishes a structured communication protocol at project kickoff to ensure every stakeholder has the right information at the right time.</p>
        <table class="pd-table"><thead><tr><th>Communication Channel</th><th>Frequency</th><th>Audience</th><th>Description</th></tr></thead>
        <tbody>
          <tr><td><b>Progress Meetings</b></td><td>Weekly</td><td>Owner + PM + Superintendent</td><td>On-site or virtual meetings covering schedule, budget, RFIs, submittals, change orders, and upcoming milestones. Minutes distributed within 24 hours.</td></tr>
          <tr><td><b>Daily Field Reports</b></td><td>Daily</td><td>Owner Dashboard</td><td>Work completed, manpower on site, weather conditions, safety observations, and progress photos uploaded to the owner-accessible project dashboard by 5:00 PM.</td></tr>
          <tr><td><b>RFI Response</b></td><td>Within 2 Business Days</td><td>Design Team → Contractor</td><td>Requests for Information are logged, tracked, and responded to within 2 business days. Urgent field RFIs are escalated same-day.</td></tr>
          <tr><td><b>Change Order Communication</b></td><td>Before Execution</td><td>Owner + PM</td><td>No change order work proceeds without a written proposal, cost/schedule impact analysis, and signed client approval. Verbal direction is documented and confirmed in writing.</td></tr>
          <tr><td><b>Emergency Contact</b></td><td>24/7</td><td>Owner → Project Team</td><td>Dedicated emergency hotline staffed 24/7. Response within 30 minutes for urgent site issues. Escalation protocol to General Superintendent and President.</td></tr>
          <tr><td><b>Monthly Invoicing</b></td><td>Monthly</td><td>Owner + Accounting</td><td>AIA G702/703 pay applications submitted by the 25th of each month with complete backup documentation. Payment terms: net 30.</td></tr>
        </tbody></table>
        <p class="pd-note">Your primary point of contact is the <b>Project Manager</b> assigned to this project. For billing inquiries, contact Accounting. For schedule and field coordination, contact the <b>Superintendent</b>. All formal correspondence is copied to the project file.</p></section>`;
    case 31: // Change Order Process
      return `<section class="pd-page"><h2 class="pd-h">Change Order Process</h2>
        <p>Green Touch Builders manages change orders through a transparent, documented process designed to protect the client\'s budget and schedule. Every change — whether owner-directed, design-driven, or field-discovered — follows the same disciplined workflow.</p>
        <div style="display:flex;gap:12px;margin:16px 0;flex-wrap:wrap">
          <div style="flex:1;min-width:200px;border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:16px;text-align:center"><div style="font-size:28px;font-weight:800;color:#0a5c30;margin-bottom:6px">1</div><b>Request</b><br><span style="font-size:12px">Client or design team identifies a change. Request is submitted in writing via email or the project dashboard.</span></div>
          <div style="flex:1;min-width:200px;border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:16px;text-align:center"><div style="font-size:28px;font-weight:800;color:#0a5c30;margin-bottom:6px">2</div><b>Evaluate</b><br><span style="font-size:12px">PM evaluates cost and schedule impact. Estimator prices the change within 3 business days. Subcontractor input obtained if trade-specific.</span></div>
          <div style="flex:1;min-width:200px;border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:16px;text-align:center"><div style="font-size:28px;font-weight:800;color:#0a5c30;margin-bottom:6px">3</div><b>Propose</b><br><span style="font-size:12px">Written Change Order Proposal (COP) provided to client with detailed cost breakdown and schedule impact. No work proceeds without this document.</span></div>
          <div style="flex:1;min-width:200px;border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:16px;text-align:center"><div style="font-size:28px;font-weight:800;color:#0a5c30;margin-bottom:6px">4</div><b>Approve</b><br><span style="font-size:12px">Client reviews and signs the COP. Verbal approvals are not accepted — signed authorization is required before any change order work begins.</span></div>
          <div style="flex:1;min-width:200px;border:1px solid #bfe9cf;background:#eafaf0;border-radius:8px;padding:16px;text-align:center"><div style="font-size:28px;font-weight:800;color:#0a5c30;margin-bottom:6px">5</div><b>Execute & Track</b><br><span style="font-size:12px">Change is executed per approved scope. All COs are logged, numbered, and tracked against the contract budget. Closeout includes a complete change order log.</span></div>
        </div>
        <p><b>Key Rules:</b></p>
        <ul style="margin-left:20px;line-height:1.8">
          <li>No verbal change orders accepted — all changes require written documentation and signed approval.</li>
          <li>Change order proposals delivered within <b>3 business days</b> of request.</li>
          <li>No change order work begins without signed client authorization.</li>
          <li>All change orders are logged in a numbered CO register and tracked against the contract sum.</li>
          <li>Time-and-material (T&M) work is pre-authorized with a not-to-exceed limit and tracked daily.</li>
        </ul>
        <p class="pd-note">This process protects both parties by ensuring every scope change is documented, priced, and approved before execution — eliminating surprises at closeout.</p></section>`;
    case 32: // Warranty / Terms
      return `<section class="pd-page">${gtbLetterheadHTML()}<h2 class="pd-h">Warranty & Terms</h2>
        <table class="pd-table"><thead><tr><th>Provision</th><th>Detail</th></tr></thead>
        <tbody>
          <tr><td><b>Workmanship Warranty</b></td><td>1-year workmanship warranty on all Green Touch-performed and subcontractor work. Warranty period begins at substantial completion. An 11-month warranty walkthrough is scheduled proactively to address any items before expiration.</td></tr>
          <tr><td><b>Manufacturer Warranties</b></td><td>All manufacturer warranties (roofing, equipment, finishes, etc.) are passed through to the owner at closeout. Warranty durations vary by product; a complete warranty matrix is included in the closeout package.</td></tr>
          <tr><td><b>Payment Terms</b></td><td>Monthly progress payments via AIA G702 Application & G703 Continuation Sheet. Payment due net 30 days from owner receipt of approved pay application. Retainage: 5% until substantial completion, reduced to 2% thereafter.</td></tr>
          <tr><td><b>Insurance</b></td><td>Commercial General Liability: $2,000,000 per occurrence / $4,000,000 aggregate. Automobile Liability: $1,000,000. Workers Compensation: Statutory limits. Umbrella/Excess Liability: $5,000,000. ${p.client} will be named as additional insured upon award.</td></tr>
          <tr><td><b>Dispute Resolution</b></td><td>Any dispute arising from this agreement shall first be submitted to non-binding mediation. If mediation does not resolve the dispute within 60 days, the parties shall proceed to binding arbitration in accordance with the Construction Industry Arbitration Rules of the American Arbitration Association.</td></tr>
          <tr><td><b>Governing Law</b></td><td>This proposal and any resulting contract shall be governed by and construed in accordance with the laws of the <b>Commonwealth of Virginia</b>. Venue for any proceedings shall be Fairfax County, Virginia.</td></tr>
          <tr><td><b>Contract Documents</b></td><td>The contract documents consist of this proposal, the AIA A101/A201 General Conditions (or equivalent), the project drawings and specifications, and any addenda issued prior to contract execution. In case of conflict, the more stringent requirement shall govern.</td></tr>
        </tbody></table>
        <p class="pd-note">This proposal, when accepted and executed, constitutes a binding agreement between ${p.client} and ${C.name} for the scope and terms described herein. Proposal No. ${ctx.no}, dated ${ctx.today}.</p></section>`;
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

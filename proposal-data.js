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
  {n:23,page:"Executive Summary",cat:"Front Matter",desc:"Project overview, differentiators, schedule, and call-to-action",req:true},
  {n:3,page:"Table of Contents",cat:"Front Matter",req:true},
  {n:4,page:"Cover Letter",cat:"Front Matter",req:true},
  {n:5,page:"Company Overview",cat:"Company",req:true},
  {n:2,page:"Team Photo",cat:"Front Matter",req:false},
  {n:6,page:"Organizational Chart",cat:"Team",req:false},
  {n:22,page:"Your GreenTouch Team",cat:"Team",req:true},
  {n:10,page:"Team Bios",cat:"Team",req:true},
  {n:24,page:"Project Understanding",cat:"Approach",desc:"Existing conditions, scope overview, challenges, and long lead items",req:true},
  {n:7,page:"Low Risk Approach",cat:"Approach",req:true},
  {n:8,page:"Technical Competence",cat:"Approach",req:true},
  {n:9,page:"Pre-Construction Approach",cat:"Approach",req:true},
  {n:25,page:"Scope Matrix",cat:"Budget",desc:"CSI MasterFormat divisions with scope inclusion and budget allocation",req:true},
  {n:14,page:"Proposal Letter",cat:"Budget",req:true},
  {n:15,page:"Budget / Estimate",cat:"Budget",req:true},
  {n:16,page:"Project Schedule",cat:"Budget",req:false},
  {n:17,page:"General Conditions",cat:"Legal",req:true},
  {n:28,page:"Safety Program",cat:"Execution",desc:"OSHA compliance, site safety plan, inspections, toolbox talks, and EMR/TRIR targets",req:true},
  {n:29,page:"Quality Control Plan",cat:"Execution",desc:"Pre-con review, submittal review, inspections, punch list, and warranty follow-up",req:true},
  {n:30,page:"Communication Plan",cat:"Execution",desc:"Weekly meetings, daily reports, RFI response, emergency contact, and monthly invoicing",req:true},
  {n:31,page:"Change Order Process",cat:"Legal",desc:"Written proposals, 3-day evaluation, client approval requirement, and CO tracking",req:true},
  {n:26,page:"Exclusions",cat:"Legal",desc:"Standard scope exclusions: owner-furnished items, permits, utilities, FF&E, and more",req:true},
  {n:27,page:"Assumptions",cat:"Legal",desc:"Pricing validity, work hours, site access, weather, and material availability assumptions",req:true},
  {n:18,page:"Contract Summary",cat:"Legal",req:true},
  {n:32,page:"Warranty & Terms",cat:"Legal",desc:"Workmanship warranty, payment terms, insurance, dispute resolution, and governing law",req:true},
  {n:11,page:"Client List",cat:"Company",req:false},
  {n:12,page:"Project Experience Portfolio",cat:"Experience",req:true},
  {n:13,page:"References",cat:"Experience",req:false},
  {n:19,page:"Qualified Subcontractors",cat:"Forms",req:false},
  {n:20,page:"Certificate of Insurance",cat:"Forms",req:true},
  {n:21,page:"Acceptance & Signature",cat:"Forms",req:true}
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

// ── CSI MasterFormat Divisions (01–33) ──
GTB.csiDivisions = [
  {id:"general-requirements", number:"01", name:"General Requirements", quantities:["submittals","meetings","QC","closeout"]},
  {id:"existing-conditions", number:"02", name:"Existing Conditions", quantities:["demolition","abatement","site clearing"]},
  {id:"concrete", number:"03", name:"Concrete", quantities:["footings","slabs","walls","columns","flatwork - cubic yards","rebar - tons"]},
  {id:"masonry", number:"04", name:"Masonry", quantities:["block","brick","stone - sqft","units"]},
  {id:"metals", number:"05", name:"Metals", quantities:["steel beams","columns","decking","railings - tons","sqft"]},
  {id:"wood-plastics", number:"06", name:"Wood/Plastics", quantities:["framing lumber","studs","trusses","millwork - board feet","linear feet"]},
  {id:"thermal-moisture", number:"07", name:"Thermal/Moisture", quantities:["insulation","roofing","waterproofing","siding - sqft","squares"]},
  {id:"doors-windows-glazing", number:"08", name:"Doors/Windows/Glazing", quantities:["doors","frames","windows","hardware - units"]},
  {id:"finishes", number:"09", name:"Finishes", quantities:["drywall","paint","flooring","ceilings","wall coverings - sqft"]},
  {id:"specialties", number:"10", name:"Specialties", quantities:["signage","toilet partitions","lockers","chalkboards - units"]},
  {id:"equipment", number:"11", name:"Equipment", quantities:["kitchen","lab","laundry","vending - units"]},
  {id:"furnishings", number:"12", name:"Furnishings", quantities:["casework","furniture","blinds","art - units","sqft"]},
  {id:"special-construction", number:"13", name:"Special Construction", quantities:["clean rooms","sound studios","pre-engineered - units","sqft"]},
  {id:"conveying", number:"14", name:"Conveying", quantities:["elevators","escalators","lifts - units"]},
  {id:"fire-suppression", number:"21", name:"Fire Suppression", quantities:["sprinklers","fire pumps - sqft","units"]},
  {id:"plumbing", number:"22", name:"Plumbing", quantities:["fixtures","pipe","valves","drains - units","linear feet"]},
  {id:"hvac", number:"23", name:"HVAC", quantities:["air handlers","ductwork","controls","exhaust - units","linear feet","sqft"]},
  {id:"electrical", number:"26", name:"Electrical", quantities:["panelboards","wire","conduit","fixtures","devices - units","linear feet"]},
  {id:"communications", number:"27", name:"Communications", quantities:["data","voice","video","access control - units","linear feet"]},
  {id:"electronic-security", number:"28", name:"Electronic Security", quantities:["access control","CCTV","intrusion","intercom - units"]},
  {id:"earthwork", number:"31", name:"Earthwork", quantities:["excavation","fill","grading","compaction - cubic yards","sqft"]},
  {id:"exterior-improvements", number:"32", name:"Exterior Improvements", quantities:["paving","curbs","sidewalks","landscaping","irrigation - sqft","linear feet","units"]},
  {id:"utilities", number:"33", name:"Utilities", quantities:["water","sewer","gas","electric service - linear feet"]}
];

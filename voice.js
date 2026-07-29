// ===== GREEN TOUCH — PREMIUM VOICE COMMAND LAYER =====
// STT: Browser Web Speech API (free, on-device recognition)
// TTS: ElevenLabs API (premium, natural voice) with browser fallback
// NLU: Factory API /api/chat (OpenRouter/Gemini) for natural language understanding
// Zero install. Works on any phone or laptop. Press mic → speak → premium voice responds.

const VT = {};
VT.listening = false;
VT.recognition = null;
VT.supported = ('webkitSpeechRecognition' in window) || ('SpeechRecognition' in window);
VT.elevenVoiceId = 'goT3UYdM9bhm0n2lmKQx'; // Green Touch voice
VT.elevenApiKey = ''; // fetched from server

// ── Init ──
function voiceInit(){
  if(!VT.supported){
    console.log('[Voice] Speech recognition not supported');
    return;
  }
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  VT.recognition = new SR();
  VT.recognition.continuous = false;
  VT.recognition.interimResults = true;
  VT.recognition.lang = 'en-US';
  
  VT.recognition.onresult = (e) => {
    const last = e.results.length - 1;
    const text = e.results[last][0].transcript;
    const isFinal = e.results[last].isFinal;
    const display = document.getElementById('vt-text');
    if(display) display.textContent = text;
    if(isFinal) VT.processCommand(text);
  };
  
  VT.recognition.onend = () => { VT.listening = false; voiceUpdateButton(); };
  VT.recognition.onerror = (e) => {
    VT.listening = false; voiceUpdateButton();
    if(e.error !== 'no-speech' && e.error !== 'aborted') voiceSpeak("Sorry, I didn't catch that.");
  };
  
  voiceCreateButton();
  console.log('[Voice] Ready — ElevenLabs TTS + OpenRouter NLU');
}

// ── Floating Mic Button + Overlay ──
function voiceCreateButton(){
  const btn = document.createElement('div');
  btn.id = 'vt-mic';
  btn.style.cssText = `position:fixed;bottom:80px;right:24px;width:64px;height:64px;border-radius:50%;background:linear-gradient(135deg,#22c55e,#15803d);color:#fff;display:flex;align-items:center;justify-content:center;font-size:28px;cursor:pointer;z-index:99999;box-shadow:0 8px 32px rgba(34,197,94,0.4);transition:all 0.2s;user-select:none;border:3px solid rgba(255,255,255,0.15)`;
  btn.innerHTML = '🎤';
  btn.title = 'Voice Commands — Click or Ctrl+Space';
  btn.onclick = voiceToggle;
  document.body.appendChild(btn);
  
  const overlay = document.createElement('div');
  overlay.id = 'vt-overlay';
  overlay.style.cssText = `position:fixed;bottom:150px;right:24px;left:24px;max-width:500px;background:rgba(10,14,23,0.95);border:1px solid rgba(34,197,94,0.3);border-radius:16px;padding:16px 20px;z-index:99998;display:none;backdrop-filter:blur(12px);box-shadow:0 8px 32px rgba(0,0,0,0.5)`;
  overlay.innerHTML = `<div style="display:flex;align-items:center;gap:10px;margin-bottom:8px"><div style="width:10px;height:10px;border-radius:50%;background:#22c55e;animation:vt-pulse 1s infinite"></div><span style="font-size:13px;font-weight:700;color:#22c55e;font-family:Inter,sans-serif">LISTENING...</span></div><div id="vt-text" style="font-size:16px;color:#e8e8ed;font-family:Inter,sans-serif;min-height:24px"></div><div id="vt-hint" style="font-size:11px;color:#8b93a7;margin-top:8px;font-family:Inter,sans-serif">Try: "show projects" · "generate proposal" · "what's the budget at Peterson?"</div>`;
  document.body.appendChild(overlay);
  
  const style = document.createElement('style');
  style.textContent = `@keyframes vt-pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:0.5;transform:scale(1.3)}}@keyframes vt-glow{0%,100%{box-shadow:0 8px 32px rgba(34,197,94,0.4)}50%{box-shadow:0 8px 48px rgba(34,197,94,0.8)}}#vt-mic.listening{background:linear-gradient(135deg,#ef4444,#b91c1c);animation:vt-glow 1s infinite;transform:scale(1.1)}#vt-mic.thinking{background:linear-gradient(135deg,#3b82f6,#1d4ed8);animation:vt-glow 1.5s infinite}`;
  document.head.appendChild(style);
  
  document.addEventListener('keydown', (e) => {
    if(e.ctrlKey && e.code === 'Space'){ e.preventDefault(); voiceToggle(); }
  });
}

// ── Toggle ──
function voiceToggle(){
  if(!VT.supported){ alert('Voice not supported. Try Chrome or Safari.'); return; }
  if(VT.listening){ VT.recognition.stop(); VT.listening = false; }
  else {
    try { VT.recognition.start(); VT.listening = true;
      const o = document.getElementById('vt-overlay'); if(o) o.style.display = 'block';
      const t = document.getElementById('vt-text'); if(t) t.textContent = '';
    } catch(e){ try{VT.recognition.stop();setTimeout(()=>VT.recognition.start(),200);}catch(e2){} }
  }
  voiceUpdateButton();
}

function voiceUpdateButton(){
  const btn = document.getElementById('vt-mic');
  const overlay = document.getElementById('vt-overlay');
  if(!btn) return;
  if(VT.listening){ btn.classList.add('listening'); btn.innerHTML='⏹'; btn.classList.remove('thinking'); if(overlay) overlay.style.display='block'; }
  else { btn.classList.remove('listening'); btn.innerHTML='🎤'; btn.classList.remove('thinking'); setTimeout(()=>{if(overlay&&!VT.listening)overlay.style.display='none';},3000); }
}

// ── Premium TTS: ElevenLabs ──
async function voiceSpeak(text){
  // Show thinking state
  const btn = document.getElementById('vt-mic');
  
  // Try ElevenLabs first (premium voice)
  try {
    const r = await fetch('/api/voice/tts', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({text: text})
    });
    if(r.ok){
      const blob = await r.blob();
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audio.play();
      return;
    }
  } catch(e) { /* fall through to browser TTS */ }
  
  // Fallback: Browser Speech Synthesis
  if('speechSynthesis' in window){
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.rate = 1.1; u.pitch = 1.0; u.volume = 0.8;
    window.speechSynthesis.speak(u);
  }
}

// ── NLU: Send to factory AI for natural language understanding ──
async function voiceAICommand(text){
  const btn = document.getElementById('vt-mic');
  if(btn) btn.classList.add('thinking');
  const hint = document.getElementById('vt-hint');
  if(hint) hint.textContent = '🤖 Processing with AI...';
  
  try {
    const r = await fetch('/api/voice/command', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({text: text, context: voiceGetContext()})
    });
    const d = await r.json();
    if(btn) btn.classList.remove('thinking');
    
    if(d.action === 'navigate'){
      voiceNavigate(d.target);
      voiceSpeak(d.spoken || 'Done');
    } else if(d.action === 'info'){
      voiceSpeak(d.spoken || d.text || 'I found that information.');
    } else if(d.action === 'execute'){
      if(d.js_eval) try { eval(d.js_eval); } catch(e){}
      voiceSpeak(d.spoken || 'Command executed');
    } else {
      voiceSpeak(d.spoken || "I didn't understand that. Try saying 'show projects' or 'how to add a client'.");
    }
    
    if(hint) hint.textContent = d.hint || 'Try: "show projects" · "generate proposal" · "how to"';
  } catch(e){
    if(btn) btn.classList.remove('thinking');
    // Fallback to local command parsing
    VT.localCommand(text);
  }
}

// ── Context for AI ──
function voiceGetContext(){
  const activeTab = document.querySelector('.tab.active');
  const activeTabId = activeTab ? activeTab.dataset.t : 'dashboard';
  const projects = (typeof GTB !== 'undefined' && GTB.projects) ? GTB.projects.map(p=>p.name) : [];
  const isPortal = (typeof PORTAL !== 'undefined' && PORTAL.token);
  return {
    page: isPortal ? 'portal' : 'proposal-engine',
    active_tab: activeTabId,
    role: isPortal ? (PORTAL.role || 'client') : 'admin',
    projects: projects,
    portal_role: isPortal ? (PORTAL.roleId || '') : ''
  };
}

// ── Navigate ──
function voiceNavigate(tab){
  if(typeof go === 'function') go(tab);
  else if(typeof goPortal === 'function') goPortal(tab);
}

// ── Main command processor ──
VT.processCommand = function(text){
  const cmd = text.toLowerCase().trim();
  
  // Fast local commands (no AI needed — instant response)
  const fastNav = {
    'projects': ['show projects','go to projects','open projects','view projects','list projects'],
    'proposals': ['show proposals','go to proposals','open proposals','view proposals'],
    'workspaces': ['show workspaces','go to workspaces','open workspaces','show workspace'],
    'dashboard': ['show dashboard','go to dashboard','open dashboard','go home','home'],
    'team': ['show team','go to team','view team','show our team'],
    'experience': ['show experience','go to experience','view experience'],
    'templates': ['show templates','go to templates','template pages'],
    'howto': ['how to','help me','guide','instructions','how do i','tutorial'],
    'builder': ['new proposal','build a proposal','create proposal','generate proposal','make a proposal','build proposal'],
    'messages': ['send message','message team','contact team','show messages','open messages'],
    'decisions': ['show decisions','pending decisions','approve','review decisions','show decision'],
    'photos': ['show photos','site photos','project photos','view photos'],
    'docs': ['show documents','project docs','show files','view documents']
  };
  
  for(const [tab, phrases] of Object.entries(fastNav)){
    if(phrases.some(p => cmd.includes(p))){
      voiceNavigate(tab);
      const speakText = phrases[0].replace('show ','Showing ').replace('go to ','Opening ').replace('open ','Opening ');
      voiceSpeak(speakText);
      return;
    }
  }
  
  // Fast actions (no AI)
  if(match(cmd, ['edit mode','turn on edit','enable editing','start editing']) && typeof GTB !== 'undefined'){
    GTB.editMode = true; voiceSpeak('Edit mode on. You can now edit any field.'); return;
  }
  if(match(cmd, ['done editing','stop editing','exit edit','turn off edit']) && typeof GTB !== 'undefined'){
    GTB.editMode = false; voiceSpeak('Edit mode off.'); return;
  }
  if(match(cmd, ['save','save changes','save data']) && typeof saveFromView !== 'undefined'){
    const a = document.querySelector('.tab.active'); if(a){ saveFromView(a.dataset.t); voiceSpeak('Changes saved.'); } return;
  }
  if(match(cmd, ['help','what can you do','commands'])){
    voiceSpeak('I can navigate the platform, generate proposals, and answer questions. Try saying: show projects, generate proposal, what is the budget at Peterson, or how to add a client.'); return;
  }
  
  // Everything else → AI-powered NLU (slower but handles natural language)
  voiceAICommand(text);
};

// Fallback local parser if AI is unavailable
VT.localCommand = function(text){
  voiceSpeak("I didn't understand that. Try: show projects, generate proposal, or how to add a client.");
};

// ── Helper ──
function match(text, keywords){ return keywords.some(k => text.includes(k)); }

// ── Start ──
if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', voiceInit);
else voiceInit();

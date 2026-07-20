// Shared module: AGENT_TEMPLATES + audit scoring logic
// Used by Netlify Functions. Stateless — loads templates from templates.json.

const fs = require('fs');
const path = require('path');

function loadTemplates() {
  try {
    const p = path.join(__dirname, 'templates.json');
    return JSON.parse(fs.readFileSync(p, 'utf8'));
  } catch (e) {
    return [];
  }
}

const TEMPLATES = loadTemplates();

// Audit: score templates by industry + needs -> matched stack
function runAudit(industry, needs) {
  industry = (industry || '').toLowerCase().trim();
  if (typeof needs === 'string') needs = [needs];
  needs = (needs || []).map(n => n.toLowerCase());

  const scored = [];
  for (const t of TEMPLATES) {
    let score = 0;
    if (industry && (t.industries || []).some(i => i.toLowerCase() === industry)) score += 3;
    for (const n of needs) {
      const cat = (t.category || '').toLowerCase();
      const role = (t.role || '').toLowerCase();
      const actions = (t.actions || []).join(' ').toLowerCase();
      if (cat.includes(n) || role.includes(n) || actions.includes(n)) score += 2;
    }
    score += 1; // base relevance
    if (score > 0) scored.push([score, t]);
  }

  scored.sort((a, b) => b[0] - a[0]);
  const matches = scored.slice(0, 6).map(([s, t]) => ({
    id: t.id, name: t.name, emoji: t.emoji, price: t.price,
    category: t.category, pitch: t.pitch || '', role: t.role || '',
    industries: t.industries || []
  }));

  const total = matches.reduce((a, m) => a + (m.price || 0), 0);
  return {
    success: true,
    industry: industry || 'general',
    matches,
    agent_count: matches.length,
    monthly_total: total,
    audit_score: Math.min(100, needs.length * 20 + (industry ? 30 : 0))
  };
}

module.exports = { TEMPLATES, runAudit };

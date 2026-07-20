const { TEMPLATES, runAudit } = require('./shared.js');

exports.handler = async (event, context) => {
  const headers = { 'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json' };
  if (event.httpMethod === 'OPTIONS') return { statusCode: 200, headers, body: '' };

  // Path like /api/templates or /api/audit
  const p = (event.path || '').replace(/^\/api\//, '').replace(/^\.netlify\/functions\/api\/?/, '');
  const route = p.split('?')[0];

  try {
    if (route === 'templates' || route === 'agents') {
      if (event.httpMethod !== 'GET') return m405(headers);
      return ok(headers, { templates: TEMPLATES });
    }

    if (route === 'audit') {
      if (event.httpMethod !== 'POST') return m405(headers);
      let body = {};
      try { body = JSON.parse(event.body || '{}'); } catch (e) {}
      return ok(headers, runAudit(body.industry, body.needs));
    }

    if (route === 'health' || route === '') {
      return ok(headers, { status: 'online', service: 'agentforce-netlify', templates: TEMPLATES.length });
    }

    // Routes not handled statically -> proxy to Hostinger Factory (murvis.fun)
    // Netlify will 404 here; configure netlify.toml to proxy these to murvis.fun
    return { statusCode: 404, headers, body: JSON.stringify({ error: 'not found on netlify edge', route }) };
  } catch (e) {
    return { statusCode: 500, headers, body: JSON.stringify({ error: e.message }) };
  }
};

function ok(headers, body) { return { statusCode: 200, headers, body: JSON.stringify(body) }; }
function m405(headers) { return { statusCode: 405, headers, body: JSON.stringify({ error: 'method not allowed' }) }; }

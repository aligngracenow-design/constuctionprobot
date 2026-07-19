-- ============================================================
-- AgentForce.work — Supabase Database Schema
-- The AI Staffing Agency: Hire, Manage, and Deploy AI Agents
-- ============================================================

-- ── Organizations (companies that hire agents) ──
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    industry TEXT,
    company_size TEXT,
    annual_revenue TEXT,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- ── Users (organization members) ──
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    email TEXT UNIQUE NOT NULL,
    full_name TEXT,
    role TEXT DEFAULT 'member', -- owner, admin, member
    telegram_id TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ── Audits (AI readiness assessments) ──
CREATE TABLE audits (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    status TEXT DEFAULT 'in_progress', -- in_progress, completed, archived
    answers JSONB DEFAULT '{}',       -- Full audit question responses
    scores JSONB DEFAULT '{}',        -- { tech: 45, ops: 60, client: 35, overall: 47 }
    tier TEXT,                        -- ai_pioneer, ready_to_scale, digital_awakening, green_field
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ── Agent Catalog (available AI agent types) ──
CREATE TABLE agent_catalog (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,                 -- "Project Command Center"
    slug TEXT UNIQUE NOT NULL,          -- "project-command-center"
    department TEXT NOT NULL,           -- engineering, operations, marketing, finance, design
    description TEXT,
    icon TEXT DEFAULT '🤖',
    skills JSONB DEFAULT '[]',         -- Hermes skill names to load
    base_cost_monthly INTEGER DEFAULT 200,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ── Deployed Agents (actual running agents for an org) ──
CREATE TABLE deployed_agents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    audit_id UUID REFERENCES audits(id),
    catalog_id UUID REFERENCES agent_catalog(id),
    name TEXT NOT NULL,                -- Custom name: "Sarah's Scheduler"
    hermes_profile TEXT,               -- Hermes profile name for this agent
    telegram_bot_token TEXT,           -- Telegram bot token
    telegram_bot_username TEXT,        -- @GreenTouchAgent
    status TEXT DEFAULT 'provisioning', -- provisioning, active, paused, terminated
    config JSONB DEFAULT '{}',         -- Custom config overrides
    metrics JSONB DEFAULT '{}',        -- { tasks_completed: 0, uptime_hours: 0 }
    last_heartbeat TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- ── Tasks (work dispatched to agents) ──
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id UUID REFERENCES deployed_agents(id) ON DELETE CASCADE,
    org_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'queued',       -- queued, in_progress, completed, failed
    priority TEXT DEFAULT 'medium',     -- low, medium, high, critical
    result JSONB,                       -- Agent output / deliverables
    scheduled_for TIMESTAMPTZ,
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ── Task Logs (agent activity feed) ──
CREATE TABLE task_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
    agent_id UUID REFERENCES deployed_agents(id) ON DELETE CASCADE,
    level TEXT DEFAULT 'info',         -- info, warn, error, success
    message TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ── Agent Marketplace Orders ──
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    audit_id UUID REFERENCES audits(id),
    status TEXT DEFAULT 'pending',     -- pending, fulfilled, cancelled
    total_monthly INTEGER DEFAULT 0,
    stripe_session_id TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE order_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
    catalog_id UUID REFERENCES agent_catalog(id),
    quantity INTEGER DEFAULT 1,
    monthly_cost INTEGER DEFAULT 0
);

-- ── Indexes ──
CREATE INDEX idx_audits_org ON audits(org_id);
CREATE INDEX idx_deployed_agents_org ON deployed_agents(org_id);
CREATE INDEX idx_deployed_agents_status ON deployed_agents(status);
CREATE INDEX idx_tasks_agent ON tasks(agent_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_task_logs_task ON task_logs(task_id);

-- ── Seed: Agent Catalog ──
INSERT INTO agent_catalog (name, slug, department, description, icon, skills, base_cost_monthly) VALUES
('Project Command Center', 'project-command-center', 'operations',
 'Centralized project hub: task tracking, crew coordination, deadline alerts, and automated daily reports.',
 '🏗️', '["telegram-bot-mvp", "notion", "google-workspace"]', 300),

('Client Experience Agent', 'client-experience-agent', 'operations',
 'Automated client updates, photo sharing, milestone celebrations, review requests, and referral follow-ups.',
 '🤝', '["telegram-bot-mvp", "email", "xurl"]', 200),

('Smart Estimator', 'smart-estimator', 'operations',
 'AI-assisted takeoffs and estimates. Upload plans → get material quantities and cost estimates in minutes.',
 '📐', '["ocr-and-documents", "jupyter-live-kernel"]', 400),

('Dispatch & Scheduling Agent', 'dispatch-scheduling', 'operations',
 'Intelligent crew scheduling, subcontractor coordination, and real-time dispatch management.',
 '📋', '["telegram-bot-mvp", "google-workspace", "maps"]', 350),

('Document AI Agent', 'document-ai', 'operations',
 'Automated permit processing, compliance checks, document extraction, and digital filing.',
 '📄', '["ocr-and-documents", "notion", "airtable"]', 250),

('Finance AI Agent', 'finance-ai', 'finance',
 'Automated invoicing, payment tracking, cash flow forecasting, and profitability dashboards.',
 '💰', '["airtable", "google-workspace"]', 300),

('Lead Gen Engine', 'lead-gen-engine', 'marketing',
 'Automated social posting, SEO content, review collection, and lead capture — built for construction.',
 '📢', '["xurl", "blogwatcher", "youtube-content", "claude-design"]', 250),

('Code Review Agent', 'code-review-agent', 'engineering',
 'Automated PR reviews, code quality checks, security scanning, and technical debt tracking.',
 '🔍', '["github-code-review", "systematic-debugging", "codebase-inspection"]', 300),

('Design Assistant', 'design-assistant', 'design',
 'Generate marketing materials, social graphics, presentations, and brand assets on demand.',
 '🎨', '["claude-design", "excalidraw", "architecture-diagram", "powerpoint"]', 250),

('Research Analyst', 'research-analyst', 'finance',
 'Market research, competitor analysis, industry trends, and business intelligence reports.',
 '📊', '["arxiv", "polymarket", "youtube-content", "blogwatcher"]', 350),

('Social Media Manager', 'social-media-manager', 'marketing',
 'Content calendar, post scheduling, engagement tracking, and audience growth across platforms.',
 '📱', '["xurl", "youtube-content", "claude-design", "gif-search"]', 200),

('Meeting Assistant', 'meeting-assistant', 'operations',
 'Transcribe meetings, extract action items, generate summaries, and track follow-ups.',
 '🎙️', '["teams-meeting-pipeline", "notion", "email"]', 200);

-- ── Enable RLS ──
ALTER TABLE organizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE audits ENABLE ROW LEVEL SECURITY;
ALTER TABLE deployed_agents ENABLE ROW LEVEL SECURITY;
ALTER TABLE tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE task_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;

-- ── RLS Policies ──
CREATE POLICY "Users see own org" ON organizations FOR ALL USING (id IN (
    SELECT org_id FROM users WHERE users.id = auth.uid()
));

CREATE POLICY "Users see org members" ON users FOR ALL USING (org_id IN (
    SELECT org_id FROM users WHERE users.id = auth.uid()
));

CREATE POLICY "Org sees own audits" ON audits FOR ALL USING (org_id IN (
    SELECT org_id FROM users WHERE users.id = auth.uid()
));

CREATE POLICY "Org sees own agents" ON deployed_agents FOR ALL USING (org_id IN (
    SELECT org_id FROM users WHERE users.id = auth.uid()
));

CREATE POLICY "Org sees own tasks" ON tasks FOR ALL USING (org_id IN (
    SELECT org_id FROM users WHERE users.id = auth.uid()
));

CREATE POLICY "Org sees own task logs" ON task_logs FOR ALL USING (agent_id IN (
    SELECT id FROM deployed_agents WHERE org_id IN (
        SELECT org_id FROM users WHERE users.id = auth.uid()
    )
));

CREATE POLICY "Org sees own orders" ON orders FOR ALL USING (org_id IN (
    SELECT org_id FROM users WHERE users.id = auth.uid()
));
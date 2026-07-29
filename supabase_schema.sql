-- ============================================================
-- ProBot Supabase Schema
-- Run this in the Supabase SQL Editor to set up tables,
-- enable RLS, and create access policies.
-- ============================================================

-- UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- -----------------------------------------------------------
-- 1. events
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS events (
    id          uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    project     text,
    type        text,
    source      text,
    priority    text,
    owner       text,
    status      text DEFAULT 'open',
    title       text,
    description text,
    due_date    text,
    location    text,
    metadata    jsonb DEFAULT '{}',
    created_at  timestamptz DEFAULT now(),
    created_by  text
);

-- -----------------------------------------------------------
-- 2. projects
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS projects (
    id              uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    name            text,
    client          text,
    type            text,
    budget          numeric,
    sqft            int,
    status          text,
    completion_pct  int DEFAULT 0,
    qualification   int,
    due_date        text,
    created_at      timestamptz DEFAULT now()
);

-- -----------------------------------------------------------
-- 3. proposals
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS proposals (
    id          uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id  uuid REFERENCES projects(id) ON DELETE CASCADE,
    title       text,
    data        jsonb DEFAULT '{}',
    created_at  timestamptz DEFAULT now()
);

-- -----------------------------------------------------------
-- 4. blueprints
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS blueprints (
    id              uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_name    text,
    industry        text,
    company_data    jsonb,
    roi_data        jsonb,
    scores          jsonb,
    total_savings   int,
    overall_score   int,
    stage           text,
    created_at      timestamptz DEFAULT now()
);

-- -----------------------------------------------------------
-- 5. team
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS team (
    id          uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    name        text,
    role        text,
    yrs         int,
    edu         text,
    bio         text,
    certs       jsonb DEFAULT '[]',
    spec        jsonb DEFAULT '[]',
    cap         text,
    created_at  timestamptz DEFAULT now()
);

-- -----------------------------------------------------------
-- 6. templates
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS templates (
    id          uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    page_num    int,
    name        text,
    category    text,
    required    boolean DEFAULT true,
    created_at  timestamptz DEFAULT now()
);

-- ============================================================
-- Row-Level Security (RLS)
-- ============================================================

ALTER TABLE events    ENABLE ROW LEVEL SECURITY;
ALTER TABLE projects  ENABLE ROW LEVEL SECURITY;
ALTER TABLE proposals ENABLE ROW LEVEL SECURITY;
ALTER TABLE blueprints ENABLE ROW LEVEL SECURITY;
ALTER TABLE team      ENABLE ROW LEVEL SECURITY;
ALTER TABLE templates ENABLE ROW LEVEL SECURITY;

-- -----------------------------------------------------------
-- anon role: INSERT only
-- -----------------------------------------------------------
CREATE POLICY anon_insert_events    ON events    FOR INSERT TO anon WITH CHECK (true);
CREATE POLICY anon_insert_projects  ON projects  FOR INSERT TO anon WITH CHECK (true);
CREATE POLICY anon_insert_proposals ON proposals FOR INSERT TO anon WITH CHECK (true);
CREATE POLICY anon_insert_blueprints ON blueprints FOR INSERT TO anon WITH CHECK (true);
CREATE POLICY anon_insert_team      ON team      FOR INSERT TO anon WITH CHECK (true);
CREATE POLICY anon_insert_templates ON templates FOR INSERT TO anon WITH CHECK (true);

-- -----------------------------------------------------------
-- authenticated role: SELECT + UPDATE
-- -----------------------------------------------------------
CREATE POLICY auth_select_events    ON events    FOR SELECT TO authenticated USING (true);
CREATE POLICY auth_select_projects  ON projects  FOR SELECT TO authenticated USING (true);
CREATE POLICY auth_select_proposals ON proposals FOR SELECT TO authenticated USING (true);
CREATE POLICY auth_select_blueprints ON blueprints FOR SELECT TO authenticated USING (true);
CREATE POLICY auth_select_team      ON team      FOR SELECT TO authenticated USING (true);
CREATE POLICY auth_select_templates ON templates FOR SELECT TO authenticated USING (true);

CREATE POLICY auth_update_events    ON events    FOR UPDATE TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY auth_update_projects  ON projects  FOR UPDATE TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY auth_update_proposals ON proposals FOR UPDATE TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY auth_update_blueprints ON blueprints FOR UPDATE TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY auth_update_team      ON team      FOR UPDATE TO authenticated USING (true) WITH CHECK (true);
CREATE POLICY auth_update_templates ON templates FOR UPDATE TO authenticated USING (true) WITH CHECK (true);
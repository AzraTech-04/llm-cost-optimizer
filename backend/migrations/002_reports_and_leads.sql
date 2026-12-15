-- Reports contain only workload inputs and deterministic API-calculated output.
-- Lead/contact data stays in a separate table and is not exposed by report routes.
CREATE TABLE IF NOT EXISTS reports (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at timestamptz NOT NULL DEFAULT now(),
    workload_inputs jsonb NOT NULL CHECK (jsonb_typeof(workload_inputs) = 'array'),
    calculated_results jsonb NOT NULL CHECK (jsonb_typeof(calculated_results) = 'object'),
    pricing_catalogue_version text NOT NULL
        CHECK (char_length(pricing_catalogue_version) BETWEEN 1 AND 40)
);

CREATE TABLE IF NOT EXISTS leads (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at timestamptz NOT NULL DEFAULT now(),
    email text NOT NULL CHECK (
        char_length(email) BETWEEN 3 AND 320 AND email = btrim(email)
    ),
    name text CHECK (name IS NULL OR char_length(name) <= 160),
    company text CHECK (company IS NULL OR char_length(company) <= 200),
    notes text CHECK (notes IS NULL OR char_length(notes) <= 2000),
    report_id uuid REFERENCES reports(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS reports_created_at_idx ON reports (created_at DESC);
CREATE INDEX IF NOT EXISTS leads_created_at_idx ON leads (created_at DESC);
CREATE INDEX IF NOT EXISTS leads_report_id_idx ON leads (report_id);

-- No anon/authenticated policies are created. Only the server-side database
-- connection can access these tables; Supabase browser roles receive no grants.
ALTER TABLE reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE leads ENABLE ROW LEVEL SECURITY;
ALTER TABLE llm_intake_daily_budget ENABLE ROW LEVEL SECURITY;
ALTER TABLE llm_intake_ip_rate_limit ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON TABLE reports, leads FROM PUBLIC, anon, authenticated, service_role;
REVOKE ALL ON TABLE llm_intake_daily_budget, llm_intake_ip_rate_limit
    FROM PUBLIC, anon, authenticated, service_role;

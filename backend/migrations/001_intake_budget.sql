-- Apply once to the configured Supabase/Postgres database before enabling intake.
-- The service uses atomic UPSERTs; keep these tables shared by every API worker.
CREATE TABLE IF NOT EXISTS llm_intake_daily_budget (
    budget_date date PRIMARY KEY,
    reserved_usd numeric(20, 12) NOT NULL DEFAULT 0 CHECK (reserved_usd >= 0),
    spent_usd numeric(20, 12) NOT NULL DEFAULT 0 CHECK (spent_usd >= 0)
);

CREATE TABLE IF NOT EXISTS llm_intake_ip_rate_limit (
    ip_hash text NOT NULL,
    hour_bucket timestamptz NOT NULL,
    request_count integer NOT NULL DEFAULT 0 CHECK (request_count >= 0),
    PRIMARY KEY (ip_hash, hour_bucket)
);

CREATE INDEX IF NOT EXISTS llm_intake_ip_rate_limit_hour_idx
    ON llm_intake_ip_rate_limit (hour_bucket);

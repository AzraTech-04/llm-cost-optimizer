-- Lead submissions are private and linked to a saved report. Existing lead
-- rows, if any, keep a nullable intent rather than receiving an invented one.
ALTER TABLE leads ADD COLUMN role text
    CHECK (role IS NULL OR char_length(role) <= 120);
ALTER TABLE leads ADD COLUMN monthly_spend_band text
    CHECK (
        monthly_spend_band IS NULL OR monthly_spend_band IN (
            'under_100', '100_to_999', '1000_to_9999', '10000_plus', 'prefer_not_to_say'
        )
    );
ALTER TABLE leads ADD COLUMN intent text
    CHECK (intent IS NULL OR intent IN ('save_report', 'meterline_call', 'price_drop_alert'));

ALTER TABLE leads ADD CONSTRAINT leads_report_email_intent_unique
    UNIQUE (report_id, email, intent);

CREATE TABLE IF NOT EXISTS leads_ip_rate_limit (
    ip_hash text NOT NULL,
    hour_bucket timestamptz NOT NULL,
    request_count integer NOT NULL DEFAULT 0 CHECK (request_count >= 0),
    PRIMARY KEY (ip_hash, hour_bucket)
);

CREATE INDEX IF NOT EXISTS leads_ip_rate_limit_hour_idx
    ON leads_ip_rate_limit (hour_bucket);

ALTER TABLE leads_ip_rate_limit ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE leads_ip_rate_limit FROM PUBLIC, anon, authenticated, service_role;

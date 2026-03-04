-- CLAUDE WAR: ONE IA ARMY
-- PostgreSQL schema initialization
-- Run automatically by docker-compose on first start

CREATE TABLE IF NOT EXISTS world_events (
    id          TEXT PRIMARY KEY,
    domain      TEXT,
    title       TEXT,
    summary     TEXT,
    severity    TEXT,
    source      TEXT,
    raw_data    JSONB DEFAULT '{}',
    confidence  FLOAT DEFAULT 0.5,
    timestamp   TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS predictions (
    id          TEXT PRIMARY KEY,
    agent_id    TEXT,
    agent_name  TEXT,
    domain      TEXT,
    prediction  TEXT,
    confidence  FLOAT DEFAULT 0.5,
    horizon_hrs INTEGER DEFAULT 24,
    resolved    BOOLEAN DEFAULT FALSE,
    outcome     TEXT,
    accuracy    FLOAT,
    timestamp   TIMESTAMPTZ DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS audit_records (
    id             TEXT PRIMARY KEY,
    iteration      INTEGER,
    agent_id       TEXT,
    prediction     TEXT,
    outcome        TEXT,
    error_type     TEXT,
    error_severity FLOAT DEFAULT 0.0,
    correction     TEXT,
    domain         TEXT,
    timestamp      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS strategic_briefings (
    id               TEXT PRIMARY KEY,
    executive_summary TEXT,
    severity         TEXT DEFAULT 'WHITE',
    domains_active   TEXT[] DEFAULT ARRAY[]::TEXT[],
    top_threats      JSONB DEFAULT '[]',
    top_options      JSONB DEFAULT '[]',
    extreme_options  JSONB DEFAULT '[]',
    timestamp        TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_events_domain     ON world_events(domain);
CREATE INDEX IF NOT EXISTS idx_events_severity   ON world_events(severity);
CREATE INDEX IF NOT EXISTS idx_events_timestamp  ON world_events(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_predictions_agent ON predictions(agent_id);
CREATE INDEX IF NOT EXISTS idx_predictions_resolved ON predictions(resolved);
CREATE INDEX IF NOT EXISTS idx_audit_agent       ON audit_records(agent_id);
CREATE INDEX IF NOT EXISTS idx_audit_error_type  ON audit_records(error_type);
CREATE INDEX IF NOT EXISTS idx_briefings_ts      ON strategic_briefings(timestamp DESC);

-- Views
CREATE OR REPLACE VIEW recent_briefings AS
    SELECT * FROM strategic_briefings ORDER BY timestamp DESC LIMIT 10;

CREATE OR REPLACE VIEW error_summary AS
    SELECT error_type, COUNT(*) as count, AVG(error_severity) as avg_severity
    FROM audit_records
    WHERE error_type IS NOT NULL
    GROUP BY error_type
    ORDER BY count DESC;

CREATE OR REPLACE VIEW prediction_accuracy AS
    SELECT agent_name, COUNT(*) as total,
           SUM(CASE WHEN resolved THEN 1 ELSE 0 END) as resolved,
           AVG(CASE WHEN accuracy IS NOT NULL THEN accuracy END) as avg_accuracy
    FROM predictions
    GROUP BY agent_name
    ORDER BY total DESC;

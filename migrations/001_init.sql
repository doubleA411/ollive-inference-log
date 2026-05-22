-- Migration 001 — initial schema
-- Runs automatically on first `docker compose up` via /docker-entrypoint-initdb.d

CREATE EXTENSION IF NOT EXISTS "pgcrypto";  -- gives us gen_random_uuid()

-- ── conversations ────────────────────────────────────────────────────────────
-- One row per chat session. status drives the UI list view.
CREATE TABLE IF NOT EXISTS conversations (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id  TEXT        NOT NULL,
    title       TEXT        NOT NULL DEFAULT 'New conversation',
    status      TEXT        NOT NULL DEFAULT 'active'
                            CHECK (status IN ('active', 'cancelled', 'completed')),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_conversations_session_id
    ON conversations (session_id);

CREATE INDEX IF NOT EXISTS idx_conversations_status_updated
    ON conversations (status, updated_at DESC);

-- ── messages ─────────────────────────────────────────────────────────────────
-- One row per turn (user or assistant). Content is the full text.
CREATE TABLE IF NOT EXISTS messages (
    id               UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id  UUID        NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role             TEXT        NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content          TEXT        NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_messages_conversation_id
    ON messages (conversation_id, created_at ASC);

-- ── inference_logs ───────────────────────────────────────────────────────────
-- One row per LLM call. Intentionally separate from messages because:
--   - one user turn can produce multiple inference calls (retries, tool calls)
--   - logs are append-only audit data; messages are mutable conversation state
--   - different retention/access patterns
CREATE TABLE IF NOT EXISTS inference_logs (
    id                 UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id    UUID        NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    message_id         UUID        REFERENCES messages(id) ON DELETE SET NULL,
    provider           TEXT        NOT NULL,   -- 'ollama' | 'openai'
    model              TEXT        NOT NULL,
    status             TEXT        NOT NULL CHECK (status IN ('success', 'error')),
    error              TEXT,                   -- null on success
    latency_ms         INTEGER,
    prompt_tokens      INTEGER,
    completion_tokens  INTEGER,
    total_tokens       INTEGER,
    input_preview      TEXT,                   -- first 200 chars, PII-redacted
    output_preview     TEXT,                   -- first 200 chars, PII-redacted
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Dashboard queries scan by time window — this index is load-bearing
CREATE INDEX IF NOT EXISTS idx_inference_logs_created_at
    ON inference_logs (created_at DESC);

CREATE INDEX IF NOT EXISTS idx_inference_logs_conversation_id
    ON inference_logs (conversation_id);

CREATE INDEX IF NOT EXISTS idx_inference_logs_status
    ON inference_logs (status, created_at DESC);

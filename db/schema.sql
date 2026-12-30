-- Animus CS database schema (PostgreSQL). Schema version 1.2, shared contract version 1.4.
-- Apply with:
--   psql "$DATABASE_URL" -f db/schema.sql
-- Safe to re-run: every statement uses IF NOT EXISTS. Changes go through pull requests.
-- Tag, difficulty and type lists must match contracts/models.py (tests/test_schema.py checks this).
-- v1.1: ask_log.topic accepts any course ID, matching contracts v1.1 AskRequest.topic.
-- v1.2: questions.topic and topic_mastery.topic accept a course ID too, so a quiz, its grading and
-- the mastery update work for a course added through the Course Library. The three taught topics
-- stay valid values. A database created from this file and one migrated with
-- db/migrations/002_dynamic_ask_topics.sql and db/migrations/003_quiz_course_topics.sql end up
-- identical.
-- v1.3 and v1.4 added the visualization request and response models to contracts/models.py. They are
-- not stored in the database, so the DDL has not changed since v1.2 and migration 003 is the newest
-- one: a v1.2 database is current for contract v1.4.

BEGIN;

CREATE TABLE IF NOT EXISTS students (
  student_id  TEXT PRIMARY KEY,                      -- e.g. 's_001', no login in the MVP
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS questions (
  question_id    TEXT PRIMARY KEY,
  topic          TEXT NOT NULL CHECK (topic ~ '^[a-z0-9][a-z0-9_-]{0,79}$'),  -- taught topic or course ID
  subtopic       TEXT NOT NULL,
  difficulty     TEXT NOT NULL CHECK (difficulty IN ('easy','medium','hard')),
  type           TEXT NOT NULL CHECK (type IN ('mcq','short_answer','explain','trace_steps')),
  body           JSONB NOT NULL,                     -- full Question document (rubric, reference answer)
  schema_version TEXT NOT NULL,
  created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS attempts (
  attempt_id       BIGSERIAL PRIMARY KEY,
  student_id       TEXT NOT NULL REFERENCES students(student_id),
  question_id      TEXT NOT NULL REFERENCES questions(question_id),
  answer           TEXT NOT NULL,
  score            INT  NOT NULL,
  max_score        INT  NOT NULL CHECK (max_score >= 1),
  is_correct       BOOLEAN NOT NULL,
  feedback         TEXT NOT NULL,
  criteria_results JSONB NOT NULL,                   -- as returned by the Grader
  trace_id         TEXT NOT NULL,
  submitted_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
  CHECK (score >= 0 AND score <= max_score)
);
CREATE INDEX IF NOT EXISTS idx_attempts_student_time ON attempts (student_id, submitted_at DESC);

CREATE TABLE IF NOT EXISTS attempt_misconceptions (
  attempt_id BIGINT NOT NULL REFERENCES attempts(attempt_id) ON DELETE CASCADE,
  tag        TEXT   NOT NULL CHECK (tag IN (
    'wrong_pass_count','confuses_best_worst_case','swaps_vs_comparisons','confuses_merge_and_quick',
    'queue_stack_mixup','wrong_visit_order','assumes_dfs_shortest_path','ignores_visited_set',
    'wrong_lr_effect','wrong_gradient_direction','momentum_misunderstood','sgd_vs_batch_confused',
    'other')),
  PRIMARY KEY (attempt_id, tag)
);

CREATE TABLE IF NOT EXISTS topic_mastery (
  student_id TEXT NOT NULL REFERENCES students(student_id),
  topic      TEXT NOT NULL CHECK (topic ~ '^[a-z0-9][a-z0-9_-]{0,79}$'),  -- taught topic or course ID
  mastery    REAL NOT NULL CHECK (mastery BETWEEN 0 AND 1),   -- written by the Planner
  attempts   INT  NOT NULL DEFAULT 0 CHECK (attempts >= 0),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (student_id, topic)
);

CREATE TABLE IF NOT EXISTS ask_log (
  ask_id     BIGSERIAL PRIMARY KEY,
  student_id TEXT NOT NULL REFERENCES students(student_id),
  topic      TEXT CHECK (topic IS NULL OR topic ~ '^[a-z0-9][a-z0-9_-]{0,79}$'),  -- course ID, any indexed course
  message    TEXT NOT NULL,
  answer     TEXT NOT NULL,
  sources    JSONB NOT NULL DEFAULT '[]',            -- [{doc, page}] as returned by /ask
  trace_id   TEXT NOT NULL,
  asked_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_ask_log_student_time ON ask_log (student_id, asked_at DESC);

COMMIT;

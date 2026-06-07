-- 나는 어떤 연구자입니까 — DB 초기화 SQL
-- Ubuntu 서버에서 실행:
--   psql -h 10.0.2.6 -U naver1 -d naver -f setup.sql

GRANT CREATE ON SCHEMA public TO naver1;

CREATE TABLE IF NOT EXISTS public.survey_sessions (
    id VARCHAR(36) PRIMARY KEY,
    session_token VARCHAR(36) UNIQUE NOT NULL,
    character_id VARCHAR(10) NOT NULL,
    answers JSONB NOT NULL,
    scores JSONB NOT NULL,
    clova_empathy TEXT,
    clova_growth TEXT,
    clova_report TEXT,
    top3_fields JSONB,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.questions (
    id SERIAL PRIMARY KEY,
    axis VARCHAR(20) NOT NULL,
    phase VARCHAR(10) NOT NULL,
    seq INTEGER NOT NULL,
    text TEXT NOT NULL,
    option_a TEXT NOT NULL,
    tag_a VARCHAR(50) NOT NULL,
    option_b TEXT NOT NULL,
    tag_b VARCHAR(50) NOT NULL,
    option_c TEXT,
    tag_c VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS public.ai_fields (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_session_token ON public.survey_sessions(session_token);
CREATE INDEX IF NOT EXISTS idx_questions_phase ON public.questions(phase, axis);

\dt public.*

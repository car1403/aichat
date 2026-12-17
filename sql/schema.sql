--schema.sql

create table if not exists public.aichat(
    id uuid primary key,
    user_id text, 
    question text,
    answer text,
    model text,
    created_at timestamptz default now()
)
create table if not exists public.career_responses (
  id bigint generated always as identity primary key,
  school_level text not null check (school_level in ('중학생', '고등학생')),
  factor text not null,
  created_at timestamptz not null default now()
);

alter table public.career_responses enable row level security;

drop policy if exists "allow anonymous survey insert" on public.career_responses;
create policy "allow anonymous survey insert"
on public.career_responses for insert to anon
with check (true);

drop policy if exists "allow anonymous survey read" on public.career_responses;
create policy "allow anonymous survey read"
on public.career_responses for select to anon
using (true);

grant insert, select on public.career_responses to anon;
grant usage, select on sequence public.career_responses_id_seq to anon;

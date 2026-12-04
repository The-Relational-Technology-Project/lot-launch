-- Anonymous tallies for the launch plan workbook: how many plans were started,
-- drafted and sent to Shareable. A name and a number, nothing about who.
-- Only the function touches it (service role).
create table if not exists public.lot_counts (
  key text primary key,
  count integer not null default 0
);
alter table public.lot_counts enable row level security;

create or replace function public.lot_count_bump(k text)
returns integer
language sql
security definer
set search_path = public
as $$
  insert into public.lot_counts (key, count) values (k, 1)
  on conflict (key) do update set count = lot_counts.count + 1
  returning count;
$$;
revoke execute on function public.lot_count_bump(text) from public, anon, authenticated;
grant execute on function public.lot_count_bump(text) to service_role;

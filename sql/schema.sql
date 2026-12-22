begin;

create table if not exists public.aichat (
    id uuid primary key default gen_random_uuid(),
    user_id text,
    question text,
    answer text,
    model text,
    created_at timestamptz default now()
);

-- Legacy tables retained for compatibility with earlier installations.
create table if not exists public.board (
    id text primary key,
    title text not null check (length(btrim(title)) > 0),
    content text not null check (length(btrim(content)) > 0)
);

create table if not exists public.item (
    id text primary key,
    name text not null check (length(btrim(name)) > 0),
    price integer not null check (price > 0),
    rate double precision not null check (rate > 0 and rate < 'Infinity'::double precision)
);

create table if not exists public.product (
    id uuid primary key default gen_random_uuid(),
    name text not null check (length(btrim(name)) > 0),
    description text not null default '',
    category text not null check (length(btrim(category)) > 0),
    price integer not null check (price > 0),
    image_url text,
    is_active boolean not null default false,
    created_at timestamptz default now()
);

create table if not exists public.product_variant (
    id uuid primary key default gen_random_uuid(),
    product_id uuid not null references public.product(id),
    sku text not null unique check (length(btrim(sku)) > 0),
    color text not null check (length(btrim(color)) > 0),
    size text not null check (length(btrim(size)) > 0),
    stock integer not null default 0 check (stock >= 0),
    unique (product_id, color, size)
);

alter table public.product enable row level security;
alter table public.board enable row level security;
alter table public.item enable row level security;
revoke all on table public.board, public.item from public, anon, authenticated;
grant select, insert, update, delete on table public.board, public.item to service_role;
alter table public.product_variant enable row level security;
revoke all on table public.product, public.product_variant from public, anon, authenticated;
grant select, insert, update on table public.product, public.product_variant to service_role;

commit;

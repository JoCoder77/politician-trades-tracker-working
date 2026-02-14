-- Create politicians table
create table public.politicians (
  id uuid default gen_random_uuid() primary key,
  name text not null,
  chamber text check (chamber in ('house', 'senate')),
  party text,
  state text,
  district text,
  committees text[],
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Create trades table
create table public.trades (
  id uuid default gen_random_uuid() primary key,
  politician_id uuid references public.politicians(id),
  asset_type text,
  ticker text,
  issuer text,
  transaction_type text,
  amount_min bigint,
  amount_max bigint,
  filing_date date,
  pub_date date,
  doc_id text unique,
  processed_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Index for faster queries
create index idx_trades_politician_id on public.trades(politician_id);
create index idx_trades_ticker on public.trades(ticker);
create index idx_trades_pub_date on public.trades(pub_date);

-- Enable pg_trgm for text matching (useful for hybrid search later)
create extension if not exists pg_trgm;

-- Create the vector search function
create or replace function match_insights (
  query_embedding vector(384),
  match_threshold float,
  match_count int
)
returns table (
  id uuid,
  content text,
  density_score int,
  source_filename text,
  similarity float
)
language sql stable
as $$
  select
    sb_insights.id,
    sb_insights.content,
    sb_insights.density_score,
    sb_sources.filename as source_filename,
    1 - (sb_insights.embedding <=> query_embedding) as similarity
  from sb_insights
  join sb_sources on sb_insights.source_id = sb_sources.id
  where 1 - (sb_insights.embedding <=> query_embedding) > match_threshold
  order by similarity desc
  limit match_count;
$$;

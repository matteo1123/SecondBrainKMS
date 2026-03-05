-- Enable the pgvector extension to work with embedding vectors
CREATE EXTENSION IF NOT EXISTS vector;

-- Create the sources table
CREATE TABLE sb_sources (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  filename TEXT NOT NULL,
  file_path TEXT NOT NULL,
  source_type TEXT NOT NULL,
  raw_content TEXT,
  fts tsvector GENERATED ALWAYS AS (to_tsvector('english', coalesce(raw_content, ''))) STORED,
  ingested_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX sb_sources_fts_idx ON sb_sources USING GIN (fts);

-- Create the insights table
-- Note: 'vector(384)' matches the dimensionality of the 'all-MiniLM-L6-v2' model.
CREATE TABLE sb_insights (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  source_id UUID NOT NULL REFERENCES sb_sources(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  density_score INTEGER NOT NULL CHECK (density_score >= 1 AND density_score <= 10),
  embedding VECTOR(384),
  topic_tags TEXT[],
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Optional: Create an index for faster similarity searches 
CREATE INDEX ON sb_insights USING hnsw (embedding vector_cosine_ops);

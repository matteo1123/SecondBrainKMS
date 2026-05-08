import os
from supabase import create_client, Client
from convex import ConvexClient
from dotenv import load_dotenv

# Load .env (for Supabase) and .env.local (for Convex)
load_dotenv()
load_dotenv(".env.local")

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
CONVEX_URL = os.environ.get("CONVEX_URL")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY in .env")

if not CONVEX_URL:
    raise ValueError("Missing CONVEX_URL in .env.local")

print(f"Connecting to Supabase at {SUPABASE_URL}")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

print(f"Connecting to Convex at {CONVEX_URL}")
convex = ConvexClient(CONVEX_URL)

def migrate_data():
    print("Fetching all sources from Supabase...")
    # Get all sources
    response = supabase.table("sb_sources").select("*").execute()
    sources = response.data
    
    if not sources:
        print("No sources found in Supabase. Migration complete.")
        return
        
    print(f"Found {len(sources)} sources. Starting migration...")
    
    for i, source in enumerate(sources):
        source_id = source["id"]
        print(f"[{i+1}/{len(sources)}] Migrating source: {source['filename']}")
        
        # Format source for Convex schema
        convex_source = {
            "filename": source["filename"],
            "file_path": source["file_path"],
            "source_type": source["source_type"],
            "raw_content": source.get("raw_content", ""),
            "ingested_at": source["ingested_at"]
        }
        
        # Get all insights for this source
        insights_response = supabase.table("sb_insights").select("*").eq("source_id", source_id).execute()
        insights = insights_response.data
        
        import json
        
        convex_insights = []
        for insight in insights:
            # Format insight for Convex schema
            # Supabase pgvector returns embedding as a string "[0.1, 0.2, ...]"
            embedding_list = json.loads(insight["embedding"]) if isinstance(insight["embedding"], str) else insight["embedding"]
            
            convex_insight = {
                "content": insight["content"],
                "density_score": insight["density_score"],
                "embedding": embedding_list,
                "topic_tags": insight.get("topic_tags") or [],
            }
            convex_insights.append(convex_insight)
            
        print(f"  -> Extracted {len(convex_insights)} insights. Sending to Convex...")
        
        # Send to Convex using our ingest mutation
        try:
            convex.mutation("insights:ingest", {
                "source": convex_source,
                "insights": convex_insights
            })
            print(f"  -> Successfully migrated {source['filename']}.")
        except Exception as e:
            print(f"  -> ERROR migrating {source['filename']}: {e}")
            
    print("\n✅ Migration completed successfully!")

if __name__ == "__main__":
    migrate_data()

import os
import glob
import json
import shutil
from datetime import datetime
from supabase import create_client, Client
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configuration
KMS_DIR = r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS"
QUEUE_STAGE_4 = os.path.join(KMS_DIR, "queue", "04_ready_to_embed")
ARCHIVE_DIR = os.path.join(KMS_DIR, "queue", "archive")

# Supabase Configuration
SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://your-project.supabase.co")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "your-anon-or-service-role-key")

def print_log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}")

def process_and_ingest():
    """Reads validated JSON files, embeds the insights, and pushes to Supabase."""
    
    json_files = glob.glob(os.path.join(QUEUE_STAGE_4, "*.json"))
    if not json_files:
        print_log("No JSON files found in 04_ready_to_embed. Exiting.")
        return
        
    print_log(f"Found {len(json_files)} files ready to embed.")
    
    if "your-project" in SUPABASE_URL:
        print_log("⚠️ ERROR: SUPABASE_URL environment variable is not set. Cannot ingest.")
        return
        
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        print_log("Connected to Supabase.")
    except Exception as e:
        print_log(f"Failed to connect to Supabase: {e}")
        return

    print_log("Loading local embedding model: all-MiniLM-L6-v2 ...")
    try:
        # Load the local embedding model
        model = SentenceTransformer('all-MiniLM-L6-v2')
    except Exception as e:
        print_log(f"Failed to load sentence-transformers model. Ensure it is installed: {e}")
        return

    for file_path in json_files:
        filename = os.path.basename(file_path)
        source_markdown_filename = filename.replace(".json", ".md")
        
        with open(file_path, "r", encoding="utf-8") as f:
            insights = json.load(f)
            
        if not insights:
            print_log(f"Skipping {filename}: No insights extracted.")
        else:
            # 1. Create the Source record
            # We use the filename as a unique identifier for now
            # In a production system, we'd check if it already exists
            file_path_full = os.path.join(r"C:\Users\matth\OneDrive\Documents\coding projects\NoteTaker\notes", source_markdown_filename)
            raw_text = ""
            if os.path.exists(file_path_full):
                with open(file_path_full, "r", encoding="utf-8") as rf:
                    raw_text = rf.read()
                    
            source_data = {
                "filename": source_markdown_filename,
                "file_path": f"OneDrive/Documents/coding projects/NoteTaker/notes/{source_markdown_filename}",
                "source_type": "NoteTaker",
                "raw_content": raw_text,
                "ingested_at": datetime.now().isoformat()
            }
            
            try:
                # Insert source and get ID
                source_res = supabase.table("sb_sources").insert(source_data).execute()
                source_id = source_res.data[0]["id"]
                
                # 2. Embed and generate Insight records
                records_to_insert = []
                for insight in insights:
                    text = insight["insight_text"]
                    # Generate vector embedding (returns a numpy array, convert to list for JSON/Supabase)
                    vector = model.encode(text).tolist()
                    
                    insight_record = {
                        "source_id": source_id,
                        "content": text,
                        "density_score": insight["density_score"],
                        "embedding": vector,
                        "topic_tags": insight.get("topic_tags", [])
                    }
                    records_to_insert.append(insight_record)
                    
                # 3. Insert Insights into Supabase
                if records_to_insert:
                    supabase.table("sb_insights").insert(records_to_insert).execute()
                    
                print_log(f"SUCCESS: Ingested {len(records_to_insert)} insights from {filename}.")
                
            except Exception as e:
                print_log(f"ERROR: Failed to ingest {filename} to Supabase: {e}")
                continue
                
        # 4. Cleanup: Move the processed JSON to archive
        target_path = os.path.join(ARCHIVE_DIR, filename)
        shutil.move(file_path, target_path)
        print_log(f"Archived {filename}.")

if __name__ == "__main__":
    process_and_ingest()

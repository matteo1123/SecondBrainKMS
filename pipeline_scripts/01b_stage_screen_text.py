import os
import json
from datetime import datetime
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables (Supabase URL and Key)
KMS_DIR = r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS"
load_dotenv(os.path.join(KMS_DIR, ".env"))

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

QUEUE_STAGE_2 = os.path.join(KMS_DIR, "queue", "02_to_be_chunked")

def print_log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}")

def stage_screen_text():
    """Fetches records from screen_text_queue in Supabase and saves them as markdown files."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        print_log("Error: Supabase credentials not found in .env file.")
        return

    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        print_log(f"Failed to initialize Supabase client: {e}")
        return

    print_log("Fetching records from screen_text_queue...")
    
    # Fetch all records from the queue
    response = supabase.table("screen_text_queue").select("*").execute()
    records = response.data

    if not records:
        print_log("No new screen text records found in the queue.")
        return

    print_log(f"Found {len(records)} records. Staging for Kimi extraction...")

    # Group records by source (or just create one big file if preferred)
    # We will create one file containing all cropped text for today to save Kimi calls
    today_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"screen_text_{today_str}.md"
    output_path = os.path.join(QUEUE_STAGE_2, output_filename)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# Screen Text captured from Chrome Extension\n\n")
        
        for record in records:
            source = record.get("source", "Unknown Source")
            content = record.get("content", "")
            created_at = record.get("created_at", "")
            
            f.write(f"## Source: {source}\n")
            f.write(f"**Captured At**: {created_at}\n\n")
            f.write(f"{content}\n\n")
            f.write("---\n\n")

    print_log(f"Successfully staged {len(records)} records into {output_filename}")

    # Delete the fetched records from the queue so they aren't processed again
    print_log("Cleaning up queue in Supabase...")
    record_ids = [r["id"] for r in records]
    
    # Delete in batches if there are many records
    batch_size = 100
    for i in range(0, len(record_ids), batch_size):
        batch = record_ids[i:i + batch_size]
        try:
            supabase.table("screen_text_queue").delete().in_("id", batch).execute()
        except Exception as e:
            print_log(f"Error deleting batch from Supabase: {e}")

    print_log("Queue cleanup complete.")

if __name__ == "__main__":
    print_log("Starting Stage 1b: Screen Text Staging")
    if not os.path.exists(QUEUE_STAGE_2):
        os.makedirs(QUEUE_STAGE_2)
    stage_screen_text()

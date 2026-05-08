import os
import shutil
import glob
from datetime import datetime

# Configuration
NOTETAKER_DIR = r"C:\Users\matth\OneDrive\Documents\coding projects\NoteTaker\notes"
QUEUE_STAGE_1 = r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS\queue\01_raw_transcripts"
QUEUE_STAGE_2 = r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS\queue\02_to_be_chunked"

def print_log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}")

def stage_raw_transcripts():
    """Reads markdown files from NoteTaker and moves them into the processing queue."""
    if not os.path.exists(NOTETAKER_DIR):
        print_log(f"Error: NoteTaker directory not found at {NOTETAKER_DIR}")
        return

    # 1. First, we stage transcripts from NoteTaker into our active processing queue
    # (Since NoteTaker might still be appending to today's file, we only take files modified before today)
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    note_files = glob.glob(os.path.join(NOTETAKER_DIR, "*.md"))
    staged_count = 0
    
    for file_path in note_files:
        filename = os.path.basename(file_path)
        
        # Prevent moving the file NoteTaker is currently writing to
        if today_str in filename:
            print_log(f"Skipping {filename} as it might be currently active.")
            continue
            
        json_filename = filename.replace('.md', '.json')
        stage_2_path = os.path.join(QUEUE_STAGE_2, filename)
        stage_3_path = os.path.join(r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS\queue\03_extracted_insights", json_filename)
        stage_4_path = os.path.join(r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS\queue\04_ready_to_embed", json_filename)
        archive_path = os.path.join(r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS\queue\archive", json_filename)
        emailed_path = os.path.join(r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS\queue\archive\emailed", json_filename)
        
        # If it's already in the active queue or processed, skip it
        if os.path.exists(stage_2_path) or os.path.exists(stage_3_path) or os.path.exists(stage_4_path) or os.path.exists(archive_path) or os.path.exists(emailed_path):
            continue
            
        # Copy to Stage 2 (Active Queue)
        shutil.copy2(file_path, stage_2_path)
        staged_count += 1
        print_log(f"Staged {filename} for processing.")
        
    print_log(f"Stage 1 Complete. Staged {staged_count} new transcripts.")

def check_queue_health():
    """Checks if any queues have stale items, indicating the pipeline is broken."""
    import time
    forty_eight_hours_ago = time.time() - (48 * 3600)
    
    queues_to_check = [
        (QUEUE_STAGE_2, "AI Critic Queue"),
        (r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS\queue\03_extracted_insights", "Insights Queue")
    ]
    
    for queue_dir, queue_name in queues_to_check:
        stale_files = []
        if os.path.exists(queue_dir):
            for filename in os.listdir(queue_dir):
                filepath = os.path.join(queue_dir, filename)
                if os.path.getmtime(filepath) < forty_eight_hours_ago:
                    stale_files.append(filename)
                    
        if stale_files:
            print_log(f"⚠️ HEALTH ALERT: {queue_name} has {len(stale_files)} items older than 48 hours!")
            print_log(f"⚠️ Please check if the Kimi CLI agent is stuck or requires login.")
            # In a real system, we might trigger a desktop notification or an email here
            # import ctypes; ctypes.windll.user32.MessageBoxW(0, f"SecondBrain pipeline blocked in {queue_name}", "Alert", 1)

if __name__ == "__main__":
    print_log("Starting Stage 1: Pipeline Activation")
    check_queue_health()
    stage_raw_transcripts()

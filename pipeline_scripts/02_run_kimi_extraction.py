import os
import subprocess
import glob
from datetime import datetime

# Configuration
KMS_DIR = r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS"
PROMPT_FILE = os.path.join(KMS_DIR, "prompts", "kimi_extractor.md")
QUEUE_STAGE_2 = os.path.join(KMS_DIR, "queue", "02_to_be_chunked")

def print_log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}")

def run_kimi_extractor():
    """Runs the Kimi CLI agent against the staged chunks, one file at a time."""
    
    # Check if there are any files to process
    files_to_process = glob.glob(os.path.join(QUEUE_STAGE_2, "*.md"))
    if not files_to_process:
        print_log("No files in 02_to_be_chunked. Exiting.")
        return
        
    print_log(f"Found {len(files_to_process)} files to process.")
    
    if not os.path.exists(PROMPT_FILE):
        print_log(f"Error: Prompt file not found at {PROMPT_FILE}")
        return
        
    with open(PROMPT_FILE, "r", encoding="utf-8") as f:
        prompt_instructions = f.read()
        
    print_log("Starting Kimi CLI Agent. Processing files sequentially (1 at a time) to avoid context limit issues...")
    
    for file_path in files_to_process:
        filename = os.path.basename(file_path)
        print_log(f"---- Processing {filename} ----")
        
        # Construct the unique prompt for this file
        full_prompt = (
            f"You are operating in the workspace: {KMS_DIR}\n"
            f"Please read the specific file `queue/02_to_be_chunked/{filename}` and process it "
            "according to the following instructions. Do not ask for confirmation, just execute the file reads and writes.\n\n"
            f"{prompt_instructions}"
        )
        
        command = [
            "kimi",
            "--yes",
            "--work-dir", KMS_DIR,
            "-p", full_prompt
        ]
        
        try:
            result = subprocess.run(command, cwd=KMS_DIR)
            
            if result.returncode == 0:
                print_log(f"Kimi finished processing {filename}.")
            else:
                print_log(f"Kimi exited with code {result.returncode} on {filename}.")
                
        except Exception as e:
            print_log(f"Failed to execute Kimi CLI for {filename}: {e}")
            
    print_log("Finished processing all staged files.")

if __name__ == "__main__":
    run_kimi_extractor()

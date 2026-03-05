import os
import glob
import json
import shutil
from datetime import datetime

# Configuration
KMS_DIR = r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS"
QUEUE_STAGE_3 = os.path.join(KMS_DIR, "queue", "03_extracted_insights")
QUEUE_STAGE_4 = os.path.join(KMS_DIR, "queue", "04_ready_to_embed")

def print_log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}")

def validate_json_insights():
    """Reads JSON files from Stage 3 and validates their schema before moving them to Stage 4."""
    json_files = glob.glob(os.path.join(QUEUE_STAGE_3, "*.json"))
    
    if not json_files:
        print_log("No JSON files found in 03_extracted_insights. Exiting.")
        return
        
    print_log(f"Found {len(json_files)} JSON files to validate.")
    valid_count = 0
    invalid_count = 0
    
    for file_path in json_files:
        filename = os.path.basename(file_path)
        valid = True
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                
            if not isinstance(data, list):
                print_log(f"Validation Error: {filename} does not contain a JSON array.")
                valid = False
            else:
                # Basic schema validation
                for item in data:
                    if not isinstance(item, dict):
                        print_log(f"Validation Error: Item in {filename} is not an object.")
                        valid = False
                        break
                    if "insight_text" not in item or "density_score" not in item or "topic_tags" not in item:
                        print_log(f"Validation Error: Missing required fields in {filename}.")
                        valid = False
                        break
                        
        except json.JSONDecodeError:
            print_log(f"Validation Error: {filename} is not valid JSON.")
            valid = False
        except Exception as e:
            print_log(f"Validation Error processing {filename}: {e}")
            valid = False
            
        if valid:
            # Move to Stage 4
            target_path = os.path.join(QUEUE_STAGE_4, filename)
            shutil.move(file_path, target_path)
            valid_count += 1
            print_log(f"SUCCESS: {filename} validated and moved to 04_ready_to_embed.")
        else:
            invalid_count += 1
            # We leave invalid files in Stage 3. The health check in Stage 1 will alert us if they sit there > 48hrs.
            print_log(f"FAILED: {filename} failed validation. Leaving in Stage 3 for manual inspection.")

    print_log(f"Validation Complete. {valid_count} valid files moved. {invalid_count} files failed.")

if __name__ == "__main__":
    validate_json_insights()

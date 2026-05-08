import os
import smtplib
from email.message import EmailMessage
import glob
import json
import subprocess
import tempfile
import shutil
from datetime import datetime
from dotenv import load_dotenv
from typing import List, Tuple

# Load environment variables
KMS_DIR = r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS"
load_dotenv(os.path.join(KMS_DIR, ".env"))

# Directories
ARCHIVE_DIR = os.path.join(KMS_DIR, "queue", "archive")
EMAILED_DIR = os.path.join(ARCHIVE_DIR, "emailed")

# Ensure emailed directory exists
os.makedirs(EMAILED_DIR, exist_ok=True)

# Email credentials
EMAIL_SENDER = os.environ.get("RECAP_EMAIL_SENDER")
EMAIL_PASSWORD = os.environ.get("RECAP_EMAIL_PASSWORD")
EMAIL_RECIPIENT = os.environ.get("RECAP_EMAIL_RECIPIENT", EMAIL_SENDER)

def print_log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}")

def process_pending_insights() -> Tuple[str, List[str]]:
    """Reads all JSON insights in archive and concatenates them for Kimi synthesis."""
    
    json_files = glob.glob(os.path.join(ARCHIVE_DIR, "*.json"))
    
    if not json_files:
        return "No new insights captured.", []

    # Prepare raw text dump for Kimi to read
    raw_payload = "Here are the high-density insights captured recently from my Second Brain system:\n\n"
    for filepath in json_files:
        filename = os.path.basename(filepath)
        raw_payload += f"--- SOURCE FILE: {filename} ---\n"
        try:
            with open(filepath, "r", encoding="utf-8") as file:
                data = json.load(file)
                raw_payload += json.dumps(data, indent=2) + "\n\n"
        except Exception as e:
            raw_payload += f"[Error reading {filename}: {e}]\n\n"

    # Temporary files for Kimi integration
    fd_in, temp_input_path = tempfile.mkstemp(suffix=".txt", prefix="kimi_input_", dir=ARCHIVE_DIR)
    os.close(fd_in)
    
    # Kimi synthesis output file (Markdown)
    temp_output_path = os.path.join(ARCHIVE_DIR, "recap_newsletter.md")
    
    try:
        with open(temp_input_path, "w", encoding="utf-8") as f:
            f.write(raw_payload)

        # RELATIVE paths for Kimi command
        rel_input = os.path.relpath(temp_input_path, KMS_DIR)
        rel_output = os.path.relpath(temp_output_path, KMS_DIR)

        premium_prompt = (
            f"You are operating in the workspace: {KMS_DIR}\n\n"
            f"You are a world-class Executive Assistant and Newsletter Editor. "
            f"Please read the specific file `{rel_input}` which contains raw JSON insights from my personal knowledge management system. "
            f"Your task is to synthesize this information into a stunning, premium 'Daily Recap' newsletter.\n\n"
            "STYLE GUIDELINES:\n"
            "1. TONE: Professional, sophisticated, yet conversational. address me directly.\n"
            "2. STRUCTURE: Group insights into logical thematic chapters (e.g., 'Engineering & AI', 'Business Strategy', 'Personal Mastery').\n"
            "3. VALUE: For each section, provide a brief 'Key Takeaway' that synthesizes the multiple insights in that group.\n"
            "4. FORMATTING: Use clean, beautiful Markdown headers and lists. Avoid any JSON or technical artifacts.\n"
            "\nCRITICAL: Write the final newsletter body directly to the file `" + rel_output + "`. "
            "Do not ask for confirmation. Once written, output 'SUCCESS' to the console. Output ONLY the human-readable newsletter to the file."
        )

        command = [
            "kimi",
            "--yes",
            "--work-dir", KMS_DIR,
            "-p", premium_prompt
        ]

        print_log(f"Starting Kimi synthesis for {len(json_files)} files...")
        subprocess.run(command, cwd=KMS_DIR, capture_output=False) # Let it run to file
        
        if os.path.exists(temp_output_path):
            with open(temp_output_path, "r", encoding="utf-8") as f:
                synthesized_text = f.read().strip()
            
            # Clean up
            if os.path.exists(temp_input_path): os.remove(temp_input_path)
            if os.path.exists(temp_output_path): os.remove(temp_output_path)
            
            if synthesized_text:
                return synthesized_text, json_files
            else:
                print_log("Kimi generated an empty output file. Falling back to raw JSON.")
                return raw_payload, json_files
        else:
            print_log("Kimi failed to generate the output file. Falling back to raw JSON.")
            if os.path.exists(temp_input_path): os.remove(temp_input_path)
            return raw_payload, json_files

    except Exception as e:
        print_log(f"Error during Kimi synthesis: {e}")
        if os.path.exists(temp_input_path): os.remove(temp_input_path)
        return raw_payload, json_files

def send_email(subject: str, body: str) -> bool:
    """Sends an email using SMTP."""
    if not EMAIL_SENDER or not EMAIL_PASSWORD:
        print_log("Email credentials not found in .env. Skipping email.")
        return False

    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECIPIENT

    try:
        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        print_log(f"Successfully sent daily recap email to {EMAIL_RECIPIENT}")
        return True
    except Exception as e:
        print_log(f"Failed to send email: {e}")
        return False

if __name__ == "__main__":
    print_log("Starting Stage 5: Daily Recap Email")
    recap_text, processed_files = process_pending_insights()
    
    if not processed_files:
        print_log("No new insights to email.")
    else:
        today_date = datetime.now().strftime("%B %d, %Y")
        success = send_email(f"Second Brain Daily Recap: {today_date}", recap_text)
        
        if success:
            print_log(f"Moving {len(processed_files)} files to emailed archive.")
            for f in processed_files:
                try:
                    dest = os.path.join(EMAILED_DIR, os.path.basename(f))
                    shutil.move(f, dest)
                except Exception as e:
                    print_log(f"Error moving {f}: {e}")
        else:
            print_log("Email failed to send. Files remain in archive for next attempt.")

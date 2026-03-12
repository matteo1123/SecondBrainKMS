import os
import smtplib
from email.message import EmailMessage
import glob
import json
import subprocess
import tempfile
from datetime import datetime
from dotenv import load_dotenv
from typing import List

# Load environment variables
KMS_DIR = r"C:\Users\matth\OneDrive\Documents\coding projects\SecondBrainKMS"
load_dotenv(os.path.join(KMS_DIR, ".env"))

# Directories
READY_QUEUE = os.path.join(KMS_DIR, "queue", "04_ready_to_embed")

# Email credentials (recommend Gmail with App Password)
EMAIL_SENDER = os.environ.get("RECAP_EMAIL_SENDER")  # e.g., your_email@gmail.com
EMAIL_PASSWORD = os.environ.get("RECAP_EMAIL_PASSWORD") # e.g., your 16-char app password
EMAIL_RECIPIENT = os.environ.get("RECAP_EMAIL_RECIPIENT", EMAIL_SENDER) # Defaults to sending to yourself

def print_log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}")

def process_today_insights() -> str:
    """Reads all JSON insights generated today and concatenates them for the email body."""
    # Note: Kimi outputs the insights as JSON during Stage 2.
    # In Stage 4, they are moved to archive, but for this step we'll assume we run
    # right after Stage 4 (or we just look in the archive for files modified today).
    # Since Stage 4 moves them to archive, let's look in the archive directory.
    
    archive_dir = os.path.join(KMS_DIR, "queue", "archive")
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    json_files = glob.glob(os.path.join(archive_dir, "*.json"))
    
    # Filter for files modified today
    today_files = []
    for f in json_files:
        mod_time = datetime.fromtimestamp(os.path.getmtime(f)).strftime("%Y-%m-%d")
        if mod_time == today_str:
            today_files.append(f)
            
    if not today_files:
        return "No new insights captured today."

    summary_text = f"Here are your high-density insights captured today ({today_str}):\n\n"
    
    for filepath in today_files:
        filename = os.path.basename(filepath)
        summary_text += f"-- From: {filename} --\n"
        
        try:
            with open(filepath, "r", encoding="utf-8") as file:
                data = json.load(file)
                summary_text += json.dumps(data, indent=2) + "\n\n"
        except Exception as e:
            summary_text += f"[Error reading file: {e}]\n\n"
            
    print_log("Synthesizing insights with Kimi...")
    
    # Write the raw JSON dump to a temporary file
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt", encoding="utf-8") as temp_file:
        temp_file.write(summary_text)
        temp_file_path = temp_file.name

    prompt = (
        f"Please read the specific file `{temp_file_path}` which contains JSON insights from my day "
        "(from NoteTaker audio and screen text). Please write a cohesive, well-formatted, and concise Daily Recap "
        "email that synthesizes all this information. Do not just list the JSON; group related items, "
        "highlight the most important facts/decisions/tasks, and write it in a professional but conversational tone "
        "addressed to me. Output ONLY the email body."
    )

    command = [
        "kimi",
        "--yes",
        "--work-dir", KMS_DIR,
        "-p", prompt
    ]

    try:
        # Run Kimi and capture stdout
        result = subprocess.run(command, cwd=KMS_DIR, capture_output=True, text=True)
        if result.returncode == 0:
            synthesized_text = result.stdout.strip()
            # Clean up the temp file
            os.remove(temp_file_path)
            
            # If Kimi output is completely empty, fallback to raw text
            if synthesized_text:
                return synthesized_text
            else:
                return summary_text
        else:
            print_log(f"Kimi exited with code {result.returncode}. Falling back to raw JSON.")
            os.remove(temp_file_path)
            return summary_text
    except Exception as e:
        print_log(f"Failed to execute Kimi CLI for summarization: {e}. Falling back to raw JSON.")
        os.remove(temp_file_path)
        return summary_text

def send_email(subject: str, body: str):
    """Sends an email using SMTP (e.g., Gmail)."""
    if not EMAIL_SENDER or not EMAIL_PASSWORD:
        print_log("Email credentials not found in .env (RECAP_EMAIL_SENDER, RECAP_EMAIL_PASSWORD). Skipping email.")
        return False

    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECIPIENT

    try:
        # Assuming Gmail SMTP. Change server/port if using a different provider.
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
    today_insights = process_today_insights()
    
    if today_insights == "No new insights captured today.":
        print_log(today_insights)
    else:
        today_date = datetime.now().strftime("%B %d, %Y")
        send_email(f"Second Brain Daily Recap: {today_date}", today_insights)

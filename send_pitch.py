# send_pitch.py - Automated Email Pitch Sender for BridgeForge
import os
import csv
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Path configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(BASE_DIR, ".env")
HISTORY_FILE = os.path.join(BASE_DIR, "outreach_history.csv")

DEFAULT_ENV_CONTENT = """# BridgeForge Email Credentials Configuration
# Replace the values below with your email credentials

SENDER_EMAIL=your_new_email@gmail.com
SENDER_PASSWORD=your_16_character_app_password
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
"""

def load_env():
    """Load credentials from .env file or create one if missing."""
    if not os.path.exists(ENV_FILE):
        with open(ENV_FILE, "w") as f:
            f.write(DEFAULT_ENV_CONTENT)
        print(f"[!] Created config file: {ENV_FILE}")
        print("[!] Please open the .env file and enter your new email credentials before running.")
        return None

    config = {}
    with open(ENV_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                key, val = line.split("=", 1)
                config[key.strip()] = val.strip()
    return config

def log_outreach(biz_name, biz_email, biz_url, subject, body):
    """Log successfully sent emails to a local CSV file."""
    file_exists = os.path.exists(HISTORY_FILE)
    with open(HISTORY_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Timestamp", "Business Name", "Email Address", "Website", "Subject"])
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            biz_name,
            biz_email,
            biz_url,
            subject
        ])
    print(f"[+] Logged outreach in outreach_history.csv")

def send_email(config, recipient_email, subject, body):
    """Send SMTP email using credentials."""
    sender_email = config.get("SENDER_EMAIL")
    sender_password = config.get("SENDER_PASSWORD")
    smtp_server = config.get("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(config.get("SMTP_PORT", 587))

    if "your_new_email" in sender_email or "app_password" in sender_password:
        print("[!] Error: You must update the .env file with your actual email credentials first.")
        return False

    # Build email envelope
    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = recipient_email
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))

    context = ssl.create_default_context()
    
    try:
        print(f"[~] Connecting to SMTP Server ({smtp_server}:{smtp_port})...")
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.ehlo()
        server.starttls(context=context) # Secure the connection
        server.ehlo()
        print("[~] Logging in...")
        server.login(sender_email, sender_password)
        print(f"[~] Sending pitch email to {recipient_email}...")
        server.sendmail(sender_email, recipient_email, message.as_string())
        server.quit()
        print("[+] Email sent successfully!")
        return True
    except Exception as e:
        print(f"[!] SMTP Error: {e}")
        print("[!] Tip: If using Gmail, make sure you are using a 16-character 'App Password' instead of your main password.")
        return False

def generate_pitch(biz_name, biz_url, sender_name="James", agency_name="BridgeForge Consulting"):
    """Generate the outcome-focused pitch body."""
    subject = f"Quick question about {biz_name}'s lead responses (from a DFW local)"
    body = f"""Hi team at {biz_name},

I was looking at your estimate request form on {biz_url} today and noticed a common operational leak:

Right now, if a homeowner submits a request at 7:00 PM after a storm, that lead sits in an inbox waiting for a manual email reply tomorrow morning. In Dallas, they've usually contacted 2 other contractors by then. 

I help local businesses plug this gap by building automated "Speed-to-Lead" systems. 

Within 45 seconds of a form submission, the system automatically sends a personalized SMS to the homeowner to book an inspection, while instantly dialing your sales estimator's mobile.

We delete the manual typing and booking friction.

If I sent you a quick, 2-minute video blueprint of how this would look for {biz_name}, would you be open to checking it out?

Best,
{sender_name}
{agency_name}
"""
    return subject, body

def main():
    print("=== BridgeForge Email Automation Tool ===")
    config = load_env()
    if not config:
        return

    # Prompt user for target details
    print("\n--- Enter Target Details ---")
    biz_name = input("Business Name: ").strip()
    if not biz_name:
        print("[!] Business Name is required.")
        return
        
    biz_url = input("Website URL: ").strip()
    if not biz_url:
        print("[!] Website URL is required.")
        return
        
    biz_email = input("Recipient Email Address: ").strip()
    if not biz_email:
        print("[!] Recipient Email is required.")
        return

    sender_name = config.get("SENDER_NAME", "James")
    agency_name = config.get("AGENCY_NAME", "BridgeForge Consulting")
    subject, body = generate_pitch(biz_name, biz_url, sender_name, agency_name)

    print("\n--- Email Preview ---")
    print(f"To: {biz_email}")
    print(f"Subject: {subject}")
    print("-" * 40)
    print(body)
    print("-" * 40)

    confirm = input("Confirm send email? (yes/no): ").strip().lower()
    if confirm in ["y", "yes"]:
        success = send_email(config, biz_email, subject, body)
        if success:
            log_outreach(biz_name, biz_email, biz_url, subject, body)
    else:
        print("[-] Cancelled.")

if __name__ == "__main__":
    main()

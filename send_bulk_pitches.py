# send_bulk_pitches.py - Safe Batch Pitch Sender for BridgeForge
import os
import re
import csv
import time
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Path Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(BASE_DIR, ".env")
HISTORY_FILE = os.path.join(BASE_DIR, "outreach_history.csv")

def is_valid_email(email):
    """Validate email format and filter out template placeholders/invalid file extensions."""
    if not email:
        return False
    email = email.strip().lower()
    if email == "unknown":
        return False
        
    # Skip placeholders/fake patterns
    invalid_patterns = [
        "your.name", "yourname", "provider.com", "example.com", "domain.com", "bugs@bunny.com",
        "@example", "@test", "@domain", "test@test.com", "admin@email.com", "info@email.com"
    ]
    if any(pat in email for pat in invalid_patterns):
        return False
        
    # Check for invalid file extension endings (assets mistakenly scraped)
    invalid_endings = [".webp", ".png", ".jpg", ".jpeg", ".gif", ".json", ".css", ".js", ".svg", ".ico", ".pdf", ".txt", ".mp4", ".mp3"]
    if any(email.endswith(end) for end in invalid_endings):
        return False
        
    # Simple regex format check
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return False
        
    return True

def load_env():
    """Load email credentials from .env config file."""
    if not os.path.exists(ENV_FILE):
        print(f"[!] Config file missing: {ENV_FILE}. Please setup credentials first.")
        return None
    
    config = {}
    with open(ENV_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                key, val = line.split("=", 1)
                config[key.strip()] = val.strip()
    return config

def get_already_sent_emails():
    """Load previously contacted email addresses from outreach history."""
    sent = set()
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, mode="r", encoding="utf-8") as f:
            reader = csv.reader(f)
            # Skip header if it exists
            next(reader, None)
            for row in reader:
                if len(row) > 2:
                    sent.add(row[2].strip().lower())
    return sent

def log_outreach(biz_name, biz_email, biz_url, subject):
    """Log successfully sent emails to outreach history."""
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

def generate_elite_pitch(lead, sender_name="James", agency_name="BridgeForge Consulting"):
    """Generate dynamic, outcome-focused pitch for elite leads based on industry niche."""
    biz_name = lead.get("Company", "Business Partner")
    biz_url = lead.get("Website", "")
    industry = lead.get("Industry", "Business").lower()
    contact_name = lead.get("Contact Person", "Unknown")
    
    # Personalize greeting if contact name is verified
    greeting = f"Hi {contact_name}," if contact_name and contact_name != "Unknown" else "Hi team,"
    
    # Standard subjects
    subject = f"Quick question about {biz_name}'s lead response times"
    
    if any(ind in industry for ind in ["roofing", "hvac", "plumbing", "pest", "construction", "electrical", "landscaping", "cleaning", "property", "real estate", "insurance", "mortgage"]):
        body = f"""{greeting}
        
I was looking at your website ({biz_url}) and noticed a common operational leak:

When a new lead fills out your contact form, they have to wait for a manual email reply. In your industry, customers usually contact 2 or 3 other local companies. If they wait, they hire whoever calls them back first.

We build automated "Speed-to-Lead" systems for contractors. Within 45 seconds of any form submission, the system automatically sends a personalized text back to the customer to start booking, while instantly alerting your team.

We actually set up an interactive CRM Friction Auditor. You can run a free, live response latency scan for {biz_name} here to see how it works:
👉 https://jameskhele.github.io/bridgeforge-launchpad/

Would you be open to a brief 10-minute Zoom call this week to see a live sandbox demo?

Best,
{sender_name}
{agency_name}
"""
    elif "dental" in industry or "dentist" in industry:
        subject = f"Quick question for {biz_name} (no-show system)"
        body = f"""{greeting}
        
I was looking at your practice online ({biz_url}) and wanted to share a solution to a common administrative leak:

Most clinics lose thousands of dollars each month from patient no-shows or last-minute cancellations, and front desk staff spend hours playing phone tag to fill those empty slots.

We build automated "Patient Intake and Reactivation Pipelines". When a patient cancels or needs a reminder, the system automatically texts them to confirm. If they cancel, it immediately texts waitlisted clients in order to backfill the spot in seconds.

We actually set up an interactive Reactivation Auditor. You can run a free, live simulation for {biz_name} here to see how it works:
👉 https://jameskhele.github.io/bridgeforge-launchpad/

Would you be open to a brief 10-minute Zoom call this week to see a live sandbox demo?

Best,
{sender_name}
{agency_name}
"""
    elif "solar" in industry:
        body = f"""{greeting}
        
I was browsing your site ({biz_url}) and noticed you don't have an interactive self-booking widget for consultations.

Most homeowners interested in solar want to check their eligibility and schedule a call immediately, without having to fill out a static form and wait hours for a sales rep to email them back.

We build automated "Self-Booking Pipelines" for solar contractors. It lets qualified leads book directly into your calendar via SMS/web in 10 seconds, which increases appointment close rates by up to 28%.

We actually set up an interactive CRM Friction Auditor. You can run a free, live self-booking audit for {biz_name} here to see how it works:
👉 https://jameskhele.github.io/bridgeforge-launchpad/

Would you be open to a brief 10-minute Zoom call this week to see a live sandbox demo?

Best,
{sender_name}
{agency_name}
"""
    else: # Law Firm or generic fallback
        body = f"""{greeting}
        
I was browsing your services on ({biz_url}) and noticed a common B2B operational leak:

When a new client reaches out, the response time is delayed by manual intake processes (like conflict checks or scheduling consultations). In high-ticket services, clients often sign with the firm that responds and schedules them first.

We build custom middleware automation that instantly parses new client queries, runs database conflict checks in 2 seconds, and auto-sends a scheduler link to the client.

We actually set up an interactive CRM Friction Auditor. You can run a free, live operational scan for {biz_name} here to see how it works:
👉 https://jameskhele.github.io/bridgeforge-launchpad/

Would you be open to a brief 10-minute Zoom call this week to see a live sandbox demo?

Best,
{sender_name}
{agency_name}
"""
    return subject, body

def send_bulk_campaign(limit=50, input_file=None):
    """Read scraped leads and send emails sequentially with safe anti-spam delays."""
    print("=== BridgeForge Safe Batch Email Sender ===")
    config = load_env()
    if not config:
        return

    sender_email = config.get("SENDER_EMAIL")
    sender_password = config.get("SENDER_PASSWORD")
    smtp_server = config.get("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(config.get("SMTP_PORT", 587))
    sender_name = config.get("SENDER_NAME", "James")
    agency_name = config.get("AGENCY_NAME", "BridgeForge Consulting")

    # Determine leads file
    if input_file:
        leads_csv = os.path.join(BASE_DIR, input_file)
    else:
        # Auto-detect elite_leads.csv first, then fall back to leads_to_pitch.csv
        elite_path = os.path.join(BASE_DIR, "elite_leads.csv")
        dfw_path = os.path.join(BASE_DIR, "leads_to_pitch.csv")
        if os.path.exists(elite_path):
            leads_csv = elite_path
        elif os.path.exists(dfw_path):
            leads_csv = dfw_path
        else:
            print(f"[!] No leads CSV file found. Please run lead research first.")
            return

    print(f"[~] Using source leads file: {os.path.basename(leads_csv)}")

    # Load leads
    leads = []
    with open(leads_csv, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Skip invalid/Unknown email rows and generic placeholders
            if row.get("Email") and is_valid_email(row["Email"]):
                leads.append(row)

    if not leads:
        print(f"[!] No valid leads with emails found in {os.path.basename(leads_csv)}.")
        return

    sent_set = get_already_sent_emails()
    unsent_leads = [l for l in leads if l["Email"].strip().lower() not in sent_set]

    print(f"[+] Total Leads Loaded: {len(leads)}")
    print(f"[+] Already Contacted: {len(sent_set)}")
    print(f"[+] Unsent Leads Remaining: {len(unsent_leads)}")

    if not unsent_leads:
        print("[!] No new unsent leads to process.")
        return

    # Determine batch count
    batch_size = min(limit, len(unsent_leads))
    print(f"[~] Initiating batch run of {batch_size} emails...")

    # Establish SMTP connection
    context = ssl.create_default_context()
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(sender_email, sender_password)
    except Exception as e:
        print(f"[!] SMTP Connection failed: {e}")
        return

    emails_sent = 0
    is_elite = "elite_leads.csv" in leads_csv.lower()
    
    for i, lead in enumerate(unsent_leads[:batch_size]):
        recipient_email = lead["Email"]
        biz_url = lead["Website"]
        
        if is_elite:
            biz_name = lead["Company"]
            subject, body = generate_elite_pitch(lead, sender_name, agency_name)
        else:
            biz_name = lead["Business Name"]
            subject = lead["Pitch Subject"]
            body = lead["Pitch Body"]

        print(f"\n[~] [{i+1}/{batch_size}] Preparing mail to {biz_name} ({recipient_email})...")
        
        # Setup MIME message
        message = MIMEMultipart()
        message["From"] = sender_email
        message["To"] = recipient_email
        message["Subject"] = subject
        message.attach(MIMEText(body, "plain"))

        # Try sending, re-connecting if the connection dropped
        sent_success = False
        for attempt in range(2):
            try:
                # Test connection or reconnect if server is None or disconnected
                try:
                    server.noop()
                except:
                    print("[~] SMTP server disconnected. Re-connecting...")
                    server = smtplib.SMTP(smtp_server, smtp_port)
                    server.ehlo()
                    server.starttls(context=context)
                    server.ehlo()
                    server.login(sender_email, sender_password)
                
                server.sendmail(sender_email, recipient_email, message.as_string())
                print(f"[+] Email delivered to {recipient_email}")
                log_outreach(biz_name, recipient_email, biz_url, subject)
                emails_sent += 1
                sent_success = True
                break
            except Exception as mail_err:
                print(f"[!] Send attempt {attempt+1} failed: {mail_err}")
                time.sleep(2)
        
        if not sent_success:
            print(f"[!] Skipping {recipient_email} due to sending failure.")

        # Anti-spam delay (30-60 seconds between emails)
        if i < batch_size - 1:
            delay = 35
            print(f"[~] Sleeping for {delay} seconds to safeguard sender reputation...")
            time.sleep(delay)

    # Cleanup SMTP connection safely
    try:
        server.quit()
    except:
        pass
    print(f"\n=== Batch Run Finished: {emails_sent} emails successfully delivered. ===")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="BridgeForge Safe Bulk Email Sender")
    parser.add_argument("--limit", type=int, default=50, help="Number of emails to send in this batch (default: 50)")
    parser.add_argument("--file", type=str, default=None, help="Specific CSV file to load leads from")
    args = parser.parse_args()
    
    send_bulk_campaign(limit=args.limit, input_file=args.file)

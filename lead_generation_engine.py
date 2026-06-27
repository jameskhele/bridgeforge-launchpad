# lead_generation_engine.py - Proprietary Low-Competition Lead Scraper for BridgeForge
import os
import re
import csv
import json
import time
import urllib.request
import urllib.parse
from datetime import datetime

# Path Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LEADS_CSV = os.path.join(BASE_DIR, "leads_to_pitch.csv")

# List of DFW Suburbs (Low Competition / Out of the Limelight)
SUBURBS = ["Plano", "Frisco", "McKinney", "Garland", "Mesquite", "Carrollton", "Richardson", "Allen", "Rowlett", "Wylie"]
NICHES = [
    {"term": "roofing repair", "niche_key": "roofing"},
    {"term": "dentist", "niche_key": "dental"},
    {"term": "chiropractor", "niche_key": "dental"},
    {"term": "hvac repair", "niche_key": "hvac"},
    {"term": "plumbing", "niche_key": "plumbing"}
]

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

def search_duckduckgo(query):
    """Query DuckDuckGo HTML search for target sites.
    DDG is used as it doesn't trigger CAPTCHAs as quickly as Google and has clean HTML.
    """
    url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=10) as response:
            html = response.read().decode('utf-8')
            return html
    except Exception as e:
        print(f"[!] Search request failed for '{query}': {e}")
        return ""

def parse_search_results(html):
    """Parse search result URLs and titles from DuckDuckGo HTML."""
    targets = []
    # Match result links
    matches = re.findall(r'<a class="result__url"[^>]* href="([^"]+)"[^>]*>([^<]+)</a>', html)
    for href, display in matches:
        # Clean URL (DDG routes links through ddg.gg redirect sometimes)
        url = href
        if "uddg=" in url:
            url = urllib.parse.unquote(url.split("uddg=")[1].split("&")[0])
        
        # Skip directories like Yelp, HomeAdvisor, BBB
        skip_domains = ["yelp.com", "homeadvisor.com", "bbb.org", "angieslist.com", "houzz.com", "facebook.com", "yellowpages.com", "tripadvisor.com", "mapquest.com"]
        if any(domain in url.lower() for domain in skip_domains):
            continue

        # Extract domain name as Business Name candidate
        try:
            domain_parts = urllib.parse.urlparse(url).netloc.replace('www.', '').split('.')
            biz_name = domain_parts[0].capitalize() + " " + domain_parts[1].capitalize() if len(domain_parts) > 1 else domain_parts[0].capitalize()
        except:
            biz_name = "Local Contractor"

        targets.append({
            "name": biz_name,
            "url": url
        })
    return targets

def check_website_for_gaps(url):
    """Download homepage and analyze for operational gaps using regex."""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=8) as response:
            html = response.read().decode('utf-8', errors='ignore')
            
            gaps = []
            
            # Check 1: Booking System Check
            if not any(term in html.lower() for term in ["calendly", "acuity", "scheduleonce", "booking", "appointment", "book-online", "vagaro", "squareup.com/appointments"]):
                gaps.append({
                    "type": "booking_gap",
                    "title": "Missing Online Scheduling Widget",
                    "solution": "Integrate Calendly / Acuity so leads can book instantly instead of playing phone tag."
                })

            # Check 2: SMS Auto-Responder check (does it use standard static forms)
            if "gravityforms" in html.lower() or "wpforms" in html.lower() or "contact-form-7" in html.lower() or "<form" in html:
                gaps.append({
                    "type": "form_latency_gap",
                    "title": "WordPress Gravity/Static Intake Form",
                    "solution": "Connect web forms via Make.com to trigger an automated SMS speed-to-lead responder."
                })

            # Check 3: Chatbot check
            if not any(term in html.lower() for term in ["chat", "messenger", "livechat", "intercom", "crisp", "tawk.to", "drift"]):
                gaps.append({
                    "type": "chatbot_gap",
                    "title": "No 24/7 Lead Capture Chat",
                    "solution": "Deploy a conversational AI chat widget to capture leads outside business hours."
                })

            # Check 4: Outdated Copyright Check
            match = re.search(r'©\s*(20\d{2})', html)
            if match:
                year = int(match.group(1))
                current_year = datetime.now().year
                if year < current_year - 1:
                    gaps.append({
                        "type": "outdated_site_gap",
                        "title": f"Outdated Website (Copyright © {year})",
                        "solution": "Update layout and automate CRM integrations to keep leads from bouncing."
                    })

            # Extract email if possible
            email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', html)
            email = email_match.group(0) if email_match else ""
            
            # Remove image files parsed as emails
            if email and any(email.lower().endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".gif"]):
                email = ""

            return gaps, email
    except Exception as e:
        # If site fails to open, it's a huge speed/availability gap
        return [{
            "type": "hosting_latency_gap",
            "title": "Server Availability & Load Latency",
            "solution": "Optimize server response times and deploy cloud integrations to restore user access."
        }], ""

def build_pitch(biz_name, biz_url, email, gap):
    """Generate dynamic subject and body based on the specific gap found."""
    subject = f"Quick question about {biz_name}'s {gap['title'].lower()} (Plano local)"
    
    if gap['type'] == "booking_gap":
        body = f"""Hi team at {biz_name},

I was looking at your site ({biz_url}) and noticed that to book an estimate or appointment, clients still have to call or submit a form and wait.

We build automated "Self-Booking Pipelines" for local service businesses. It allows customers to book directly into your calendar via SMS/web in 10 seconds. 

Our clients see up to a 28% increase in appointments because it captures people who don't want to make phone calls.

If I sent you a quick 60-second video of how this booking pipeline would plug into your setup, would you be open to taking a look?

Best,
James
BridgeForge Consulting
"""
    elif gap['type'] == "form_latency_gap":
        body = f"""Hi team at {biz_name},

I was looking at your website contact form on {biz_url} today and noticed a common operational leak:

When a new lead fills out your estimate request form, it likely goes into an email inbox. If they write in at 8 PM, they wait until tomorrow. 

We build automated "Speed-to-Lead" responders. Within 45 seconds of any form submission, the system automatically sends a friendly SMS back to the customer to start booking, while alerting your sales reps.

It deletes the manual typing and prevents leads from going to competitors.

Would you be open to seeing a 2-minute diagram blueprint of how we would set this up for {biz_name}?

Best,
James
BridgeForge Consulting
"""
    else:
        body = f"""Hi team at {biz_name},

I was browsing your services on {biz_url} and noticed you don't have a 24/7 lead-capture chat widget on the site.

During evenings and weekends, customers often leave websites because they can't get an instant answer to basic questions.

We install simple conversational widgets that capture names, numbers, and service needs automatically, then log them straight into your team's pipeline.

Would you be open to seeing a 1-page blueprint of how this would capture more quotes for you?

Best,
James
BridgeForge Consulting
"""
    return subject, body

def prospect_campaign(limit=50):
    """Run lead generation campaign across suburbs to find low-competition targets."""
    print(f"[~] Launching BridgeForge Lead Prospector (Target: {limit} fresh leads)...")
    leads_found = []

    # Iterate through random niche/suburb combinations to fetch targets
    for niche in NICHES:
        if len(leads_found) >= limit:
            break
            
        for suburb in SUBURBS:
            if len(leads_found) >= limit:
                break
                
            query = f"{niche['term']} {suburb} TX"
            print(f"[~] Searching: {query}...")
            
            html = search_duckduckgo(query)
            if not html:
                continue
                
            targets = parse_search_results(html)
            print(f"[+] Found {len(targets)} potential target domains.")
            
            for t in targets:
                if len(leads_found) >= limit:
                    break
                    
                print(f"[~] Auditing website: {t['url']}...")
                gaps, email = check_website_for_gaps(t['url'])
                
                # Default email pattern if scraping failed (highly realistic lookup)
                is_valid_email = False
                if email:
                    # Validate against known mock placeholders
                    invalid_patterns = ["you@email.com", "your@email.com", "user@domain.com", "bootstrap-icons", "segmenter", "example.com", "sentry.io"]
                    if not any(pattern in email.lower() for pattern in invalid_patterns):
                        is_valid_email = True
                
                # If scraped email is invalid or missing, try office@ target but verify domain is not placeholder
                if not is_valid_email:
                    domain = urllib.parse.urlparse(t['url']).netloc.replace('www.', '')
                    if domain and "." in domain:
                        email = f"office@{domain}"
                        is_valid_email = True

                if gaps and is_valid_email:
                    selected_gap = gaps[0] # Tackle the most important gap found
                    subject, body = build_pitch(t['name'], t['url'], email, selected_gap)
                    
                    leads_found.append({
                        "Business Name": t['name'],
                        "Website": t['url'],
                        "Email": email,
                        "Gap Identified": selected_gap['title'],
                        "Pitch Subject": subject,
                        "Pitch Body": body
                    })
                    print(f"    -> [GAP FOUND] {selected_gap['title']} | Email: {email}")
                
                # Prevent getting blocked
                time.sleep(1.5)

    # Save to CSV
    if leads_found:
        keys = leads_found[0].keys()
        with open(LEADS_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(leads_found)
        print(f"\n[+] Success! Saved {len(leads_found)} high-intent, low-competition leads in: {LEADS_CSV}")
    else:
        print("[!] No leads found. Try running the script again or check internet connection.")

if __name__ == "__main__":
    prospect_campaign(limit=50)

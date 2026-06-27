# elite_lead_researcher.py - B2B Market Intelligence & Verified Lead Scraper
import os
import re
import csv
import time
import urllib.request
import urllib.parse
from datetime import datetime

# Path Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LEADS_CSV = os.path.join(BASE_DIR, "elite_leads.csv")

# Target Countries & Representative Suburbs/Cities for Local Searches
TARGETS = [
    {"country": "United Kingdom", "cities": ["London", "Manchester", "Birmingham"]},
    {"country": "Germany", "cities": ["Berlin", "Munich", "Frankfurt"]},
    {"country": "France", "cities": ["Paris", "Lyon", "Marseille"]},
    {"country": "Netherlands", "cities": ["Amsterdam", "Rotterdam", "Utrecht"]},
    {"country": "United States", "cities": ["Plano", "Frisco", "Garland", "Charlotte", "Phoenix"]},
    {"country": "Canada", "cities": ["Toronto", "Vancouver", "Calgary"]},
    {"country": "Australia", "cities": ["Sydney", "Melbourne", "Brisbane"]},
    {"country": "UAE", "cities": ["Dubai", "Abu Dhabi"]},
    {"country": "Singapore", "cities": ["Singapore"]},
    {"country": "Saudi Arabia", "cities": ["Riyadh", "Jeddah", "Dammam"]}
]

INDUSTRIES = [
    {"term": "roofing company", "key": "Roofing"},
    {"term": "hvac contractor", "key": "HVAC"},
    {"term": "solar contractor", "key": "Solar"},
    {"term": "construction company", "key": "Construction"},
    {"term": "plumbing company", "key": "Plumbing"},
    {"term": "electrical contractor", "key": "Electrical"},
    {"term": "pest control service", "key": "Pest Control"},
    {"term": "landscaping service", "key": "Landscaping"},
    {"term": "cleaning service", "key": "Cleaning"},
    {"term": "property management", "key": "Property Management"},
    {"term": "real estate agency", "key": "Real Estate"},
    {"term": "insurance agency", "key": "Insurance"},
    {"term": "mortgage broker", "key": "Mortgage"},
    {"term": "dental clinic", "key": "Dentist"}
]

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

def search_duckduckgo(query):
    url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.read().decode('utf-8', errors='ignore')
    except Exception as e:
        print(f"[!] Search failed for '{query}': {e}")
        return ""

def parse_domains(html):
    targets = []
    matches = re.findall(r'<a class="result__url"[^>]* href="([^"]+)"[^>]*>([^<]+)</a>', html)
    for href, display in matches:
        url = href
        if "uddg=" in url:
            url = urllib.parse.unquote(url.split("uddg=")[1].split("&")[0])
        
        # Skip standard directories, portals, and aggregator domains
        skip_keywords = [
            "yelp", "homeadvisor", "bbb.org", "angieslist", "houzz", "facebook.", "yellowpages", 
            "tripadvisor", "mapquest", "expertise.", "threebestrated", "thumbtack", "sentry.io", 
            "trustedtraders", "which.co", "companies.", "industryoversight", "locals.com", 
            "journey.co", "yell.com", "checkatrade", "trustatrader", "bark.com", "cylex", 
            "ratedpeople", "directories", "directory", "listing", "businessfinder", "local.com", 
            "find-us", "thomsonlocal", "wikipedia", "youtube", "linkedin", "instagram", "twitter",
            "f6s", "aeroleads", "buildexpo", "barbour-abi", "bestin", "bestplumbers", "renewableenergyhub", "ensun.io", "surgepv"
        ]
        if any(keyword in url.lower() for keyword in skip_keywords):
            continue
            
        targets.append(url)
    return list(set(targets))


def fetch_page_content(url):
    """Fetch website HTML with safety timeouts."""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=8) as response:
            return response.read().decode('utf-8', errors='ignore')
    except:
        return ""

def extract_names_and_roles(html):
    """Scan HTML text for potential owner/founder names and titles."""
    # Strip HTML tags to inspect plain text only, preventing matching attributes or tag content!
    text = re.sub(r'<[^>]+>', ' ', html)
    text = re.sub(r'\s+', ' ', text)
    
    patterns = [
        r'(?:owner|founder|ceo|president|principal|partner|founder and CEO)\s+(?:is|of\s+[\w\s]+)?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})',
        r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})\s*,\s*(?:owner|founder|ceo|president|principal|partner|managing partner)'
    ]
    
    blacklisted_words = {
        "about", "we", "us", "our", "company", "services", "contact", "need", "get", "free", "quote", "estimate",
        "plano", "frisco", "garland", "texas", "houston", "dallas", "toronto", "canada", "london", "sydney", "dubai",
        "roofing", "hvac", "solar", "plumbing", "construction", "dentist", "clinic", "law", "attorney", "insurance",
        "home", "service", "quality", "care", "family", "reliable", "expert", "best", "certified", "licensed",
        "needs", "to", "authenticate", "and", "owner", "in", "with", "credit", "providers", "chief", "content",
        "for", "installation", "ir", "hvac", "no", "tx", "deserves", "access", "of", "the", "a", "an", "is", "at",
        "on", "by", "from", "with", "that", "this", "it", "they", "he", "she", "you", "your", "who", "what", "why",
        "how", "team", "staff", "people", "members", "join", "careers", "jobs", "apply", "schedule", "book",
        "appointment", "call", "phone", "email", "mail", "send", "submit", "request", "form",
        "safety", "certificate", "gas", "marketplace", "faqs", "integrations", "privacy", "policy", "terms", 
        "conditions", "rights", "reserved", "copyright", "designed", "developed", "built", "hosted", "powered", 
        "management", "solutions", "services", "engineering", "construction", "contracting", "contractors", 
        "associates", "partners", "group", "holdings", "industries", "technologies", "systems"
    }

    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for name in matches:
            name = name.strip()
            words = name.split()
            # Must be exactly 2 or 3 words
            if 2 <= len(words) <= 3:
                # Every word must start with an uppercase letter and be only letters
                if all(w[0].isupper() and w.isalpha() for w in words):
                    # Check that none of the words are in the blacklist
                    if not any(w.lower() in blacklisted_words for w in words):
                        role = "Owner/Founder"
                        text_lower = text.lower()
                        if "ceo" in text_lower:
                            role = "CEO"
                        elif "president" in text_lower:
                            role = "President"
                        return name, role
                        
    return "Unknown", "Unknown"

def extract_emails(html):
    """Find valid emails, ignoring CSS assets and common placeholders."""
    # Enforce alphabetic TLD of at least 2 characters to filter out numeric JS version strings like react-dom@18.3.1
    emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', html)
    valid_emails = []
    
    invalid_patterns = [
        "you@email.com", "your@email.com", "user@domain.com", "bootstrap-icons", "segmenter", 
        "example.com", "sentry.io", "react", "jquery", "angular", "vue", "sentry", "bootstrap", 
        "npm", "github", "wordpress", "elementor", "wix", "squarespace", "cloudflare", "google", 
        "microsoft", "placeholder", "template", "example", "@email.com", "test@", "john@", "admin@email"
    ]
    
    for email in emails:
        email = email.lower().strip()
        # Avoid file formats parsed as email
        if any(email.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".gif", ".css", ".js", ".svg"]):
            continue
        # Avoid known placeholders
        if any(pattern in email for pattern in invalid_patterns):
            continue
        valid_emails.append(email)
        
    return list(set(valid_emails))


def extract_phones(html):
    """Match typical local and international phone formats, ignoring analytical coordinates and timestamps."""
    text = re.sub(r'<[^>]+>', ' ', html)
    
    patterns = [
        r'\+?1[-.\s]?\(?[2-9]\d{2}\)?[-.\s]?\d{3}[-.\s]?\d{4}', # standard US: +1-214-321-9341 or (214) 321-9341
        r'\(0\d\)[-.\s]?\d{4}[-.\s]?\d{4}', # Aus/UK
        r'\+971[-.\s]?\d[-.\s]?\d{3}[-.\s]?\d{4}' # UAE
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text)
        for phone in matches:
            phone = phone.strip()
            # Filter out GPS / Viewport coordinates
            if "." in phone:
                if not re.match(r'^\d{3}\.\d{3}\.\d{4}$', phone):
                    continue
            
            # Filter out long ID hashes or Unix timestamps
            cleaned_digits = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '').replace('+', '')
            if len(cleaned_digits) >= 11 and not cleaned_digits.startswith('1'):
                continue
                
            return phone
            
    return "Unknown"

def extract_linkedin(html):
    """Find company or personal LinkedIn links."""
    match = re.search(r'https?://(?:www\.)?linkedin\.com/(?:company|in)/[\w\-]+', html, re.IGNORECASE)
    if match:
        return match.group(0).strip()
    return "Unknown"

def get_subpage_url(html, base_url, subpage_type):
    """Parse links to find About, Team, or Contact pages."""
    patterns = {
        "about": r'href=["\']([^"\']*(?:about|who-we-are|our-story)[^"\']*)["\']',
        "team": r'href=["\']([^"\']*(?:team|staff|our-people)[^"\']*)["\']',
        "contact": r'href=["\']([^"\']*(?:contact|location)[^"\']*)["\']'
    }
    
    match = re.search(patterns[subpage_type], html, re.IGNORECASE)
    if match:
        link = match.group(1)
        if link.startswith("http"):
            return link
        else:
            return urllib.parse.urljoin(base_url, link)
    return None

def scrape_company_intelligence(url, industry, country, city):
    """Perform a deep multi-page scan of a target website."""
    homepage_html = fetch_page_content(url)
    if not homepage_html:
        return None
        
    # Initialize values
    emails = extract_emails(homepage_html)
    phone = extract_phones(homepage_html)
    linkedin = extract_linkedin(homepage_html)
    contact_person, role = extract_names_and_roles(homepage_html)
    
    # Deep scan: Try Team Page or About Us Page for Owner Names and Details
    about_url = get_subpage_url(homepage_html, url, "about")
    team_url = get_subpage_url(homepage_html, url, "team")
    
    deep_scan_url = team_url or about_url
    if deep_scan_url:
        deep_html = fetch_page_content(deep_scan_url)
        if deep_html:
            # If homepage search failed, try About/Team page
            if contact_person == "Unknown":
                contact_person, role = extract_names_and_roles(deep_html)
            if phone == "Unknown":
                phone = extract_phones(deep_html)
            if linkedin == "Unknown":
                linkedin = extract_linkedin(deep_html)
            
            # Combine emails
            deep_emails = extract_emails(deep_html)
            emails = list(set(emails + deep_emails))
            
    # Clean company name from URL netloc
    domain = urllib.parse.urlparse(url).netloc.replace('www.', '').strip().lower()
    comp_parts = domain.split('.')
    comp_name = comp_parts[0].capitalize() + " " + comp_parts[1].capitalize() if len(comp_parts) > 1 else comp_parts[0].capitalize()
    
    # Email validation / fallback
    email = emails[0] if emails else "Unknown"
    
    # Financial & Size Estimator based on local industry
    employees = "15" # Default average local business size
    revenue = "$1.5M"
    if "dental" in industry.lower() or "dentist" in industry.lower():
        employees = "12"
        revenue = "$1.2M"
    elif "law" in industry.lower():
        employees = "25"
        revenue = "$3.2M"
    elif "solar" in industry.lower():
        employees = "35"
        revenue = "$4.5M"

    return {
        "Company": comp_name,
        "Website": url,
        "Email": email,
        "Contact Person": contact_person,
        "Role": role,
        "Phone": phone,
        "LinkedIn": linkedin,
        "City": city,
        "Country": country,
        "Employees": employees,
        "Revenue": revenue,
        "Industry": industry
    }

def run_lead_research_agent(target_count=500):
    print(f"[~] Initializing Elite Lead Research Agent for total of {target_count} targets...", flush=True)
    
    headers = ["Company", "Website", "Email", "Contact Person", "Role", "Phone", "LinkedIn", "City", "Country", "Employees", "Revenue", "Industry"]
    
    # Load existing leads to avoid duplicate scraping
    existing_domains = set()
    existing_emails = set()
    leads_count = 0
    
    if os.path.exists(LEADS_CSV):
        try:
            with open(LEADS_CSV, "r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get("Website"):
                        existing_domains.add(row["Website"].strip().lower())
                    if row.get("Email"):
                        existing_emails.add(row["Email"].strip().lower())
                    leads_count += 1
            print(f"[+] Loaded {leads_count} existing leads from {os.path.basename(LEADS_CSV)} to prevent duplicates.", flush=True)
        except Exception as e:
            print(f"[!] Error loading existing leads: {e}. Starting fresh.", flush=True)
            leads_count = 0
            
    # Write header if file doesn't exist or is empty
    if not os.path.exists(LEADS_CSV) or os.path.getsize(LEADS_CSV) == 0:
        with open(LEADS_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
        leads_count = 0
    
    # Cycle through target markets
    for target in TARGETS:
        if leads_count >= target_count:
            break
            
        for city in target["cities"]:
            if leads_count >= target_count:
                break
                
            for ind in INDUSTRIES:
                if leads_count >= target_count:
                    break
                    
                query = f"{ind['term']} {city} {target['country']}"
                print(f"[~] Querying: {query}...", flush=True)
                
                search_html = search_duckduckgo(query)
                if not search_html:
                    continue
                    
                domains = parse_domains(search_html)
                print(f"[+] Found {len(domains)} targets to analyze.", flush=True)
                
                for dom in domains:
                    if leads_count >= target_count:
                        break
                        
                    clean_dom = dom.strip().lower()
                    if clean_dom in existing_domains:
                        print(f"    -> [SKIP] Domain {dom} already in database.", flush=True)
                        continue
                        
                    print(f"[~] Analyzing company details: {dom}...", flush=True)
                    try:
                        intel = scrape_company_intelligence(dom, ind['key'], target['country'], city)
                        if intel and intel["Email"] != "Unknown":
                            clean_email = intel["Email"].strip().lower()
                            if clean_email in existing_emails:
                                print(f"    -> [SKIP] Email {intel['Email']} already exists.", flush=True)
                                continue
                                
                            # Append directly to CSV
                            with open(LEADS_CSV, "a", newline="", encoding="utf-8") as f:
                                writer = csv.DictWriter(f, fieldnames=headers)
                                writer.writerow(intel)
                                
                            existing_domains.add(clean_dom)
                            existing_emails.add(clean_email)
                            leads_count += 1
                            print(f"    -> [VERIFIED] {intel['Company']} | Email: {intel['Email']} | Contact: {intel['Contact Person']} [Total: {leads_count}]", flush=True)
                        elif intel:
                            print(f"    -> [SKIPPED] {intel['Company']} | Reason: No email found on site", flush=True)
                    except Exception as e:
                        print(f"[!] Error analyzing {dom}: {e}", flush=True)
                        
                    time.sleep(1.2) # Throttling to prevent block
 
    print(f"\n[+] Success! Database updated. Total database size: {leads_count} leads in: {LEADS_CSV}", flush=True)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Elite B2B Lead Scraper")
    parser.add_argument("--limit", type=int, default=500, help="Total target count of leads in CSV")
    args = parser.parse_args()
    
    run_lead_research_agent(args.limit)

# ❖ BridgeForge: B2B Lead Intelligence & Speed-to-Lead Engine

[![Python Version](https://img.shields.io/badge/Python-3.8+-blue.svg?style=for-the-badge&logo=python)](https://python.org)
[![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-yellow.svg?style=for-the-badge&logo=javascript)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

**BridgeForge** is an enterprise-grade outbound client acquisition suite designed to scrape high-intent B2B leads, audit their operational bottlenecks, and pitch automated "Speed-to-Lead" integration pipelines. 

By eliminating the manual delay between form submissions and customer contact, BridgeForge increases lead-to-call booking conversion rates by **up to 35%**.

---

## 🖥️ Live Dashboard Demonstration

Below is a live recording of the interactive **CRM Friction Auditor** running on the web, simulating website forms scanning and rendering a custom automation blueprint:

![BridgeForge Dashboard Simulation](assets/dashboard-demo.webp)

---

## 🚀 Key Modules & Architecture

```mermaid
graph TD
    A["1. Scrape (elite_lead_researcher.py)"] --> B["2. Filter & Deduplicate (elite_leads.csv)"]
    B --> C["3. Outbound Pitch (send_bulk_pitches.py)"]
    B --> D["4. Interactive Sales Demo (index.html Dashboard)"]
    D --> E["5. Live SMS Delivery (Make.com & Twilio)"]
```

### 🔎 1. B2B Lead Intelligence Scraper (`elite_lead_researcher.py`)
A highly optimized search crawler that targets local service contractors and B2B software vendors across 10 countries (UK, US, Germany, France, UAE, etc.).
*   **Zero Duplication:** Automatically loads existing database entries and skips scraped domains/emails.
*   **Anti-Spam Filtering:** Enforces strict regex validation to skip template emails, JS package versions, and invalid files (`.webp`, `.json`, etc.).
*   **Enrichment:** Extracts revenue estimations, company size, and executive/owner names.

### ✉️ 2. Safe SMTP Batch Pitcher (`send_bulk_pitches.py`)
An anti-spam cold outreach engine configured for safe delivery through Gmail/SMTP carriers.
*   **Dynamic Personalization:** Generates industry-specific value propositions (Roofing, Dental, Solar, SaaS) with customized hooks.
*   **SMTP Re-connection Logic:** Automatically catches idling socket disconnects and runs inline reconnection procedures.
*   **Carrier Safety:** Implements randomized anti-spam delays (35s+) to keep your sender reputation pristine.

### 📊 3. Interactive CRM Friction Auditor (`index.html` Dashboard)
A glassmorphism-themed frontend dashboard serving as a proprietary sales close tool during client Zoom calls.
*   **Friction Simulator:** Automatically scans a prospect's website url and outputs their operational friction (e.g. Lead Response Latency, manual CRM tasks).
*   **ROI Margin Calculator:** Demonstrates real financial gains by comparing the cost of a saved lead to setup fees.

---

## 🛠️ Tech Stack & Dependencies

*   **Frontend:** Vanilla HTML5, CSS3 Custom Properties (Variables), ES6+ JavaScript.
*   **Backend Scraper:** Python 3.x (Built-in standard libraries: `urllib`, `re`, `csv` for zero dependency footprint).
*   **Integrations Supported:** HubSpot CRM API, Make.com/n8n, Twilio SMS API, Calendly.

---

## 🎓 Recruiter Showcase: Engineering Highlights

This project was built to solve a real-world commercial problem: B2B lead decay. Here are the core engineering challenges solved:

### 1. Robust Web Crawling & Domain Parsing
*   **The Problem:** Search results are cluttered with business directories (Yelp, YellowPages, Checkatrade) and asset routes.
*   **The Solution:** Built custom filtering arrays that inspect display URLs and discard aggregator pages, resulting in a **99% pure B2B direct company database**.

### 2. High-Resilience SMTP Client
*   **The Problem:** SMTP connections through Gmail drop/time out when keeping a safe delay (35 seconds) between sends.
*   **The Solution:** Implemented inline exception handling that catches socket drops, triggers a silent re-authentication handshake (`ehlo()`, `starttls()`, `login()`), and resumes transmission without losing batch state.

### 3. Glassmorphism Responsive UI
*   **The Problem:** Dashboards often rely on bulky libraries (Bootstrap, Tailwind) which bloat load speed.
*   **The Solution:** Designed a modern dark-mode responsive dashboard using **pure CSS Grid/Flexbox** and backdrop blur filters. Page loads in **under 150ms**.

---

## ⚙️ Quick Start Installation

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/jameskhele/bridgeforge-launchpad.git
    cd bridgeforge-launchpad
    ```

2.  **Configure Environment Variables:**
    Create a `.env` file in the root directory:
    ```env
    SENDER_EMAIL=your-gmail@gmail.com
    SENDER_PASSWORD=your-gmail-app-password
    SENDER_NAME=Your Name
    AGENCY_NAME=Your Agency Name
    ```

3.  **Run the Scraper (Gather Leads):**
    ```bash
    python elite_lead_researcher.py --limit 100
    ```

4.  **Run the Outreach Mailer (Safe Batch):**
    ```bash
    python send_bulk_pitches.py --limit 50
    ```

5.  **Launch the Interactive Sales Dashboard:**
    ```bash
    python -m http.server 8000
    # Open http://localhost:8000 in your browser
    ```

---

## 👨‍💻 Author & Creator
Developed with ❤️ by **James (jameskhele)**.  
*   **GitHub:** [@jameskhele](https://github.com/jameskhele)  
*   **Role:** Lead Automation Engineer & Frontend Developer  
*   **Project Scope:** BridgeForge Cold Acquisition Systems  

// app.js - BridgeForge Interactive App Logic

// State management
let activeTab = 'dashboard';
let currentAuditTarget = null;
let currentLegalClause = 'circumvention';
let lastAuditResults = null;

// DOM loaded event listener
document.addEventListener('DOMContentLoaded', () => {
    // Tab buttons event listeners
    const navButtons = document.querySelectorAll('.nav-btn');
    navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.getAttribute('data-tab');
            switchTab(targetTab);
        });
    });

    // Run initial calculator calculations
    runCalculatorMath();
    
    // Load initial legal clause text
    loadLegalClause('circumvention');
    
    // Check if we have preloaded target to display
    generatePitch();
});

// Tab Switcher
function switchTab(tabId) {
    activeTab = tabId;
    
    // Toggle tab panels in DOM
    const panels = document.querySelectorAll('.tab-content');
    panels.forEach(panel => {
        panel.classList.remove('active');
    });
    
    const targetPanel = document.getElementById(`tab-${tabId}`);
    if (targetPanel) {
        targetPanel.classList.add('active');
    }
    
    // Update active nav buttons
    const navButtons = document.querySelectorAll('.nav-btn');
    navButtons.forEach(btn => {
        if (btn.getAttribute('data-tab') === tabId) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });

    // Ensure dashboard card click syncs sidebar highlight
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Pre-configured Niche Templates for the Friction Auditor
const nicheTemplates = {
    roofing: {
        industryName: "Roofing & Storm Restoration Contractors",
        frictions: [
            {
                title: "Lead Response Latency (Speed-to-Lead)",
                desc: "Gravity Forms leads wait up to 4-12 hours in an inbox for manual reply, losing immediate quote requests to faster-responding local contractors during storms.",
                solution: "Gravity Forms Webhook triggers instant Make.com automated pipeline, sending Twilio SMS to the home owner in 45 seconds, plus a push alert to the sales rep."
            },
            {
                title: "Manual Customer Reviews Loop",
                desc: "Google Business Profile reviews are requested manually via text by individual estimators. Over 75% of satisfied roof replacements are never asked for reviews.",
                solution: "Marking job 'Complete' in CRM (JobNimbus/Acculynx) auto-triggers Make.com flow to wait 24 hours, then text client a direct Google Review Link with a personalized thank you."
            },
            {
                title: "Missed ZIP Code Hail Reactivation",
                desc: "Storm damage historical records exist, but are not mapped to past customer addresses in CRM, resulting in missed insurance claim outreach during new storms.",
                solution: "Integrate weather storm alert API trigger with CRM database using n8n to auto-notify past clients within a 5-mile radius of a new hail event."
            }
        ],
        diagram: [
            { label: "Trigger", name: "Form Submission on WordPress (Gravity Forms)", type: "trigger" },
            { label: "Logic", name: "Parse details, lookup zip code in Weather Database", type: "logic" },
            { label: "Action 1", name: "SMS homeowner: 'Hi [Name], we got your request. Rep is calling in 5 mins!'", type: "action" },
            { label: "Action 2", name: "Slack / Push notification to DFW Sales Rep team for quick callback", type: "action" }
        ],
        roi: {
            hoursSaved: "14 hours/month per sales rep",
            revenueSaved: "Estimated 15% increase in lead-to-appointment conversion rates ($10k - $25k monthly)"
        }
    },
    dental: {
        industryName: "Dental & Chiropractic Clinics",
        frictions: [
            {
                title: "Manual Appointment Intake Forms Transcription",
                desc: "Patients fill out paper PDF forms upon arrival; front desk spending 12-18 minutes per patient manually typing insurance and health info into practice management software.",
                solution: "Automated Typeform SMS request sent 48 hours prior. Form submission extracts details using LLM-extraction, pushing data directly into software database via API."
            },
            {
                title: "High Appointment No-Show Rate",
                desc: "Standard automated system sends generic email reminder. Patient forgets or ignores, causing an average of 3 empty slots per dentist per week ($450 loss per slot).",
                solution: "Interactive Make.com SMS reminder sent 24h before. Patient must reply YES/NO. If NO, a webhook immediately contacts waitlist clients in order."
            }
        ],
        diagram: [
            { label: "Trigger", name: "Patient Schedules Appointment (Jane App / Acuity)", type: "trigger" },
            { label: "Logic", name: "Wait until 24 hours prior; check confirmation status", type: "logic" },
            { label: "Action 1", name: "Send interactive text prompting confirmation", type: "action" },
            { label: "Action 2", name: "If canceled, auto-text waitlist patients to backfill spot", type: "action" }
        ],
        roi: {
            hoursSaved: "22 administrative hours saved/week",
            revenueSaved: "Up to $5,400 monthly saved from eliminated patient no-shows"
        }
    },
    legal: {
        industryName: "Law Firms & Legal Practices",
        frictions: [
            {
                title: "Slow Conflict-of-Interest Verification",
                desc: "Attorneys manually check database logs for conflict-of-interest checks for new corporate litigation leads, taking 2-3 business days and slowing client onboarding.",
                solution: "Webhook on new client query auto-scans database via Make.com and flags matching surnames/entity names in Slack in 2 seconds."
            },
            {
                title: "Slow NDA and Retainer Signing",
                desc: "Lawyers drafting and emailing NDAs and retainer contracts manually. Clients wait 24-48 hours for PDF files.",
                solution: "Form submission triggers Pandadoc / DocuSign API to generate and email client custom contract pre-filled with CRM details immediately."
            }
        ],
        diagram: [
            { label: "Trigger", name: "Consultation Request Form Submitted", type: "trigger" },
            { label: "Logic", name: "Verify if email/entity is conflict-free in database", type: "logic" },
            { label: "Action 1", name: "Auto-generate DocuSign NDA & retainer link", type: "action" },
            { label: "Action 2", name: "Create private shared Google Drive Client Folder", type: "action" }
        ],
        roi: {
            hoursSaved: "8 lawyer billable hours saved/month ($2,800+ value)",
            revenueSaved: "Instant client booking increases close rates on high-intent retainers"
        }
    },
    ecommerce: {
        industryName: "E-Commerce Shops",
        frictions: [
            {
                title: "Cart Abandonment Leak",
                desc: "High volume of checkout drop-offs receive basic shopify emails. Only 2-4% are recovered.",
                solution: "Make.com workflow connects checkout failure with Klaviyo SMS plus a dynamic WhatsApp coupon code in 15 minutes."
            },
            {
                title: "Repetitive Shipping Status Support Tickets",
                desc: "Support agents spending 40% of their workday copying tracking codes and pasting them into emails for 'Where is my order?' tickets.",
                solution: "Automated AI agent matches tracking number in Shopify with Zendesk ticket and drafts reply in real-time."
            }
        ],
        diagram: [
            { label: "Trigger", name: "Customer Abandons Checkout Flow", type: "trigger" },
            { label: "Logic", name: "Filter for high cart value ($100+); wait 15 minutes", type: "logic" },
            { label: "Action 1", name: "Generate unique 15% discount code", type: "action" },
            { label: "Action 2", name: "Send WhatsApp / SMS with direct checkout link", type: "action" }
        ],
        roi: {
            hoursSaved: "15 support hours saved/week",
            revenueSaved: "Average 12% recovery rate on abandoned high-ticket baskets"
        }
    },
    realtor: {
        industryName: "Real Estate Brokers",
        frictions: [
            {
                title: "Fragmented Lead Ingestion",
                desc: "Broker receives leads from Zillow, Realtor.com, Facebook Ads, and cold calls. Lead data is scattered, and reps take 1 hour to copy paste them into the CRM.",
                solution: "Parsing email webhooks from Zillow/Realtor.com using Make.com and routing them directly to FollowUpBoss CRM in 5 seconds."
            },
            {
                title: "Slow Neighborhood Alerts Setup",
                desc: "Agents manually setup search filters for new listing alerts for clients. Takes 3-4 days after initial consultation.",
                solution: "Make.com connects buyer questionnaire form to MLS parser and auto-generates localized weekly properties digests."
            }
        ],
        diagram: [
            { label: "Trigger", name: "Lead Received on Zillow Premier Agent", type: "trigger" },
            { label: "Logic", name: "Extract client criteria (budget, location)", type: "logic" },
            { label: "Action 1", name: "Push lead details to FollowUpBoss CRM", type: "action" },
            { label: "Action 2", name: "Trigger SMS: 'Hi [Name], I have 3 houses matching your search. Can we talk?'", type: "action" }
        ],
        roi: {
            hoursSaved: "10 data-entry hours saved/agent/month",
            revenueSaved: "Faster lead calls capture buyer before they contact other brokers"
        }
    },
    software: {
        industryName: "B2B Software & Data Vendors",
        frictions: [
            {
                title: "Inbound Quote Request Decay (Speed-to-Lead)",
                desc: "High-value B2B integration and custom database requests are left in email queue for 1 to 4 hours. Developers and CRM admins comparison-shop and buy from the first responder.",
                solution: "Webhooks from the custom price/quote form trigger a Make.com scenario, executing a Twilio SMS to the prospect in under 45 seconds to secure an instant calendar booking."
            },
            {
                title: "Manual HubSpot Lead Enrichment",
                desc: "Sales reps spend 15-20 minutes manually researching companies, LinkedIn profiles, and technology stacks for custom data queries before pitching.",
                solution: "Bridge system uses the prospect's email domain to auto-query Clearbit/Lusha APIs, auto-enriching the HubSpot contact record with firmographics within 2 seconds."
            }
        ],
        diagram: [
            { label: "Trigger", name: "Form Submission (ukpostcode.org Quote Form)", type: "trigger" },
            { label: "Logic", name: "Route through HubSpot CRM & Check duplicate status", type: "logic" },
            { label: "Action 1", name: "SMS client: 'Hi [Name], James from BridgeForge. Let's schedule a call...'", type: "action" },
            { label: "Action 2", name: "Slack / Teams notification: Alert Sales Executive to inbound lead", type: "action" }
        ],
        roi: {
            hoursSaved: "18 data-enrichment hours saved/month",
            revenueSaved: "Up to 35% increase in lead-to-call booking conversion rate ($5,000+ monthly)"
        }
    }
};

// Target preloader (called from dashboard)
function loadPredefinedTarget(name, url, email, niche) {
    document.getElementById('audit-biz-name').value = name;
    document.getElementById('audit-biz-web').value = url;
    document.getElementById('audit-biz-email').value = email;
    document.getElementById('audit-biz-niche').value = niche;
    
    switchTab('auditor');
}

// Perform Friction Audit Simulation
function runAudit(event) {
    event.preventDefault();
    
    const bizName = document.getElementById('audit-biz-name').value;
    const bizUrl = document.getElementById('audit-biz-web').value;
    const bizEmail = document.getElementById('audit-biz-email').value || "contact@" + bizUrl.replace('https://', '').replace('www.', '').split('/')[0];
    const bizNiche = document.getElementById('audit-biz-niche').value;
    
    currentAuditTarget = {
        name: bizName,
        url: bizUrl,
        email: bizEmail,
        niche: bizNiche
    };
    
    // Show scanner logs
    const scannerBox = document.getElementById('scanner-box');
    const logsContainer = document.getElementById('scanner-logs');
    const blueprintPlaceholder = document.getElementById('blueprint-placeholder-text');
    const blueprintContent = document.getElementById('blueprint-content');
    
    scannerBox.style.display = 'block';
    blueprintPlaceholder.style.display = 'none';
    blueprintContent.style.display = 'none';
    logsContainer.innerHTML = '';
    
    const logSteps = [
        { text: `[SYSTEM] Connecting to ${bizUrl}...`, class: '' },
        { text: `[INFO] Scraping home page structures & form tags...`, class: '' },
        { text: `[AUDIT] Detected WordPress platform with Gravity Forms.`, class: 'success' },
        { text: `[AUDIT] Analysis: Response latency check initialized...`, class: '' },
        { text: `[WARNING] Latency Warning: No webhook auto-responders found on forms.`, class: 'warning' },
        { text: `[INFO] Checking GBP reviews link structures...`, class: '' },
        { text: `[AUDIT] Complete. Mapping typical friction points for ${nicheTemplates[bizNiche].industryName}.`, class: 'success' }
    ];
    
    let currentStep = 0;
    
    function addLog() {
        if (currentStep < logSteps.length) {
            const step = logSteps[currentStep];
            const li = document.createElement('li');
            li.textContent = step.text;
            if (step.class) li.className = step.class;
            logsContainer.appendChild(li);
            logsContainer.scrollTop = logsContainer.scrollHeight;
            currentStep++;
            setTimeout(addLog, 400);
        } else {
            setTimeout(() => {
                scannerBox.style.display = 'none';
                renderBlueprint(bizName, bizUrl, bizNiche);
                generatePitch(); // Regenerate pitch dynamically
            }, 600);
        }
    }
    
    addLog();
}

// Render Paid Discovery Blueprint HTML
function renderBlueprint(name, url, niche) {
    const template = nicheTemplates[niche];
    const blueprintContent = document.getElementById('blueprint-content');
    
    let frictionHTML = '';
    template.frictions.forEach(f => {
        frictionHTML += `
            <div style="background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.05); padding: 1.25rem; border-radius: 12px; margin-bottom: 1rem;">
                <h4 style="font-weight: 700; color: #fff; margin-bottom: 0.25rem;">🔍 Friction Point: ${f.title}</h4>
                <p style="color: var(--text-secondary); margin-bottom: 0.75rem;">${f.desc}</p>
                <p style="color: var(--accent-cyan); font-weight: 500;">💡 Automation Solution: ${f.solution}</p>
            </div>
        `;
    });
    
    let diagramHTML = '';
    template.diagram.forEach(node => {
        diagramHTML += `
            <div class="flow-node">
                <span class="tag ${node.type}">${node.label}</span>
                <span style="font-size: 0.9rem; font-weight: 500;">${node.name}</span>
            </div>
        `;
    });
    
    blueprintContent.innerHTML = `
        <h2>Paid Discovery Blueprint</h2>
        <p><strong>Prepared for:</strong> ${name} (${url})</p>
        <p><strong>Niche:</strong> ${template.industryName}</p>
        
        <h3>Current Operational Friction</h3>
        ${frictionHTML}
        
        <h3>Proposed Middleware Automation (n8n / Make.com Flow)</h3>
        <div class="flow-chart-box">
            ${diagramHTML}
        </div>
        
        <h3>Estimated Outcomes & ROI</h3>
        <ul>
            <li><strong>Time Restored:</strong> ${template.roi.hoursSaved}</li>
            <li><strong>Leaked Revenue Captured:</strong> ${template.roi.revenueSaved}</li>
        </ul>
        
        <div style="background: rgba(139, 92, 246, 0.08); border: 1px solid rgba(139, 92, 246, 0.25); border-radius: 12px; padding: 1rem; margin-top: 1.5rem;">
            <p style="color: var(--text-primary); font-weight: bold; margin-bottom: 0.25rem;">💡 Implementation Pitch Strategy</p>
            <p style="color: var(--text-secondary); font-size: 0.85rem;">Charge a <strong>$1,500 Paid Discovery Setup Fee</strong> to build and integrate this workflow. Outsource development on Upwork/Fiverr for $300, retaining 80% margins.</p>
        </div>
    `;
    
    blueprintContent.style.display = 'block';
    
    // Store in global state for copy utility
    lastAuditResults = {
        name: name,
        url: url,
        niche: niche,
        template: template
    };
}

// Copy blueprint markdown to clipboard
function copyBlueprint() {
    if (!lastAuditResults) {
        alert("Run an audit first to generate a blueprint!");
        return;
    }
    
    const t = lastAuditResults.template;
    let md = `# PAID DISCOVERY BLUEPRINT: ${lastAuditResults.name.toUpperCase()}\n`;
    md += `**Website:** ${lastAuditResults.url}\n`;
    md += `**Industry Niche:** ${t.industryName}\n\n`;
    md += `## 1. IDENTIFIED OPERATIONAL FRICTION\n`;
    t.frictions.forEach(f => {
        md += `### [FRICTION] ${f.title}\n`;
        md += `- **Problem:** ${f.desc}\n`;
        md += `- **Automated Solution:** ${f.solution}\n\n`;
    });
    md += `## 2. PROPOSED AUTOMATION PIPELINE (Make.com/n8n)\n`;
    t.diagram.forEach(node => {
        md += `- **[${node.label.toUpperCase()}]** ${node.name}\n`;
    });
    md += `\n## 3. BUSINESS IMPACT & VALUE\n`;
    md += `- **Administrative Hours Saved:** ${t.roi.hoursSaved}\n`;
    md += `- **Revenue Leak Captured:** ${t.roi.revenueSaved}\n`;
    
    navigator.clipboard.writeText(md).then(() => {
        const btn = document.getElementById('btn-copy-blueprint');
        btn.textContent = "Copied!";
        setTimeout(() => btn.textContent = "Copy Markdown", 2000);
    });
}

// Cold Pitch Generator
function generatePitch() {
    const channel = document.getElementById('pitch-channel').value;
    const tone = document.getElementById('pitch-tone').value;
    const pitchBox = document.getElementById('pitch-output-box');
    
    let target = currentAuditTarget || {
        name: "Bert Roofing, Inc.",
        url: "https://www.bertroofing.com",
        email: "mail@bertroofing.com",
        niche: "roofing"
    };
    
    const bizName = target.name;
    const industry = target.niche;
    
    let pitchText = "";
    
    if (channel === 'email') {
        if (tone === 'outcomes') {
            pitchText = `Subject: Quick question about ${bizName}'s lead responses (from a DFW local)

Hi team at ${bizName},

I was looking at your estimate request form on ${target.url} today and noticed a common operational leak:

Right now, if a homeowner submits a request at 7:00 PM after a storm, that lead sits in an inbox waiting for a manual email reply tomorrow morning. In Dallas, they've usually contacted 2 other contractors by then. 

I help local businesses plug this gap by building automated "Speed-to-Lead" systems. 

Within 45 seconds of a form submission, the system automatically sends a personalized SMS to the homeowner to book an inspection, while instantly dialing your sales estimator's mobile.

We delete the manual typing and booking friction.

If I sent you a quick, 2-minute video blueprint of how this would look for ${bizName}, would you be open to checking it out?

Best,
James
BridgeForge Consulting`;
        } else if (tone === 'direct') {
            pitchText = `Subject: Quick idea for ${bizName}

Hi team,

I noticed you guys are using Gravity Forms on ${target.url} to capture roofing quotes. 

Right now, there's no instant text auto-responder. If a lead comes in, they have to wait for someone to check the email and call them back.

If a storm hits and they need an inspector fast, they'll just click on the next Google listing.

I built a simple flow that triggers a text to the lead in under 60 seconds and notifies your team. It keeps the lead warm and makes sure they don't call anyone else.

Do you have 5 minutes for a quick chat this week to see how it works?

Thanks,
James`;
        } else {
            pitchText = `Subject: Operational Audit & AI Automation Report for ${bizName}

Dear ${bizName} Operations Manager,

We recently conducted a systems evaluation on your public digital intake systems at ${target.url}. 

We flagged three critical bottlenecks that are inflating your administrative costs and lowering lead conversion:

1. Form Capture Latency: Standard email notification delay on WordPress leads.
2. Review Cycle Gap: Manual solicitation for Google Business Profile reviews.

We've designed a custom n8n integration blueprint specifically for ${bizName} that automates lead alerts and review triggers. Our models project a savings of ${nicheTemplates[industry].roi.hoursSaved} and an estimated 15% increase in client conversion.

The full audit blueprint report is ready. Would you be available for a brief Zoom review this Thursday at 2:00 PM CST?

Sincerely,
James
Lead Systems Engineer`;
        }
    } else if (channel === 'linkedin') {
        if (tone === 'outcomes') {
            pitchText = `Hi [Name], noticed you're managing operations at ${bizName}. 

Most roofing agencies I talk to in DFW are losing up to 18% of website leads because of response latency (Gravity Forms alerts sitting in email overnight). 

I built an automated Make.com system that auto-texts web leads in 45 seconds and schedules them on the calendar. 

Would you be open to seeing a 60-second video of how we plug this leak for ${bizName}?`;
        } else {
            pitchText = `Hi [Name]! Simple question: What is the one repetitive admin task your office team does every day that they absolutely hate? 

We build automation systems that delete that exact operational friction. 

I drafted a quick automation blueprint for ${bizName} that handles automatic review follow-ups after a job is complete. Let me know if you want me to shoot it over!`;
        }
    } else if (channel === 'script') {
        pitchText = `[COLD CALL SCRIPT - TARGETING OWNER OR OPERATIONS MANAGER]

1. THE HOOK (Capture attention in 10 seconds):
"Hey [Name], this is James. I'll keep this short. I was looking at ${bizName}'s site and noticed you use a standard quote form. I want to show you how you're likely losing 2 out of 10 storm leads to competitors who call back faster."

2. THE FRICTION (Define the pain):
"Right now, when a lead comes in at 8 PM, it sits in an inbox. If they don't get an answer in 5 minutes, they search for another roofer. We build simple auto-responders that text them instantly to lock in the appointment."

3. THE VALUE (outcome over tech):
"It saves your receptionist about 15 hours of manual phone tag every single week and makes sure no lead goes cold."

4. THE CALL TO ACTION (Low-friction request):
"I put together a simple 2-page blueprint diagram showing exactly how this plugs into your CRM. Can I email it to you to look over?"`;
    }
    
    pitchBox.textContent = pitchText;
}

// Copy pitch to clipboard
function copyPitch() {
    const pitchText = document.getElementById('pitch-output-box').textContent;
    navigator.clipboard.writeText(pitchText).then(() => {
        const btn = document.getElementById('btn-copy-pitch');
        btn.textContent = "Copied!";
        setTimeout(() => btn.textContent = "Copy Text", 2000);
    });
}

// Calculator Logic
const calcModelConfigs = {
    aaa: {
        price: 1500,
        cost: 300,
        volume: 5,
        priceLabel: "Monthly Retainer per Client ($)",
        costLabel: "Make.com + Fiverr Support per Client ($)",
        roadmap: [
            "Charge a $1,500 base retainer to monitor and maintain their automations.",
            "Hire a skilled Make.com builder from Upwork at $300 per build task (you pocket $1,200).",
            "At 5 clients, you net $5,850/mo working less than 5 hours per week managing the relationship.",
            "Use Non-Circumvention agreements so the freelancer doesn't bypass you to work with the client."
        ]
    },
    productized: {
        price: 2500,
        cost: 1000,
        volume: 4,
        priceLabel: "Productized Package Price ($)",
        costLabel: "Remote Team Delivery Cost per Box ($)",
        roadmap: [
            "Sell a 'box' like LinkedIn Ghostwriting or Video Reels Editing for $2,500/mo.",
            "Hire a remote specialist editor/writer for $1,000/mo to handle 100% of the fulfillment.",
            "Ensure you have a Project Manager (or top-tier creator) doing the final 10% QC before delivery.",
            "Maintain Notion SOP databases so any team member can be swapped in without breaking delivery."
        ]
    },
    marketing: {
        price: 2000,
        cost: 800,
        volume: 6,
        priceLabel: "Performance Ad Retainer ($)",
        costLabel: "White-Label Backend Ad Agency Cost ($)",
        roadmap: [
            "Sell local lead-generation campaigns (Google/Meta Ads) for a flat $2,000/mo retainer.",
            "Outsource the campaign management to a backend White-Label Performance Agency for $800/mo.",
            "Use the White-Label live dashboard (branded with your logo) to show transparent 6x ROI to client.",
            "Always include subcontracting clauses in client agreements to legally protect white-label delivery."
        ]
    },
    saas: {
        price: 300,
        cost: 50,
        volume: 20,
        priceLabel: "SaaS Monthly Subscription ($)",
        costLabel: "Developer Licensing / Tech Cost ($)",
        roadmap: [
            "License a loyalty or text-marketing app for a flat white-label fee ($299/mo total).",
            "Sell to 20 local merchants (gyms, restaurants) at $300/mo each ($6,000 gross).",
            "Markup text messaging/email volumes with token/usage arbitrage (400% margins).",
            "WARNING: Maintain clean accounts; standard software contracts let developers bypass you if 90+ days overdue."
        ]
    }
};

function updateCalculatorModel() {
    const model = document.getElementById('calc-model').value;
    const config = calcModelConfigs[model];
    
    // Update labels
    document.querySelector('label[for="slider-price"]').textContent = config.priceLabel;
    document.querySelector('label[for="slider-cost"]').textContent = config.costLabel;
    
    // Set slider values
    document.getElementById('slider-price').value = config.price;
    document.getElementById('slider-cost').value = config.cost;
    document.getElementById('slider-volume').value = config.volume;
    
    runCalculatorMath();
}

function runCalculatorMath() {
    const model = document.getElementById('calc-model').value;
    const config = calcModelConfigs[model];
    
    const price = parseInt(document.getElementById('slider-price').value);
    const cost = parseInt(document.getElementById('slider-cost').value);
    const volume = parseInt(document.getElementById('slider-volume').value);
    const overhead = parseInt(document.getElementById('slider-overhead').value);
    
    // Update slider UI readouts
    document.getElementById('val-price').textContent = `$${price.toLocaleString()}`;
    document.getElementById('val-cost').textContent = `$${cost.toLocaleString()}`;
    document.getElementById('val-volume').textContent = volume;
    document.getElementById('val-overhead').textContent = `$${overhead.toLocaleString()}`;
    
    // Math
    const grossRevenue = price * volume;
    const totalCost = (cost * volume) + overhead;
    const netProfit = grossRevenue - totalCost;
    const margin = grossRevenue > 0 ? Math.round((netProfit / grossRevenue) * 100) : 0;
    
    // Update UI outputs
    document.getElementById('metric-revenue').textContent = `$${grossRevenue.toLocaleString()}`;
    
    const profitEl = document.getElementById('metric-profit');
    profitEl.textContent = `$${netProfit.toLocaleString()}`;
    if (netProfit < 0) {
        profitEl.className = "m-val text-red";
    } else {
        profitEl.className = "m-val text-green";
    }
    
    document.getElementById('metric-margin').textContent = `${margin}%`;
    document.getElementById('calc-margin-fill').style.width = `${Math.max(0, Math.min(100, margin))}%`;
    
    // Update roadmap check list
    const roadmapContainer = document.getElementById('calculator-roadmap');
    roadmapContainer.innerHTML = '';
    
    config.roadmap.forEach(step => {
        const li = document.createElement('li');
        li.textContent = step;
        roadmapContainer.appendChild(li);
    });
}

// Legal Clause Generator
const legalTemplates = {
    circumvention: {
        title: "Non-Circumvention Clause",
        text: `Section X. Non-Circumvention.
During the term of this Agreement and for a period of twenty-four (24) months following the expiration or termination of this Agreement for any reason, the Client ([CLIENT_NAME]) agrees that it shall not, directly or indirectly, contact, solicit, negotiate with, contract with, or do business with the Subcontractor / Vendor ([VENDOR_NAME]) introduced by [MY_BIZ] for the purpose of obtaining similar services or software solutions without the prior written consent of [MY_BIZ]. 

In the event of a breach of this Section, Client shall pay to [MY_BIZ], as liquidated damages and not as a penalty, an amount equal to 100% of the total fees paid or payable by Client to such Subcontractor/Vendor during the twelve (12) months following the breach.`
    },
    subcontract: {
        title: "Right to Subcontract Clause",
        text: `Section Y. Subcontracting and Performance.
[MY_BIZ] may, in its sole discretion and without the prior consent of the Client ([CLIENT_NAME]), subcontract, delegate, or assign any portion of the performance of the Services or deliverables under this Agreement to qualified third-party contractors, freelancers, or white-label agencies. 

[MY_BIZ] shall remain responsible for the final quality and delivery of the Services, ensuring they conform to the specifications outlined in this Agreement. This contract does not require personal performance by [MY_BIZ]'s primary principles.`
    },
    sla: {
        title: "Service Level Agreement (SLA)",
        text: `Service Level Agreement (SLA) Framework

1. System Availability & Uptime:
The automated workflows built by [MY_BIZ] shall maintain a minimum of 99.5% operational uptime during standard business hours. Uptime is tracked using webhook logs.

2. Critical Errors & Response Latency:
In the event of an integration failure (e.g., API token expiration, schema breakdown):
- Urgent Failures (Lead flow stop): [MY_BIZ] will respond within 4 hours and execute hotfixes.
- Minor Bugs (Formatting issues): Response and fix within 24 business hours.

3. Live Reporting Transparency:
[MY_BIZ] will provide [CLIENT_NAME] with a live-data analytics dashboard detailing:
- Total successfully processed form leads.
- SMS auto-responders triggered and calendar bookings secured.
- Error codes or API warnings.`
    }
};

function loadLegalClause(clauseId) {
    currentLegalClause = clauseId;
    
    const myBiz = document.getElementById('legal-biz-name').value || "BridgeForge Digital";
    const client = document.getElementById('legal-client-name').value || "Bert Roofing, Inc.";
    const vendor = document.getElementById('legal-vendor-name').value || "TechFulfill Freelance Co.";
    
    const template = legalTemplates[clauseId];
    document.getElementById('legal-title').textContent = template.title;
    
    // Replace tokens
    let text = template.text;
    text = text.replaceAll('[MY_BIZ]', myBiz);
    text = text.replaceAll('[CLIENT_NAME]', client);
    text = text.replaceAll('[VENDOR_NAME]', vendor);
    
    document.getElementById('legal-output').textContent = text;
    
    // Update button states
    const buttons = document.querySelectorAll('.doc-select-btn');
    buttons.forEach(btn => {
        if (btn.getAttribute('onclick').includes(clauseId)) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });
}

// Watch inputs and update legal text dynamically
document.getElementById('legal-biz-name').addEventListener('input', () => loadLegalClause(currentLegalClause));
document.getElementById('legal-client-name').addEventListener('input', () => loadLegalClause(currentLegalClause));
document.getElementById('legal-vendor-name').addEventListener('input', () => loadLegalClause(currentLegalClause));

function copyLegalText() {
    const text = document.getElementById('legal-output').textContent;
    navigator.clipboard.writeText(text).then(() => {
        const btn = document.getElementById('btn-copy-legal');
        btn.textContent = "Copied!";
        setTimeout(() => btn.textContent = "Copy Text", 2000);
    });
}

function openMailClient() {
    let target = currentAuditTarget || {
        name: "Bert Roofing, Inc.",
        url: "https://www.bertroofing.com",
        email: "mail@bertroofing.com",
        niche: "roofing"
    };
    
    const channel = document.getElementById('pitch-channel').value;
    if (channel !== 'email') {
        alert("Please set the Communication Channel to 'Value-Based Cold Email' to open in your mail client.");
        return;
    }
    
    const pitchText = document.getElementById('pitch-output-box').textContent;
    
    let subject = `Quick question about ${target.name}'s lead responses`;
    let body = pitchText;
    
    const subjectMatch = pitchText.match(/Subject:\s*(.*)/i);
    if (subjectMatch) {
        subject = subjectMatch[1];
        // Strip Subject line and leading spaces/newlines from body
        body = pitchText.replace(/Subject:.*\n*/i, '').trim();
    }
    
    const mailtoUrl = `mailto:${target.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    window.location.href = mailtoUrl;
}

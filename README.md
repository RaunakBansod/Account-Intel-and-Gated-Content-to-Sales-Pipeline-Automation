# Account Intel & Gated Content-to-Sales-Pipeline Automation

An end-to-end **Content-to-Revenue** automation system that connects self-hosted gated marketing assets (blogs, case studies, and ebooks) with **Pre-CRM Email Validation**, **HubSpot**, **n8n**, and an **AI-powered Account Intel GTM Engine**—turning verified corporate readers into pre-briefed sales pipeline opportunities with a **Living Account Brief** that improves after every meeting.

## Table of Contents

* [Overview](https://www.google.com/search?q=%23overview)

* [System Architecture](https://www.google.com/search?q=%23system-architecture)

* [End-to-End Workflow](https://www.google.com/search?q=%23end-to-end-workflow)

* [Repository Structure](https://www.google.com/search?q=%23repository-structure)

* [Tech Stack](https://www.google.com/search?q=%23tech-stack)

* [Quick Start & Setup](https://www.google.com/search?q=%23quick-start--setup)

* [8-Question Account Intel & ICP Logic](https://www.google.com/search?q=%238-question-account-intel--icp-logic)

* [Living Account Brief & Re-Entry Loop](https://www.google.com/search?q=%23living-account-brief--re-entry-loop)

* [Environment Variables](https://www.google.com/search?q=%23environment-variables)

* [Testing Locally](https://www.google.com/search?q=%23testing-locally)

* [License](https://www.google.com/search?q=%23license)

## Overview

Most B2B gated content workflows pollute the CRM with personal/invalid emails and dump unresearched leads onto sales reps. Worse, if a deal goes to **Nurture** or **Disqualified**, all meeting context is lost when the account returns months later.

This system enforces strict quality and deep intelligence at every stage:

1. **Content & Gated Asset Layer**: Self-designed blogs, case studies, and ebooks deployed directly to production web pages with embedded gated forms.

2. **Pre-CRM Email Gate**: Validates every form submission **before** HubSpot creation or PDF delivery—blocking invalid, disposable, and personal/freemail addresses (e.g., Gmail, Yahoo) so only valid corporate emails enter the pipeline.

3. **HubSpot CRM + n8n PDF Delivery**: Validated corporate leads are created in HubSpot, which fires the webhook trigger to **n8n** to email the full detailed PDF.

4. **Account Intel (GTM System)**: Extracts company data from **annual reports** (industry, annual revenue), detects the **current procurement portal / system**, runs an **8-question ICP & account check**, and triggers **enrichment + multithreading** to map key stakeholders.

5. **SDR & AE Pre-Meeting Dispatch**: Assigns the account to an SDR/AE and delivers a complete brief covering revenue, current system, **how to convert them into a customer**, and **tailored discovery questions**.

6. **SDR Outreach & Continuous Meeting Loop**: SDR books the first meeting; after every call, **meeting transcripts** feed back into the Living Account Brief so it gets smarter over time—retaining loss/nurture reasons and requirements if the account re-enters later.

## System Architecture

```
flowchart TD
    A["Reader Visits Blog / Case Study / Ebook Page"] --> B["Fills Gated Form to Unlock Full PDF"]
    B --> C{"Email & Domain Validation Gate"}

    C -->|"Invalid, Disposable, or Personal Email"| D["Blocked: No PDF Sent & No HubSpot Record Created"]
    C -->|"Valid Corporate Email"| E["Create / Update Lead in HubSpot CRM"]

    E -->|"Webhook Trigger"| F["n8n Workflow 01: Gated PDF Delivery"]
    F --> G["Send Email with Full Detailed PDF to Lead"]

    E -->|"Trigger GTM Signal"| H["Account Intel (GTM System)"]

    H --> I["Annual Report & Company Extraction (Industry, Annual Revenue, Current System)"]
    H --> J["8-Question Account Intel & ICP Check (Lead + Company Fit)"]
    I & J --> K["Account Enrichment & Multithreading (Map Buying Committee)"]

    K --> L["Build Living Account Brief (Revenue, Current System, Conversion Strategy & Questions)"]
    L --> M["Assign SDR / AE & Dispatch Account Intel Brief"]

    M --> N["SDR Outreach & First Meeting Booked"]
    N --> O["Meeting Conducted & Transcript Captured"]
    O -->|"Webhook"| P["n8n Workflow 03: Transcript Feedback Loop"]
    P --> Q["Update Living Account Brief (Gets Smarter After Every Meeting)"]

    Q --> R{"Deal Outcome"}
    R -->|"Qualified"| S["Active Sales Pipeline"]
    R -->|"Disqualified / Nurture"| T["Archived with Loss Reason & Requirements"]
    T -.->|"Account Re-Enters Funnel Later"| L


```

## End-to-End Workflow

### 1. Asset Creation & Production Deployment

* Full-length **blogs**, **case studies**, and **ebooks** are designed, laid out, and deployed directly to production web pages.

* Case studies and ebooks include a **gated conversion form** (`frontend/gated-form-embed.html`) that gates access to the full downloadable PDF.

### 2. Pre-CRM Email Validation Gate (Personal & Invalid Emails Blocked)

* Immediately upon form submission, the email is validated **before** any HubSpot record is created or any PDF is sent.

* **Blocked**: Invalid syntax, disposable domains, and **personal emails** (`gmail.com`, `yahoo.com`, `outlook.com`, etc.) are rejected at the gate—they do **not** receive the PDF and do **not** pollute HubSpot.

* **Allowed**: Only verified corporate email addresses proceed to HubSpot CRM creation.

### 3. HubSpot Creation & n8n PDF Delivery (`workflows/n8n/01-hubspot-gated-pdf-delivery.json`)

* Once the valid corporate lead is stored in HubSpot, HubSpot fires a webhook trigger.

* **n8n** receives the signal, maps the requested asset slug to its PDF URL, and emails the full detailed PDF to the lead.

* In parallel, the HubSpot trigger invokes the **Account Intel GTM System**.

### 4. Account Intel GTM System (`services/account-intel/`)

* **Annual Report & Company Data Extraction**: Pulls company industry, annual revenue, and current procurement/ERP system from annual reports and company filings/profiles.

* **8-Question Account Intel & ICP Check**: Evaluates the company and the form-submitter's role across 8 structured qualification questions (`icp_scorer.py`).

* **Enrichment & Multithreading**: Enriches the account and identifies additional stakeholders/decision-makers (multithreading) around the initial reader.

### 5. SDR / AE Assignment & Pre-Meeting Account Brief (`workflows/n8n/02-account-intel-brief-dispatch.json`)

* Assigns the account to the appropriate **SDR and AE** and sends them the **Account Intel Brief** containing:

  * Company revenue, industry, and annual report highlights

  * **Current system / procurement portal** in use

  * **Conversion strategy** (how to convert this specific account into a customer)

  * **Tailored discovery questions** to ask on the call

* The SDR uses this context to outreach and book the **first meeting**.

### 6. Post-Meeting Transcript Feedback Loop (`workflows/n8n/03-meeting-transcript-loop.json`)

* After the first meeting—and after **every subsequent meeting**—the meeting transcript is ingested via webhook.

* The **Living Account Brief** automatically updates with newly uncovered requirements, doubts/objections, and next steps, getting sharper over time.

* If an account is **Disqualified** or moved to **Nurture**, the brief preserves why they were lost and what their requirements were—so if they re-enter the funnel later, the team has full context immediately.

## Repository Structure

```
account-intel-pipeline/
├── README.md
├── .env.example
├── .gitignore
├── LICENSE
├── docs/
│   ├── architecture.md               # Detailed component & sequence diagrams
│   └── icp-scoring-rubric.md         # 8-question ICP & annual report scoring rules
├── frontend/
│   └── gated-form-embed.html         # Production-ready gated form with pre-CRM corporate email check
├── workflows/
│   └── n8n/
│       ├── 01-hubspot-gated-pdf-delivery.json
│       ├── 02-account-intel-brief-dispatch.json
│       └── 03-meeting-transcript-loop.json
├── services/
│   └── account-intel/
│       ├── requirements.txt
│       ├── main.py                   # FastAPI entrypoint (/validate-email, /analyze, /transcript-update)
│       ├── models.py                 # Pydantic data models
│       ├── icp_scorer.py             # 8-question ICP, annual report & corporate email validation logic
│       ├── brief_generator.py        # Living Account Brief builder, multithreading & transcript updater
│       └── prompts/
│           ├── account_research_prompt.md
│           └── transcript_update_prompt.md
└── scripts/
    └── test_webhook.sh               # End-to-end local cURL test script


```

## Tech Stack

| Layer | Technology | Purpose | 
| ----- | ----- | ----- | 
| **Frontend Assets** | HTML / CSS / JS | Self-deployed blogs, case studies, ebooks & gated forms with email gate | 
| **CRM & Signal Trigger** | HubSpot | Stores validated corporate leads & triggers GTM webhook | 
| **Orchestration** | n8n | PDF email delivery, Account Intel routing, SDR/AE alerts & transcript sync | 
| **Account Intel API** | Python 3.11 + FastAPI | Email gate, annual report extraction, 8-question ICP check, multithreading & brief synthesis | 
| **Intelligence** | LLM API (OpenAI / Gemini) | Annual report analysis, conversion strategy, discovery questions & transcript updates | 
| **Notifications** | Slack / Email | Real-time Account Intel delivery to assigned SDR & AE | 

## Quick Start & Setup

### 1. Clone the Repository

```
git clone https://github.com/<your-username>/account-intel-pipeline.git
cd account-intel-pipeline


```

### 2. Configure Environment Variables

```
cp .env.example .env
# Fill in HubSpot, n8n, LLM, Enrichment, and Slack credentials


```

### 3. Run the Account Intel Service

```
cd services/account-intel
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload


```

### 4. Import n8n Workflows

1. Open your **n8n** instance.

2. Go to **Workflows → Import from File** and import all three JSON files from `workflows/n8n/`:

   * `01-hubspot-gated-pdf-delivery.json`

   * `02-account-intel-brief-dispatch.json`

   * `03-meeting-transcript-loop.json`

3. Configure your HubSpot, SMTP/Email, Slack, and Account Intel API credentials in n8n.

4. Activate the workflows.

### 5. Connect Gated Forms & HubSpot

1. Embed `frontend/gated-form-embed.html` on your case study and ebook pages (replacing `[HUBSPOT_PORTAL_ID]` and `[HUBSPOT_FORM_ID]`). The form blocks personal/invalid emails before submission.

2. In HubSpot, create a workflow triggered on **Form Submission** (validated corporate leads only) that sends a `POST` webhook to your n8n `01-hubspot-gated-pdf-delivery` webhook URL.

## 8-Question Account Intel & ICP Logic

After a validated lead enters HubSpot, `services/account-intel/icp_scorer.py` evaluates the account using **annual report data**, **company enrichment**, and **8 structured qualification questions**:

1. **Corporate Email & Domain**: Is the domain an active, valid corporate domain (non-freemail, non-disposable)?

2. **Industry Fit**: Does the company's industry (from annual report / enrichment) match target verticals?

3. **Annual Revenue Threshold**: Does reported annual revenue meet target ICP bands (e.g., \$10M–$500M+ ARR)?

4. **Current System / Procurement Portal**: What procurement portal or ERP are they currently using (e.g., Coupa, SAP Ariba, Jaggaer, NetSuite)?

5. **Buying Persona / Seniority**: Does the form submitter hold a decision-maker or champion role?

6. **Strategic Pain Signal**: Does the downloaded ebook/case study align with a known bottleneck in their current system?

7. **Multithreading Potential**: Can we identify 2–4 adjacent stakeholders (Finance, Procurement, IT) for multithreaded outreach?

8. **Conversion Readiness**: Are there active growth, cost-optimization, or digital-transformation initiatives in their annual report?

* **80–100 pts (`PERFECT_ICP`)**: Immediate AE + SDR assignment with full Account Intel, multithreaded contacts, conversion strategy, and discovery questions.

* **50–79 pts (`PARTIAL_ICP`)**: Assigned to SDR for targeted discovery outreach.

* **0–49 pts (`NON_ICP`)**: Logged in HubSpot and routed to automated nurture.

## Living Account Brief & Re-Entry Loop

Each account maintains a **Living Account Brief** (`brief_generator.py`) keyed by company domain:

* **Initial Trigger**: Populated from annual report data, current system detection, 8-question ICP check, multithreaded contacts, conversion strategy, and discovery questions.

* **Post-Meeting Evolution**: After **every meeting**, call transcripts update `Captured Requirements`, `Doubts / Objections`, and `Conversion Strategy` so the brief gets smarter over time.

* **Re-Entry Intelligence**: If a previously **Disqualified** or **Nurture** account downloads another asset months later, the system surfaces *"Why We Lost Last Time"* and *"Previous Requirements"* immediately for the assigned rep.

## Environment Variables

See `.env.example` for the full list:

* `HUBSPOT_ACCESS_TOKEN` — HubSpot Private App token for reading/updating contact & company records

* `LLM_API_KEY` — API key for annual report extraction, brief generation, and transcript summarization

* `ENRICHMENT_API_KEY` — Enrichment provider key for multithreading & company data (Clearbit, Apollo, PDL, etc.)

* `SLACK_WEBHOOK_URL` — Incoming webhook for SDR/AE Account Intel notifications

* `ACCOUNT_INTEL_API_KEY` — Shared secret between n8n and the FastAPI service

* `BRIEFS_STORAGE_DIR` — Directory for persisting Living Account Briefs

## Testing Locally

Run the included test script to simulate email validation, a HubSpot gated lead trigger, and a post-meeting transcript update:

```
chmod +x scripts/test_webhook.sh
./scripts/test_webhook.sh


```

## License

This project is licensed under the MIT License — see the [LICENSE](https://www.google.com/search?q=LICENSE) file for details.
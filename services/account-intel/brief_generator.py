import os
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Tuple
from models import CompanyProfile, ICPAssessment, LeadPayload, MeetingTranscriptUpdate

BRIEFS_DIR = Path(os.getenv("BRIEFS_STORAGE_DIR", "./data/briefs"))


def get_brief_path(domain: str) -> Path:
    safe_domain = domain.lower().strip().replace("/", "_")
    BRIEFS_DIR.mkdir(parents=True, exist_ok=True)
    return BRIEFS_DIR / f"{safe_domain}.md"


def load_existing_brief(domain: str) -> Optional[str]:
    path = get_brief_path(domain)
    if path.exists():
        return path.read_text(encoding="utf-8")
    return None


def generate_strategy_and_questions(
    lead: LeadPayload, company: CompanyProfile, icp: ICPAssessment
) -> Tuple[List[str], List[str]]:
    portal = company.procurement_portal
    asset = lead.asset_slug.replace("-", " ").title()

    strategy = [
        f"Anchor outreach on {company.name}'s current {portal} setup and show how we eliminate manual procurement bottlenecks without a rip-and-replace.",
        f"Tie the themes in '{asset}' directly to their annual report priorities.",
        f"Multithread early with the {len(company.multithreaded_contacts)} identified stakeholders across Procurement, Finance, and IT.",
    ]

    questions = [
        f"You recently unlocked '{asset}'—what prompted your team to look into this right now?",
        f"With {portal} currently in place, where do intake, vendor approvals, or PO workflows still break down?",
        "How are Finance and Procurement aligned on your cost-optimization targets for this fiscal year?",
        "Who else on your team owns procurement tooling decisions alongside you?",
    ]
    return strategy, questions


def build_initial_brief(
    lead: LeadPayload,
    company: CompanyProfile,
    icp: ICPAssessment,
    strategy: List[str],
    questions: List[str],
    existing_brief: Optional[str] = None,
) -> Tuple[str, Path]:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    reentry_banner = ""
    if existing_brief:
        reentry_banner = (
            "\n> **RE-ENTRY ALERT:** This account has prior meeting history on file. "
            "Review Section 5 before SDR outreach or the first meeting.\n"
        )

    ar_block = "\n".join(f"- {h}" for h in company.annual_report_highlights) or "- No annual report highlights extracted"
    mt_block = "\n".join(
        f"- **{c.name}** — {c.title} ({c.department}): {c.rationale}"
        for c in company.multithreaded_contacts
    ) or "- Pending multithreading enrichment"
    r_block = "\n".join(f"- {r}" for r in icp.reasons)
    s_block = "\n".join(f"- {s}" for s in strategy)
    q_block = "\n".join(f"- {q}" for q in questions)

    content = f"""# Living Account Brief: {company.name} ({company.domain})
{reentry_banner}
**Last Updated:** {now}  
**ICP Verdict:** `{icp.tier}` (**{icp.score}/100**)  
**Assigned SDR:** {lead.assigned_sdr} | **Assigned AE:** {lead.assigned_ae}

## 1. Lead & Gated Asset Trigger
- **Contact:** {lead.first_name} {lead.last_name} ({lead.job_title or 'N/A'})
- **Verified Corporate Email:** {lead.email}
- **Asset Downloaded:** `{lead.asset_slug}`

## 2. Annual Report & System Intel
- **Industry:** {company.industry}
- **Annual Revenue:** {f"${company.annual_revenue_usd:,}" if company.annual_revenue_usd else "Unknown"}
- **Current Procurement System:** **{company.procurement_portal}**
- **Detected Tech Stack:** {", ".join(company.tech_stack) if company.tech_stack else "Unknown"}

### Annual Report Highlights
{ar_block}

### 8-Question ICP Assessment
{r_block}

## 3. Enrichment & Multithreading (Target Stakeholders)
{mt_block}

## 4. Conversion Playbook (For SDR & AE)
### How to Convert Into a Customer
{s_block}

### Discovery Questions to Ask
{q_block}

## 5. Meeting History, Transcripts & Loss/Nurture Context
"""

    if existing_brief and "## 5. Meeting History, Transcripts & Loss/Nurture Context" in existing_brief:
        prior_history = existing_brief.split("## 5. Meeting History, Transcripts & Loss/Nurture Context", 1)[1].strip()
        content += f"\n{prior_history}\n"
    else:
        content += "\n_No meetings logged yet. Transcript updates will enrich this brief after every meeting._\n"

    path = get_brief_path(company.domain)
    path.write_text(content, encoding="utf-8")
    return content, path


def append_transcript_update(
    update: MeetingTranscriptUpdate,
    requirements: List[str],
    doubts: List[str],
) -> Tuple[str, Path]:
    path = get_brief_path(update.company_domain)
    existing = (
        path.read_text(encoding="utf-8")
        if path.exists()
        else f"# Living Account Brief: {update.company_name or update.company_domain}\n\n## 5. Meeting History, Transcripts & Loss/Nurture Context\n"
    )

    date_str = update.meeting_date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    req_md = "\n".join(f"  - {r}" for r in requirements) or "  - None extracted"
    doubt_md = "\n".join(f"  - {d}" for d in doubts) or "  - None raised"
    outcome_line = f"**Outcome:** `{update.deal_outcome}`"
    if update.loss_or_nurture_reason:
        outcome_line += f" — **Reason:** {update.loss_or_nurture_reason}"

    entry = f"""
### Meeting Update ({date_str})
- **Attendees:** {", ".join(update.attendees) if update.attendees else "Not specified"}
- {outcome_line}
- **Captured Requirements:**
{req_md}
- **Doubts / Objections Raised:**
{doubt_md}
"""
    updated = existing.rstrip() + "\n" + entry
    path.write_text(updated, encoding="utf-8")
    return updated, path

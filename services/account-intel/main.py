import os
from datetime import datetime, timezone
from fastapi import FastAPI, Header, HTTPException
from dotenv import load_dotenv

from models import (
    AccountIntelResponse,
    CompanyProfile,
    EmailValidationRequest,
    EmailValidationResponse,
    LeadPayload,
    MeetingTranscriptUpdate,
    StakeholderContact,
    TranscriptUpdateResponse,
)
from icp_scorer import score_icp, validate_email_domain
from brief_generator import (
    append_transcript_update,
    build_initial_brief,
    generate_strategy_and_questions,
    load_existing_brief,
)

load_dotenv()

app = FastAPI(
    title="Account Intel GTM & Living Brief API",
    version="1.1.0",
    description="Pre-CRM email validation gate, annual report & 8-question ICP intel, multithreading, and Living Account Briefs.",
)

API_KEY = os.getenv("ACCOUNT_INTEL_API_KEY", "")


def verify_api_key(x_api_key: str | None):
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")


def enrich_from_annual_report_and_crm_stub(domain: str, company_name: str) -> CompanyProfile:
    '''
    Replace with live Annual Report parser + Enrichment API (Apollo / Clearbit / PDL)
    to extract industry, revenue, current procurement system, and multithreaded contacts.
    '''
    return CompanyProfile(
        domain=domain,
        name=company_name or domain.split(".")[0].title(),
        industry="Manufacturing & Supply Chain",
        annual_revenue_usd=75_000_000,
        annual_report_highlights=[
            "FY25 Annual Report cites 14% target reduction in indirect procurement spend.",
            "Expanding supplier base across North America and EMEA.",
        ],
        employee_count=420,
        procurement_portal="Coupa",
        tech_stack=["Coupa", "NetSuite", "Salesforce"],
        multithreaded_contacts=[
            StakeholderContact(
                name="Alex Rivera",
                title="Director of Indirect Procurement",
                department="Procurement",
                rationale="Day-to-day owner of Coupa workflows and vendor onboarding.",
            ),
            StakeholderContact(
                name="Priya Nair",
                title="VP of Finance",
                department="Finance",
                rationale="Budget sign-off for cost-optimization initiatives.",
            ),
        ],
    )


def extract_transcript_insights_stub(transcript_text: str) -> tuple[list[str], list[str]]:
    requirements = []
    doubts = []
    for line in transcript_text.splitlines():
        low = line.lower()
        if any(k in low for k in ["need", "require", "must have", "looking for", "integration"]):
            requirements.append(line.strip())
        if any(k in low for k in ["concern", "doubt", "budget", "timing", "security", "not sure"]):
            doubts.append(line.strip())

    if not requirements:
        requirements.append("Reviewed core workflow fit; follow-up technical scoping needed.")
    if not doubts:
        doubts.append("No major blockers explicitly flagged in transcript.")
    return requirements[:5], doubts[:5]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/v1/validate-email", response_model=EmailValidationResponse)
def validate_email_gate(payload: EmailValidationRequest, x_api_key: str | None = Header(default=None)):
    verify_api_key(x_api_key)
    valid, is_corp, domain, reason = validate_email_domain(payload.email)
    return EmailValidationResponse(
        email=payload.email,
        valid=valid,
        is_corporate=is_corp,
        domain=domain,
        reason=reason,
    )


@app.post("/api/v1/analyze", response_model=AccountIntelResponse)
def analyze_lead(payload: LeadPayload, x_api_key: str | None = Header(default=None)):
    verify_api_key(x_api_key)

    valid, is_corp, domain, reason = validate_email_domain(payload.email)
    if not (valid and is_corp):
        raise HTTPException(status_code=422, detail=reason)

    domain = (payload.company_domain or domain).lower().strip()
    company = enrich_from_annual_report_and_crm_stub(domain, payload.company_name or "")
    icp = score_icp(payload.email, payload.job_title or "", company)

    existing_brief = load_existing_brief(domain)
    is_reentry = existing_brief is not None
    prev_summary = (
        "Prior account history found on file. See Section 5 of the Living Brief for previous doubts and loss/nurture reasons."
        if is_reentry
        else None
    )

    strategy, questions = generate_strategy_and_questions(payload, company, icp)
    brief_md, brief_path = build_initial_brief(
        payload, company, icp, strategy, questions, existing_brief=existing_brief
    )

    return AccountIntelResponse(
        company_domain=domain,
        icp=icp,
        company=company,
        is_reentry=is_reentry,
        previous_context_summary=prev_summary,
        conversion_strategy=strategy,
        discovery_questions=questions,
        brief_markdown=brief_md,
        brief_path=str(brief_path),
        generated_at=datetime.now(timezone.utc),
    )


@app.post("/api/v1/transcript-update", response_model=TranscriptUpdateResponse)
def update_from_transcript(
    payload: MeetingTranscriptUpdate, x_api_key: str | None = Header(default=None)
):
    verify_api_key(x_api_key)
    requirements, doubts = extract_transcript_insights_stub(payload.transcript_text)
    brief_md, brief_path = append_transcript_update(payload, requirements, doubts)

    return TranscriptUpdateResponse(
        company_domain=payload.company_domain,
        updated_requirements=requirements,
        unresolved_doubts=doubts,
        deal_outcome=payload.deal_outcome,
        brief_markdown=brief_md,
        brief_path=str(brief_path),
    )

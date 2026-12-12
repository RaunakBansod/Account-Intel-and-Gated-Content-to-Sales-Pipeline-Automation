from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, EmailStr, Field


class EmailValidationRequest(BaseModel):
    email: EmailStr


class EmailValidationResponse(BaseModel):
    email: str
    valid: bool
    is_corporate: bool
    domain: str
    reason: str


class LeadPayload(BaseModel):
    email: EmailStr
    first_name: Optional[str] = ""
    last_name: Optional[str] = ""
    job_title: Optional[str] = ""
    company_name: Optional[str] = ""
    company_domain: Optional[str] = ""
    asset_slug: str = Field(..., description="Downloaded ebook or case study identifier")
    hubspot_contact_id: Optional[str] = None
    assigned_sdr: Optional[str] = "SDR Queue"
    assigned_ae: Optional[str] = "AE Queue"


class StakeholderContact(BaseModel):
    name: str
    title: str
    department: str
    rationale: str


class CompanyProfile(BaseModel):
    domain: str
    name: str
    industry: str = "Unknown"
    annual_revenue_usd: Optional[int] = None
    annual_report_highlights: List[str] = Field(default_factory=list)
    employee_count: Optional[int] = None
    procurement_portal: str = "Unknown"
    tech_stack: List[str] = Field(default_factory=list)
    multithreaded_contacts: List[StakeholderContact] = Field(default_factory=list)


class ICPAssessment(BaseModel):
    email_valid: bool
    is_corporate_email: bool
    score: int
    tier: Literal["PERFECT_ICP", "PARTIAL_ICP", "NON_ICP"]
    eight_question_checks: dict
    reasons: List[str]


class AccountIntelResponse(BaseModel):
    company_domain: str
    icp: ICPAssessment
    company: CompanyProfile
    is_reentry: bool
    previous_context_summary: Optional[str] = None
    conversion_strategy: List[str]
    discovery_questions: List[str]
    brief_markdown: str
    brief_path: str
    generated_at: datetime


class MeetingTranscriptUpdate(BaseModel):
    company_domain: str
    company_name: Optional[str] = ""
    meeting_date: Optional[str] = None
    attendees: List[str] = Field(default_factory=list)
    transcript_text: str
    deal_outcome: Literal["ACTIVE_PIPELINE", "NURTURE", "DISQUALIFIED", "CLOSED_WON"] = "ACTIVE_PIPELINE"
    loss_or_nurture_reason: Optional[str] = None


class TranscriptUpdateResponse(BaseModel):
    company_domain: str
    updated_requirements: List[str]
    unresolved_doubts: List[str]
    deal_outcome: str
    brief_markdown: str
    brief_path: str

import dns.resolver
from typing import Tuple, List, Dict
from models import CompanyProfile, ICPAssessment

FREEMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com",
    "icloud.com", "protonmail.com", "aol.com", "live.com"
}

DISPOSABLE_DOMAINS = {
    "mailinator.com", "tempmail.com", "10minutemail.com", "guerrillamail.com"
}

ENTERPRISE_PROCUREMENT_PORTALS = {
    "coupa", "sap ariba", "ariba", "jaggaer", "oracle procurement", "gep smart", "ivalua"
}

MIDMARKET_PROCUREMENT_PORTALS = {
    "procurify", "zip", "precoro", "netsuite", "workday"
}


def validate_email_domain(email: str) -> Tuple[bool, bool, str, str]:
    domain = email.split("@")[-1].lower().strip()
    if domain in DISPOSABLE_DOMAINS:
        return False, False, domain, "Blocked: disposable email domain"
    if domain in FREEMAIL_DOMAINS:
        return False, False, domain, "Blocked: personal/freemail domain"

    try:
        dns.resolver.resolve(domain, "MX", lifetime=3.0)
        return True, True, domain, "Valid corporate email with active MX record"
    except Exception:
        return False, True, domain, "Blocked: domain has no valid MX record"


def score_icp(email: str, job_title: str, company: CompanyProfile) -> ICPAssessment:
    email_valid, is_corporate, _, val_reason = validate_email_domain(email)
    score = 0
    reasons: List[str] = []

    # 8-Question Check
    q1_valid_corp = email_valid and is_corporate
    q2_industry_fit = company.industry.lower() not in {"", "unknown"}
    rev = company.annual_revenue_usd or 0
    q3_revenue_fit = rev >= 10_000_000
    portal_lower = company.procurement_portal.lower()
    q4_portal_detected = portal_lower not in {"", "unknown"}
    title_lower = (job_title or "").lower()
    q5_persona_fit = any(
        k in title_lower
        for k in ["vp", "vice president", "director", "head", "chief", "cpo", "cfo", "manager", "procurement"]
    )
    q6_annual_report_signals = len(company.annual_report_highlights) > 0
    q7_multithreading_ready = len(company.multithreaded_contacts) >= 2
    q8_enterprise_stack = any(p in portal_lower for p in ENTERPRISE_PROCUREMENT_PORTALS)

    eight_checks: Dict[str, bool] = {
        "1_valid_corporate_email": q1_valid_corp,
        "2_target_industry_fit": q2_industry_fit,
        "3_annual_revenue_fit": q3_revenue_fit,
        "4_current_system_detected": q4_portal_detected,
        "5_icp_buyer_persona": q5_persona_fit,
        "6_annual_report_signals": q6_annual_report_signals,
        "7_multithreading_available": q7_multithreading_ready,
        "8_enterprise_procurement_stack": q8_enterprise_stack,
    }

    if q1_valid_corp:
        score += 15
        reasons.append(f"Q1: {val_reason} (+15)")
    if q2_industry_fit:
        score += 10
        reasons.append(f"Q2: Target industry confirmed ({company.industry}) (+10)")
    if rev >= 50_000_000:
        score += 20
        reasons.append(f"Q3: Enterprise annual revenue (${rev:,}) (+20)")
    elif rev >= 10_000_000:
        score += 12
        reasons.append(f"Q3: Mid-market annual revenue (${rev:,}) (+12)")
    if q8_enterprise_stack:
        score += 20
        reasons.append(f"Q4/Q8: Enterprise procurement portal ({company.procurement_portal}) (+20)")
    elif any(p in portal_lower for p in MIDMARKET_PROCUREMENT_PORTALS):
        score += 12
        reasons.append(f"Q4: Mid-market procurement portal ({company.procurement_portal}) (+12)")
    if q5_persona_fit:
        score += 15
        reasons.append(f"Q5: ICP persona title ({job_title}) (+15)")
    if q6_annual_report_signals:
        score += 10
        reasons.append("Q6: Strategic initiatives extracted from annual report (+10)")
    if q7_multithreading_ready:
        score += 10
        reasons.append(f"Q7: {len(company.multithreaded_contacts)} multithreaded stakeholders mapped (+10)")

    tier = "PERFECT_ICP" if score >= 80 else ("PARTIAL_ICP" if score >= 50 else "NON_ICP")

    return ICPAssessment(
        email_valid=email_valid,
        is_corporate_email=is_corporate,
        score=min(score, 100),
        tier=tier,
        eight_question_checks=eight_checks,
        reasons=reasons,
    )

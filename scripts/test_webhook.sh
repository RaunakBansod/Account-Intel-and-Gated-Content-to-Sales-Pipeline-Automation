#!/usr/bin/env bash
set -euo pipefail

API_URL="${API_URL:-http://localhost:8000}"
API_KEY="${ACCOUNT_INTEL_API_KEY:-change-me-shared-secret}"

echo "1) Testing Pre-CRM Email Gate (Personal email should be blocked)..."
curl -sS -X POST "${API_URL}/api/v1/validate-email" \
  -H "Content-Type: application/json" \
  -H "x-api-key: ${API_KEY}" \
  -d '{"email": "reader@gmail.com"}' | python3 -m json.tool

echo ""
echo "2) Simulating HubSpot Validated Corporate Lead -> Account Intel..."
curl -sS -X POST "${API_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -H "x-api-key: ${API_KEY}" \
  -d '{
    "email": "jane.doe@acmecorp.com",
    "first_name": "Jane",
    "last_name": "Doe",
    "job_title": "VP of Procurement",
    "company_name": "Acme Corp",
    "company_domain": "acmecorp.com",
    "asset_slug": "enterprise-procurement-ebook-2026",
    "assigned_sdr": "Alex",
    "assigned_ae": "Jordan"
  }' | python3 -m json.tool

echo ""
echo "3) Simulating Post-Meeting Transcript Update..."
curl -sS -X POST "${API_URL}/api/v1/transcript-update" \
  -H "Content-Type: application/json" \
  -H "x-api-key: ${API_KEY}" \
  -d '{
    "company_domain": "acmecorp.com",
    "company_name": "Acme Corp",
    "attendees": ["Jane Doe", "Jordan (AE)"],
    "transcript_text": "We need native Coupa integration for PO approvals.\nOur main concern is Q1 budget freeze until March.",
    "deal_outcome": "NURTURE",
    "loss_or_nurture_reason": "Q1 budget freeze; revisit in March with Coupa integration proof."
  }' | python3 -m json.tool

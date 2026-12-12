# Architecture Deep Dive

This document details the exact execution order, pre-CRM email gate, Account Intel GTM engine, and post-meeting transcript feedback loop.

## Sequence Diagram: Pre-CRM Email Gate to SDR/AE Account Intel

```mermaid
sequenceDiagram
    autonumber
    participant Lead as Website Visitor
    participant Page as Gated Case Study / Ebook Form
    participant Gate as Email Validation Gate
    participant HS as HubSpot CRM
    participant N8N as n8n Orchestrator
    participant Intel as Account Intel (GTM System)
    participant Rep as Assigned SDR & AE

    Lead->>Page: Fills gated form for PDF access
    Page->>Gate: Validate email (syntax, MX, block personal/disposable)
    alt Invalid or Personal Email (Gmail, Yahoo, etc.)
        Gate-->>Lead: Blocked — no PDF sent, no HubSpot record created
    else Valid Corporate Email
        Gate->>HS: Create / Update Contact + Form Signal
        par PDF Delivery
            HS->>N8N: Fires Webhook Trigger
            N8N->>Lead: Emails full detailed PDF
        and Account Intel GTM Flow
            HS->>Intel: Trigger Account Intel (/api/v1/analyze)
            Intel->>Intel: Extract Annual Report data (industry, revenue)
            Intel->>Intel: Run 8-Question ICP Check & detect current system
            Intel->>Intel: Enrich account & run Multithreading (stakeholders)
            Intel-->>N8N: Return Living Brief (conversion strategy + questions)
        end
        N8N->>Rep: Assign SDR/AE & send Account Intel Brief
        Rep->>Lead: SDR outreach & First Meeting booked
    end
```

## Sequence Diagram: Post-Meeting Transcript Feedback Loop

```mermaid
sequenceDiagram
    autonumber
    participant Call as Sales Meeting
    participant Transcriber as Meeting Transcript Source
    participant N8N as n8n Workflow 03
    participant Intel as Account Intel (GTM System)
    participant HS as HubSpot CRM

    Call->>Transcriber: Meeting ends, transcript captured
    Transcriber->>N8N: Webhook (company_domain, transcript_text, outcome)
    N8N->>Intel: POST /api/v1/transcript-update
    Intel->>Intel: Extract requirements, doubts & loss/nurture reasons
    Intel->>Intel: Update Living Account Brief (gets better every meet)
    Intel-->>N8N: Return updated brief
    N8N->>HS: Sync updated brief & deal/nurture status
```

# Project 1: Clinical Informatics & EHR Integration Analytics — NYGH / Meditech Style
**Target Role:** Clinical Informatics Analyst — North York General Hospital
**GitHub:** github.com/nicholasstevenr/NorthYorkGeneral-health-data-project

## Project Overview
Built a clinical informatics and EHR integration analytics pipeline for a Meditech Expanse configuration mirroring North York General Hospital's digital health environment. The pipeline monitors interface data quality across HL7 ADT, laboratory (ORU), and pharmacy (RDE) feeds, validates clinical documentation completeness, and supports the clinical informatics team with evidence for HIMSS EMRAM Stage 6/7 readiness assessment.

## Business Problem
NYGH, as a community academic hospital and Greater Toronto Top Employer 2025, is advancing its digital health maturity through Meditech Expanse. The Clinical Informatics team needed: (1) an interface monitoring system to detect HL7 message failures, duplicate ADT events, and lab result routing errors before they impact care; (2) a clinical documentation completeness audit for nursing assessments and physician orders; and (3) a HIMSS EMRAM Stage readiness scorecard tracking 8 capability domains.

## Methods & Technical Approach

### Data Sources
- Meditech Expanse interface engine logs: HL7 ADT A01/A02/A03/A08, ORU R01 lab results, RDE pharmacy orders
- Clinical documentation audit: nursing assessments (Braden scale, fall risk, skin integrity), physician order completeness, discharge summary timeliness
- HIMSS EMRAM Stage 6/7 capability mapping: closed-loop medication, CPOE with CDS, nursing documentation, physician documentation, CDSS, analytics/reporting

### Interface Quality Metrics
1. **HL7 Message Failure Rate** — % messages NAK'd or timed out by interface type and hour of day
2. **ADT Duplicate Detection** — A01 admit events for same MRN within 2h; probabilistic merge review
3. **Lab Result Routing Accuracy** — ORU R01 messages routed to correct ordering provider; misroute rate by lab type
4. **Pharmacy Order Transmission** — RDE order time to EMAR acknowledgement; latency SPC XmR
5. **Critical Alert Acknowledgement** — CPOE CDS critical drug-drug interaction alerts; override rate by provider group

### HIMSS EMRAM Readiness
- Scored 8 domains on 0–4 scale (0=not implemented, 4=fully optimized)
- Gap analysis vs. Stage 6 threshold (all domains ≥3): identifies domains needing investment
- Radar chart visualization for leadership reporting

## Key Results
- HL7 ADT failure rate: 0.4% overall; spike to 2.1% during scheduled maintenance windows (SPC signal detected)
- Lab result misroute: 0.8% of ORU messages; Microbiology highest (1.4%); root cause: provider directory not updated for locum physicians
- Pharmacy EMAR latency: mean 8.2 min (UCL 14.6 min via XmR); 3 signals traced to overnight pharmacy staffing
- HIMSS EMRAM: 6 of 8 domains at Stage ≥3; gaps in Patient Education (score 2) and Analytics/Reporting (score 2) — directly addressed by this analytics project
- CDS override rate: 23% for non-interruptive alerts; 8% for hard-stop critical DDI alerts (within benchmark)

## Tools
Python (pandas, numpy, scipy, matplotlib), Meditech Expanse HL7 interface simulation, SPC XmR, HIMSS EMRAM scoring, CPOE/CDS analytics, nursing documentation audit, PHIPA-compliant simulation

## Files
- `project1_clinical_informatics_ehr.py` — full pipeline
- `Project1_ClinicalInformatics_EHR_Integration_Writeup.md` — this document

# Project 2: Operational KPI Analytics — Community Teaching Hospital Benchmarking
**Target Role:** Clinical Informatics Analyst — North York General Hospital
**GitHub:** github.com/nicholasstevenr/NorthYorkGeneral-health-data-project

## Project Overview
Built an operational KPI analytics and benchmarking pipeline for North York General Hospital's Decision Support team, tracking surgical program efficiency (NSQIP-aligned), length of stay benchmarking against CIHI Ontario peer teaching hospitals, and ED performance against Ministry of Health wait time targets. The pipeline supports NYGH's accountability reporting to Ontario Health and the board quality committee.

## Business Problem
NYGH as a community academic hospital competes for operational credibility with larger academic centres while serving a high-complexity North York catchment. The Decision Support team needed a peer benchmarking pipeline that could risk-adjust NYGH's performance on LOS, readmission, and surgical outcomes against the CIHI Ontario peer group, identify clinical programs with the greatest improvement opportunity, and produce board-quality visualizations for the quarterly quality report.

## Methods & Technical Approach

### Data Sources
- CIHI DAD: CMG+ case-mix adjusted ALOS, 30-day readmission (all-cause), HSMR
- ACS NSQIP-aligned surgical outcomes: 30-day complications (SSI, DVT/PE, pneumonia), unplanned return to OR
- Ontario Health ED Wait Time reporting: CTAS 1-5 time to physician, admitted patient boarding time
- NYGH patient satisfaction: Picker Institute-aligned questionnaire (inpatient, outpatient)

### KPI Suite
1. **ALOS Efficiency Ratio** — actual ALOS / CMG-expected ALOS; by program and top 20 CMG groups
2. **30-day Readmission O/E** — observed/expected with Elixhauser comorbidity adjustment; funnel plot vs. Ontario community teaching hospitals
3. **Surgical Complication Rate** — NSQIP-aligned: SSI, VTE, pneumonia, unplanned reoperation; SPC p-chart 13-week rolling
4. **ED CTAS 2 Wait Time** — 90th percentile time to physician initial assessment; Ontario target ≤30 min for CTAS 2
5. **Patient Experience Score** — Picker domain scores (communication, responsiveness, discharge preparation); radar chart

## Key Results
- ALOS efficiency ratio: NYGH mean 1.06 (6% above CMG-expected); Orthopaedics 1.18 (highest opportunity); Medicine 1.04; target <1.05
- 30-day readmission O/E: 0.94 (below Ontario community teaching mean of 1.00) — top-quartile performer; maintained in funnel within 2σ
- Surgical complications: SSI rate 2.1%; SPC p-chart signal in Q3 (colon surgery program); investigation revealed instrument sterilization gap
- ED CTAS 2 wait: 90th percentile 34 min (target 30 min); overnight 4h block highest (54 min); staffing adjustment reduced to 28 min
- Patient experience: Communication score 78% positive (Ontario mean 74%); Discharge Preparation 61% (below Ontario mean 68%) — improvement target

## Tools
Python (pandas, numpy, scipy, statsmodels, matplotlib), CIHI DAD CMG+ benchmarking, Elixhauser comorbidity, NSQIP-aligned surgical outcomes, SPC p-chart, funnel plot, radar chart, Power BI board reporting

## Files
- `project2_operational_kpi_teaching_hospital.py` — full pipeline
- `Project2_OperationalKPI_TeachingHospital_Writeup.md` — this document

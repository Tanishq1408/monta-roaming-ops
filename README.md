# ⚡ EV Roaming Ops Toolkit

A full-stack operations dashboard for managing EV charging roaming 
networks — built to mirror the internal tooling used by roaming 
operations teams at EV charging platforms.

**Live demo:** [your-app.streamlit.app](https://your-app.streamlit.app)

---

## The Problem

EV roaming connects drivers to chargers across different networks 
and countries. A driver with a Plugsurfing account charging at an 
Ionity station — that works because of roaming integrations over 
the OCPI protocol.

Managing those integrations at scale means:
- Dozens of CPO and EMP partners, each with their own OCPI 
  version, pricing config, and integration health
- Thousands of CDRs (Charge Detail Records) flowing daily — 
  the only billing document between operators
- Data quality issues that, if missed, result in wrong driver 
  invoices and failed settlements

There is no single tool that shows all of this in one place.

---

## What I Built

Three tools in one dashboard:

### 🌐 Partner Registry
A live view of all roaming partners — CPOs (Charge Point Operators) 
and EMPs (E-Mobility Service Providers). Shows OCPI version, 
integration health, last sync time, monthly CDR volume, and open 
issues per partner. Search and filter by partner type.

### 🔍 CDR Validator
Paste any OCPI Charge Detail Record (CDR) JSON and run 12 
validation checks instantly:
- Required fields present (id, timestamps, token, location, 
  currency, cost, energy)
- Timestamps logically valid (end after start, duration <24h)
- Energy delivered is positive and realistic (<300 kWh)
- Cost is non-negative (negative values require a Credit CDR)
- Currency is recognised in European markets
- Location contains country code and EVSE identifier
- Charging periods present for tariff reconciliation

Returns VALID / WARNING / INVALID with field-level detail on 
every failure.

### ⚠️ Issues Tracker
All partner issues prioritised by severity. Critical issues 
(integration down, token sync failed) at the top. Warnings 
(contract expiring, elevated CDR rejection rate) below. Each 
issue maps directly to a Jira ticket in a real workflow.

---

## Tech Stack

| Technology | Why |
|---|---|
| **Python** | Data processing, validation logic, clean readable code |
| **Streamlit** | Fast dashboard UI without frontend complexity |
| **Pandas** | Partner data filtering and table rendering |
| **GitHub** | Version control — every change tracked |
| **Streamlit Cloud** | Free deployment, live URL in 90 seconds |

---

## Domain Knowledge Applied

- **OCPI 2.2.1** — Open Charge Point Interface, the protocol 
  that enables EV roaming between CPOs and EMPs
- **CDR validation** — checks aligned with OCPI spec required 
  fields and real-world settlement rules
- **CPO vs EMP** — correctly models both sides of the roaming 
  relationship and their different data responsibilities
- **Real partner names** — Ionity, Allego, Shell Recharge, 
  Fastned, Plugsurfing, Octopus Electroverse, Chargemap, 
  ADAC e-Charge, EnBW mobility+

---

## How to Run Locally

```bash
git clone https://github.com/Tanishq1408/monta-roaming-ops.git
cd monta-roaming-ops
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501

---

## What I Would Add With More Time

- **Live OCPI API connection** — connect to a real OCPI 
  endpoint and pull live partner status
- **CDR batch upload** — validate a CSV of CDRs at once and 
  download a rejection report
- **Email draft generator** — AI-powered draft to partner 
  technical teams for each CDR failure type
- **Jira integration** — one-click ticket creation from the 
  Issues Tracker
- **Settlement reconciliation view** — monthly CDR totals 
  vs invoiced amounts per partner

---

## Built By

**Tanishq Singh**  
MSc Project Management & Data Science — HTW Berlin  
Previously: FIS Global, payment infrastructure for UK banks  
GitHub: [github.com/Tanishq1408](https://github.com/Tanishq1408)

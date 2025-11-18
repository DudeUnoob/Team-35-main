# claude.md

## Black Heart Association Hackathon App – Backend Implementation Guide

---

### Context

This backend powers the **Black Heart Association** policy + impact dashboard, focused on:
- Monitoring policy changes affecting mobile health services and grant funding.
- Delivering real-time actionable alerts to staff.
- Tracking impact analytics for reporting and fundraising.

The app is **in active development for hackathon demo purposes**.

---

## 1. Initial Setup

- **Backend:** Python with FastAPI (API), Groq (LLM integration), Supabase (storage).
- **Frontend:** Planned for Tailwind + React (see module specs), but this doc focuses backend only.

---

## 2. Main Modules

### Module 2: Policy Intelligence System 📋

#### **A. Policy Monitoring Engine**
- **Tracks:**
  - *Mobile Health Unit Ops*: Permits, inspections, HIPAA, screening compliance (TX, LA, etc.)
  - *Funding/Grants*: Grant lists, DEI rules, banking/pharma sponsor restrictions.
  - *Screening Regulations*: Test types, reporting, referrals, state rules.
  - *Expansion Planning*: Regulatory requirements for new locations (e.g., Louisiana 2026, Houston/ATL).

- **How it works:**
  1. **Automated Web Scraping & API Monitoring**
     - Cron job scrapes official sources every 24h: health departments, CMS, FDA, HHS, grant DBs, news.
  2. **LLM Filtering & Change Detection**
     - Diff current/new scrape using a Groq-powered LLM; flags *only BHA-relevant* changes.
     - Categorizes by urgency, impact.
  3. **Actionable Simplification**
     - Stores: raw policy text, plain summary, action list ("You must do X by Y"), target group.
     - Example output:
       ```
       ACTION REQUIRED - "New TX Mobile Health Unit Permit Requirements"
         - Annual inspection now required.
         - Cardi V vehicle due by Dec 31.
         - Schedule inspection, allocate $500, update insurance.
       ```

#### **B. Staff Policy Dashboard**
- Real-time alert feed:
  - 🔴 **URGENT**: new permits, deadlines, inspection needs
  - 🟡 **MONITOR**: pending new proposals, comment periods
  - 🟢 **FYI**: new grant opportunities, positive updates

- Actions & UI components (for frontend):
  - [View Policy] [Mark Handled] [Add to Calendar], etc.

#### **C. Policy Research Tool**
- **API Endpoint**: `/policy/query` – accepts search, returns summarized requirements, links, costs, related rules.
- **LLM summarizes**: e.g. "Louisiana permit requirements (2026): registration, facility standards, staff licenses, $2,500+ setup, 3-4mo approval, insurance min $1M".
- Custom actions: [Export Summary] [Plan Expansion] [Set Reminder].

---

### Module 4: Impact Analytics & Reporting 📊

#### **A. Real-Time Impact Dashboard**
- API endpoints to return:
  - **Year-to-date stats:** total screened, high risk found, communities served, follow-up rate, events hosted.
  - **Map data**: locations served.
  - **Top health concerns** (cholesterol, BP, A1C, LPA).

#### **B. Demographics & Outreach**
- Endpoints for demographic breakdown (age, insurance, region).
- Flexible filters for custom reporting (date range, region, health category).

#### **C. Health Outcomes Page**
- Track improvement metrics: % rescreened & improved, success stories.
- API for anonymized testimonials/outcomes for fundraising.

#### **D. Fundraising Data Export**
- **Grant package export**: total served, outcome data, stories, partner quotes, maps, etc.
- **Supported formats** (on backend): raw data (JSON/CSV), ready for conversion to Excel, PDF, PPT, infographic (handled by frontend).
- **Filters:** time, location, population segment.

---

## 3. Backend Patterns (Adapted from Example)

- **Commands/Automation:** Cron job executes daily scrape-diff-save flow.
- **Linting/Testing:** Recommended to set up FastAPI + pytest (run `pytest` suite regularly).
- **Interactivity:** API endpoints for all main dashboard queries and actions; triggers webhooks for urgent alerts (for frontend integration).
- **Debugging:** Use FastAPI logging, Supabase dashboard for live data changes, and Groq's test harness for LLM filtering.
- **Patterns:** Prefer endpoint, model, and worker names that are self-explanatory (e.g. `get_policy_diff`, `push_dashboard_alert`, `export_grant_data`).

---

## 4. Notes for Agents (If Automating/ChatOps Deployed)

- Use API calls/tools for most backend interactions.
- When troubleshooting, check web service logs, review Supabase row diffs, inspect Groq response JSON.
- Key files/components:
  - `scraper_worker.py` (`find_policy_updates`, `save_to_db`)
  - `routes/policy.py`, `routes/dashboard.py`, `routes/export.py`
  - DB tables: `policy_alerts`, `analytics_stats`, `events`

---

## 5. Examples (for quick reference)

- **Policy Alert Record:**
{
"type": "URGENT",
"title": "TX Permit Rule Change",
"summary": "Annual inspection required",
"impact": "Vehicle Cardi V must comply by Dec 31, 2025",
"actions": [
"Schedule inspection",
"Budget $500",
"Update insurance"
],
"deadline": "2025-12-31"
}

text

- **Impact Stats API Response:**
{
"screened": 2847,
"high_risk_found": 512,
"communities_served": 47,
"follow_up_rate": 87,
"events_hosted": 89
}

text

---

## 6. Guidance (see attached reference image for clarity)

- **Context upfront:** Explain what the app does, what parts are running.
- **Useful commands/methods:** Show how to run main jobs, test flows, migrate data.
- **Interaction/Debug:** Give clear steps for jobs, logging, troubleshooting, log inspection.
- **Patterns:** Use clear, logical method/function names.
- **Comments:** Favor context-rich comments in code, brief but explicit.
- **Bird's eye logic:** Give big-picture summaries, then detailed code comments for agents/devs.

---

## 7. TODO

- Finalize FastAPI endpoints.
- Tune Groq LLM flows for policy diff/summary.
- Lock Supabase DB tables.
- Document worker/scraper schedules + error handling.

---

> **This claude.md gives backend context, logic, and code comment advice tailored for building a hackathon-ready Black Heart Association dashboard app.**
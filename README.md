# Checklist Pro — Product Analytics

**Simulated activation, engagement, and retention analysis for Checklist Pro, a checklist/template SaaS app I designed and am building (browse templates, generate a checklist with AI, customize it, track progress, export).**

This project treats Checklist Pro's own feature set as the basis for a product analytics case study: given the app's actual planned features (template library, AI generator, checklist editor, progress tracking, PDF/Markdown/CSV export), what would a data analyst want to instrument and watch once it has real users?

**Important note on the data:** Checklist Pro does not have real production users yet. The dataset here (`src/generate_data.py`) is **synthetically generated** to model plausible usage patterns for this exact feature set — it's a forward-looking analytics exercise, not a report on live traffic. The value of the project is the analytical framework and SQL/Python execution, which would plug into real event data unchanged once the app ships.

---

## Business Questions

1. Where in the **activation funnel** (signup → first checklist → customization → task completion → return visit) are users dropping off?
2. Which **templates** are popular, and — separately — which ones actually get *used* (exported), since popularity and utility aren't the same thing?
3. Does the **AI generator** actually drive more usage than manually building a checklist, or is it a novelty?
4. What does the **retention curve** look like after a user activates?
5. Which **acquisition channel** brings users who actually activate, not just sign up?

---

## Key Findings

### 1. The biggest drop-off is signup → first checklist created (82% → 61%)
Users who browse the template library convert reasonably well, but only 61% of all signups ever create a first checklist — the largest single-step loss in the funnel. This is the highest-leverage point for onboarding improvements (e.g., a guided first-checklist flow, or surfacing the AI generator earlier).

![Activation Funnel](outputs/01_activation_funnel.png)

### 2. Popularity and utility diverge — the most-created templates aren't the most-exported
Move-Out Checklist and Travel Packing List are the two most-created templates by volume, but they have the *lowest* export rates (28-29%). Wedding Vendor Tracker and Home Cleaning Routine are created less often but exported at a noticeably higher rate (33-34%) — suggesting these serve a more sustained, ongoing use case rather than a one-time task.

![Template Performance](outputs/02_template_performance.png)

**Product implication:** template *popularity* on its own is a misleading prioritization signal. Export rate (a proxy for a user actually finishing and taking the checklist with them) is arguably the better metric to optimize the template library around.

### 3. AI-generated checklists show modestly higher export rates than manual ones
AI-generated checklists export at 31.2% vs. 29.8% for manually built ones — a small but directionally positive signal that the AI generator isn't just a demo feature. The gap is modest enough that it's worth validating with a real A/B test once live, rather than treating this as conclusive.

![AI Adoption](outputs/03_ai_adoption.png)

### 4. Retention decays steeply in the first 4 weeks, then stabilizes
Week-1 retention is 84%, but by week 4 only 49% of activated users are still active, flattening to a ~10-15% long-term steady state by week 10-12. The steepest drop is weeks 1-4 — the highest-leverage window for a re-engagement nudge (e.g., a reminder email, a "you have an unfinished checklist" prompt).

![Retention Curve](outputs/04_retention_curve.png)

### 5. Word of Mouth and Organic Search bring the highest-activating users
Both channels activate at ~62%, vs. 58% for Social/Content — a modest but consistent gap suggesting paid/content-driven signups may need a stronger onboarding nudge compared to users who arrive already primed by a referral or a specific search intent.

![Acquisition vs Activation](outputs/05_acquisition_activation.png)

---

## Project Structure

```
checklistpro-analytics/
├── data/
│   ├── users.csv, funnel_events.csv, checklists.csv, weekly_sessions.csv
│   └── checklistpro.db          # SQLite database
├── sql/
│   └── kpi_queries.sql          # Standalone, commented SQL queries
├── src/
│   ├── generate_data.py         # Synthetic usage data generator
│   ├── load_db.py               # CSV -> SQLite loader
│   └── analyze.py               # Funnel, template, retention, and channel analysis
├── outputs/                     # Generated charts
└── README.md
```

## How to Run

```bash
pip install pandas numpy matplotlib seaborn

python src/generate_data.py
python src/load_db.py
python src/analyze.py
```

## Tools Used

**SQL** (SQLite, conditional aggregation) · **Python** (pandas, matplotlib, seaborn) · **Product Analytics** (activation funnel, cohort retention, feature-adoption analysis)

---

*Portfolio project analyzing synthetic usage data modeled on Checklist Pro's real, in-progress feature set. Built to demonstrate the product analytics framework — funnel diagnosis, feature-level utility metrics, retention curves — that would apply directly to real event data once the app is live.*

"""
generate_data.py
Generates a synthetic product-usage dataset for Checklist Pro (a
checklist/template SaaS app: browse templates, generate a checklist,
customize it, track progress, optionally export). Simulates 6 months of
usage across 4,000 users to support activation funnel, feature adoption,
template popularity, and retention analysis.

Modeled directly on Checklist Pro's real feature set: template library,
AI generator, checklist editor, progress tracking, export (PDF/Markdown/CSV),
and 7 themes.
"""
import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(3)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

TEMPLATES = [
    "Move-Out Checklist", "Freelancer Tax Prep", "Wedding Vendor Tracker",
    "New Parent Essentials", "Travel Packing List", "Home Buying Checklist",
    "Weekly Grocery Planner", "Home Cleaning Routine", "Bill Payment Tracker",
    "Habit Tracker", "New Job Onboarding", "Small Business Launch",
]
THEMES = ["Light", "Dark", "Ocean", "Forest", "Midnight", "Sand", "Rose"]
EXPORT_FORMATS = ["PDF", "Markdown", "CSV"]
ACQUISITION = ["Organic Search", "Social/Content", "Word of Mouth", "Direct"]

N_USERS = 4000
START = datetime(2025, 3, 1)
N_DAYS = 180

# ---------------------------------------------------------------------
# 1. Users: signup date, acquisition source
# ---------------------------------------------------------------------
signup_offsets = np.random.uniform(0, N_DAYS - 14, N_USERS)  # need runway to observe activity
signup_dates = [START + timedelta(days=float(o)) for o in signup_offsets]

users = pd.DataFrame({
    "user_id": [f"USR-{5000+i}" for i in range(N_USERS)],
    "signup_date": signup_dates,
    "acquisition_source": np.random.choice(ACQUISITION, N_USERS, p=[0.38, 0.27, 0.20, 0.15]),
    "preferred_theme": np.random.choice(THEMES, N_USERS,
                                         p=[0.22, 0.30, 0.10, 0.10, 0.13, 0.08, 0.07]),
})

# ---------------------------------------------------------------------
# 2. Activation funnel events (per user, sequential, with drop-off at
#    each step -- classic SaaS activation funnel)
# ---------------------------------------------------------------------
FUNNEL_STEPS = [
    ("signed_up", 1.00),
    ("browsed_template_library", 0.82),
    ("created_first_checklist", 0.61),
    ("customized_checklist", 0.44),
    ("completed_first_task", 0.36),
    ("returned_within_7_days", 0.27),
]

funnel_records = []
for u in users.itertuples():
    reached_prev = True
    event_time = u.signup_date
    for step_idx, (step, base_rate) in enumerate(FUNNEL_STEPS):
        if step_idx == 0:
            funnel_records.append((u.user_id, step, event_time.date()))
            continue
        # Conditional probability of completing this step given the previous one
        conditional_rate = base_rate / FUNNEL_STEPS[step_idx - 1][1]
        if reached_prev and np.random.random() < conditional_rate:
            event_time = event_time + timedelta(hours=np.random.exponential(20))
            funnel_records.append((u.user_id, step, event_time.date()))
        else:
            reached_prev = False

funnel_df = pd.DataFrame(funnel_records, columns=["user_id", "event", "event_date"])

# ---------------------------------------------------------------------
# 3. Checklist creation events (for activated users: which template,
#    which theme, AI-generated vs. manual, exported or not)
# ---------------------------------------------------------------------
activated_users = set(funnel_df[funnel_df["event"] == "created_first_checklist"]["user_id"])
checklist_records = []
cl_id = 90000
for u in users.itertuples():
    if u.user_id not in activated_users:
        continue
    n_checklists = np.random.poisson(2.2) + 1
    used_templates = np.random.choice(TEMPLATES, size=min(n_checklists, len(TEMPLATES)),
                                       replace=n_checklists > len(TEMPLATES),
                                       p=_p if (_p := np.array([
                                           0.16, 0.07, 0.09, 0.06, 0.14, 0.08,
                                           0.11, 0.09, 0.06, 0.05, 0.05, 0.04
                                       ])) is not None else None)
    for tmpl in used_templates:
        created_at = u.signup_date + timedelta(days=np.random.uniform(0, 60))
        ai_generated = np.random.random() < 0.58  # AI generator usage rate
        exported = np.random.random() < 0.31
        export_format = np.random.choice(EXPORT_FORMATS, p=[0.55, 0.30, 0.15]) if exported else None
        checklist_records.append((
            f"CL-{cl_id}", u.user_id, tmpl, created_at.date(), ai_generated, exported, export_format
        ))
        cl_id += 1

checklists_df = pd.DataFrame(checklist_records, columns=[
    "checklist_id", "user_id", "template", "created_date", "ai_generated", "exported", "export_format"
])

# ---------------------------------------------------------------------
# 4. Weekly active sessions (for retention curve analysis)
# ---------------------------------------------------------------------
session_records = []
for u in users.itertuples():
    if u.user_id not in activated_users:
        continue
    # Retention hazard: probability of churning (no more sessions) each week
    weekly_churn_hazard = np.random.uniform(0.08, 0.22)
    week = 0
    active = True
    while active and (u.signup_date + timedelta(weeks=week)) < (START + timedelta(days=N_DAYS)):
        if week > 0 and np.random.random() < weekly_churn_hazard:
            active = False
            break
        session_records.append((u.user_id, week, (u.signup_date + timedelta(weeks=week)).date()))
        week += 1

sessions_df = pd.DataFrame(session_records, columns=["user_id", "week_index", "week_date"])

# ---------------------------------------------------------------------
# 5. Save
# ---------------------------------------------------------------------
users.to_csv(os.path.join(DATA_DIR, "users.csv"), index=False)
funnel_df.to_csv(os.path.join(DATA_DIR, "funnel_events.csv"), index=False)
checklists_df.to_csv(os.path.join(DATA_DIR, "checklists.csv"), index=False)
sessions_df.to_csv(os.path.join(DATA_DIR, "weekly_sessions.csv"), index=False)

print(f"users:           {users.shape}")
print(f"funnel_events:   {funnel_df.shape}")
print(f"checklists:      {checklists_df.shape}")
print(f"weekly_sessions: {sessions_df.shape}")
print("Saved to /data")

"""
analyze.py
Runs activation funnel, template performance, AI-adoption, retention, and
acquisition-channel analysis for Checklist Pro, saving charts to /outputs.
"""
import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "checklistpro.db")
OUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams["figure.dpi"] = 130

conn = sqlite3.connect(DB_PATH)
def q(sql): return pd.read_sql(sql, conn)

FUNNEL_ORDER = [
    "signed_up", "browsed_template_library", "created_first_checklist",
    "customized_checklist", "completed_first_task", "returned_within_7_days"
]
FUNNEL_LABELS = [
    "Signed Up", "Browsed Templates", "Created Checklist",
    "Customized It", "Completed a Task", "Returned in 7 Days"
]

# ------------------------------------------------------------------
# 1. Activation funnel
# ------------------------------------------------------------------
funnel = q("""
    SELECT event, COUNT(DISTINCT user_id) AS users_reached
    FROM funnel_events GROUP BY event
""").set_index("event").reindex(FUNNEL_ORDER).reset_index()
funnel["pct_of_signups"] = round(funnel["users_reached"] / funnel["users_reached"].iloc[0] * 100, 1)
funnel["step_label"] = FUNNEL_LABELS
print("=== Activation Funnel ===")
print(funnel.to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 6))
colors = sns.color_palette("crest", len(funnel))
bars = ax.barh(funnel["step_label"][::-1], funnel["users_reached"][::-1], color=colors[::-1])
for bar, pct in zip(bars, funnel["pct_of_signups"][::-1]):
    ax.text(bar.get_width() + 30, bar.get_y() + bar.get_height()/2, f"{pct}%",
            va="center", fontweight="bold")
ax.set_xlabel("Users Reaching This Step")
ax.set_title("Checklist Pro — Activation Funnel", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "01_activation_funnel.png"))
plt.close()

# ------------------------------------------------------------------
# 2. Template popularity + export rate
# ------------------------------------------------------------------
templates = q("""
    SELECT template, COUNT(*) AS times_created,
           ROUND(100.0 * SUM(CASE WHEN exported THEN 1 ELSE 0 END) / COUNT(*), 1) AS export_rate_pct
    FROM checklists GROUP BY template ORDER BY times_created DESC
""")
print("\n=== Template Popularity & Export Rate ===")
print(templates.to_string(index=False))

fig, axes = plt.subplots(1, 2, figsize=(15, 6))
sns.barplot(data=templates, y="template", x="times_created", ax=axes[0],
            hue="template", palette="crest", legend=False)
axes[0].set_title("Template Popularity", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Checklists Created")
axes[0].set_ylabel("")

templates_sorted = templates.sort_values("export_rate_pct", ascending=False)
sns.barplot(data=templates_sorted, y="template", x="export_rate_pct", ax=axes[1],
            hue="template", palette="flare", legend=False)
axes[1].set_title("Export Rate by Template (proxy for real utility)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Export Rate (%)")
axes[1].set_ylabel("")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "02_template_performance.png"))
plt.close()

# ------------------------------------------------------------------
# 3. AI generator adoption vs export rate
# ------------------------------------------------------------------
ai_adoption = q("""
    SELECT ai_generated, COUNT(*) AS checklists_created,
           ROUND(100.0 * SUM(CASE WHEN exported THEN 1 ELSE 0 END) / COUNT(*), 1) AS export_rate_pct
    FROM checklists GROUP BY ai_generated
""")
ai_adoption["ai_generated"] = ai_adoption["ai_generated"].map({1: "AI-Generated", 0: "Manually Built"})
print("\n=== AI Generator vs. Manual Creation ===")
print(ai_adoption.to_string(index=False))

fig, ax = plt.subplots(figsize=(7, 5.5))
bars = ax.bar(ai_adoption["ai_generated"], ai_adoption["export_rate_pct"],
               color=["#8e44ad", "#7f8c8d"], width=0.5)
for bar, val in zip(bars, ai_adoption["export_rate_pct"]):
    ax.text(bar.get_x() + bar.get_width()/2, val + 1, f"{val}%", ha="center", fontweight="bold")
ax.set_ylabel("Export Rate (%)")
ax.set_title("Does the AI Generator Drive Real Usage?\n(export rate as a completion/utility proxy)",
              fontsize=12, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "03_ai_adoption.png"))
plt.close()

# ------------------------------------------------------------------
# 4. Retention curve
# ------------------------------------------------------------------
retention = q("""
    SELECT week_index, COUNT(DISTINCT user_id) AS active_users
    FROM weekly_sessions GROUP BY week_index ORDER BY week_index
""")
retention["pct_retained"] = round(retention["active_users"] / retention["active_users"].iloc[0] * 100, 1)
retention = retention[retention["week_index"] <= 12]
print("\n=== Weekly Retention Curve (first 8 weeks) ===")
print(retention.head(8).to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(retention["week_index"], retention["pct_retained"], marker="o",
        color="#2980b9", linewidth=2.5)
ax.fill_between(retention["week_index"], retention["pct_retained"], alpha=0.15, color="#2980b9")
ax.set_xlabel("Weeks Since Activation")
ax.set_ylabel("% of Activated Users Still Active")
ax.set_title("Checklist Pro — Weekly Retention Curve", fontsize=13, fontweight="bold")
ax.yaxis.set_major_formatter(mticker.PercentFormatter())
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "04_retention_curve.png"))
plt.close()

# ------------------------------------------------------------------
# 5. Acquisition source vs activation rate
# ------------------------------------------------------------------
acq = q("""
    SELECT u.acquisition_source, COUNT(DISTINCT u.user_id) AS signups,
           COUNT(DISTINCT f.user_id) AS activated,
           ROUND(100.0 * COUNT(DISTINCT f.user_id) / COUNT(DISTINCT u.user_id), 1) AS activation_rate_pct
    FROM users u
    LEFT JOIN funnel_events f ON u.user_id = f.user_id AND f.event = 'created_first_checklist'
    GROUP BY u.acquisition_source ORDER BY activation_rate_pct DESC
""")
print("\n=== Activation Rate by Acquisition Source ===")
print(acq.to_string(index=False))

fig, ax = plt.subplots(figsize=(8, 5.5))
sns.barplot(data=acq, y="acquisition_source", x="activation_rate_pct", ax=ax,
            hue="acquisition_source", palette="mako", legend=False)
ax.set_xlabel("Activation Rate (%)")
ax.set_ylabel("")
ax.set_title("Activation Rate by Acquisition Source", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "05_acquisition_activation.png"))
plt.close()

conn.close()
print(f"\nCharts saved to {OUT_DIR}")

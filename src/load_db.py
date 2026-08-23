"""
load_db.py
Loads generated CSVs into a SQLite database (checklistpro.db).
"""
import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "checklistpro.db")

conn = sqlite3.connect(DB_PATH)

users = pd.read_csv(os.path.join(DATA_DIR, "users.csv"), parse_dates=["signup_date"])
funnel = pd.read_csv(os.path.join(DATA_DIR, "funnel_events.csv"), parse_dates=["event_date"])
checklists = pd.read_csv(os.path.join(DATA_DIR, "checklists.csv"), parse_dates=["created_date"])
sessions = pd.read_csv(os.path.join(DATA_DIR, "weekly_sessions.csv"), parse_dates=["week_date"])

users.to_sql("users", conn, if_exists="replace", index=False)
funnel.to_sql("funnel_events", conn, if_exists="replace", index=False)
checklists.to_sql("checklists", conn, if_exists="replace", index=False)
sessions.to_sql("weekly_sessions", conn, if_exists="replace", index=False)

conn.execute("CREATE INDEX IF NOT EXISTS idx_funnel_user ON funnel_events(user_id);")
conn.execute("CREATE INDEX IF NOT EXISTS idx_checklists_user ON checklists(user_id);")
conn.commit()
conn.close()

print(f"Database written to {DB_PATH}")
print("Tables: users, funnel_events, checklists, weekly_sessions")

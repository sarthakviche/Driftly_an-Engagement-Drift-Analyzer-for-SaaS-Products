from email import contentmanager
import random
from datetime import datetime, timedelta

# --- CONFIG ---
NUM_USERS = 80
TOTAL_ROWS = 500

FEATURE_FLOWS = {
    "power_user": ["dashboard_view", "search", "export_report"],
    "casual_user": ["dashboard_view", "profile_update"],
    "explorer": ["search", "page_docs", "dashboard_view"],
    "new_user": ["signup_flow", "dashboard_view"]
}

PAGE_VIEWS = ["home", "pricing_page", "docs"]
USER_TYPES = ["power_user", "casual_user", "explorer", "new_user"]

# --- USER ASSIGNMENT ---
users = {}
for i in range(1, NUM_USERS + 1):
    user_id = f"U-{i:03}"
    users[user_id] = random.choices(
        USER_TYPES,
        weights=[0.2, 0.4, 0.25, 0.15]  # realistic distribution
    )[0]

# --- TIME SETUP ---
current_time = datetime(2026, 4, 1, 8, 0)

def is_weekend(dt):
    return dt.weekday() >= 5

# --- GENERATION ---
rows = []
session_counter = 1000

while len(rows) < TOTAL_ROWS:
    user = random.choice(list(users.keys()))
    user_type = users[user]

    session_id = f"S-{session_counter}"
    session_counter += 1

    # simulate time gaps between sessions
    gap_minutes = random.randint(5, 180)
    current_time += timedelta(minutes=gap_minutes)

    # fewer sessions on weekends
    if is_weekend(current_time) and random.random() < 0.4:
        continue

    # --- LOGIN ---
    rows.append(f"{user},{session_id},login,,{current_time.isoformat()}Z,")

    session_time = current_time

    # --- SESSION FLOW ---
    flow = FEATURE_FLOWS[user_type]

    for step in flow:
        session_time += timedelta(seconds=random.randint(30, 120))

        duration = random.randint(60, 600)

        rows.append(
            f"{user},{session_id},feature_use,{step},{session_time.isoformat()}Z,{duration}"
        )

    # --- OPTIONAL PAGE VIEW ---
    if random.random() < 0.6:
        session_time += timedelta(seconds=random.randint(20, 90))
        rows.append(
            f"{user},{session_id},page_view,{random.choice(PAGE_VIEWS)},{session_time.isoformat()}Z,{random.randint(20,200)}"
        )

    # --- OCCASIONAL SUPPORT ---
    if user_type in ["new_user", "casual_user"] and random.random() < 0.15:
        session_time += timedelta(seconds=random.randint(10, 60))
        rows.append(
            f"{user},{session_id},support_ticket,,{session_time.isoformat()}Z,"
        )

# --- OUTPUT ---
csv_content = "user_id,session_id,event_type,feature_name,timestamp,duration\n"
csv_content += "\n".join(rows[:TOTAL_ROWS])

with open("events_sample.csv", "w", encoding="utf-8") as f:
    f.write(csv_content)

print(f"✅ Generated {TOTAL_ROWS} rows and saved to events_sample.csv")

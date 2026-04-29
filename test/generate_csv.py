import csv
import random
from datetime import datetime, timedelta

num_rows = 500
start_date = datetime(2026, 4, 1)

event_types = ["login", "feature_use", "button_click", "logout"]
features = ["search", "order", "payment", "profile", "recommendation", None]

with open("sample_data.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["user_id", "session_start", "session_end", "event_type", "feature_name"])

    for i in range(num_rows):
        user_id = random.randint(1, 100)

        session_start = start_date + timedelta(
            days=random.randint(0, 10),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )

        duration = random.randint(5, 60)
        session_end = session_start + timedelta(minutes=duration)

        event_type = random.choice(event_types)
        feature = random.choice(features)

        writer.writerow([
            user_id,
            session_start.isoformat(),
            session_end.isoformat(),
            event_type,
            feature
        ])

print("CSV generated: sample_data.csv")
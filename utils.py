import json
import csv
import os

def save_to_json(data, filename):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"💾 Data saved to {filename}")

def save_to_csv(data, filename):
    file_exists = os.path.isfile(filename)
    with open(filename, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Date", "Title", "Price", "Link"])
        if not file_exists:
            writer.writeheader()
        writer.writerows(data)
    print(f"📑 Data appended to {filename}")

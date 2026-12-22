import csv
import json
import os

import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_CSV = os.path.join(BASE_DIR, "students.csv")
SUPPLEMENTARY_JSON = os.path.join(BASE_DIR, "supplementary.json")
OUTPUT_JSON = os.path.join(BASE_DIR, "combined_result.json")

API_URL = "https://jsonplaceholder.typicode.com/users"  # public REST API


# ---------------------------------------------------------------------------
# Step 1: read the CSV of student records
# ---------------------------------------------------------------------------
def read_students(csv_path):
    """Return a list of dictionaries, one per student."""
    students = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            students.append({
                "roll_no": int(row["roll_no"]),
                "name": row["name"].strip(),
                "marks": [
                    int(row["subject1"]),
                    int(row["subject2"]),
                    int(row["subject3"]),
                ],
            })
    return students


# ---------------------------------------------------------------------------
# Step 2: compute per-student totals and grades (functions + lists + dicts)
# ---------------------------------------------------------------------------
def grade_for(percentage):
    """Return a letter grade for a percentage using a decision ladder."""
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 40:
        return "D"
    return "F"


def compute_results(students):
    """Build a list of result dictionaries from the list of students."""
    results = []
    for student in students:
        marks = student["marks"]                     # a list of marks
        total = sum(marks)                           # function over the list
        percentage = round(total / (len(marks) * 100) * 100, 2)
        results.append({
            "roll_no": student["roll_no"],
            "name": student["name"],
            "marks": marks,
            "total": total,
            "percentage": percentage,
            "grade": grade_for(percentage),
        })
    return results


# ---------------------------------------------------------------------------
# Step 3: fetch supplementary data from a public REST API (or sample JSON)
# ---------------------------------------------------------------------------
def fetch_supplementary(json_path, api_url=API_URL, timeout=5):
    """
    Try the public REST API first; if it is unreachable, fall back to the
    provided sample JSON file. Always returns a dict keyed by roll number.
    """
    raw = None
    try:
        response = requests.get(api_url, timeout=timeout)
        response.raise_for_status()
        raw = response.json()                        # parse the JSON response
        print("Fetched {} records from REST API: {}".format(len(raw), api_url))
    except requests.RequestException as exc:
        print("REST API unavailable ({}); using sample JSON file.".format(exc))
        with open(json_path, encoding="utf-8") as f:
            raw = json.load(f)                       # parse the sample JSON file

    # The API returns users with an `id`; the sample file uses `roll_no`.
    lookup = {}
    for record in raw:
        key = record.get("roll_no", record.get("id"))
        address = record.get("address", {}) or {}
        lookup[key] = {
            "email": record.get("email", ""),
            "city": record.get("city", address.get("city", "")),
        }
    return lookup


# ---------------------------------------------------------------------------
# Step 4: combine and save to a new JSON file
# ---------------------------------------------------------------------------
def combine(results, supplementary):
    """Merge each result dict with its supplementary information."""
    combined = []
    for result in results:
        entry = dict(result)                         # dictionary copy
        entry.update(
            supplementary.get(result["roll_no"], {"email": "", "city": ""})
        )
        combined.append(entry)
    return combined


def save_json(data, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    print("Saved {} combined records to {}".format(len(data), output_path))


def main():
    students = read_students(STUDENTS_CSV)
    results = compute_results(students)
    supplementary = fetch_supplementary(SUPPLEMENTARY_JSON)
    combined = combine(results, supplementary)

    save_json(combined, OUTPUT_JSON)
    print("\n--- Combined result ---")
    print(json.dumps(combined, indent=2))


if __name__ == "__main__":
    main()

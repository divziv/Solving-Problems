
import csv
import json
import time
import argparse

from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


HANDLE = "DivyaHariKumar"

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "problems.csv"

API_URL = "https://codeforces.com/api/user.status"
PAGE_SIZE = 1000


def fetch_submissions(handle):

    all_submissions = []
    start = 1

    print(f"Fetching submissions for {handle}...")

    while True:

        params = (
            f"?handle={handle}"
            f"&from={start}"
            f"&count={PAGE_SIZE}"
        )

        request = Request(
            API_URL + params,
            headers={
                "User-Agent": "CompetitiveProgrammingArchive/1.0"
            }
        )

        for attempt in range(5):

            try:
                with urlopen(request, timeout=30) as response:
                    result = json.loads(
                        response.read().decode("utf-8")
                    )

                if result.get("status") != "OK":
                    raise RuntimeError(
                        result.get("comment", "API request failed")
                    )

                submissions = result["result"]
                break

            except (
                URLError,
                HTTPError,
                TimeoutError,
                json.JSONDecodeError,
                RuntimeError
            ) as error:

                if attempt == 4:
                    raise RuntimeError(
                        f"Failed to fetch submissions: {error}"
                    )

                print(f"Request failed: {error}")
                print("Retrying in 5 seconds...")
                time.sleep(5)

        if not submissions:
            break

        all_submissions.extend(submissions)

        print(f"Fetched {len(all_submissions)} submissions")

        if len(submissions) < PAGE_SIZE:
            break

        start += PAGE_SIZE
        time.sleep(2)

    return all_submissions


def format_date(timestamp):

    return datetime.fromtimestamp(
        timestamp,
        tz=timezone.utc
    ).strftime("%Y-%m-%d %H:%M:%S")


def group_problems(submissions):

    problems = {}

    for submission in submissions:

        problem = submission["problem"]

        contest_id = problem.get("contestId")
        index = problem.get("index")

        if contest_id is None or index is None:
            continue

        problem_id = f"{contest_id}{index}"

        if problem_id not in problems:

            problems[problem_id] = {
                "problem_id": problem_id,
                "problem_name": problem.get("name", ""),
                "problem_url": (
                    f"https://codeforces.com/problemset/problem/"
                    f"{contest_id}/{index}"
                ),
                "contest_id": contest_id,
                "problem_index": index,
                "difficulty": problem.get("rating", ""),
                "tags": problem.get("tags", []),
                "submissions": []
            }

        problems[problem_id]["submissions"].append(submission)

    return problems


def create_csv_rows(problems):

    rows = []

    for problem in problems.values():

        submissions = problem["submissions"]

        submissions.sort(
            key=lambda s: s.get("creationTimeSeconds", 0),
            reverse=True
        )

        accepted = [
            s for s in submissions
            if s.get("verdict") == "OK"
        ]

        latest = submissions[0]
        best = accepted[0] if accepted else latest

        first_timestamp = min(
            s["creationTimeSeconds"] for s in submissions
        )

        latest_timestamp = max(
            s["creationTimeSeconds"] for s in submissions
        )

        verdicts = sorted(set(
            s.get("verdict", "UNKNOWN")
            for s in submissions
        ))

        rows.append({
            "problem_id": problem["problem_id"],
            "problem_name": problem["problem_name"],
            "problem_url": problem["problem_url"],
            "contest_id": problem["contest_id"],
            "problem_index": problem["problem_index"],
            "difficulty": problem["difficulty"],
            "tags": "; ".join(problem["tags"]),
            "first_submitted": format_date(first_timestamp),
            "last_submitted": format_date(latest_timestamp),
            "submission_count": len(submissions),
            "submission_ids": "; ".join(
                str(s["id"]) for s in submissions
            ),
            "verdicts": "; ".join(verdicts),
            "status": "Accepted" if accepted else "Attempted",
            "accepted_submission_id": (
                best["id"] if accepted else ""
            ),
            "language": best.get("programmingLanguage", ""),
            "time_ms": best.get("timeConsumedMillis", ""),
            "memory_kb": (
                best.get("memoryConsumedBytes", 0) // 1024
            )
        })

    rows.sort(
        key=lambda row: row["last_submitted"],
        reverse=True
    )

    return rows


def save_csv(rows):

    CSV_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    columns = [
        "problem_id",
        "problem_name",
        "problem_url",
        "contest_id",
        "problem_index",
        "difficulty",
        "tags",
        "first_submitted",
        "last_submitted",
        "submission_count",
        "submission_ids",
        "verdicts",
        "status",
        "accepted_submission_id",
        "language",
        "time_ms",
        "memory_kb"
    ]

    with CSV_PATH.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"\nCSV updated: {CSV_PATH}")


def main():

    submissions = fetch_submissions(HANDLE)

    problems = group_problems(submissions)

    rows = create_csv_rows(problems)

    save_csv(rows)

    accepted_count = sum(
        row["status"] == "Accepted"
        for row in rows
    )

    print("\nSummary")
    print("-" * 30)
    print(f"Total submissions : {len(submissions)}")
    print(f"Unique problems   : {len(rows)}")
    print(f"Accepted problems : {accepted_count}")
    print(f"Attempted only    : {len(rows) - accepted_count}")


if __name__ == "__main__":
    main()
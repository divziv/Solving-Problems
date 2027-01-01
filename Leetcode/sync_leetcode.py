
import csv
import json
import time
import getpass

from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


USERNAME = "DivyaHariKumar"

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "problems.csv"

API_URL = "https://leetcode.com/graphql/"
PAGE_SIZE = 1000


QUERY = """
query userProgressQuestionList(
    $filters: UserProgressQuestionListInput
) {
    userProgressQuestionList(filters: $filters) {
        totalNum
        questions {
            frontendId
            title
            titleSlug
            difficulty
            lastSubmittedAt
            topicTags {
                name
            }
        }
    }
}
"""


def get_credentials():

    print("\nLeetCode authentication required.")

    session = getpass.getpass("Enter LEETCODE_SESSION: ")
    csrf = getpass.getpass("Enter csrftoken: ")

    if not session or not csrf:
        raise ValueError("Both authentication values are required.")

    return session, csrf


def fetch_page(skip, session, csrf):

    payload = {
        "query": QUERY,
        "variables": {
            "filters": {
                "questionStatus": "SOLVED",
                "skip": skip,
                "limit": PAGE_SIZE
            }
        }
    }

    request = Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
            "Referer": "https://leetcode.com/progress/",
            "Origin": "https://leetcode.com",
            "x-csrftoken": csrf,
            "Cookie": (
                f"LEETCODE_SESSION={session}; "
                f"csrftoken={csrf}"
            )
        },
        method="POST"
    )

    with urlopen(request, timeout=30) as response:

        result = json.loads(
            response.read().decode("utf-8")
        )

    if result.get("errors"):
        raise RuntimeError(
            f"LeetCode API error: {result['errors']}"
        )

    data = result.get("data", {}).get(
        "userProgressQuestionList"
    )

    if data is None:
        raise RuntimeError(
            "Could not retrieve the progress list."
        )

    return data


def fetch_all_problems(session, csrf):

    all_problems = []
    skip = 0
    total = None

    print(f"\nFetching solved problems for {USERNAME}...\n")

    while True:

        data = fetch_page(skip, session, csrf)

        questions = data.get("questions", [])
        total = data.get("totalNum", 0)

        if not questions:
            break

        all_problems.extend(questions)

        print(
            f"Fetched {len(all_problems)} / {total} problems"
        )

        skip += len(questions)

        if skip >= total:
            break

        time.sleep(1)

    return all_problems


def create_csv_rows(problems):

    rows = []

    for problem in problems:

        slug = problem.get("titleSlug", "")

        tags = sorted(set(
            tag.get("name", "")
            for tag in problem.get("topicTags", [])
            if tag.get("name")
        ))

        difficulty = problem.get("difficulty", "")

        if difficulty:
            difficulty = difficulty.capitalize()

        rows.append({

            "problem_id": problem.get("frontendId", ""),

            "problem_name": problem.get("title", ""),

            "problem_url": (
                f"https://leetcode.com/problems/{slug}/"
            ),

            "problem_slug": slug,

            "difficulty": difficulty,

            "tags": "; ".join(tags),

            "tag_count": len(tags),

            "last_submitted": (
                problem.get("lastSubmittedAt") or ""
            ),

            "status": "Solved"

        })

    rows.sort(
        key=lambda row: (
            row["last_submitted"] or "9999"
        )
    )

    return rows


def save_csv(rows):

    columns = [
        "problem_id",
        "problem_name",
        "problem_url",
        "problem_slug",
        "difficulty",
        "tags",
        "tag_count",
        "last_submitted",
        "status"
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

    print("\nCSV updated successfully!")
    print(f"Location: {CSV_PATH}")


def print_summary(rows):

    print("\nSummary")
    print("-" * 35)

    print(f"Username         : {USERNAME}")
    print(f"Unique problems  : {len(rows)}")

    for difficulty in ["Easy", "Medium", "Hard"]:

        count = sum(
            row["difficulty"] == difficulty
            for row in rows
        )

        print(f"{difficulty:<16}: {count}")

    total_tags = sum(
        row["tag_count"] for row in rows
    )

    print(f"Total tag entries: {total_tags}")

    print("-" * 35)


def main():

    try:

        session, csrf = get_credentials()

        problems = fetch_all_problems(
            session,
            csrf
        )

        rows = create_csv_rows(problems)

        save_csv(rows)

        print_summary(rows)

    except (
        URLError,
        HTTPError,
        TimeoutError,
        RuntimeError,
        ValueError
    ) as error:

        print(f"\nError: {error}")

        print(
            "\nCheck your authentication credentials "
            "and try again."
        )


if __name__ == "__main__":
    main()

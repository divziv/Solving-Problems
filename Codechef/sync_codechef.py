
import csv
import re
import time
import random

import requests

from bs4 import BeautifulSoup
from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


USERNAME = "divyahk21"

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "problems.csv"

PROFILE_URL = f"https://www.codechef.com/users/{USERNAME}"
SUBMISSIONS_URL = "https://www.codechef.com/recent/user"
PROBLEM_API_URL = "https://www.codechef.com/api/contests/PRACTICE/problems"

# Increase this limit. Pagination will stop when no records remain.
MAX_PAGES = 1000

# Be gentle with CodeChef's servers.
PAGE_DELAY = 3
DETAIL_DELAY = 1


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/html, */*",
    "X-Requested-With": "XMLHttpRequest",
    "Referer": PROFILE_URL
}


def create_session():

    session = requests.Session()
    session.headers.update(HEADERS)

    retry_strategy = Retry(
        total=8,
        connect=5,
        read=5,
        status=8,
        backoff_factor=3,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True
    )

    adapter = HTTPAdapter(
        max_retries=retry_strategy,
        pool_connections=10,
        pool_maxsize=10
    )

    session.mount("https://", adapter)
    session.mount("http://", adapter)

    return session


def fetch_profile(session):

    response = session.get(
        PROFILE_URL,
        timeout=30
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    solved_count = None

    for heading in soup.find_all(
        string=re.compile("Total Problems Solved", re.I)
    ):

        parent = heading.parent

        if parent:
            match = re.search(
                r"(\d+)",
                parent.get_text(" ", strip=True)
            )

            if match:
                solved_count = int(match.group(1))
                break

    print(f"Profile: {PROFILE_URL}")

    if solved_count is not None:
        print(f"Profile problems solved: {solved_count}")

    return solved_count


def fetch_submission_page(session, page):

    response = session.get(
        SUBMISSIONS_URL,
        params={
            "user_handle": USERNAME,
            "page": page
        },
        timeout=45
    )

    response.raise_for_status()

    data = response.json()

    if not isinstance(data, dict):
        raise RuntimeError(
            f"Unexpected response on page {page}"
        )

    html = data.get("content", "")

    if not html:
        return None

    return BeautifulSoup(html, "html.parser")


def extract_problem_code(url):

    match = re.search(
        r"/problems/([A-Za-z0-9_-]+)",
        url
    )

    return match.group(1) if match else None


def extract_submission_date(row):

    for element in row.find_all(["time", "span", "td"]):

        value = element.get("datetime")

        if value:
            return value

        text = element.get_text(" ", strip=True)

        match = re.search(
            r"\d{4}-\d{1,2}-\d{1,2}"
            r"(?:\s+\d{1,2}:\d{2}(?::\d{2})?)?",
            text
        )

        if match:
            return match.group(0)

    return ""


def is_accepted(row):

    # Check the complete row text and its HTML attributes.
    text = row.get_text(" ", strip=True).lower()

    if re.search(r"\baccepted\b", text):
        return True

    for element in row.find_all(True):

        for key, value in element.attrs.items():

            if key.lower() in ("class", "title", "data-status", "aria-label"):

                value_text = " ".join(value) if isinstance(
                    value, list
                ) else str(value)

                if re.search(
                    r"\baccepted\b",
                    value_text,
                    re.I
                ):
                    return True

    return False


def extract_problems(session):

    problems = {}

    total_accepted = 0
    seen_pages = set()

    print("\nFetching CodeChef submissions...\n")

    for page in range(MAX_PAGES):

        try:

            soup = fetch_submission_page(
                session,
                page
            )

        except (
            requests.RequestException,
            ValueError,
            RuntimeError
        ) as error:

            print(
                f"\nUnable to fetch page {page}: {error}"
            )

            print(
                "Stopping pagination to avoid losing "
                "already collected records."
            )

            break

        if soup is None:
            print("\nNo more submissions available.")
            break

        rows = soup.select("table tr")

        if not rows:
            print("\nNo more submission records found.")
            break

        # Avoid infinite pagination if CodeChef repeats a page.
        page_signature = tuple(
            row.get_text(" ", strip=True)
            for row in rows
        )

        if page_signature in seen_pages:
            print(
                f"\nRepeated page detected at page {page}. "
                "Stopping pagination."
            )
            break

        seen_pages.add(page_signature)

        page_accepted = 0

        for row in rows:

            links = row.find_all("a", href=True)

            problem_link = next(
                (
                    link for link in links
                    if "/problems/" in link["href"]
                ),
                None
            )

            if problem_link is None:
                continue

            code = extract_problem_code(
                problem_link["href"]
            )

            if not code:
                continue

            # Only accepted submissions are counted.
            if not is_accepted(row):
                continue

            name = problem_link.get_text(
                " ",
                strip=True
            )

            submission_date = extract_submission_date(row)

            if code not in problems:

                problems[code] = {
                    "problem_code": code,
                    "problem_name": name,
                    "problem_url": (
                        f"https://www.codechef.com/problems/{code}"
                    ),
                    "last_submitted": submission_date,
                    "submission_count": 0,
                    "status": "Solved"
                }

            problem = problems[code]

            # Count EVERY accepted submission.
            problem["submission_count"] += 1

            total_accepted += 1
            page_accepted += 1

            if not problem["problem_name"] and name:
                problem["problem_name"] = name

            if (
                submission_date
                and (
                    not problem["last_submitted"]
                    or submission_date > problem["last_submitted"]
                )
            ):
                problem["last_submitted"] = submission_date

        print(
            f"Page {page + 1}: "
            f"{page_accepted} accepted submissions | "
            f"{len(problems)} unique problems | "
            f"{total_accepted} total accepted submissions"
        )

        time.sleep(
            PAGE_DELAY + random.uniform(0.5, 1.5)
        )

    print("\nSubmission extraction completed.")

    print(f"Total accepted submissions: {total_accepted}")
    print(f"Unique solved problems: {len(problems)}")

    return problems


def fetch_problem_details(session, code):

    url = f"{PROBLEM_API_URL}/{code}"

    try:

        response = session.get(
            url,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            return {
                "difficulty_rating": "",
                "tags": []
            }

        tags = (
            data.get("computed_tags")
            or data.get("user_tags")
            or []
        )

        if isinstance(tags, str):
            tags = tags.split(",")

        return {
            "difficulty_rating": data.get(
                "difficulty_rating", ""
            ),
            "tags": sorted(set(
                str(tag).strip()
                for tag in tags
                if str(tag).strip()
            ))
        }

    except requests.RequestException as error:

        # A 404 here does not mean the problem is unsolved.
        # It may belong to a different contest.

        if response_status(error) == 404:
            pass
        else:
            print(
                f"Could not fetch details for {code}: {error}"
            )

    except ValueError as error:

        print(
            f"Invalid problem API response for {code}: {error}"
        )

    return {
        "difficulty_rating": "",
        "tags": []
    }


def response_status(error):

    if isinstance(error, requests.HTTPError):
        if error.response is not None:
            return error.response.status_code

    return None


def create_csv_rows(session, problems):

    rows = []

    print("\nFetching problem details and tags...\n")

    for index, problem in enumerate(
        problems.values(),
        start=1
    ):

        details = fetch_problem_details(
            session,
            problem["problem_code"]
        )

        rows.append({

            "problem_code": problem["problem_code"],

            "problem_name": problem["problem_name"],

            "problem_url": problem["problem_url"],

            "difficulty_rating": details["difficulty_rating"],

            "tags": "; ".join(details["tags"]),

            "tag_count": len(details["tags"]),

            "last_submitted": problem["last_submitted"],

            "submission_count": problem["submission_count"],

            "status": problem["status"]

        })

        print(
            f"Processed {index}/{len(problems)}: "
            f"{problem['problem_code']}"
        )

        time.sleep(DETAIL_DELAY)

    rows.sort(
        key=lambda row: row["last_submitted"] or "9999"
    )

    return rows


def save_csv(rows):

    columns = [
        "problem_code",
        "problem_name",
        "problem_url",
        "difficulty_rating",
        "tags",
        "tag_count",
        "last_submitted",
        "submission_count",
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


def main():

    session = create_session()

    try:

        expected_count = fetch_profile(session)

        problems = extract_problems(session)

        if not problems:

            print(
                "\nNo accepted submissions extracted. "
                "Check CodeChef's response structure."
            )

            return

        rows = create_csv_rows(
            session,
            problems
        )

        save_csv(rows)

        unique_problems = len(rows)

        total_accepted = sum(
            row["submission_count"]
            for row in rows
        )

        problems_with_tags = sum(
            bool(row["tags"])
            for row in rows
        )

        print("\n" + "=" * 45)
        print("             FINAL SUMMARY")
        print("=" * 45)

        print(f"Username                  : {USERNAME}")
        print(f"Unique solved problems    : {unique_problems}")
        print(f"Total accepted submissions: {total_accepted}")
        print(f"Problems with tags        : {problems_with_tags}")

        if expected_count is not None:

            print(f"Profile solved count      : {expected_count}")

            print(
                f"Difference                : "
                f"{expected_count - unique_problems}"
            )

        print("=" * 45)

        print(
            "\nNote: The profile count and extracted unique "
            "problem count may differ if pagination is "
            "incomplete or the submission endpoint has "
            "additional visibility restrictions."
        )

    except requests.RequestException as error:

        print(f"\nNetwork error: {error}")

    finally:

        session.close()


if __name__ == "__main__":
    main()

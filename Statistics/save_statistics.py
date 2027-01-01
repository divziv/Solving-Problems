
import csv
import json
import requests

from collections import Counter
from datetime import datetime
from pathlib import Path


# Paths

BASE_DIR = Path(__file__).resolve().parent.parent

STATISTICS_DIR = BASE_DIR / "Statistics"

PLATFORMS = {
    "codechef": BASE_DIR / "Codechef",
    "leetcode": BASE_DIR / "LeetCode",
    "codeforces": BASE_DIR / "Codeforces"
}

STATISTICS_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# User profiles

CODECHEF_USERNAME = "divyahk21"
LEETCODE_USERNAME = "DivyaHariKumar"
CODEFORCES_USERNAME = "DivyaHariKumar"


# Helper functions

def save_json(filename, data):

    path = STATISTICS_DIR / filename

    with path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Saved: {path}")


def find_csv(platform_dir):

    for filename in ["submissions.csv", "problems.csv"]:

        path = platform_dir / filename

        if path.exists():
            return path

    return None


def parse_date(value):

    if not value:
        return None

    value = value.strip()

    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%S.%f%z"
    ]

    for date_format in formats:

        try:
            return datetime.strptime(
                value,
                date_format
            ).date()

        except ValueError:
            continue

    try:
        return datetime.fromisoformat(
            value.replace("Z", "+00:00")
        ).date()

    except ValueError:
        print(f"Invalid date ignored: {value}")
        return None


# Heatmap generation

def generate_heatmap(platform):

    platform_dir = PLATFORMS[platform]

    csv_path = find_csv(platform_dir)

    if csv_path is None:

        print(f"No CSV found for {platform}")

        return {
            "platform": platform,
            "source": None,
            "years": {},
            "total_active_days": 0,
            "total_recorded_problems": 0,
            "max_streak": 0
        }

    print(f"\nGenerating {platform} heatmap...")

    daily_counts = Counter()

    total_records = 0
    invalid_dates = 0

    with csv_path.open(
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        reader = csv.DictReader(file)

        if "last_submitted" not in (reader.fieldnames or []):

            print(
                f"Missing last_submitted column: {csv_path}"
            )

            return {
                "platform": platform,
                "source": str(csv_path),
                "years": {},
                "total_active_days": 0,
                "total_recorded_problems": 0,
                "max_streak": 0
            }

        for row in reader:

            date = parse_date(
                row.get("last_submitted", "")
            )

            if date is None:
                invalid_dates += 1
                continue

            daily_counts[date.isoformat()] += 1
            total_records += 1

    years = {}

    for date_string, count in daily_counts.items():

        date = datetime.strptime(
            date_string,
            "%Y-%m-%d"
        ).date()

        year = str(date.year)
        month = f"{date.month:02d}"
        day = str(date.day)

        if year not in years:

            years[year] = {
                "total": 0,
                "months": {
                    f"{month_number:02d}": {
                        "total": 0,
                        "days": {}
                    }
                    for month_number in range(1, 13)
                }
            }

        years[year]["months"][month]["days"][day] = count

        years[year]["months"][month]["total"] += count
        years[year]["total"] += count

    active_dates = sorted(
        datetime.strptime(
            date_string,
            "%Y-%m-%d"
        ).date()
        for date_string in daily_counts
    )

    max_streak = 0
    current_streak = 0
    previous_date = None

    for date in active_dates:

        if (
            previous_date is not None
            and (date - previous_date).days == 1
        ):

            current_streak += 1

        else:

            current_streak = 1

        max_streak = max(
            max_streak,
            current_streak
        )

        previous_date = date

    result = {
        "platform": platform,
        "source": str(csv_path),
        "date_field": "last_submitted",
        "counting_method": "One record per problem per last_submitted date",
        "years": dict(sorted(years.items())),
        "total_active_days": len(active_dates),
        "total_recorded_problems": total_records,
        "max_streak": max_streak,
        "invalid_or_missing_dates": invalid_dates
    }

    print(f"Years available : {len(years)}")
    print(f"Active days     : {len(active_dates)}")
    print(f"Recorded rows   : {total_records}")
    print(f"Maximum streak  : {max_streak}")

    return result


# CodeChef statistics

def save_codechef_stats():

    data = {
        "platform": "CodeChef",
        "username": CODECHEF_USERNAME,
        "profile_url": (
            f"https://www.codechef.com/users/{CODECHEF_USERNAME}"
        ),
        "contests_participated": 62,
        "rating": {
            "current_rating": 1272,
            "rating_change": -27,
            "latest_contest": "Starters 197",
            "contest_status": "Rated",
            "contest_date": "2025-07-30 22:00:06",
            "global_rank": 14454
        },
        "rating_graph": {
            "profile_url": (
                f"https://www.codechef.com/users/{CODECHEF_USERNAME}"
            ),
            "current_rating_graph": [],
            "old_rating_graph": [],
            "note": (
                "Rating history points must be collected "
                "from CodeChef's profile rating-history data."
            )
        },
        "heatmap": "heatmaps.json"
    }

    save_json(
        "codechef_stats.json",
        data
    )


# LeetCode statistics

def save_leetcode_stats():

    data = {
        "platform": "LeetCode",
        "username": LEETCODE_USERNAME,
        "profile_url": (
            f"https://leetcode.com/u/{LEETCODE_USERNAME}/"
        ),
        "contest": {
            "rating": 1402,
            "level": "Knight",
            "global_ranking": "750,510/897,632",
            "contests_attended": 43,
            "top_percentage": 83.83
        },
        "problems": {
            "total_solved": 808,
            "acceptance_rate": 74.76,
            "easy": {
                "solved": 350,
                "total": 983
            },
            "medium": {
                "solved": 355,
                "total": 2168
            },
            "hard": {
                "solved": 103,
                "total": 1006
            }
        },
        "badges": {
            "total": 14,
            "earned": [
                "365 Days Badge",
                "500 Days Badge",
                "Annual Badge 2026",
                "Most Recent Badge"
            ]
        },
        "submissions": {
            "past_year": 412,
            "attempting": 59,
            "total_active_days": 346,
            "maximum_streak": 78
        },
        "heatmap": "heatmaps.json"
    }

    save_json(
        "leetcode_stats.json",
        data
    )


# Codeforces statistics

def save_codeforces_stats():

    username = CODEFORCES_USERNAME

    base_url = "https://codeforces.com/api"

    data = {
        "platform": "Codeforces",
        "username": username,
        "profile_url": (
            f"https://codeforces.com/profile/{username}"
        ),
        "profile": {},
        "contest_rating_history": [],
        "api_status": "Not fetched"
    }

    try:

        session = requests.Session()

        session.headers.update({
            "User-Agent": "CompetitiveProgrammingStatistics/1.0"
        })

        response = session.get(
            f"{base_url}/user.info",
            params={"handles": username},
            timeout=30
        )

        response.raise_for_status()

        profile_result = response.json()

        if profile_result["status"] != "OK":
            raise RuntimeError(
                profile_result.get("comment", "Profile API failed")
            )

        profile = profile_result["result"][0]

        data["profile"] = {
            "rating": profile.get("rating"),
            "max_rating": profile.get("maxRating"),
            "rank": profile.get("rank"),
            "max_rank": profile.get("maxRank"),
            "contribution": profile.get("contribution"),
            "friend_of_count": profile.get("friendOfCount"),
            "registration_time": profile.get("registrationTimeSeconds")
        }

        response = session.get(
            f"{base_url}/user.rating",
            params={"handle": username},
            timeout=30
        )

        response.raise_for_status()

        rating_result = response.json()

        if rating_result["status"] != "OK":
            raise RuntimeError(
                rating_result.get("comment", "Rating API failed")
            )

        for contest in rating_result["result"]:

            data["contest_rating_history"].append({

                "contest_id": contest["contestId"],
                "contest_name": contest["contestName"],
                "rank": contest["rank"],
                "old_rating": contest["oldRating"],
                "new_rating": contest["newRating"],
                "rating_change": (
                    contest["newRating"] -
                    contest["oldRating"]
                ),
                "date": datetime.fromtimestamp(
                    contest["ratingUpdateTimeSeconds"]
                ).isoformat()

            })

        data["contests_participated"] = len(
            data["contest_rating_history"]
        )

        data["api_status"] = "Success"

        session.close()

    except (
        requests.RequestException,
        ValueError,
        KeyError,
        RuntimeError
    ) as error:

        data["api_status"] = "Failed"
        data["error"] = str(error)

        print(f"Codeforces API error: {error}")

    save_json(
        "codeforces_stats.json",
        data
    )


# Main execution

def main():

    print("\nCOMPETITIVE PROGRAMMING STATISTICS")
    print("=" * 50)

    save_codechef_stats()
    save_leetcode_stats()
    save_codeforces_stats()

    heatmaps = {}

    for platform in PLATFORMS:

        heatmaps[platform] = generate_heatmap(
            platform
        )

    save_json(
        "heatmaps.json",
        heatmaps
    )

    print("\n" + "=" * 50)
    print("STATISTICS SAVED SUCCESSFULLY!")
    print("=" * 50)

    print(f"Output directory: {STATISTICS_DIR}")


if __name__ == "__main__":
    main()

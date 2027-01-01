python
import csv
import json
import re

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "problems.csv"
PROBLEMS_DIR = BASE_DIR / "Problems"

BATCH_SIZE = 7


def clean_name(name):
    name = re.sub(r'[<>:"/\\|?*]', "", name)
    name = re.sub(r"\s+", "-", name.strip())

    return name


def get_problem_folder_name(problem):
    return (
        f"{problem['problem_id']}-"
        f"{clean_name(problem['problem_name'])}"
    )


def get_existing_problem_ids():
    existing_ids = set()

    if not PROBLEMS_DIR.exists():
        return existing_ids

    for folder in PROBLEMS_DIR.iterdir():

        if not folder.is_dir():
            continue

        metadata_path = folder / "metadata.json"

        if metadata_path.exists():

            try:
                with metadata_path.open(
                    "r",
                    encoding="utf-8"
                ) as file:

                    metadata = json.load(file)

                problem_id = metadata.get("problem_id")

                if problem_id:
                    existing_ids.add(str(problem_id).strip())
                    continue

            except (json.JSONDecodeError, OSError):
                pass

        problem_id = folder.name.split("-", 1)[0]
        existing_ids.add(problem_id.strip())

    return existing_ids


def create_problem_folder(problem):

    folder_name = get_problem_folder_name(problem)
    folder_path = PROBLEMS_DIR / folder_name

    folder_path.mkdir(
        parents=True,
        exist_ok=True
    )

    solution_path = folder_path / "solution.cpp"
    explanation_path = folder_path / "explanation.md"
    metadata_path = folder_path / "metadata.json"

    if not solution_path.exists():

        solution_path.write_text(
            "// Add your C++ solution here.\n",
            encoding="utf-8"
        )

    if not explanation_path.exists():

        explanation_path.write_text(
            f"""# {problem['problem_name']}

**Platform:** Codeforces

**Problem ID:** {problem['problem_id']}

**Problem Link:** {problem['problem_url']}

## Problem Understanding

Explain the problem in your own words.

## Key Observation

What is the main observation?

## Approach

Explain your approach step by step.

## Dry Run

Walk through an example.

## Code Explanation

Explain the important parts of your implementation.

## Complexity Analysis

- Time Complexity:
- Space Complexity:

## Edge Cases

-

## What I Learned

-

## Revision Notes

-
""",
            encoding="utf-8"
        )

    if not metadata_path.exists():

        metadata = {
            "platform": "Codeforces",
            "problem_id": problem["problem_id"],
            "problem_name": problem["problem_name"],
            "problem_url": problem["problem_url"],
            "contest_id": problem["contest_id"],
            "problem_index": problem["problem_index"],
            "difficulty": problem["difficulty"],
            "tags": [
                tag.strip()
                for tag in problem["tags"].split(";")
                if tag.strip()
            ],
            "first_submitted": problem["first_submitted"],
            "last_submitted": problem["last_submitted"],
            "submission_count": int(
                problem["submission_count"] or 0
            ),
            "submission_ids": [
                item.strip()
                for item in problem["submission_ids"].split(";")
                if item.strip()
            ],
            "status": problem["status"],
            "accepted_submission_id": problem[
                "accepted_submission_id"
            ],
            "language": problem["language"],
            "time_ms": problem["time_ms"],
            "memory_kb": problem["memory_kb"]
        }

        metadata_path.write_text(
            json.dumps(metadata, indent=4),
            encoding="utf-8"
        )

    print(f"Created: {folder_name}")


def main():

    if not CSV_PATH.exists():
        print("problems.csv not found!")
        return

    PROBLEMS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with CSV_PATH.open(
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        reader = csv.DictReader(file)
        problems = list(reader)

    # Keep solved problems only.
    eligible_problems = [
        problem
        for problem in problems
        if problem.get("status", "").strip().lower()
        in ["solved", "accepted", "fully solved"]
    ]

    # Process the earliest solved problems first.
    eligible_problems.sort(
        key=lambda problem: (
            problem.get("first_submitted", "").strip() or "9999",
            problem.get("problem_id", "")
        )
    )

    # Exclude problems whose folders already exist.
    existing_ids = get_existing_problem_ids()

    pending_problems = [
        problem
        for problem in eligible_problems
        if problem["problem_id"].strip() not in existing_ids
    ]

    # Select the next seven problems.
    batch = pending_problems[:BATCH_SIZE]

    print("\nCodeforces Problem Folder Generator")
    print("-" * 40)

    print(f"Total problems in CSV : {len(problems)}")
    print(f"Eligible problems     : {len(eligible_problems)}")
    print(f"Already generated     : {len(eligible_problems) - len(pending_problems)}")
    print(f"Pending problems      : {len(pending_problems)}")
    print(f"Generating this batch : {len(batch)}")

    if not batch:
        print("\nAll eligible problem folders have been generated!")
        return

    print("\nGenerating problem folders...\n")

    for problem in batch:
        create_problem_folder(problem)

    print("\nSummary")
    print("-" * 40)

    print(f"Folders generated : {len(batch)}")
    print(f"Remaining         : {len(pending_problems) - len(batch)}")
    print(f"Eligible problems : {len(eligible_problems)}")

    print("-" * 40)


if __name__ == "__main__":
    main()
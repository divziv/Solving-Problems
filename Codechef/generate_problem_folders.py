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


def is_cpp_problem(problem):
    language = problem.get("language", "").strip().lower()

    cpp_languages = [
        "c++",
        "cpp",
        "g++",
        "gnu c++",
        "c++14",
        "c++17",
        "c++20",
        "c++23"
    ]

    return any(
        language == cpp or language.startswith(cpp + " ")
        for cpp in cpp_languages
    )


def has_tags(problem):
    tags = problem.get("tags", "").strip()

    return bool(
        tags and any(tag.strip() for tag in tags.split(";"))
    )


def is_solved(problem):
    status = problem.get("status", "").strip().lower()

    return status in [
        "solved",
        "accepted",
        "fully solved"
    ]


def get_problem_folder_name(problem):
    return (
        f"{problem['problem_code']}-"
        f"{clean_name(problem['problem_name'])}"
    )


def get_existing_problem_codes():
    existing_codes = set()

    if not PROBLEMS_DIR.exists():
        return existing_codes

    for folder in PROBLEMS_DIR.iterdir():

        if not folder.is_dir():
            continue

        metadata_path = folder / "metadata.json"

        # Check metadata first.
        if metadata_path.exists():

            try:
                with metadata_path.open(
                    "r",
                    encoding="utf-8"
                ) as file:

                    metadata = json.load(file)

                problem_code = metadata.get("problem_code")

                if problem_code:
                    existing_codes.add(
                        str(problem_code).strip().upper()
                    )
                    continue

            except (json.JSONDecodeError, OSError):
                pass

        # Fall back to the folder name.
        problem_code = folder.name.split("-", 1)[0]

        existing_codes.add(
            problem_code.strip().upper()
        )

    return existing_codes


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

**Platform:** CodeChef

**Problem Code:** {problem['problem_code']}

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
            "platform": "CodeChef",
            "problem_code": problem["problem_code"],
            "problem_name": problem["problem_name"],
            "problem_url": problem["problem_url"],
            "difficulty_rating": problem.get(
                "difficulty_rating", ""
            ),
            "tags": [
                tag.strip()
                for tag in problem.get("tags", "").split(";")
                if tag.strip()
            ],
            "tag_count": int(
                problem.get("tag_count") or 0
            ),
            "last_submitted": problem.get(
                "last_submitted", ""
            ),
            "submission_count": int(
                problem.get("submission_count") or 0
            ),
            "status": problem.get("status", "Solved"),
            "language": problem.get("language", "Unknown")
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

    # Keep only solved C++ problems with tags.
    eligible_problems = [
        problem
        for problem in problems
        if (
            is_solved(problem)
            and is_cpp_problem(problem)
            and has_tags(problem)
        )
    ]

    # Process the oldest solved submissions first.
    eligible_problems.sort(
        key=lambda problem: (
            problem.get("last_submitted", "").strip() or "9999",
            problem.get("problem_code", "")
        )
    )

    # Identify problems whose folders already exist.
    existing_codes = get_existing_problem_codes()

    pending_problems = [
        problem
        for problem in eligible_problems
        if problem["problem_code"].strip().upper()
        not in existing_codes
    ]

    # Select the next seven problems.
    batch = pending_problems[:BATCH_SIZE]

    print("\nCodeChef C++ Problem Folder Generator")
    print("-" * 45)

    print(f"Total problems in CSV : {len(problems)}")
    print(f"Eligible problems     : {len(eligible_problems)}")
    print(f"Already generated     : {len(eligible_problems) - len(pending_problems)}")
    print(f"Pending problems      : {len(pending_problems)}")
    print(f"Generating this batch : {len(batch)}")

    if not batch:
        print("\nNo new problem folders to generate.")
        return

    print("\nGenerating problem folders...\n")

    for problem in batch:
        create_problem_folder(problem)

    print("\nSummary")
    print("-" * 45)

    print(f"Folders generated : {len(batch)}")
    print(f"Remaining         : {len(pending_problems) - len(batch)}")
    print(f"Eligible problems : {len(eligible_problems)}")

    print("-" * 45)


if __name__ == "__main__":
    main()

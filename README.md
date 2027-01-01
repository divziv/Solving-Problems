# 🚀 Solving Problems
Learning. Unlearning. Relearning.

A personal repository documenting my journey through Data Structures, Algorithms, and Competitive Programming.

This repository is more than a collection of solutions. It is a record of how I approach problems, understand algorithms, learn new patterns, make mistakes, revisit concepts, and improve my problem-solving skills over time.

The goal is simple:

Don't just solve a problem. Understand it. Remember it. Be able to solve it again.

📚 Platforms

I use three platforms to practice different aspects of problem-solving.

Platform	Focus	Repository
Codeforces	Competitive programming, mathematical thinking, problem-solving under constraints	Codeforces
LeetCode	Data structures, algorithms, and interview preparation	Leetcode
CodeChef	Competitive programming, contests, and algorithmic problem-solving	Codechef

Each platform has its own collection of problems, solutions, explanations, and learning notes.

📂 Repository Structure
text
Solving-Problems/
│
├── Codeforces/
│   ├── sync_codeforces.py
│   ├── generate_problem_folders.py
│   ├── problems.csv
│   ├── README.md
│   └── Problems/
│       └── problem-name/
│           ├── solution.cpp
│           ├── explanation.md
│           └── metadata.json
│
├── Leetcode/
│   ├── problems.csv
│   ├── README.md
│   └── Problems/
│
├── Codechef/
│   ├── problems.csv
│   ├── README.md
│   └── Problems/
│
├── Concepts/
│   └── README.md
│
├── Template.cpp
├── index.html
└── README.md

Folder descriptions
Directory / File	Purpose
Codeforces/	Codeforces submissions, solutions, and explanations
Leetcode/	LeetCode problems and their explanations
Codechef/	CodeChef problems and their explanations
Concepts/	Independent notes on algorithms, DSA concepts, and patterns
Template.cpp	Reusable C++ competitive programming template
index.html	Future visual dashboard for exploring the problem collection
problems.csv	Central index of problems for each platform
📝 Format of Every Problem

Every problem follows a consistent three-file structure.

text
problem-name/
│
├── solution.cpp
├── explanation.md
└── metadata.json

1. solution.cpp — The Implementation

Contains the actual solution to the problem.

Clean and readable code.
Meaningful variable names.
Necessary comments.
Correct and tested implementation.
Language-specific solution.
2. explanation.md — The Understanding

This is the most important file.

Every solution should have an explanation written in my own words.

The explanation follows this format:

Problem Understanding — What is the problem asking?
Key Observation — What is the important insight?
Approach — How do I arrive at the solution?
Dry Run — How does the algorithm work on an example?
Code Explanation — What does the implementation do?
Complexity Analysis — Time and space complexity.
Edge Cases — What scenarios should I consider?
What I Learned — What new concept or pattern did I discover?
Revision Notes — What should I remember when revisiting this problem?
3. metadata.json — The Problem Information

Stores structured information about each problem.

Includes:

Platform
Problem ID and name
Problem URL
Difficulty or rating
Topics and tags
Submission details
Date solved
Programming language
Time and space complexity

This metadata will eventually power problem searching, filtering, and statistics on the project dashboard.

⚙️ My Workflow

I want to make this repository a continuous and manageable learning process rather than trying to document everything at once.

Codeforces

Codeforces has an existing submission history that I want to gradually document.

The workflow is:

Fetch submissions using sync_codeforces.py.
Update the master problems.csv.
Generate seven problem folders per run using generate_problem_folders.py.
Start with the earliest submissions first.
Add the original solution and write the explanation.
Review the problem and mark the documentation as complete.
LeetCode

For LeetCode:

Add the problem to problems.csv.
Create its problem folder.
Add the solution.
Document the intuition and approach.
Identify reusable patterns and related problems.
CodeChef

For CodeChef:

Maintain a central problem index.
Add problems from practice and contests.
Document solutions and explanations.
Record contest learnings and observations.
🧠 Concepts

The Concepts/ directory is for understanding algorithms independently of individual problems.

Some topics I intend to document:

Arrays and Strings
Sorting and Searching
Binary Search
Two Pointers
Sliding Window
Greedy Algorithms
Recursion and Backtracking
Trees and Graphs
Dynamic Programming
Bit Manipulation
Number Theory
C++ STL

Whenever a problem introduces an interesting concept, I can link its explanation to the corresponding concept note.

🔄 Learning. Unlearning. Relearning.

This is the philosophy behind the repository.

Learning

Understand a new problem, discover the underlying algorithm, and write a solution.

Unlearning

Question previously learned approaches.

Understand why a solution may not be optimal, identify misconceptions, and challenge assumptions.

Relearning

Return to previously solved problems after some time.

Try solving them again without looking at the original code. Recognize the pattern, reconstruct the intuition, and strengthen long-term understanding.

The objective is not to memorize solutions but to develop problem-solving intuition.

📈 Progress and Consistency

I intend to maintain this repository continuously.

Some things I want to track:

Total unique problems solved.
Problems by platform.
Problems by difficulty.
Problems by topic.
Problems documented.
Problems revisited.
Concepts learned.
Common mistakes and recurring patterns.

The index.html page will eventually provide a visual overview of this journey.

🎯 Long-Term Goal

Build a personal knowledge base that I can return to whenever I need to:

Revise Data Structures and Algorithms.
Prepare for coding interviews.
Improve competitive programming skills.
Recognize patterns in unfamiliar problems.
Understand how my problem-solving ability has evolved.

This repository will grow one problem at a time.

Consistency over quantity. Understanding over memorization. Progress over perfection.

Learning. Unlearning. Relearning.
#!/usr/bin/env python3
"""
autograder.py — CS354 Final Project
=====================================
Run from the command line to check your score without launching the web app.

Usage:
    python autograder.py
"""

from grade import grade_all, POINTS, PART_LABELS, QUESTION_TITLES

def main():
    print("\n" + "=" * 60)
    print("  CS354 · Scripture & SQL · Autograder")
    print("=" * 60)

    print("\nRunning queries...\n")
    results = grade_all()

    current_part = None
    correct_count = 0
    total_questions = len(POINTS)
    earned_total = 0
    possible_total = sum(POINTS.values())

    for name, r in results.items():
        part = PART_LABELS.get(name, "")
        if part != current_part:
            current_part = part
            print(f"\n  {part}")
            print("  " + "-" * 40)

        pts_possible = r["points_possible"]
        pts_earned   = r["earned"]
        title        = QUESTION_TITLES.get(name, name)

        if r["status"] == "correct":
            symbol = "✓"
            correct_count += 1
        elif r["status"] == "empty":
            symbol = "·"
        elif r["status"] == "wrong":
            symbol = "✗"
        else:  # error
            symbol = "!"

        score_str = f"{pts_earned}/{pts_possible} pts"
        print(f"  {symbol}  {name:4s}  {title:<40s}  {score_str}")

        if r["status"] == "error":
            print(f"       Error: {r['error']}")

        earned_total += pts_earned

    print("\n" + "=" * 60)
    print(f"  Questions correct : {correct_count} / {total_questions}")
    print(f"  Auto-graded score : {earned_total} / {possible_total} pts")
    print(f"  (Part 5 · Open Investigation is graded separately)")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()

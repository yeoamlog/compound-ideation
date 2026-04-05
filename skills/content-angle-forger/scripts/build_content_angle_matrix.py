#!/usr/bin/env python3
import argparse


ROWS = [
    ("reversal", "What common belief about this topic should be inverted?"),
    ("operator-reality", "What do practitioners privately know that outsiders miss?"),
    ("anomaly", "What edge case or outlier changes the whole interpretation?"),
    ("failure-mode", "Where does the standard advice break?"),
    ("timing-window", "Why does this matter now, not in general?"),
    ("tradeoff", "What gets better only by making something else worse?"),
    ("identity", "What identity or status signal shapes behavior here?"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a content angle matrix for a topic.")
    parser.add_argument("topic", help="Topic, claim, or source theme.")
    args = parser.parse_args()

    print("# Content Angle Matrix\n")
    print(f"Topic: {args.topic}\n")
    print("| Angle Type | Prompt | Thesis Seed | Title Seed |")
    print("|---|---|---|---|")
    for angle_type, prompt in ROWS:
        print(f"| {angle_type} | {prompt} |  |  |")

    print("\n## Reminder")
    print("- If two angles lead to the same reader payoff, merge or sharpen them.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import argparse


ROWS = [
    ("segment", "Who feels the pain first and most intensely?"),
    ("trigger", "What event forces the user to act now?"),
    ("current-workaround", "What hack, spreadsheet, ritual, or human labor exists today?"),
    ("wedge", "What narrow promise gets initial adoption?"),
    ("trust-risk", "Why might users refuse the system even if it works?"),
    ("business-logic", "What repeat behavior, data asset, or distribution edge could compound?"),
    ("experiment", "What is the cheapest falsifiable test this week?"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a startup opportunity hypothesis grid.")
    parser.add_argument("idea", help="One-line startup or venture concept.")
    args = parser.parse_args()

    print("# Startup Opportunity Frame\n")
    print(f"Idea: {args.idea}\n")
    print("| Field | Prompt | Draft Notes |")
    print("|---|---|---|")
    for field, prompt in ROWS:
        print(f"| {field} | {prompt} |  |")

    print("\n## Pressure Questions")
    print("- Which narrow segment would actually feel embarrassed not to solve this?")
    print("- What makes the first version useful before the full platform exists?")
    print("- What breaks if the system tries to automate too much?")


if __name__ == "__main__":
    main()

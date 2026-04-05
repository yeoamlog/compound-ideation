#!/usr/bin/env python3
import argparse


ROWS = [
    ("wedge-user", "Who should adopt first, in what exact moment?"),
    ("wedge-promise", "What single promise earns the first repeated use?"),
    ("core-loop", "What behavior returns the user without needing a full suite?"),
    ("anti-feature", "What should stay out to protect clarity and trust?"),
    ("trust-layer", "What must the product explain or expose to be believable?"),
    ("adoption-friction", "What habit, workflow, or politics blocks use?"),
    ("experiment", "What can be tested in the next week with minimal build?"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a product concept evolution sheet.")
    parser.add_argument("concept", help="One-line product concept.")
    args = parser.parse_args()

    print("# Product Concept Sheet\n")
    print(f"Concept: {args.concept}\n")
    print("| Field | Prompt | Draft Notes |")
    print("|---|---|---|")
    for field, prompt in ROWS:
        print(f"| {field} | {prompt} |  |")

    print("\n## Pressure Questions")
    print("- What would make the first adopter say 'this is for me' in under ten seconds?")
    print("- What must remain manual or visible for trust to hold?")
    print("- Which feature idea is actually hiding wedge confusion?")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import argparse

LENSES = [
    ("user shift", "How does the problem change for a different actor?"),
    ("moment shift", "What changes before, during, after, or on recurrence?"),
    ("incentive shift", "What if the main value is speed, trust, status, or money?"),
    ("constraint flip", "What if one important resource is cut in half?"),
    ("surface change", "What interaction surface would force a new shape?"),
    ("social layer", "How does the idea behave across solo, pair, and team contexts?"),
    ("failure first", "What version survives confusion, abuse, or delay?"),
    ("counter-position", "What would the ideological opposite build?"),
    ("odd signal", "What niche pattern or anomaly should be over-weighted?"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Emit a divergence lens grid for ideation.")
    parser.add_argument("objective", help="Short objective or problem statement.")
    args = parser.parse_args()

    print(f"# Lens Grid\n")
    print(f"Objective: {args.objective}\n")
    print("| Lens | Prompt |")
    print("|---|---|")
    for name, prompt in LENSES:
        print(f"| {name} | {prompt} Apply it to: {args.objective} |")


if __name__ == "__main__":
    main()

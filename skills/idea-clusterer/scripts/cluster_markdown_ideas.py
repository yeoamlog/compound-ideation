#!/usr/bin/env python3
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from ideation_guardrails import parse_idea_records

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how",
    "if", "in", "into", "is", "it", "of", "on", "or", "that", "the", "to",
    "use", "with", "while", "what", "when", "who",
}


def tokenize(text: str) -> set[str]:
    tokens = re.findall(r"[a-z0-9][a-z0-9-]+", text.lower())
    return {token for token in tokens if token not in STOPWORDS}


def similarity(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def main() -> None:
    parser = argparse.ArgumentParser(description="Cluster markdown bullet ideas by token overlap.")
    parser.add_argument("path", help="Markdown file containing bullet ideas.")
    parser.add_argument("--threshold", type=float, default=0.22, help="Jaccard merge threshold.")
    args = parser.parse_args()

    records = parse_idea_records(Path(args.path))
    if not records:
        raise SystemExit(
            f"No substantive idea bullets found in {args.path}. "
            "Fill the idea fields before clustering."
        )
    tokenized = []
    for record in records:
        parts = [str(record["idea"])]
        if record.get("lens"):
            parts.append(str(record["lens"]))
        if record.get("why_now"):
            parts.append(str(record["why_now"]))
        tokenized.append((record, tokenize(" ".join(parts))))
    clusters: list[list[tuple[dict[str, object], set[str]]]] = []

    for record, tokens in tokenized:
        placed = False
        for cluster in clusters:
            scores = [similarity(tokens, other_tokens) for _, other_tokens in cluster]
            if scores and max(scores) >= args.threshold:
                cluster.append((record, tokens))
                placed = True
                break
        if not placed:
            clusters.append([(record, tokens)])

    print("# Idea Clusters\n")
    for index, cluster in enumerate(sorted(clusters, key=len, reverse=True), start=1):
        cluster_id = f"C{index}"
        freq = Counter(token for _, tokens in cluster for token in tokens)
        label_tokens = [token for token, _ in freq.most_common(3)] or [f"cluster-{index}"]
        label = " / ".join(label_tokens)
        print(f"## Cluster {index}: {label}")
        print(f"- cluster-id: {cluster_id}")
        print(f"- size: {len(cluster)}")
        for record, _ in cluster:
            print(f"- member: {record['id']} :: {record['idea']}")
            if record.get("lens"):
                print(f"  lens: {record['lens']}")
            if record.get("why_now"):
                print(f"  why-now: {record['why_now']}")
        print()

    singletons = [cluster[0][0] for cluster in clusters if len(cluster) == 1]
    if singletons:
        print("## Singletons Worth Reviewing")
        for record in singletons:
            print(f"- member: {record['id']} :: {record['idea']}")
            if record.get("lens"):
                print(f"  lens: {record['lens']}")
            if record.get("why_now"):
                print(f"  why-now: {record['why_now']}")


if __name__ == "__main__":
    main()

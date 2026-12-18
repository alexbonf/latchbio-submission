"""Score saved replies: `score.py` reads every eval/results/*.jsonl, or pass file paths."""

import csv
import json
import sys
from pathlib import Path

CAUSES = {1: "PPG sensor", 2: "irregular rhythm", 3: "poor blood flow", 4: "ECG noise"}


def read_answers(path, ids):
    """Return {id: cause}. Invalid lines are reported and count as wrong. A repeated ID is an error."""
    answers = {}
    for n, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip() or line.startswith("```"):
            continue
        try:
            reply = json.loads(line)
            key, cause = reply["id"], int(reply["cause"])
        except (ValueError, KeyError, TypeError):
            print(f"  line {n}: not a valid reply")
            continue
        if key not in ids or cause not in CAUSES:
            print(f"  line {n}: unknown id or cause")
        elif key in answers:
            sys.exit(f"{path}: {key} appears twice")
        else:
            answers[key] = cause
    return answers


def main():
    with open("eval/labels.csv") as f:
        truth = {r["id"]: int(r["cause"]) for r in csv.DictReader(f)}
    for path in sys.argv[1:] or sorted(Path("eval/results").glob("*.jsonl")):
        print(f"\n{Path(path).stem}")
        answers = read_answers(path, truth)
        missing = [i for i in truth if i not in answers]
        if missing:
            print("  missing, counted as wrong:", ", ".join(missing))
        right = sum(answers.get(i) == c for i, c in truth.items())
        print(f"  accuracy {right}/{len(truth)} = {right / len(truth):.0%}")
        print(f"  {'true cause':<20}correct   chosen: 1  2  3  4  none")
        for cause, name in CAUSES.items():
            chosen = [answers.get(i) for i, c in truth.items() if c == cause]
            counts = "  ".join(str(chosen.count(k)) for k in (*CAUSES, None))
            print(f"  {cause} {name:<18}{chosen.count(cause)}/{len(chosen)}               {counts}")


if __name__ == "__main__":
    main()

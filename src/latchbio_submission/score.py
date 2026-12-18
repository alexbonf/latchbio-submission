"""Read the saved model replies. The results are shown in app.py."""

import json

CAUSES = {1: "PPG sensor", 2: "irregular rhythm", 3: "poor blood flow", 4: "ECG noise"}


def read_replies(path, ids):
    """Return ({id: reply}, [problems]). Invalid lines and repeated IDs are reported; the first reply per ID counts."""
    replies, problems = {}, []
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip() or line.startswith("```"):
            continue
        try:
            reply = json.loads(line)
            key, reply["cause"] = reply["id"], int(reply["cause"])
        except (ValueError, KeyError, TypeError):
            problems.append(f"line {n} is not a valid reply")
            continue
        if key not in ids or reply["cause"] not in CAUSES:
            problems.append(f"line {n} has an unknown ID or cause")
        elif key in replies:
            problems.append(f"line {n} repeats {key} and was ignored")
        else:
            replies[key] = reply
    missing = [i for i in ids if i not in replies]
    if replies and missing:
        problems.append("no answer, counted as wrong: " + ", ".join(missing))
    return replies, problems

"""Compare the signals found by the analyser with the signals marked by hand.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.data.catalogue import SignalCatalogue  # noqa: E402
from app.domain.analyzer import Analyzer  # noqa: E402

wanted_set = sys.argv[1] if len(sys.argv) > 1 else "evaluation"
examples = json.loads((ROOT / "data" / "examples.json").read_text(encoding="utf-8"))
analyzer = Analyzer(SignalCatalogue.load().rules)

marked_by_email = {}
for annotation in examples["annotations"]:
    marked_by_email.setdefault(annotation["email_id"], set()).add(annotation["signal_id"])

results = {"clear": {}, "ambiguous": {}}

for email in examples["emails"]:
    if email["set"] != wanted_set:
        continue
    marked = marked_by_email.get(email["id"], set())
    found = set(analyzer.analyze(email["body"]).signals)
    group = results["ambiguous" if email["label"] == "ambiguous" else "clear"]

    for signal in marked | found:
        counts = group.setdefault(signal, [0, 0, 0])  # detected, missed, false alarm
        if signal in marked and signal in found:
            counts[0] += 1
        elif signal in marked:
            counts[1] += 1
        else:
            counts[2] += 1

    if marked != found:
        print(f"{email['id']} ({email['label']}): marked {sorted(marked)}, found {sorted(found)}")

for group, counts in results.items():
    print(f"\n{group}:")
    for signal, (detected, missed, false_alarms) in sorted(counts.items()):
        print(f"  {signal}: {detected} detected, {missed} missed, {false_alarms} false alarms")

"""Create data/examples.json and data/quiz.json from data/source/emails.json.

Remove the markers from each email. Save where each marked part starts and
ends in the clean text.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "source" / "emails.json"
TARGET = ROOT / "data" / "examples.json"
QUIZ_TARGET = ROOT / "data" / "quiz.json"
MARK = re.compile(r"\[\[([a-z_]+)\|(.+?)\]\]", re.S)


def split_body(marked_body: str) -> tuple[str, list[dict]]:
    clean = []
    annotations = []
    position = 0  # length of the clean text written so far
    last = 0
    for match in MARK.finditer(marked_body):
        before = marked_body[last:match.start()]
        clean.append(before)
        position += len(before)
        fragment = match.group(2)
        annotations.append(
            {"signal_id": match.group(1), "start": position, "end": position + len(fragment)}
        )
        clean.append(fragment)
        position += len(fragment)
        last = match.end()
    clean.append(marked_body[last:])
    return "".join(clean), annotations


def main() -> None:
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    emails = []
    annotations = []
    for item in source["emails"]:
        body, found = split_body(item["body"])
        email = {key: value for key, value in item.items() if key != "body"}
        email["body"] = body
        emails.append(email)
        for annotation in found:
            annotations.append({"email_id": item["id"], **annotation})
    result = {"version": 1, "emails": emails, "annotations": annotations}
    TARGET.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    quiz_ids = {email["id"] for email in emails if email["set"] == "quiz"}
    quiz = {
        "version": 1,
        "emails": [email for email in emails if email["id"] in quiz_ids],
        "annotations": [a for a in annotations if a["email_id"] in quiz_ids],
    }
    QUIZ_TARGET.write_text(json.dumps(quiz, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    by_set = {}
    for email in emails:
        by_set[email["set"]] = by_set.get(email["set"], 0) + 1
    print(f"Wrote {TARGET.relative_to(ROOT)}: {by_set}, {len(annotations)} annotations")


if __name__ == "__main__":
    main()

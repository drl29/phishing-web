"""Tests of the JSON files before deployment."""
import json
import re

from jsonschema import Draft7Validator

from app.data.catalogue import SignalCatalogue


def schema(data_dir, name: str) -> dict:
    return json.loads((data_dir / "schemas" / name).read_text(encoding="utf-8"))


def test_catalogue_follows_its_schema(data_dir, catalogue_data):
    errors = list(Draft7Validator(schema(data_dir, "catalogue.schema.json")).iter_errors(catalogue_data))
    assert errors == []


def test_examples_follow_their_schema(data_dir, examples):
    errors = list(Draft7Validator(schema(data_dir, "examples.schema.json")).iter_errors(examples))
    assert errors == []


def test_catalogue_has_the_five_signals(catalogue_data):
    ids = [signal["id"] for signal in catalogue_data["signals"]]
    assert ids == ["urgency", "sensitive_data", "suspicious_link", "generic_greeting", "unexpected_money"]


def test_ids_are_unique(catalogue_data, examples):
    rule_ids = [rule["id"] for signal in catalogue_data["signals"] for rule in signal["rules"]]
    email_ids = [email["id"] for email in examples["emails"]]
    assert len(rule_ids) == len(set(rule_ids))
    assert len(email_ids) == len(set(email_ids))


def test_regex_patterns_compile_and_are_already_normalised(catalogue_data):
    for signal in catalogue_data["signals"]:
        for rule in signal["rules"]:
            if rule["type"] != "regex":
                continue
            for pattern in rule["patterns"]:
                re.compile(pattern)
                assert pattern == pattern.lower(), rule["id"]
                assert not re.search("[áéíóúüñ]", pattern), rule["id"]


def test_catalogue_loads_one_rule_object_per_rule(catalogue_data):
    catalogue = SignalCatalogue.load()
    expected = sum(len(signal["rules"]) for signal in catalogue_data["signals"])
    assert len(catalogue.rules) == expected
    assert set(catalogue.signals) == {signal["id"] for signal in catalogue_data["signals"]}


def test_annotations_are_valid(catalogue_data, examples):
    signal_ids = {signal["id"] for signal in catalogue_data["signals"]}
    bodies = {email["id"]: email["body"] for email in examples["emails"]}
    for annotation in examples["annotations"]:
        assert annotation["signal_id"] in signal_ids
        body = bodies[annotation["email_id"]]
        assert 0 <= annotation["start"] < annotation["end"] <= len(body)
        fragment = body[annotation["start"]:annotation["end"]]
        assert fragment == fragment.strip(), "an annotation must not start or end with a space"


def test_quiz_has_ten_examples_in_order(examples):
    quiz = [email for email in examples["emails"] if email["set"] == "quiz"]
    assert sorted(email["quiz_order"] for email in quiz) == list(range(1, 11))
    assert sum(email["label"] == "phishing" for email in quiz) == 7
    assert sum(email["label"] == "legitimate" for email in quiz) == 3
    assert all(email.get("feedback") for email in quiz)


def test_evaluation_emails_are_not_in_other_sets(examples):
    def clean(text: str) -> str:
        return " ".join(text.lower().split())

    evaluation = {clean(e["body"]) for e in examples["emails"] if e["set"] == "evaluation"}
    others = {clean(e["body"]) for e in examples["emails"] if e["set"] != "evaluation"}
    assert evaluation & others == set()


def test_quiz_file_is_in_sync_with_the_examples(data_dir, examples):
    quiz = json.loads((data_dir / "quiz.json").read_text(encoding="utf-8"))
    expected = [email for email in examples["emails"] if email["set"] == "quiz"]
    assert quiz["emails"] == expected
    assert all(email["set"] == "quiz" for email in quiz["emails"])

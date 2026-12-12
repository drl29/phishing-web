"""This module reads the JSON catalogue when the API starts.

The rest of the app uses the loaded data from memory.
"""
import json
import os
from dataclasses import dataclass
from pathlib import Path

from ..domain.normalizer import TextNormalizer
from ..domain.rules import DetectionRule, KeywordRule, RegexRule, UrlRule

REPO_ROOT = Path(__file__).resolve().parents[3]


def data_dir() -> Path:
    return Path(os.environ.get("DATA_DIR", REPO_ROOT / "data"))


@dataclass(frozen=True)
class Signal:
    id: str
    name: str
    explanation: str
    recommendation: str
    limitations: str


class RuleFactory:
    """Create a rule based on its type in the catalogue."""

    def __init__(self):
        self._normalizer = TextNormalizer()

    def create(self, signal_id: str, rule_data: dict) -> DetectionRule:
        kind = rule_data["type"]
        patterns = rule_data["patterns"]
        if kind == "keyword":
            keywords = [self._normalizer.normalize_pattern(p) for p in patterns]
            return KeywordRule(signal_id, keywords)
        if kind == "regex":
            return RegexRule(
                signal_id,
                patterns,
                max_start=rule_data.get("max_start"),
                unless_before=rule_data.get("unless_before"),
            )
        if kind == "url":
            return UrlRule(signal_id, patterns)
        raise ValueError(f"Unknown rule type: {kind}")


class SignalCatalogue:
    def __init__(self, signals: dict[str, Signal], rules: list[DetectionRule]):
        self.signals = signals
        self.rules = rules

    @classmethod
    def load(cls, path: Path | None = None) -> "SignalCatalogue":
        path = path or data_dir() / "catalogue.json"
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        factory = RuleFactory()
        signals: dict[str, Signal] = {}
        rules: list[DetectionRule] = []
        for item in data["signals"]:
            signals[item["id"]] = Signal(
                id=item["id"],
                name=item["name"],
                explanation=item["explanation"],
                recommendation=item["recommendation"],
                limitations=item["limitations"],
            )
            for rule_data in item["rules"]:
                rules.append(factory.create(item["id"], rule_data))
        return cls(signals, rules)

from .models import AnalysisResult, Finding, Span
from .normalizer import TextNormalizer
from .rules import DetectionRule


class Analyzer:
    """Check text for phishing signals and return where they appear."""

    def __init__(self, rules: list[DetectionRule]):
        self._rules = rules
        self._normalizer = TextNormalizer()

    def analyze(self, text: str) -> AnalysisResult:
        normalized = self._normalizer.normalize(text)

        spans_by_signal: dict[str, list[Span]] = {}
        for rule in self._rules:
            for span in rule.find(normalized.value):
                # Rules check the normalised text. We highlight the original text.
                original = normalized.to_original(span)
                if original.start < original.end:
                    spans_by_signal.setdefault(rule.signal_id, []).append(original)

        # Join matches that overlap and have the same signal.
        findings: list[Finding] = []
        for signal_id, spans in spans_by_signal.items():
            for span in self._merge(spans):
                findings.append(
                    Finding(signal_id, span.start, span.end, text[span.start:span.end])
                )

        findings.sort(key=lambda f: (f.start, f.end))
        signals = list(dict.fromkeys(f.signal_id for f in findings))
        return AnalysisResult(findings=findings, signals=signals)

    @staticmethod
    def _merge(spans: list[Span]) -> list[Span]:
        merged: list[Span] = []
        for span in sorted(spans, key=lambda s: (s.start, s.end)):
            if merged and span.start <= merged[-1].end:
                merged[-1] = Span(merged[-1].start, max(merged[-1].end, span.end))
            else:
                merged.append(span)
        return merged

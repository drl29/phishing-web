from dataclasses import dataclass, field


@dataclass(frozen=True)
class Span:
    """A piece of text from `start` up to but excluding `end`."""

    start: int
    end: int


@dataclass(frozen=True)
class Finding:
    """Start and end are positions in the original text."""
    signal_id: str
    start: int
    end: int
    excerpt: str


@dataclass
class AnalysisResult:
    findings: list[Finding] = field(default_factory=list)
    signals: list[str] = field(default_factory=list)

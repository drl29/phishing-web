"""Convert text to lowercase and remove accents.

Keep the original positions so matches can be highlighted in the original text.
"""
import unicodedata

from .models import Span


class NormalizedText:
    def __init__(self, value: str, origin: list[int]):
        self.value = value
        # origin[i] gives the original position of value[i].
        self._origin = origin

    def to_original(self, span: Span) -> Span:
        if span.start >= span.end or span.start >= len(self._origin):
            return Span(0, 0)
        last = min(span.end, len(self._origin)) - 1
        return Span(self._origin[span.start], self._origin[last] + 1)


class TextNormalizer:
    def normalize(self, text: str) -> NormalizedText:
        characters: list[str] = []
        origin: list[int] = []
        for position, character in enumerate(text):
            # NFD splits "á" into "a" plus an accent mark
            decomposed = unicodedata.normalize("NFD", character)
            base = "".join(c for c in decomposed if unicodedata.category(c) != "Mn")
            for c in base.lower():
                characters.append(c)
                origin.append(position)
        return NormalizedText("".join(characters), origin)

    def normalize_pattern(self, pattern: str) -> str:
        return self.normalize(pattern).value

"""Detection rules (Strategy pattern).

All rules use `find(text)` to return match positions in the normalised text.
"""
import re
from abc import ABC, abstractmethod

from .models import Span


class DetectionRule(ABC):
    """Classes that inherit from this class must define `find`."""

    signal_id: str

    @abstractmethod
    def find(self, text: str) -> list[Span]:
        """Return match positions in the normalised text."""
        ...

class KeywordRule(DetectionRule):
    """Find specific words or phrases."""

    def __init__(self, signal_id: str, keywords: list[str]):
        self.signal_id = signal_id
        self.keywords = keywords

    def find(self, text: str) -> list[Span]:
        spans = []
        for keyword in self.keywords:
            start = text.find(keyword)
            while start != -1:
                spans.append(Span(start, start + len(keyword)))
                start = text.find(keyword, start + len(keyword))
        return spans


class RegexRule(DetectionRule):
    """Find text that matches a regular expression.

    `max_start` sets the last position where a match can start.
    The greeting rule uses it to check the start of the email.

    `unless_before` is a pattern that can cancel a match.
    """

    LOOK_BACK = 60  # characters checked before a match

    def __init__(
        self,
        signal_id: str,
        patterns: list[str],
        max_start: int | None = None,
        unless_before: str | None = None,
    ):
        self.signal_id = signal_id
        self.patterns = [re.compile(pattern) for pattern in patterns]
        self.max_start = max_start
        self.unless_before = re.compile(unless_before) if unless_before else None

    def find(self, text: str) -> list[Span]:
        spans = []
        for pattern in self.patterns:
            for match in pattern.finditer(text):
                if self.max_start is not None and match.start() > self.max_start:
                    continue
                if self.unless_before is not None:
                    before = text[max(0, match.start() - self.LOOK_BACK):match.start()]
                    # Check only the part before the match in the same sentence.
                    before = re.split(r"[.!?\n]", before)[-1]
                    if self.unless_before.search(before):
                        continue
                spans.append(Span(match.start(), match.end()))
        return spans


# links

TOKEN = re.compile(r"\S+")
WITH_PREFIX = re.compile(r"(?:https?://|www\.)\S+")
BARE_DOMAIN = re.compile(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+(?:[/?#].*)?")
IP_HOST = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}$")
OPENING = "([<«\"'¡¿"
CLOSING = ".,;:!?)]>»\"'"

SHORTENERS = {
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "is.gd", "cutt.ly", "rebrand.ly",
    "acortar.link", "ow.ly", "rb.gy", "n9.cl", "shorturl.at", "t.ly",
}
RARE_TLDS = {
    "top", "xyz", "click", "icu", "buzz", "cam", "rest", "monster", "cfd", "sbs",
    "gq", "tk", "ml",
}
# Official domains
BRANDS = {
    "bbva": {"bbva.es", "bbva.com"},
    "santander": {"bancosantander.es", "santander.com"},
    "caixabank": {"caixabank.es", "caixabank.com"},
    "sabadell": {"bancsabadell.com"},
    "bankinter": {"bankinter.com"},
    "ing": {"ing.es"},
    "correos": {"correos.es", "correos.com"},
    "seur": {"seur.com"},
    "dhl": {"dhl.com", "dhl.es"},
    "mrw": {"mrw.es"},
    "amazon": {"amazon.es", "amazon.com"},
    "netflix": {"netflix.com"},
    "paypal": {"paypal.com"},
    "microsoft": {"microsoft.com"},
    "apple": {"apple.com"},
    "google": {"google.com", "google.es"},
    "endesa": {"endesa.com"},
    "iberdrola": {"iberdrola.es", "iberdrola.com"},
    "movistar": {"movistar.es"},
    "vodafone": {"vodafone.es"},
    "orange": {"orange.es"},
    "dgt": {"dgt.es", "dgt.gob.es"},
    "hacienda": {"hacienda.gob.es"},
    "agenciatributaria": {"agenciatributaria.es", "agenciatributaria.gob.es"},
}
# Skip file names like "something.pdf".
FILE_EXTENSIONS = {"pdf", "doc", "docx", "xls", "xlsx", "jpg", "jpeg", "png", "zip", "txt"}
# Links without "http" or "www" need a known domain ending
KNOWN_TLDS = (
    {"com", "es", "net", "org", "info", "eu", "cat", "gal", "eus", "io", "co", "me",
     "app", "online", "site", "shop", "store", "biz", "link", "page", "tv", "fr",
     "pt", "it", "de", "uk", "us", "ru", "cn"}
    | RARE_TLDS
    | {shortener.rsplit(".", 1)[-1] for shortener in SHORTENERS}
)


def host_of(url: str) -> str:
    """Get the host of a link. For example, get 'a.es' from 'https://www.a.es/x'."""
    host = re.sub(r"^https?://", "", url)
    host = re.split(r"[/?#:]", host, maxsplit=1)[0]
    host = host.rstrip(".,;")
    return host.removeprefix("www.")


class UrlRule(DetectionRule):
    """Check links that are visible in the pasted text.

    Use `checks` to choose from "ip", "shortener", "brand_mix" and "rare_tld".
    """

    def __init__(self, signal_id: str, checks: list[str]):
        self.signal_id = signal_id
        self.checks = checks

    def find(self, text: str) -> list[Span]:
        spans = []
        # Look for links one word at a time.
        for token in TOKEN.finditer(text):
            link = self._link_in(token.group(0))
            if link is None:
                continue
            offset, url = link
            if self._is_suspicious(host_of(url)):
                start = token.start() + offset
                spans.append(Span(start, start + len(url)))
        return spans

    @staticmethod
    def _link_in(word: str) -> tuple[int, str] | None:
        """Return the link and where it starts in the word, or None."""
        if "@" in word:
            return None  # Skip email addresses.
        with_prefix = WITH_PREFIX.search(word)
        if with_prefix:
            url = with_prefix.group(0).rstrip(CLOSING)
            return (with_prefix.start(), url) if "." in host_of(url) else None
        offset = len(word) - len(word.lstrip(OPENING))
        url = word.lstrip(OPENING).rstrip(CLOSING)
        if not BARE_DOMAIN.fullmatch(url):
            return None
        ending = host_of(url).rsplit(".", 1)[-1]
        if ending in FILE_EXTENSIONS or ending not in KNOWN_TLDS:
            return None
        return offset, url

    def _is_suspicious(self, host: str) -> bool:
        if "ip" in self.checks and IP_HOST.match(host):
            return True
        if "shortener" in self.checks and host in SHORTENERS:
            return True
        if "rare_tld" in self.checks and host.rsplit(".", 1)[-1] in RARE_TLDS:
            return True
        if "brand_mix" in self.checks and self._mixes_a_brand(host):
            return True
        return False

    @staticmethod
    def _mixes_a_brand(host: str) -> bool:
        """Check if a host uses an organisation's name outside its official domains."""
        for brand, real_domains in BRANDS.items():
            if not re.search(rf"(?<![a-z0-9]){brand}(?![a-z0-9])", host):
                continue
            is_real = any(host == d or host.endswith("." + d) for d in real_domains)
            if not is_real:
                return True
        return False

import json
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND.parent
sys.path.insert(0, str(BACKEND))

from app.data.catalogue import SignalCatalogue  # noqa: E402
from app.domain.analyzer import Analyzer  # noqa: E402


@pytest.fixture(scope="session")
def data_dir() -> Path:
    return REPO_ROOT / "data"


@pytest.fixture(scope="session")
def analyzer() -> Analyzer:
    return Analyzer(SignalCatalogue.load().rules)


@pytest.fixture(scope="session")
def examples(data_dir) -> dict:
    return json.loads((data_dir / "examples.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def catalogue_data(data_dir) -> dict:
    return json.loads((data_dir / "catalogue.json").read_text(encoding="utf-8"))

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Every test works on its own throw-away database."""
    monkeypatch.setenv("CAREERLENS_DB", str(tmp_path / "test.db"))
    from careerlens import database as db
    db.init_db()
    yield

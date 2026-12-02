"""Fixtures de test : application Flask sur une base SQLite temporaire."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest

# La configuration est lue à l'import de mnews.config : on pointe la base et les
# journaux vers un dossier temporaire AVANT d'importer l'application.
_TMP_DIR = Path(tempfile.mkdtemp(prefix="mnews-tests-"))
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP_DIR / 'test.db'}"
os.environ["LOG_DIR"] = str(_TMP_DIR / "logs")

from mnews.db import Base, get_engine, session_scope  # noqa: E402
from web.app import app as flask_app  # noqa: E402


@pytest.fixture()
def db():
    """Base vide pour chaque test ; renvoie le helper session_scope."""
    engine = get_engine()
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield session_scope


@pytest.fixture()
def client(db):
    """Client de test Flask, sans session connectée."""
    flask_app.config["TESTING"] = True
    with flask_app.test_client() as c:
        yield c

"""Point d'accès public GET /api/editions : newsletters envoyées, une par date."""
from __future__ import annotations

from datetime import datetime

from mnews.db import Newsletter


def _add(db, date, status, sent_at=None, subject=None, body=None):
    with db() as s:
        s.add(Newsletter(
            date=date,
            status=status,
            subject=subject or f"Sujet {date} {status}",
            body_text=body or f"Corps {date} {status}",
            sent_at=sent_at,
        ))


def test_seules_les_newsletters_envoyees_sont_exposees(client, db):
    _add(db, "2026-11-01", "preview")
    _add(db, "2026-11-02", "draft")
    _add(db, "2026-11-03", "failed")
    _add(db, "2026-11-04", "sent", sent_at=datetime(2026, 11, 4, 6, 0))

    resp = client.get("/api/editions")

    assert resp.status_code == 200
    data = resp.get_json()
    assert [e["date"] for e in data] == ["2026-11-04"]
    assert data[0]["subject"] == "Sujet 2026-11-04 sent"


def test_une_seule_edition_par_date_la_plus_recemment_envoyee(client, db):
    _add(db, "2026-11-10", "sent", sent_at=datetime(2026, 11, 10, 6, 0), subject="Premier envoi")
    _add(db, "2026-11-10", "sent", sent_at=datetime(2026, 11, 10, 9, 30), subject="Renvoi corrigé")

    data = client.get("/api/editions").get_json()

    assert len(data) == 1
    assert data[0]["subject"] == "Renvoi corrigé"
    assert data[0]["sent_at"] == "2026-11-10T09:30:00+00:00"


def test_editions_triees_de_la_plus_recente_a_la_plus_ancienne(client, db):
    _add(db, "2026-11-05", "sent", sent_at=datetime(2026, 11, 5, 6, 0))
    _add(db, "2026-11-07", "sent", sent_at=datetime(2026, 11, 7, 6, 0))
    _add(db, "2026-11-06", "sent", sent_at=datetime(2026, 11, 6, 6, 0))

    data = client.get("/api/editions").get_json()

    assert [e["date"] for e in data] == ["2026-11-07", "2026-11-06", "2026-11-05"]


def test_aucune_edition_envoyee_renvoie_liste_vide(client, db):
    _add(db, "2026-11-01", "draft")

    resp = client.get("/api/editions")

    assert resp.status_code == 200
    assert resp.get_json() == []


def test_accessible_sans_session_connectee(client, db):
    resp = client.get("/api/editions")

    assert resp.status_code == 200
    assert "/login" not in resp.headers.get("Location", "")
    assert resp.is_json


def test_champs_exacts_et_valeurs(client, db):
    _add(db, "2026-11-08", "sent", sent_at=datetime(2026, 11, 8, 6, 15),
         subject="Veille du 8", body="Texte de la newsletter")

    data = client.get("/api/editions").get_json()

    assert data == [{
        "date": "2026-11-08",
        "subject": "Veille du 8",
        "body": "Texte de la newsletter",
        "sent_at": "2026-11-08T06:15:00+00:00",
    }]
    assert set(data[0]) == {"date", "subject", "body", "sent_at"}


def test_sent_at_porte_le_decalage_utc(client, db):
    _add(db, "2026-11-09", "sent", sent_at=datetime(2026, 11, 9, 23, 59, 59))

    data = client.get("/api/editions").get_json()

    assert data[0]["sent_at"].endswith("+00:00")

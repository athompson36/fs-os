"""Tests for FS-OS Studio Service store."""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from studio_service import StudioServiceStore, StudioServiceManager, SESSION_STATUSES


def _store(tmp: str) -> StudioServiceStore:
    root = Path(tmp)
    db = root / "studio-service.db"
    return StudioServiceStore(db_path=db, project_root=root)


def test_seed_and_status():
    with tempfile.TemporaryDirectory() as tmp:
        store = _store(tmp)
        st = store.status()
        assert st["module"] == "studio-service"
        assert st["rooms"] >= 3
        assert st["inventory_items"] >= 4
        assert st["team_members"] >= 1
        assert st["philosophy"] == "AI proposes → human approves"


def test_client_session_quote_approve_gate():
    with tempfile.TemporaryDirectory() as tmp:
        store = _store(tmp)
        client = store.create_client("Test Artist", email="a@example.com")
        rooms = store.list_table("rooms")
        session = store.create_session(
            client_id=client["id"],
            title="Vocal Day",
            session_type="vocal",
            room_id=rooms[0]["id"],
        )
        assert session["status"] == "inquiry"
        assert session["session_number"]

        inv = store.list_table("inventory_items")[0]
        store.add_session_item(
            session_id=session["id"],
            description="",
            quantity=1,
            inventory_id=inv["id"],
        )

        quote = store.create_quote_from_session(session["id"])
        assert quote["status"] == "draft"
        assert quote["total"] > 0

        approved = store.approve_quote(quote["id"])
        assert approved["status"] == "approved"
        assert approved["approved_at"]


def test_invoice_payment_marks_session_paid():
    with tempfile.TemporaryDirectory() as tmp:
        store = _store(tmp)
        client = store.create_client("Band X")
        session = store.create_session(client_id=client["id"], title="Mix")
        store.add_session_item(
            session_id=session["id"],
            description="Mix package",
            quantity=1,
            unit_price=200.0,
        )
        inv = store.create_invoice_from_session(session["id"])
        assert inv["status"] == "draft"
        store.approve_invoice(inv["id"])
        pay = store.record_payment(inv["id"], amount=200.0, method="transfer")
        assert pay["amount"] == 200.0
        updated = store.list_table("sessions")
        paid = next(s for s in updated if s["id"] == session["id"])
        assert paid["status"] == "paid"


def test_communication_stays_draft_until_approved():
    with tempfile.TemporaryDirectory() as tmp:
        store = _store(tmp)
        client = store.create_client("Label Y")
        msg = store.draft_communication(
            subject="Quote ready",
            body="Please review",
            client_id=client["id"],
        )
        assert msg["status"] == "draft"
        approved = store.approve_communication(msg["id"])
        assert approved["status"] == "approved"


def test_manager_dashboard():
    with tempfile.TemporaryDirectory() as tmp:
        store = _store(tmp)
        mgr = StudioServiceManager(store=store)
        dash = mgr.dashboard()
        assert "recent_sessions" in dash
        assert "pending_quote_approvals" in dash
        assert dash["domain_map"].endswith("studio-service-department-context.md")


def test_invalid_session_status_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        store = _store(tmp)
        client = store.create_client("Z")
        session = store.create_session(client_id=client["id"], title="T")
        try:
            store.update_session_status(session["id"], "not_a_status")
            assert False, "expected ValueError"
        except ValueError:
            pass
        assert "booked" in SESSION_STATUSES
        updated = store.update_session_status(session["id"], "booked")
        assert updated["status"] == "booked"

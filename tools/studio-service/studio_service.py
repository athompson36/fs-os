"""Flyover Studio OS — Studio Service Department.

Adapted from https://github.com/athompson36/service-department (electrical
contracting OS) for an independent recording studio / artist / producer.

Philosophy: AI proposes → human approves. Nothing sent/billed/paid without approval.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Optional
import json
import sqlite3
import uuid


SCHEMA_VERSION = 1

SESSION_STATUSES = [
    "inquiry", "quoted", "booked", "in_progress", "delivered",
    "invoiced", "paid", "cancelled",
]

SESSION_TYPES = [
    "tracking", "vocal", "overdub", "mix", "master", "rehearsal",
    "writing", "production", "remote", "other",
]

INVENTORY_CATEGORIES = [
    "consumable", "media", "cable", "string", "drum_head",
    "loaner_gear", "rental_sku", "software", "other",
]


def _utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _id(prefix: str = "") -> str:
    return f"{prefix}{uuid.uuid4().hex[:12]}" if prefix else uuid.uuid4().hex[:12]


class StudioServiceStore:
    """SQLite-backed store for studio operations."""

    def __init__(self, db_path: Optional[Path] = None, project_root: Optional[Path] = None):
        self.project_root = project_root or Path(__file__).resolve().parents[2]
        self.db_path = db_path or (
            self.project_root / "Cursor Docs" / "config" / "studio-service.db"
        )
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS clients (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    phone TEXT,
                    email TEXT,
                    notes TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS billing_profiles (
                    id TEXT PRIMARY KEY,
                    client_id TEXT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
                    label TEXT,
                    billing_name TEXT NOT NULL,
                    billing_email TEXT,
                    billing_phone TEXT,
                    address_line1 TEXT,
                    address_line2 TEXT,
                    city TEXT,
                    state TEXT,
                    postal_code TEXT,
                    country TEXT DEFAULT 'USA',
                    is_default INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS team_members (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    role TEXT DEFAULT 'engineer',
                    email TEXT,
                    phone TEXT,
                    hourly_rate REAL DEFAULT 0,
                    active INTEGER DEFAULT 1,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS rooms (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    hourly_rate REAL DEFAULT 0,
                    day_rate REAL DEFAULT 0,
                    active INTEGER DEFAULT 1,
                    notes TEXT
                );

                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    session_number TEXT UNIQUE,
                    client_id TEXT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
                    billing_profile_id TEXT REFERENCES billing_profiles(id) ON DELETE SET NULL,
                    title TEXT NOT NULL,
                    session_type TEXT DEFAULT 'tracking',
                    status TEXT DEFAULT 'inquiry',
                    room_id TEXT REFERENCES rooms(id) ON DELETE SET NULL,
                    location TEXT,
                    scheduled_start TEXT,
                    scheduled_end TEXT,
                    engineer_id TEXT REFERENCES team_members(id) ON DELETE SET NULL,
                    notes TEXT,
                    project_path TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS inventory_items (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    sku TEXT,
                    category TEXT DEFAULT 'consumable',
                    unit TEXT DEFAULT 'each',
                    unit_cost REAL DEFAULT 0,
                    unit_price REAL DEFAULT 0,
                    qty_on_hand REAL DEFAULT 0,
                    is_common INTEGER DEFAULT 0,
                    is_studio_stock INTEGER DEFAULT 1,
                    notes TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS vendors (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    contact_email TEXT,
                    contact_phone TEXT,
                    notes TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS session_items (
                    id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
                    inventory_id TEXT REFERENCES inventory_items(id) ON DELETE SET NULL,
                    description TEXT NOT NULL,
                    quantity REAL DEFAULT 1,
                    unit_cost REAL DEFAULT 0,
                    unit_price REAL DEFAULT 0,
                    source TEXT DEFAULT 'STUDIO_STOCK',
                    notes TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS quotes (
                    id TEXT PRIMARY KEY,
                    quote_number TEXT UNIQUE,
                    client_id TEXT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
                    session_id TEXT REFERENCES sessions(id) ON DELETE SET NULL,
                    billing_profile_id TEXT REFERENCES billing_profiles(id) ON DELETE SET NULL,
                    status TEXT DEFAULT 'draft',
                    line_items_json TEXT NOT NULL DEFAULT '[]',
                    subtotal REAL DEFAULT 0,
                    total REAL DEFAULT 0,
                    notes TEXT,
                    approved_at TEXT,
                    sent_at TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS invoices (
                    id TEXT PRIMARY KEY,
                    invoice_number TEXT UNIQUE,
                    client_id TEXT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
                    session_id TEXT REFERENCES sessions(id) ON DELETE SET NULL,
                    billing_profile_id TEXT REFERENCES billing_profiles(id) ON DELETE SET NULL,
                    status TEXT DEFAULT 'draft',
                    line_items_json TEXT NOT NULL DEFAULT '[]',
                    subtotal REAL DEFAULT 0,
                    total REAL DEFAULT 0,
                    amount_paid REAL DEFAULT 0,
                    notes TEXT,
                    approved_at TEXT,
                    sent_at TEXT,
                    due_at TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS payments (
                    id TEXT PRIMARY KEY,
                    invoice_id TEXT REFERENCES invoices(id) ON DELETE SET NULL,
                    client_id TEXT REFERENCES clients(id) ON DELETE SET NULL,
                    vendor_id TEXT REFERENCES vendors(id) ON DELETE SET NULL,
                    direction TEXT DEFAULT 'inbound',
                    amount REAL NOT NULL,
                    method TEXT DEFAULT 'other',
                    status TEXT DEFAULT 'recorded',
                    notes TEXT,
                    paid_at TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS time_entries (
                    id TEXT PRIMARY KEY,
                    session_id TEXT REFERENCES sessions(id) ON DELETE CASCADE,
                    team_member_id TEXT NOT NULL REFERENCES team_members(id) ON DELETE CASCADE,
                    started_at TEXT,
                    ended_at TEXT,
                    hours REAL DEFAULT 0,
                    billable INTEGER DEFAULT 1,
                    hourly_rate REAL DEFAULT 0,
                    notes TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS compliance_items (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    category TEXT DEFAULT 'business',
                    due_at TEXT,
                    status TEXT DEFAULT 'open',
                    notes TEXT,
                    document_path TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS communications (
                    id TEXT PRIMARY KEY,
                    client_id TEXT REFERENCES clients(id) ON DELETE SET NULL,
                    session_id TEXT REFERENCES sessions(id) ON DELETE SET NULL,
                    channel TEXT DEFAULT 'email',
                    direction TEXT DEFAULT 'outbound',
                    subject TEXT,
                    body TEXT,
                    status TEXT DEFAULT 'draft',
                    approved_at TEXT,
                    sent_at TEXT,
                    created_at TEXT NOT NULL
                );
                """
            )
            row = conn.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()
            if not row:
                conn.execute(
                    "INSERT INTO meta(key, value) VALUES ('schema_version', ?)",
                    (str(SCHEMA_VERSION),),
                )
                self._seed(conn)

    def _seed(self, conn: sqlite3.Connection) -> None:
        now = _utcnow()
        rooms = [
            ("room_a", "Control Room A", 75.0, 500.0),
            ("room_b", "Live Room", 50.0, 350.0),
            ("room_edit", "Edit Suite", 40.0, 250.0),
        ]
        for rid, name, hourly, day in rooms:
            conn.execute(
                "INSERT OR IGNORE INTO rooms(id,name,hourly_rate,day_rate,active,notes) VALUES (?,?,?,?,1,?)",
                (rid, name, hourly, day, "Seeded default room"),
            )
        conn.execute(
            """INSERT OR IGNORE INTO team_members
               (id,name,role,email,hourly_rate,active,created_at,updated_at)
               VALUES (?,?,?,?,?,1,?,?)""",
            ("tm_owner", "Studio Owner", "producer", "", 75.0, now, now),
        )
        defaults = [
            ("Strings — Electric", "consumable", 8.0, 15.0),
            ("SD Card 128GB", "media", 12.0, 25.0),
            ("XLR Cable 20ft", "cable", 8.0, 18.0),
            ("Drum Head — Snare", "drum_head", 18.0, 35.0),
        ]
        for name, cat, cost, price in defaults:
            conn.execute(
                """INSERT INTO inventory_items
                   (id,name,category,unit,unit_cost,unit_price,qty_on_hand,is_common,is_studio_stock,created_at,updated_at)
                   VALUES (?,?,?,?,?,?,?,?,1,?,?)""",
                (_id("inv_"), name, cat, "each", cost, price, 5, 1, now, now),
            )
        conn.execute(
            """INSERT INTO compliance_items
               (id,title,category,due_at,status,notes,created_at,updated_at)
               VALUES (?,?,?,?,?,?,?,?)""",
            (
                _id("cmp_"),
                "Studio liability insurance renewal",
                "insurance",
                (datetime.now(timezone.utc) + timedelta(days=90)).strftime("%Y-%m-%d"),
                "open",
                "Adapted from Service Department compliance reminders",
                now,
                now,
            ),
        )

    # ------------------------------------------------------------------
    # Stats / dashboard
    # ------------------------------------------------------------------

    def status(self) -> dict:
        with self._connect() as conn:
            def count(table: str, where: str = "1=1") -> int:
                return conn.execute(f"SELECT COUNT(*) AS c FROM {table} WHERE {where}").fetchone()["c"]

            return {
                "module": "studio-service",
                "source": "Adapted from athompson36/service-department",
                "philosophy": "AI proposes → human approves",
                "clients": count("clients"),
                "sessions": count("sessions"),
                "sessions_open": count("sessions", "status NOT IN ('paid','cancelled')"),
                "quotes_draft": count("quotes", "status='draft'"),
                "invoices_open": count("invoices", "status IN ('draft','sent','approved')"),
                "inventory_items": count("inventory_items"),
                "team_members": count("team_members", "active=1"),
                "vendors": count("vendors"),
                "compliance_open": count("compliance_items", "status='open'"),
                "comms_draft": count("communications", "status='draft'"),
                "rooms": count("rooms", "active=1"),
            }

    def list_table(self, table: str, limit: int = 100) -> list[dict]:
        allowed = {
            "clients", "billing_profiles", "team_members", "rooms", "sessions",
            "inventory_items", "vendors", "session_items", "quotes", "invoices",
            "payments", "time_entries", "compliance_items", "communications",
        }
        if table not in allowed:
            raise ValueError(f"Unknown table: {table}")
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM {table} ORDER BY rowid DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Clients
    # ------------------------------------------------------------------

    def create_client(self, name: str, phone: str = "", email: str = "", notes: str = "") -> dict:
        now = _utcnow()
        cid = _id("cli_")
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO clients(id,name,phone,email,notes,created_at,updated_at)
                   VALUES (?,?,?,?,?,?,?)""",
                (cid, name.strip(), phone, email, notes, now, now),
            )
            # Default billing profile = self
            bid = _id("bil_")
            conn.execute(
                """INSERT INTO billing_profiles
                   (id,client_id,label,billing_name,billing_email,billing_phone,is_default,created_at,updated_at)
                   VALUES (?,?,?,?,?,?,1,?,?)""",
                (bid, cid, "Primary", name.strip(), email, phone, now, now),
            )
            row = conn.execute("SELECT * FROM clients WHERE id=?", (cid,)).fetchone()
            return dict(row)

    # ------------------------------------------------------------------
    # Sessions (jobs → sessions)
    # ------------------------------------------------------------------

    def create_session(
        self,
        client_id: str,
        title: str,
        session_type: str = "tracking",
        room_id: Optional[str] = None,
        engineer_id: Optional[str] = None,
        scheduled_start: Optional[str] = None,
        scheduled_end: Optional[str] = None,
        notes: str = "",
        project_path: str = "",
    ) -> dict:
        now = _utcnow()
        sid = _id("ses_")
        # session number like 26-001
        with self._connect() as conn:
            year = datetime.now().strftime("%y")
            n = conn.execute("SELECT COUNT(*) AS c FROM sessions").fetchone()["c"] + 1
            number = f"{year}-{n:03d}"
            # default billing profile
            bp = conn.execute(
                "SELECT id FROM billing_profiles WHERE client_id=? AND is_default=1 LIMIT 1",
                (client_id,),
            ).fetchone()
            conn.execute(
                """INSERT INTO sessions
                   (id,session_number,client_id,billing_profile_id,title,session_type,status,
                    room_id,location,scheduled_start,scheduled_end,engineer_id,notes,project_path,
                    created_at,updated_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    sid, number, client_id, bp["id"] if bp else None, title.strip(),
                    session_type if session_type in SESSION_TYPES else "other",
                    "inquiry", room_id, None, scheduled_start, scheduled_end,
                    engineer_id, notes, project_path, now, now,
                ),
            )
            return dict(conn.execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone())

    def update_session_status(self, session_id: str, status: str) -> dict:
        if status not in SESSION_STATUSES:
            raise ValueError(f"Invalid status: {status}")
        with self._connect() as conn:
            conn.execute(
                "UPDATE sessions SET status=?, updated_at=? WHERE id=?",
                (status, _utcnow(), session_id),
            )
            row = conn.execute("SELECT * FROM sessions WHERE id=?", (session_id,)).fetchone()
            if not row:
                raise KeyError("Session not found")
            return dict(row)

    def add_session_item(
        self,
        session_id: str,
        description: str,
        quantity: float = 1,
        unit_price: float = 0,
        unit_cost: float = 0,
        inventory_id: Optional[str] = None,
        source: str = "STUDIO_STOCK",
    ) -> dict:
        now = _utcnow()
        iid = _id("sit_")
        with self._connect() as conn:
            if inventory_id:
                inv = conn.execute(
                    "SELECT * FROM inventory_items WHERE id=?", (inventory_id,)
                ).fetchone()
                if inv:
                    description = description or inv["name"]
                    unit_price = unit_price or inv["unit_price"]
                    unit_cost = unit_cost or inv["unit_cost"]
                    if source == "STUDIO_STOCK":
                        conn.execute(
                            "UPDATE inventory_items SET qty_on_hand=qty_on_hand-?, updated_at=? WHERE id=?",
                            (quantity, now, inventory_id),
                        )
            conn.execute(
                """INSERT INTO session_items
                   (id,session_id,inventory_id,description,quantity,unit_cost,unit_price,source,created_at)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (iid, session_id, inventory_id, description, quantity, unit_cost, unit_price, source, now),
            )
            return dict(conn.execute("SELECT * FROM session_items WHERE id=?", (iid,)).fetchone())

    # ------------------------------------------------------------------
    # Quotes & invoices (approve before send)
    # ------------------------------------------------------------------

    def create_quote_from_session(self, session_id: str) -> dict:
        now = _utcnow()
        with self._connect() as conn:
            ses = conn.execute("SELECT * FROM sessions WHERE id=?", (session_id,)).fetchone()
            if not ses:
                raise KeyError("Session not found")
            items = conn.execute(
                "SELECT * FROM session_items WHERE session_id=?", (session_id,)
            ).fetchall()
            line_items = []
            subtotal = 0.0
            for it in items:
                amt = float(it["quantity"]) * float(it["unit_price"] or 0)
                subtotal += amt
                line_items.append({
                    "description": it["description"],
                    "quantity": it["quantity"],
                    "unit_price": it["unit_price"],
                    "amount": amt,
                })
            # room day estimate if scheduled
            if ses["room_id"]:
                room = conn.execute("SELECT * FROM rooms WHERE id=?", (ses["room_id"],)).fetchone()
                if room and room["day_rate"]:
                    line_items.insert(0, {
                        "description": f"Room — {room['name']} (day rate)",
                        "quantity": 1,
                        "unit_price": room["day_rate"],
                        "amount": room["day_rate"],
                    })
                    subtotal += float(room["day_rate"])

            n = conn.execute("SELECT COUNT(*) AS c FROM quotes").fetchone()["c"] + 1
            qid = _id("quo_")
            qnum = f"Q{datetime.now().strftime('%y')}-{n:03d}"
            conn.execute(
                """INSERT INTO quotes
                   (id,quote_number,client_id,session_id,billing_profile_id,status,
                    line_items_json,subtotal,total,notes,created_at,updated_at)
                   VALUES (?,?,?,?,?,'draft',?,?,?,?,?,?)""",
                (
                    qid, qnum, ses["client_id"], session_id, ses["billing_profile_id"],
                    json.dumps(line_items), subtotal, subtotal,
                    "Draft — approve before sending to client", now, now,
                ),
            )
            conn.execute(
                "UPDATE sessions SET status='quoted', updated_at=? WHERE id=? AND status='inquiry'",
                (now, session_id),
            )
            return dict(conn.execute("SELECT * FROM quotes WHERE id=?", (qid,)).fetchone())

    def approve_quote(self, quote_id: str) -> dict:
        """Human approval gate — required before send."""
        now = _utcnow()
        with self._connect() as conn:
            conn.execute(
                "UPDATE quotes SET status='approved', approved_at=?, updated_at=? WHERE id=? AND status='draft'",
                (now, now, quote_id),
            )
            row = conn.execute("SELECT * FROM quotes WHERE id=?", (quote_id,)).fetchone()
            if not row:
                raise KeyError("Quote not found")
            return dict(row)

    def create_invoice_from_session(self, session_id: str) -> dict:
        now = _utcnow()
        with self._connect() as conn:
            ses = conn.execute("SELECT * FROM sessions WHERE id=?", (session_id,)).fetchone()
            if not ses:
                raise KeyError("Session not found")
            items = conn.execute(
                "SELECT * FROM session_items WHERE session_id=?", (session_id,)
            ).fetchall()
            times = conn.execute(
                "SELECT * FROM time_entries WHERE session_id=? AND billable=1", (session_id,)
            ).fetchall()
            line_items = []
            subtotal = 0.0
            for it in items:
                amt = float(it["quantity"]) * float(it["unit_price"] or 0)
                subtotal += amt
                line_items.append({
                    "description": it["description"],
                    "quantity": it["quantity"],
                    "unit_price": it["unit_price"],
                    "amount": amt,
                })
            for te in times:
                amt = float(te["hours"]) * float(te["hourly_rate"] or 0)
                subtotal += amt
                line_items.append({
                    "description": f"Engineering time ({te['hours']}h)",
                    "quantity": te["hours"],
                    "unit_price": te["hourly_rate"],
                    "amount": amt,
                })
            n = conn.execute("SELECT COUNT(*) AS c FROM invoices").fetchone()["c"] + 1
            iid = _id("invc_")
            inum = f"INV{datetime.now().strftime('%y')}-{n:03d}"
            due = (datetime.now(timezone.utc) + timedelta(days=14)).strftime("%Y-%m-%d")
            conn.execute(
                """INSERT INTO invoices
                   (id,invoice_number,client_id,session_id,billing_profile_id,status,
                    line_items_json,subtotal,total,amount_paid,notes,due_at,created_at,updated_at)
                   VALUES (?,?,?,?,?,'draft',?,?,?,0,?,?,?,?)""",
                (
                    iid, inum, ses["client_id"], session_id, ses["billing_profile_id"],
                    json.dumps(line_items), subtotal, subtotal,
                    "Draft — approve before sending", due, now, now,
                ),
            )
            conn.execute(
                "UPDATE sessions SET status='invoiced', updated_at=? WHERE id=?",
                (now, session_id),
            )
            return dict(conn.execute("SELECT * FROM invoices WHERE id=?", (iid,)).fetchone())

    def approve_invoice(self, invoice_id: str) -> dict:
        now = _utcnow()
        with self._connect() as conn:
            conn.execute(
                "UPDATE invoices SET status='approved', approved_at=?, updated_at=? WHERE id=? AND status='draft'",
                (now, now, invoice_id),
            )
            row = conn.execute("SELECT * FROM invoices WHERE id=?", (invoice_id,)).fetchone()
            if not row:
                raise KeyError("Invoice not found")
            return dict(row)

    def record_payment(self, invoice_id: str, amount: float, method: str = "transfer") -> dict:
        now = _utcnow()
        with self._connect() as conn:
            inv = conn.execute("SELECT * FROM invoices WHERE id=?", (invoice_id,)).fetchone()
            if not inv:
                raise KeyError("Invoice not found")
            pid = _id("pay_")
            conn.execute(
                """INSERT INTO payments
                   (id,invoice_id,client_id,direction,amount,method,status,paid_at,created_at)
                   VALUES (?,?,?,'inbound',?,?, 'recorded',?,?)""",
                (pid, invoice_id, inv["client_id"], amount, method, now, now),
            )
            paid = float(inv["amount_paid"] or 0) + amount
            status = "paid" if paid >= float(inv["total"] or 0) else inv["status"]
            conn.execute(
                "UPDATE invoices SET amount_paid=?, status=?, updated_at=? WHERE id=?",
                (paid, status, now, invoice_id),
            )
            if status == "paid" and inv["session_id"]:
                conn.execute(
                    "UPDATE sessions SET status='paid', updated_at=? WHERE id=?",
                    (now, inv["session_id"]),
                )
            return dict(conn.execute("SELECT * FROM payments WHERE id=?", (pid,)).fetchone())

    # ------------------------------------------------------------------
    # Time / team
    # ------------------------------------------------------------------

    def add_time_entry(
        self,
        team_member_id: str,
        hours: float,
        session_id: Optional[str] = None,
        billable: bool = True,
        notes: str = "",
    ) -> dict:
        now = _utcnow()
        with self._connect() as conn:
            tm = conn.execute(
                "SELECT * FROM team_members WHERE id=?", (team_member_id,)
            ).fetchone()
            if not tm:
                raise KeyError("Team member not found")
            tid = _id("tim_")
            conn.execute(
                """INSERT INTO time_entries
                   (id,session_id,team_member_id,hours,billable,hourly_rate,notes,created_at)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (
                    tid, session_id, team_member_id, hours, 1 if billable else 0,
                    tm["hourly_rate"], notes, now,
                ),
            )
            return dict(conn.execute("SELECT * FROM time_entries WHERE id=?", (tid,)).fetchone())

    # ------------------------------------------------------------------
    # Communications (draft only until approved)
    # ------------------------------------------------------------------

    def draft_communication(
        self,
        subject: str,
        body: str,
        client_id: Optional[str] = None,
        session_id: Optional[str] = None,
        channel: str = "email",
    ) -> dict:
        now = _utcnow()
        cid = _id("msg_")
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO communications
                   (id,client_id,session_id,channel,direction,subject,body,status,created_at)
                   VALUES (?,?,?,?, 'outbound', ?, ?, 'draft', ?)""",
                (cid, client_id, session_id, channel, subject, body, now),
            )
            return dict(conn.execute("SELECT * FROM communications WHERE id=?", (cid,)).fetchone())

    def approve_communication(self, comm_id: str) -> dict:
        now = _utcnow()
        with self._connect() as conn:
            conn.execute(
                "UPDATE communications SET status='approved', approved_at=? WHERE id=? AND status='draft'",
                (now, comm_id),
            )
            row = conn.execute("SELECT * FROM communications WHERE id=?", (comm_id,)).fetchone()
            if not row:
                raise KeyError("Communication not found")
            return dict(row)


class StudioServiceManager:
    """High-level facade used by the FS-OS dashboard."""

    def __init__(self, store: Optional[StudioServiceStore] = None):
        self.store = store or StudioServiceStore()

    def dashboard(self) -> dict:
        status = self.store.status()
        sessions = self.store.list_table("sessions", 8)
        quotes = [q for q in self.store.list_table("quotes", 20) if q["status"] == "draft"]
        invoices = [
            i for i in self.store.list_table("invoices", 20)
            if i["status"] in ("draft", "approved", "sent")
        ]
        compliance = [c for c in self.store.list_table("compliance_items", 20) if c["status"] == "open"]
        return {
            **status,
            "recent_sessions": sessions,
            "pending_quote_approvals": quotes[:5],
            "open_invoices": invoices[:5],
            "compliance_due": compliance[:5],
            "domain_map": "Cursor Docs/context/studio-service-department-context.md",
        }

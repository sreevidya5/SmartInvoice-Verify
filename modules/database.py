
import sqlite3
import json
from pathlib import Path

DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "database"
    / "smartinvoice.sqlite3"
)


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        DB_PATH,
        timeout=30
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db():
    with connect() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT,
                vendor TEXT,
                invoice_number TEXT,
                invoice_date TEXT,
                due_date TEXT,
                total_amount REAL,
                currency TEXT,
                risk_level TEXT,
                decision TEXT DEFAULT 'Pending review',
                issues TEXT,
                extracted_json TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                action TEXT NOT NULL,
                invoice_id INTEGER,
                details TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Safe schema migration for existing installations.
        existing_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(invoices)"
            ).fetchall()
        }

        additions = {
            "reviewer": "TEXT",
            "reviewed_at": "TEXT",
            "updated_at": "TEXT",
            "subtotal": "REAL",
            "tax": "REAL",
            "po_number": "TEXT"
        }

        for column, data_type in additions.items():
            if column not in existing_columns:
                connection.execute(
                    f"ALTER TABLE invoices ADD COLUMN {column} {data_type}"
                )


def prior_invoices():
    with connect() as connection:
        rows = connection.execute("""
            SELECT vendor, invoice_number FROM invoices
        """).fetchall()

        return [dict(row) for row in rows]


def find_duplicate(vendor, invoice_number):
    if not vendor or not invoice_number:
        return False

    with connect() as connection:
        row = connection.execute("""
            SELECT id FROM invoices
            WHERE LOWER(TRIM(vendor)) = LOWER(TRIM(?))
              AND LOWER(TRIM(invoice_number)) = LOWER(TRIM(?))
            LIMIT 1
        """, (
            str(vendor),
            str(invoice_number)
        )).fetchone()

        return row is not None


def save_invoice(
    filename,
    data,
    risk_level,
    issues="",
    decision="Pending review"
):
    if not isinstance(data, dict):
        raise TypeError("Invoice data must be a dictionary.")

    if isinstance(risk_level, dict):
        result = risk_level
        risk_value = result.get("risk_level", "Medium")
        issue_value = result.get("issues", [])
    else:
        risk_value = str(risk_level)
        issue_value = issues

    if isinstance(issue_value, list):
        issue_text = " | ".join(
            str(item) for item in issue_value
        )
    else:
        issue_text = str(issue_value or "")

    total = data.get("total")
    subtotal = data.get("subtotal")
    tax = data.get("tax")

    with connect() as connection:
        cursor = connection.execute("""
            INSERT INTO invoices (
                filename, vendor, invoice_number,
                invoice_date, due_date, total_amount,
                currency, risk_level, decision, issues,
                extracted_json, subtotal, tax, po_number
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            filename,
            data.get("vendor"),
            data.get("invoice_number"),
            data.get("invoice_date"),
            data.get("due_date"),
            total,
            data.get("currency"),
            risk_value,
            decision,
            issue_text,
            json.dumps(data, ensure_ascii=False, default=str),
            subtotal,
            tax,
            data.get("po_number")
        ))

        invoice_id = cursor.lastrowid

        connection.execute("""
            INSERT INTO audit_logs (
                action, invoice_id, details
            )
            VALUES (?, ?, ?)
        """, (
            "INVOICE_SAVED",
            invoice_id,
            "Invoice verification record created"
        ))

        return invoice_id


def history():
    with connect() as connection:
        rows = connection.execute("""
            SELECT * FROM invoices
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_history():
    return history()


def update_decision(
    invoice_id,
    decision,
    reviewer="Reviewer",
    details=""
):
    allowed = {
        "Approved",
        "Rejected",
        "Needs clarification",
        "Pending review"
    }

    if decision not in allowed:
        raise ValueError("Invalid review decision.")

    with connect() as connection:
        connection.execute("""
            UPDATE invoices
            SET decision = ?,
                reviewer = ?,
                reviewed_at = CURRENT_TIMESTAMP,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (
            decision,
            reviewer,
            invoice_id
        ))

        connection.execute("""
            INSERT INTO audit_logs (
                username, action, invoice_id, details
            )
            VALUES (?, ?, ?, ?)
        """, (
            reviewer,
            "REVIEW_DECISION",
            invoice_id,
            details or decision
        ))


def log_action(
    action,
    username=None,
    invoice_id=None,
    details=None
):
    with connect() as connection:
        connection.execute("""
            INSERT INTO audit_logs (
                username, action, invoice_id, details
            )
            VALUES (?, ?, ?, ?)
        """, (
            username,
            action,
            invoice_id,
            details
        ))


def get_audit_logs():
    with connect() as connection:
        rows = connection.execute("""
            SELECT * FROM audit_logs
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]

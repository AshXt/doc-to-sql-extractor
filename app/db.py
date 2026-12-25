import sqlite3
from pathlib import Path
from app.schemas import Invoice

DB_PATH = Path("invoices.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Lets us access columns by name like dict keys
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    """Creates the invoices and line_items tables if they don't exist yet."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_name TEXT NOT NULL,
                invoice_number TEXT NOT NULL,
                invoice_date TEXT NOT NULL,
                currency TEXT NOT NULL,
                subtotal REAL NOT NULL,
                tax_amount REAL NOT NULL,
                total_amount REAL NOT NULL,
                is_valid INTEGER NOT NULL,
                validation_flags TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS line_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                description TEXT NOT NULL,
                quantity REAL NOT NULL,
                unit_price REAL NOT NULL,
                line_total REAL NOT NULL,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id) ON DELETE CASCADE
            )
        """)
        conn.commit()


def save_invoice(invoice: Invoice, flags: list[str]) -> int:
    """Saves an Invoice, its validation status, and its line items. Returns the new invoice_id."""
    init_db()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO invoices (
                vendor_name, invoice_number, invoice_date, currency,
                subtotal, tax_amount, total_amount, is_valid, validation_flags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                invoice.vendor_name,
                invoice.invoice_number,
                invoice.invoice_date,
                invoice.currency,
                invoice.subtotal,
                invoice.tax_amount,
                invoice.total_amount,
                1 if len(flags) == 0 else 0,
                " | ".join(flags) if flags else None,
            ),
        )
        invoice_id = cursor.lastrowid

        for item in invoice.line_items:
            conn.execute(
                """
                INSERT INTO line_items (invoice_id, description, quantity, unit_price, line_total)
                VALUES (?, ?, ?, ?, ?)
                """,
                (invoice_id, item.description, item.quantity, item.unit_price, item.line_total),
            )
        conn.commit()
        return invoice_id


def get_all_invoices() -> list[dict]:
    """Fetches all saved invoices along with their nested line items."""
    init_db()
    with get_connection() as conn:
        invoices = [dict(row) for row in conn.execute("SELECT * FROM invoices ORDER BY id DESC").fetchall()]
        for inv in invoices:
            items = conn.execute(
                "SELECT description, quantity, unit_price, line_total FROM line_items WHERE invoice_id = ?",
                (inv["id"],),
            ).fetchall()
            inv["line_items"] = [dict(item) for item in items]
        return invoices
import json
import uuid
import base64
import aiosqlite

DB_PATH = "vault.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
  id TEXT PRIMARY KEY,
  document_type TEXT NOT NULL,
  vendor_name TEXT NOT NULL,
  date TEXT,
  invoice_number TEXT,
  total REAL NOT NULL,
  currency TEXT NOT NULL DEFAULT 'INR',
  category TEXT NOT NULL DEFAULT 'Other',
  payment_method TEXT,
  tax REAL,
  line_items TEXT NOT NULL,
  raw_data TEXT NOT NULL,
  image_b64 TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(SCHEMA)
        await db.commit()


async def save_entry(data: dict, image_bytes: bytes) -> str:
    entry_id = str(uuid.uuid4())
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO entries (id, document_type, vendor_name, date, invoice_number, "
            "total, currency, category, payment_method, tax, line_items, raw_data, image_b64) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                entry_id,
                data.get("document_type", "receipt"),
                data.get("vendor_name", "Unknown"),
                data.get("date"),
                data.get("invoice_number"),
                float(data.get("total") or 0),
                data.get("currency", "INR"),
                data.get("category", "Other"),
                data.get("payment_method"),
                float(data.get("tax") or 0) or None,
                json.dumps(data.get("line_items", [])),
                json.dumps(data),
                base64.b64encode(image_bytes).decode(),
            ),
        )
        await db.commit()
    return entry_id


async def list_entries() -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT id, document_type, vendor_name, date, invoice_number, "
            "total, currency, category, payment_method, tax, line_items, created_at "
            "FROM entries ORDER BY created_at DESC"
        )
        rows = await cursor.fetchall()
    return [{**dict(r), "line_items": json.loads(r["line_items"])} for r in rows]


async def get_entry(entry_id: str) -> dict | None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM entries WHERE id = ?", (entry_id,))
        row = await cursor.fetchone()
    if not row:
        return None
    d = dict(row)
    d["line_items"] = json.loads(d["line_items"])
    d["raw_data"] = json.loads(d["raw_data"])
    return d


async def get_summary() -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT category, SUM(total) as total, COUNT(*) as count FROM entries GROUP BY category"
        )
        by_cat = await cursor.fetchall()
        cursor2 = await db.execute("SELECT SUM(total), COUNT(*) FROM entries")
        totals = await cursor2.fetchone()
    return {
        "total_spent": round(totals[0] or 0, 2),
        "total_entries": totals[1] or 0,
        "by_category": [{"category": r[0], "total": round(r[1], 2), "count": r[2]} for r in by_cat],
    }


async def delete_entry(entry_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
        await db.commit()

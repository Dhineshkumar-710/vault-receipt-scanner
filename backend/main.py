import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import io, csv, json

import db
from vision import extract_receipt, has_vision
import demo as demodata

DEMO_MODE = not has_vision()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.init_db()
    yield


app = FastAPI(title="Vault — Receipt & Invoice Scanner", lifespan=lifespan)
origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])


@app.get("/api/health")
async def health():
    return {"status": "ok", "demoMode": DEMO_MODE, "visionConfigured": has_vision()}


@app.post("/api/scan")
async def scan_receipt(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(400, "Image files only (JPEG, PNG, WebP)")
    image_bytes = await file.read()
    if DEMO_MODE:
        data = demodata.demo_extract(image_bytes)
    else:
        data = await extract_receipt(image_bytes, file.content_type)
    entry_id = await db.save_entry(data, image_bytes)
    return {"id": entry_id, **data, "demoMode": DEMO_MODE}


@app.get("/api/entries")
async def list_entries():
    entries = await db.list_entries()
    return {"entries": entries}


@app.get("/api/entries/{entry_id}")
async def get_entry(entry_id: str):
    entry = await db.get_entry(entry_id)
    if not entry:
        raise HTTPException(404, "Entry not found")
    return entry


@app.delete("/api/entries/{entry_id}")
async def delete_entry(entry_id: str):
    await db.delete_entry(entry_id)
    return {"success": True}


@app.get("/api/summary")
async def summary():
    return await db.get_summary()


@app.get("/api/export.csv")
async def export_csv():
    entries = await db.list_entries()
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=[
        "id", "date", "vendor_name", "document_type", "category",
        "total", "currency", "tax", "payment_method", "invoice_number", "created_at"
    ])
    writer.writeheader()
    for e in entries:
        writer.writerow({k: e.get(k, "") for k in writer.fieldnames})
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=vault-ledger.csv"},
    )

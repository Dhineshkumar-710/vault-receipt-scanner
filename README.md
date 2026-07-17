# Vault — Receipt & Invoice Scanner → ERP Ledger

> Photograph a receipt or invoice. Groq vision reads it and extracts vendor, date, line items, GST, totals, and category — then logs it to a structured ledger you can filter, view, and export as CSV.

![Vault Screenshot](screenshots/vault-screenshot.png)

## What it does

Every small business in India accumulates paper receipts, printed invoices, electricity bills, and purchase orders. Vault turns a phone photo into a structured ledger entry in seconds — no manual data entry. The extracted data includes line items with quantities and unit prices, GST breakdown, payment method, and automatic expense categorisation.

Built specifically with an Indian SME context in mind: ₹ currency, GST extraction, TNEB bills, Reliance/supplier invoices, and UPI payment detection all appear in the demo data.

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| Vision extraction | Groq (`llama-3.2-11b-vision-preview`) | Free tier; strong at reading structured document layouts |
| Storage | SQLite with aiosqlite | Single-file, zero-config ledger |
| Export | CSV via FastAPI StreamingResponse | Direct download, importable into Excel / Tally |
| Backend | FastAPI (Python) | |
| Frontend | Next.js 14 + TypeScript + Tailwind | Scan button, line-item detail view, ledger table |

## Demo mode

Runs without any API keys — uses realistic Indian receipt/invoice fixture data (PP resin supplier invoice, hotel meal receipt, TNEB electricity bill). Add `GROQ_API_KEY` to enable real vision extraction.

## Quick start

```bash
# Backend
cd backend
pip install -r requirements.txt
cp .env.example .env        # add GROQ_API_KEY (free)
uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

## What gets extracted

```json
{
  "document_type": "invoice",
  "vendor_name": "Reliance Industries Ltd",
  "date": "2024-10-15",
  "invoice_number": "INV-2024-00847",
  "line_items": [
    {"description": "PP Homopolymer AM650N (25kg bag)", "quantity": 40, "unit_price": 98.50, "total": 3940.00}
  ],
  "subtotal": 6040.00,
  "tax": 1087.20,
  "tax_rate": "GST 18%",
  "total": 7127.20,
  "currency": "INR",
  "payment_method": "NEFT",
  "category": "Office"
}
```

## API endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/api/scan` | POST | Upload receipt image → extract + save |
| `/api/entries` | GET | List all ledger entries |
| `/api/entries/{id}` | GET | Full detail for one entry |
| `/api/entries/{id}` | DELETE | Remove an entry |
| `/api/summary` | GET | Total spend + breakdown by category |
| `/api/export.csv` | GET | Download full ledger as CSV |

## Project structure

```
backend/
  main.py    FastAPI: scan, ledger, export endpoints
  vision.py  Groq vision receipt extraction + JSON parsing
  db.py      SQLite ledger: save, list, summarise, export
  demo.py    Realistic Indian receipt/invoice fixture data
frontend/
  app/page.tsx  Scan button, stat cards, detail panel, ledger table
```

## License
MIT

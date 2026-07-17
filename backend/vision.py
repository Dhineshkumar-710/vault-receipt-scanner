"""
Groq vision extracts structured financial data from receipt/invoice images.
Model: llama-3.2-11b-vision-preview (free tier).
"""
import os
import json
import re
import base64
from groq import AsyncGroq

MODEL = "llama-3.2-11b-vision-preview"
_client: AsyncGroq | None = None


def has_vision() -> bool:
    return bool(os.getenv("GROQ_API_KEY"))


def _get_client() -> AsyncGroq:
    global _client
    if not _client:
        _client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))
    return _client


RECEIPT_PROMPT = """Extract all data from this receipt or invoice image.
Respond ONLY with a valid JSON object (no markdown, no extra text):
{
  "document_type": "receipt" or "invoice" or "bill",
  "vendor_name": "<business name>",
  "vendor_address": "<address or null>",
  "date": "<date in YYYY-MM-DD format or null>",
  "invoice_number": "<invoice/receipt number or null>",
  "line_items": [
    {"description": "<item>", "quantity": <number or 1>, "unit_price": <number>, "total": <number>}
  ],
  "subtotal": <number or null>,
  "tax": <number or null>,
  "tax_rate": "<e.g. GST 18% or null>",
  "discount": <number or null>,
  "total": <number>,
  "currency": "<INR or USD or etc>",
  "payment_method": "<Cash/UPI/Card/etc or null>",
  "category": "<Food/Travel/Office/Shopping/Utilities/Medical/Other>"
}"""


async def extract_receipt(image_bytes: bytes, mime_type: str = "image/jpeg") -> dict:
    b64 = base64.b64encode(image_bytes).decode()
    completion = await _get_client().chat.completions.create(
        model=MODEL,
        messages=[{
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{b64}"}},
                {"type": "text", "text": RECEIPT_PROMPT},
            ],
        }],
        max_tokens=800,
        temperature=0.1,
    )
    raw = completion.choices[0].message.content or "{}"
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    return {"document_type": "receipt", "vendor_name": "Unknown", "total": 0,
            "line_items": [], "currency": "INR", "category": "Other", "raw": raw}

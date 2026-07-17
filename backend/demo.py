"""Demo receipts representative of Tamil Nadu small business context."""
import random
from datetime import datetime, timedelta


def _random_date():
    d = datetime.now() - timedelta(days=random.randint(0, 90))
    return d.strftime("%Y-%m-%d")


DEMO_RECEIPTS = [
    {
        "document_type": "invoice",
        "vendor_name": "Reliance Industries Ltd",
        "vendor_address": "Trichy Road, Coimbatore - 641018",
        "date": None,
        "invoice_number": "INV-2024-00847",
        "line_items": [
            {"description": "PP Homopolymer AM650N (25 kg bag)", "quantity": 40, "unit_price": 98.50, "total": 3940.00},
            {"description": "PP Copolymer B650MN (25 kg bag)", "quantity": 20, "unit_price": 105.00, "total": 2100.00},
        ],
        "subtotal": 6040.00, "tax": 1087.20, "tax_rate": "GST 18%",
        "discount": None, "total": 7127.20,
        "currency": "INR", "payment_method": "NEFT", "category": "Office",
    },
    {
        "document_type": "receipt",
        "vendor_name": "Sri Murugan Hotel",
        "vendor_address": "Anna Nagar, Madurai - 625020",
        "date": None,
        "invoice_number": "R-5521",
        "line_items": [
            {"description": "Meals (Thali)", "quantity": 4, "unit_price": 120.00, "total": 480.00},
            {"description": "Filter Coffee", "quantity": 4, "unit_price": 30.00, "total": 120.00},
        ],
        "subtotal": 600.00, "tax": None, "tax_rate": None,
        "discount": None, "total": 600.00,
        "currency": "INR", "payment_method": "UPI", "category": "Food",
    },
    {
        "document_type": "bill",
        "vendor_name": "TNEB - Tamil Nadu Electricity Board",
        "vendor_address": "Madurai South Division",
        "date": None,
        "invoice_number": "EB-20240930-00341",
        "line_items": [
            {"description": "Units consumed (0-100 units @ ₹1.50)", "quantity": 100, "unit_price": 1.50, "total": 150.00},
            {"description": "Units consumed (101-500 units @ ₹3.00)", "quantity": 280, "unit_price": 3.00, "total": 840.00},
            {"description": "Fixed charges", "quantity": 1, "unit_price": 50.00, "total": 50.00},
        ],
        "subtotal": 1040.00, "tax": None, "tax_rate": None,
        "discount": None, "total": 1040.00,
        "currency": "INR", "payment_method": "Online", "category": "Utilities",
    },
]


def demo_extract(_image_bytes: bytes) -> dict:
    receipt = random.choice(DEMO_RECEIPTS).copy()
    receipt["date"] = _random_date()
    return receipt

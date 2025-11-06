# app/analyzer.py
import pytesseract
import re
from PIL import Image
import io
from .models import InvoiceResponse, LineItem

def extract_text_from_image(image_bytes: bytes) -> str:
    """Uses Tesseract to OCR an image from bytes."""
    try:
        image = Image.open(io.BytesIO(image_bytes))
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        print(f"Error during OCR: {e}")
        return ""

def parse_invoice_text(text: str) -> dict:
    """
    Parses raw text to extract invoice fields using regex.
    This is highly dependent on the invoice format and needs
    to be tuned based on your sample invoices.
    """
    
    # --- This is the most fragile part ---
    # You will need to write and test many regex patterns.
    # These are basic, non-universal examples.
    
    vendor_match = re.search(r"^(.*?)\n", text) # Example: assumes vendor is on the first line
    inv_num_match = re.search(r"Invoice Number:\s*([A-Z0-9-]+)", text, re.IGNORECASE)
    date_match = re.search(r"Invoice Date:\s*(\d{2}/\d{2}/\d{4})", text, re.IGNORECASE)
    total_match = re.search(r"Total Due:\s*\$?([\d,]+\.\d{2})", text, re.IGNORECASE)
    tax_match = re.search(r"Tax \(\d+%\):\s*\$?([\d,]+\.\d{2})", text, re.IGNORECASE)

    # Simple function to clean and convert currency
    def clean_currency(value_str):
        if value_str:
            return float(value_str.replace(",", "").replace("$", ""))
        return None

    # --- Parsing Line Items is Very Hard ---
    # This requires a more robust table-detection approach.
    # For a simple regex, you might look for lines with a qty and two amounts.
    # Example: (description) (qty) (unit_price) (amount)
    line_items = []
    # A very basic regex to find line items (e.g., "Item Name 2 10.00 20.00")
    line_item_pattern = re.compile(r"(.+?)\s+(\d+)\s+([\d\.]+)\s+([\d\.]+)", re.MULTILINE)
    
    for match in line_item_pattern.finditer(text):
        desc, qty, unit_price, amount = match.groups()
        # Filter out lines that are probably not line items (like the total)
        if "total" not in desc.lower() and "subtotal" not in desc.lower():
             line_items.append(LineItem(
                description=desc.strip(),
                quantity=int(qty),
                unit_price=float(unit_price),
                amount=float(amount)
             ))

    # Build the data dictionary
    data = {
        "vendor": vendor_match.group(1).strip() if vendor_match else None,
        "invoice_number": inv_num_match.group(1) if inv_num_match else None,
        "invoice_date": date_match.group(1) if date_match else None,
        "total": clean_currency(total_match.group(1) if total_match else None),
        "tax": clean_currency(tax_match.group(1) if tax_match else None),
        "line_items": line_items,
        # Subtotal would likely be calculated or parsed
    }
    
    # Calculate subtotal if not found
    if not data["subtotal"] and data["total"] and data["tax"]:
        data["subtotal"] = data["total"] - data["tax"]
    
    return data
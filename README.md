# AI Agent: Invoice Image Analyzer

This project is a FastAPI-based AI agent that analyzes an uploaded invoice image, uses OCR (Tesseract) to extract text, parses key fields, and returns a structured JSON output.

The application is containerized with Docker and deployed on Render.

**Deployed Link:** `[Your Render App URL]`

---

## 🏛️ Architecture

The service works as follows:
1.  A user POSTs an image to the `/analyze` endpoint.
2.  FastAPI receives the image.
3.  Tesseract OCR engine extracts raw text from the image.
4.  A Python parsing function with regex extracts key-value pairs (vendor, total, etc.) and line items.
5.  Pydantic models validate the extracted data.
6.  A structured JSON response is returned.

---

## 🚀 Usage

### Local Setup & Running (with Docker)

1.  **Prerequisites:** Docker and Docker Compose must be installed.
2.  **Clone the repository:**
    ```bash
    git clone [Your-Repo-URL]
    cd invoice-analyzer
    ```
3.  **Build and run the container:**
    ```bash
    docker compose up --build
    ```
    The API will be running at `http://localhost:8000`.

### API Endpoint

#### `POST /analyze`

Analyzes an invoice image.

**cURL Example:**
```bash
curl -X 'POST' \
  'http://localhost:8000/analyze' \
  -H 'accept: application/json' \
  -H 'Content-Type: multipart/form-data' \
  -F 'file=@/path/to/your/invoice.png'
```

**Expected JSON Output:**
```json
{
  "vendor": "TechCorp Ltd.",
  "invoice_number": "INV-2024-001",
  "invoice_date": "01/01/2024",
  "currency": "USD",
  "subtotal": 1400.0,
  "tax": 100.0,
  "total": 1500.0,
  "line_items": [
    {
      "description": "Cloud Hosting",
      "quantity": 2,
      "unit_price": 500.0,
      "amount": 1000.0
    },
    {
      "description": "SSL Certificate",
      "quantity": 1,
      "unit_price": 400.0,
      "amount": 400.0
    }
  ]
}
```
---

## 🧪 Testing

This project uses `pytest`.

1.  Ensure you have the development dependencies installed:
    ```bash
    pip install -r requirements.txt
    ```
2.  Run the tests from the root directory:
    ```bash
    pytest
    ```
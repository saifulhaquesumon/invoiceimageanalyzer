# tests/test_api.py
from fastapi.testclient import TestClient
from pathlib import Path
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import app

client = TestClient(app)

# Path to your sample invoices
SAMPLE_INVOICE_DIR = Path(__file__).parent / "sample_invoices"

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "Invoice Analyzer is running."}

def test_analyze_sample_1():
    """Test with a clear, digital invoice."""
    file_path = SAMPLE_INVOICE_DIR / "sample_1.png"
    
    with open(file_path, "rb") as f:
        response = client.post("/analyze", files={"file": (file_path.name, f, "image/png")})
    
    assert response.status_code == 200
    data = response.json()
    
    # Assertions based on your known sample_1.png data
    assert data["vendor"] == "TechCorp Ltd."
    assert data["invoice_number"] == "INV-2024-001"
    assert data["total"] == 1500.0
    assert len(data["line_items"]) >= 1
    assert data["line_items"][0]["description"] == "Cloud Hosting"

def test_analyze_scanned_invoice():
    """Test with a scanned (photo) invoice."""
    file_path = SAMPLE_INVOICE_DIR / "sample_2.jpg" # A photo
    
    with open(file_path, "rb") as f:
        response = client.post("/analyze", files={"file": (file_path.name, f, "image/jpeg")})
    
    assert response.status_code == 200
    data = response.json()
    # Scanned invoices are harder, so results might be less perfect
    assert data["vendor"] is not None 
    assert data["total"] is not None

def test_invalid_file_type():
    """Test uploading a non-image file."""
    file_path = SAMPLE_INVOICE_DIR / "not_an_image.txt"
    # Create a dummy txt file if it doesn't exist
    if not file_path.exists():
        with open(file_path, "w") as f:
            f.write("this is a test")

    with open(file_path, "rb") as f:
        response = client.post("/analyze", files={"file": (file_path.name, f, "text/plain")})
        
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]
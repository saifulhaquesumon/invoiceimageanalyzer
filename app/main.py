# app/main.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from .models import InvoiceResponse
from .analyzer import extract_text_from_image, parse_invoice_text

app = FastAPI(
    title="Invoice Image Analyzer",
    description="Analyzes an uploaded invoice image and returns structured JSON.",
)

@app.get("/", tags=["Health Check"])
async def root():
    return {"status": "ok", "message": "Invoice Analyzer is running."}

@app.post("/analyze", 
          response_model=InvoiceResponse, 
          summary="Analyze Invoice Image",
          tags=["Analyzer"])
async def analyze_invoice(file: UploadFile = File(...)):
    """
    Accepts an invoice image (PNG, JPG) and returns extracted
    structured data in JSON format.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload an image.")

    try:
        # Read image contents
        image_bytes = await file.read()
        
        # 1. Extract text using OCR
        raw_text = extract_text_from_image(image_bytes)
        
        if not raw_text:
            raise HTTPException(status_code=500, detail="OCR processing failed or no text found.")
            
        # 2. Parse text to structured data
        parsed_data = parse_invoice_text(raw_text)
        
        # 3. Validate and return
        # The Pydantic model will automatically validate the dict
        return InvoiceResponse(**parsed_data)

    except Exception as e:
        # Log the error
        print(f"Error in /analyze: {e}")
        raise HTTPException(status_code=500, detail=f"An internal error occurred: {str(e)}")
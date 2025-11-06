# Start from a slim Python base image
FROM python:3.10-slim

# Set the working directory
WORKDIR /app

# 1. Install OS-level dependencies
# This is CRITICAL: We need to install the Tesseract OCR engine
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

# 2. Copy and install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 3. Copy the rest of the application code
COPY ./app /app/app

# 4. Expose the port the app runs on
EXPOSE 8000

# 5. Define the command to run the app
# Use 0.0.0.0 to be accessible outside the container
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
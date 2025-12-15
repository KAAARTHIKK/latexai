# Use a lightweight Python base
FROM python:3.9-slim

# Install system dependencies and Tectonic
# We install curl to download tectonic, and libssl/openssl for its dependencies
RUN apt-get update && apt-get install -y curl libssl-dev openssl && \
    curl --proto '=https' --tlsv1.2 -fsSL https://drop-sh.fullyjustified.net |sh && \
    mv tectonic /usr/local/bin/ && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Run the application
# Host 0.0.0.0 is crucial for Docker/HF Spaces
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
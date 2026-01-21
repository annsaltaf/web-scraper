# Lightweight container using official Playwright Python image (includes browsers)
FROM mcr.microsoft.com/playwright/python:v1.55.0-jammy

WORKDIR /app

# System env for Flask host binding
ENV HOST=0.0.0.0
ENV PORT=8000

# Install Python deps first for layer caching
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy app source
COPY . .

# Expose web port
EXPOSE 8000

# Run the app
CMD ["python", "app.py"]


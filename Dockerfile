# Use a slim, modern Python image
FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Install system dependencies required by OpenCV, Matplotlib, and PyVista
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first to leverage Docker cache
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Compile Flask-Babel translations
RUN pybabel compile -d translations

# Create non-root runtime user and writable runtime directories
RUN adduser --disabled-password --gecos "" appuser \
    && mkdir -p /app/uploads /app/output /app/logs \
    && chown -R appuser:appuser /app

USER appuser

# Expose port 5000 for the Flask app
EXPOSE 5000

# Set environment variables for production
ENV FLASK_ENV=production
ENV PYTHONUNBUFFERED=1

# Healthcheck against /health (respecting optional SCRIPT_NAME)
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import os, urllib.request; prefix = os.environ.get('SCRIPT_NAME', '').rstrip('/'); urllib.request.urlopen(f'http://127.0.0.1:5000{prefix}/health', timeout=4)" || exit 1

# Run the application with Gunicorn (single-threaded workers keep matplotlib rendering isolated)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--threads", "1", "--timeout", "120", "app:app"]

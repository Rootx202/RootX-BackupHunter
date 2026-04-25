FROM python:3.11-slim

LABEL maintainer="RootX <rootx@rootx.dev>"
LABEL description="RootX-BackupHunter - Advanced Backup File Discovery Tool"
LABEL version="1.0.0"

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Install the package
RUN pip install -e .

# Create directories for reports
RUN mkdir -p /app/reports /app/wordlists

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Default command
ENTRYPOINT ["backup-hunter"]
CMD ["--help"]

# MODEL FUSION v0.1 — Hardened Docker Container
FROM python:3.10-slim-bookworm

LABEL maintainer="Model Fusion Team"
LABEL version="0.1"
LABEL description="Tri-Engine Model Fusion Agent Harness Command Center v0.1"

# Prevent interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Install system dependencies, Node.js 20, git, and curl
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    ca-certificates \
    gnupg \
    && mkdir -p /etc/apt/keyrings \
    && curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg \
    && echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_20.x nodistro main" | tee /etc/apt/sources.list.d/nodesource.list \
    && apt-get update && apt-get install -y --no-install-recommends \
    nodejs \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install Vitest globally for automated Node.js unit & security runner
RUN npm install -g vitest

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application codebase
COPY . .

# Ensure required persistent directory paths exist
RUN mkdir -p docs/slices models .lancedb

# Expose Web Command Center REST API & Dashboard Port
EXPOSE 8000

ENV PORT=8000

# Health check probe
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:8000/api/status || exit 1

# Launch Web Command Center REST API Server
CMD ["python3", "master_harness.py", "--web", "--port", "8000"]

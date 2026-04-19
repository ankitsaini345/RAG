#!/bin/bash
# Production startup script

set -e

echo "Starting Enterprise RAG System..."

# Check for required environment variables
if [ -z "$OPENAI_API_KEY" ]; then
  echo "ERROR: OPENAI_API_KEY environment variable not set"
  exit 1
fi

echo "✅ Environment variables configured"

# Create necessary directories
echo "Creating directories..."
mkdir -p logs data/uploads chroma_db

# Initialize system
echo "Initializing system..."
python scripts/init_system.py

# Start application
echo "Starting FastAPI application..."
exec gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile - \
  --log-level info

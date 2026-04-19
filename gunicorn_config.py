"""
Production ASGI configuration with Gunicorn.
"""
import multiprocessing
import os

# Server socket configuration
bind = os.getenv("GUNICORN_BIND", "0.0.0.0:8000")
backlog = 2048
timeout = 60
keepalive = 5

# Worker processes
workers = os.getenv("GUNICORN_WORKERS", multiprocessing.cpu_count() * 2 + 1)
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 50

# Logging
accesslog = "-"
errorlog = "-"
loglevel = os.getenv("GUNICORN_LOG_LEVEL", "info")

# Process naming
proc_name = "rag-system"

# Server mechanics
daemon = False
pidfile = None
umask = 0
user = None
group = None

# SSL configuration (optional)
# keyfile = "/path/to/keyfile"
# certfile = "/path/to/certfile"
# ca_certs = "/path/to/ca_certs"

def on_starting(server):
    """Hook run on server startup."""
    print("🚀 Enterprise RAG System starting...")


def on_exit(server):
    """Hook run on server exit."""
    print("🛑 Enterprise RAG System stopped")


def worker_int(worker):
    """Hook run on worker interrupt."""
    print(f"🛑 Worker {worker.pid} interrupted")

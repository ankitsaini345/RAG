# Deployment Guide for Enterprise RAG System

## Local Development

### Prerequisites

- Python 3.11+
- Virtual environment (venv)
- OpenAI API key

### Steps

```bash
# 1. Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy and configure environment
cp .env.example .env
# Edit .env with your OpenAI API key

# 4. Initialize system
python scripts/init_system.py

# 5. Run development server
uvicorn app.main:app --reload

# 6. Access API
# Browser: http://localhost:8000/docs
# API: http://localhost:8000
```

## Docker Deployment

### Using Docker Compose (Recommended)

```bash
# 1. Configure environment
cp .env.example .env
# Edit .env with your OpenAI API key

# 2. Build and start services
docker-compose up -d

# 3. Check logs
docker-compose logs -f rag-backend

# 4. Test API
curl http://localhost:8000/health

# 5. Stop services
docker-compose down
```

### Using Docker Directly

```bash
# 1. Build image
docker build -t rag-system:latest .

# 2. Run container
docker run -d \
  --name rag-backend \
  -p 8000:8000 \
  -e OPENAI_API_KEY=sk-... \
  -e SECRET_KEY=your-secret-key \
  -v $(pwd)/chroma_db:/app/chroma_db \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  rag-system:latest

# 3. Check logs
docker logs -f rag-backend

# 4. Stop container
docker stop rag-backend
```

## Production Deployment

### Prerequisites

- Linux server (Ubuntu 20.04+ or equivalent)
- Python 3.11+
- PostgreSQL (optional, for future enhancements)
- Nginx or Apache (reverse proxy)
- SSL certificate (Let's Encrypt)

### Deployment Steps

#### 1. Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install -y python3.11 python3.11-venv python3-pip

# Install system dependencies
sudo apt install -y build-essential libpq-dev nginx supervisor

# Create application user
sudo useradd -m -s /bin/bash rag_user
sudo su - rag_user
```

#### 2. Application Setup

```bash
# Clone repository
git clone <repository-url>
cd RAG

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

# Copy configuration
cp .env.example .env
# Edit .env with production values
```

#### 3. Gunicorn Configuration

Create `/etc/supervisor/conf.d/rag-system.conf`:

```ini
[program:rag-system]
directory=/home/rag_user/RAG
command=/home/rag_user/RAG/venv/bin/gunicorn \
  -c gunicorn_config.py \
  app.main:app
user=rag_user
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/rag_user/RAG/logs/gunicorn.log
environment=PATH="/home/rag_user/RAG/venv/bin"
```

#### 4. Nginx Configuration

Create `/etc/nginx/sites-available/rag-system`:

```nginx
upstream rag_app {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name your-domain.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    # SSL configuration
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;

    # Logging
    access_log /var/log/nginx/rag-access.log;
    error_log /var/log/nginx/rag-error.log;

    # Proxy configuration
    location / {
        proxy_pass http://rag_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;

        # Buffering
        proxy_buffering on;
        proxy_buffer_size 4k;
        proxy_buffers 8 4k;
    }

    # Static files (if applicable)
    location /static/ {
        alias /home/rag_user/RAG/static/;
        expires 30d;
    }
}
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/rag-system /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 5. SSL Certificate (Let's Encrypt)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot certonly --nginx -d your-domain.com
```

#### 6. Start Services

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start rag-system
sudo supervisorctl status rag-system
```

#### 7. Monitoring

```bash
# View logs
sudo tail -f /home/rag_user/RAG/logs/rag_system.log
sudo tail -f /home/rag_user/RAG/logs/gunicorn.log

# Service status
sudo supervisorctl status

# System resources
htop
```

## Kubernetes Deployment

### Create Kubernetes manifests

`k8s/deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rag-system
spec:
  replicas: 3
  selector:
    matchLabels:
      app: rag-system
  template:
    metadata:
      labels:
        app: rag-system
    spec:
      containers:
        - name: rag-system
          image: your-registry/rag-system:latest
          ports:
            - containerPort: 8000
          env:
            - name: OPENAI_API_KEY
              valueFrom:
                secretKeyRef:
                  name: rag-secrets
                  key: openai-api-key
          resources:
            requests:
              memory: "512Mi"
              cpu: "250m"
            limits:
              memory: "1024Mi"
              cpu: "500m"
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 30
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 5
          volumeMounts:
            - name: chroma-volume
              mountPath: /app/chroma_db
      volumes:
        - name: chroma-volume
          persistentVolumeClaim:
            claimName: chroma-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: rag-system-service
spec:
  selector:
    app: rag-system
  ports:
    - protocol: TCP
      port: 80
      targetPort: 8000
  type: LoadBalancer
```

Deploy:

```bash
kubectl apply -f k8s/deployment.yaml
kubectl get services
```

## Monitoring & Logging

### Application Logs

- Location: `/var/log/rag_system.log` or `./logs/rag_system.log`
- Format: Structured with timestamps
- Rotation: 10MB per file, 5 backups

### System Monitoring

```bash
# Monitor resource usage
watch -n 1 'supervisorctl status && free -h && df -h'

# Monitor application metrics
curl http://localhost:8000/health/stats
```

### Log Aggregation (Optional)

- Consider using ELK (Elasticsearch, Logstash, Kibana)
- Or CloudWatch, DataDog, New Relic, etc.

## Scaling Considerations

### Vertical Scaling

- Increase server resources (CPU, RAM)
- Adjust Gunicorn workers: `workers = cpu_count * 2 + 1`

### Horizontal Scaling

- Deploy multiple instances behind load balancer
- Share data volume for chroma_db (NFS or cloud storage)
- Use centralized logging

### Performance Optimization

- Cache frequently asked questions
- Implement query rate limiting
- Use CDN for static content
- Optimize chunk size and embedding models

## Backup & Recovery

### Backup Strategy

```bash
# Backup vector database
tar -czf chroma_backup_$(date +%Y%m%d).tar.gz chroma_db/

# Backup uploaded PDFs
tar -czf data_backup_$(date +%Y%m%d).tar.gz data/

# Automated backup (cron)
0 2 * * * tar -czf /backups/rag_backup_$(date +\%Y\%m\%d).tar.gz /home/rag_user/RAG/chroma_db/ /home/rag_user/RAG/data/
```

### Recovery

```bash
tar -xzf chroma_backup_YYYYMMDD.tar.gz
supervisorctl restart rag-system
```

## Troubleshooting

### Issue: High Memory Usage

Solution: Reduce chunk size, limit concurrent workers

### Issue: Slow Queries

Solution: Verify chunk retrieval, check OpenAI API latency

### Issue: Connection Timeouts

Solution: Increase proxy_read_timeout, check network

## Performance Targets

- API Response Time: < 5 seconds
- Uptime: 99.9%
- Concurrent Users: 100+
- Document Ingestion: 50-100 docs/minute

---

For more information, see [README.md](../README.md)

# 📦 Deployment & Production Setup Guide

## Table of Contents
1. [Environment Configuration](#environment-configuration)
2. [Backend Deployment](#backend-deployment)
3. [Frontend Deployment](#frontend-deployment)
4. [Database Setup](#database-setup)
5. [Security Configuration](#security-configuration)
6. [Monitoring & Logging](#monitoring--logging)
7. [Scaling Considerations](#scaling-considerations)
8. [Troubleshooting](#troubleshooting)

---

## 🔧 Environment Configuration

### Backend Environment Variables

Create `.env` file in `backend/` directory:

```env
# Environment
ENVIRONMENT=production

# Database
MONGODB_CONNECTION_STRING=mongodb+srv://user:password@cluster.mongodb.net/traffic_analyzer?retryWrites=true&w=majority
DATABASE_NAME=traffic_analyzer

# Authentication
SECRET_KEY=your-super-secret-key-min-32-chars-random
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Security
CORS_ORIGINS=https://traffic-analyzer.example.com,https://app.traffic-analyzer.com
ALLOWED_HOSTS=traffic-analyzer.example.com,api.traffic-analyzer.com

# Rate Limiting
RATE_LIMIT_AUTH=5
RATE_LIMIT_EXPORT=10
RATE_LIMIT_GENERAL=60

# Logging
LOG_LEVEL=INFO
LOG_FILE=/var/log/traffic-analyzer/app.log

# WebSocket
WEBSOCKET_RECONNECT_TIMEOUT=5000
WEBSOCKET_PING_INTERVAL=30

# Admin
ADMIN_EMAIL=admin@traffic-analyzer.com
ADMIN_PASSWORD=<secure-password>

# Email (optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Frontend Environment Variables

Create `.env` file in `frontend/` directory:

```env
# API
VITE_API_URL=https://api.traffic-analyzer.com
VITE_API_PORT=443
VITE_API_PROTOCOL=https

# WebSocket
VITE_WS_URL=wss://api.traffic-analyzer.com
VITE_WS_PORT=443

# Features
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_EXPORT=true
VITE_ENABLE_ALERTS=true

# Environment
VITE_ENVIRONMENT=production
VITE_LOG_LEVEL=warn
```

---

## 🚀 Backend Deployment

### Option 1: Docker Deployment

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app/ ./app/
COPY tests/ ./tests/

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/api/health')"

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Create `backend/docker-compose.yml`:

```yaml
version: '3.8'

services:
  mongodb:
    image: mongo:6.0
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db
    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: password
    networks:
      - app_network

  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      MONGODB_CONNECTION_STRING: mongodb://admin:password@mongodb:27017/traffic_analyzer?authSource=admin
      ENVIRONMENT: production
    depends_on:
      - mongodb
    networks:
      - app_network
    restart: unless-stopped

volumes:
  mongo_data:

networks:
  app_network:
    driver: bridge
```

Deploy:

```bash
cd backend
docker-compose up -d

# Check logs
docker-compose logs -f backend

# Rebuild
docker-compose up --build -d
```

### Option 2: Traditional Server Deployment

1. **Install dependencies:**
```bash
cd /opt/traffic-analyzer/backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

2. **Setup systemd service** (`/etc/systemd/system/traffic-analyzer.service`):

```ini
[Unit]
Description=Traffic Analyzer Backend
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/opt/traffic-analyzer/backend
Environment="PATH=/opt/traffic-analyzer/backend/venv/bin"
ExecStart=/opt/traffic-analyzer/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

3. **Start service:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable traffic-analyzer
sudo systemctl start traffic-analyzer
sudo systemctl status traffic-analyzer
```

### Option 3: Cloud Deployment (Heroku)

1. **Create Procfile:**
```
web: uvicorn app.main:app --host=0.0.0.0 --port=${PORT:-8000}
```

2. **Create runtime.txt:**
```
python-3.11.8
```

3. **Deploy:**
```bash
heroku login
heroku create traffic-analyzer-api
heroku config:set ENVIRONMENT=production
heroku config:set MONGODB_CONNECTION_STRING=<your-atlas-connection>
git push heroku main
heroku logs -t
```

---

## 🎨 Frontend Deployment

### Option 1: Static Hosting (Vercel)

1. **Configure `frontend/vercel.json`:**

```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "env": {
    "VITE_API_URL": "@api_url",
    "VITE_WS_URL": "@ws_url"
  }
}
```

2. **Deploy:**
```bash
npm install -g vercel
vercel
```

### Option 2: AWS S3 + CloudFront

1. **Build application:**
```bash
npm run build
```

2. **Upload to S3:**
```bash
aws s3 sync dist/ s3://traffic-analyzer-frontend/

# Set S3 bucket as static website
aws s3 website s3://traffic-analyzer-frontend/ \
  --index-document index.html \
  --error-document index.html
```

3. **Configure CloudFront distribution** for HTTPS and caching

### Option 3: Docker + Nginx

Create `frontend/Dockerfile`:

```dockerfile
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:latest
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

Create `frontend/nginx.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    types {
        text/html html htm;
        text/css css;
        application/javascript js;
        image/png png;
        image/jpeg jpg jpeg;
    }

    gzip on;
    gzip_types text/css application/javascript;

    server {
        listen 80;
        server_name _;

        root /usr/share/nginx/html;
        index index.html;

        location / {
            try_files $uri $uri/ /index.html;
        }

        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
}
```

---

## 🗄️ Database Setup

### MongoDB Atlas (Cloud)

1. **Create cluster:**
   - Go to https://www.mongodb.com/cloud/atlas
   - Create organization and project
   - Build cluster (choose free tier or paid)

2. **Create database user:**
```
Username: traffic_analyzer
Password: <secure-password>
Permissions: Read/write to traffic_analyzer database
```

3. **Whitelist IP addresses:**
   - Add your server IP
   - Add 0.0.0.0/0 for development (NOT for production)

4. **Get connection string:**
```
mongodb+srv://traffic_analyzer:password@cluster.mongodb.net/traffic_analyzer?retryWrites=true&w=majority
```

### MongoDB Local Setup

```bash
# Mac
brew install mongodb-community
brew services start mongodb-community

# Ubuntu
sudo apt-get install -y mongodb
sudo systemctl start mongodb

# Windows
# Download from https://www.mongodb.com/try/download/community
# Run installer and select "Install MongoDB as a Service"

# Connect
mongosh
use traffic_analyzer
db.createUser({
  user: "traffic_analyzer",
  pwd: "secure-password",
  roles: ["readWrite"]
})
```

### Database Indexes

Create indexes for performance:

```bash
mongosh << EOF
use traffic_analyzer

// Create indexes
db.traffic_records.createIndex({ road_id: 1, timestamp: -1 })
db.traffic_records.createIndex({ timestamp: -1 })
db.users.createIndex({ email: 1 }, { unique: true })
db.roads.createIndex({ name: 1 }, { unique: true })

// Check indexes
db.traffic_records.getIndexes()
EOF
```

---

## 🔐 Security Configuration

### SSL/TLS Certificate

Using Let's Encrypt with Nginx:

```bash
# Install certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --nginx -d api.traffic-analyzer.com

# Setup auto-renewal
sudo certbot renew --dry-run
```

### Nginx Security Configuration

Create `nginx-security.conf`:

```nginx
# Security headers
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "geolocation=(), microphone=(), camera=()" always;

# HSTS (uncomment after testing)
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;

# SSL Configuration
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers HIGH:!aNULL:!MD5;
ssl_prefer_server_ciphers on;

# Rate limiting
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=60r/m;
limit_req zone=api_limit burst=100 nodelay;
```

### Firewall Rules

```bash
# UFW (Ubuntu)
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# AWS Security Groups
# Inbound:
#   - HTTP (80) from 0.0.0.0/0
#   - HTTPS (443) from 0.0.0.0/0
#   - SSH (22) from your IP
# Outbound:
#   - All traffic
```

---

## 📊 Monitoring & Logging

### Application Logging

Backend logging configuration:

```python
import logging
from logging.handlers import RotatingFileHandler

LOG_DIR = "/var/log/traffic-analyzer"
LOG_FILE = f"{LOG_DIR}/app.log"

# Create handler
handler = RotatingFileHandler(
    LOG_FILE,
    maxBytes=10485760,  # 10MB
    backupCount=10
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[handler]
)
```

### Health Checks

Backend health endpoint:

```python
@app.get("/api/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        # Check database
        await db.execute(text("ping"))
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow(),
            "database": "connected"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "timestamp": datetime.utcnow(),
            "error": str(e)
        }, 500
```

### Monitoring Tools

1. **Prometheus:**
```bash
# Add to backend
pip install prometheus-client

# Collect metrics
from prometheus_client import Counter, Histogram

request_count = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint'])
request_duration = Histogram('api_request_duration_seconds', 'API request duration')
```

2. **Grafana:**
   - Install from https://grafana.com
   - Connect Prometheus datasource
   - Build dashboards

3. **ELK Stack:**
   - Elasticsearch for log storage
   - Logstash for log processing
   - Kibana for visualization

---

## 📈 Scaling Considerations

### Horizontal Scaling

1. **Load Balancer Setup:**

```nginx
upstream backend {
    least_conn;
    server backend1.example.com:8000;
    server backend2.example.com:8000;
    server backend3.example.com:8000;
    keepalive 32;
}

server {
    listen 443 ssl http2;
    
    location /api {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Connection "";
    }
}
```

2. **Docker Swarm:**

```bash
docker swarm init
docker service create \
    --name traffic-analyzer \
    --replicas 3 \
    --publish 8000:8000 \
    traffic-analyzer:latest
```

3. **Kubernetes:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: traffic-analyzer
spec:
  replicas: 3
  selector:
    matchLabels:
      app: traffic-analyzer
  template:
    metadata:
      labels:
        app: traffic-analyzer
    spec:
      containers:
      - name: traffic-analyzer
        image: traffic-analyzer:latest
        ports:
        - containerPort: 8000
        env:
        - name: ENVIRONMENT
          value: "production"
        livenessProbe:
          httpGet:
            path: /api/health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
```

### Caching Strategy

1. **Redis Cache:**

```bash
# Install
docker run -d -p 6379:6379 redis:latest

# Configure backend
pip install redis
```

```python
from redis import Redis

redis = Redis(host='localhost', port=6379, decode_responses=True)

# Cache traffic data
def get_cached_traffic(road_id: str):
    cached = redis.get(f"traffic:{road_id}")
    if cached:
        return json.loads(cached)
    
    # Fetch from database
    data = fetch_from_db(road_id)
    redis.setex(f"traffic:{road_id}", 300, json.dumps(data))
    return data
```

2. **CDN for Frontend:**
   - Use CloudFront, Cloudflare, or BunnyCDN
   - Cache static assets (JS, CSS, images)
   - Set 1-year expiration for versioned files

### Database Optimization

1. **Connection Pooling:**

```python
from sqlalchemy.pool import QueuePool

engine = create_async_engine(
    "mongodb://...",
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40
)
```

2. **Query Optimization:**
   - Add database indexes
   - Use projection to return only needed fields
   - Implement pagination

3. **Replication:**
   - Setup MongoDB replica set for redundancy
   - Enable automatic failover

---

## 🔧 Troubleshooting

### Common Issues

#### Backend Not Starting
```bash
# Check for port conflicts
lsof -i :8000

# Check logs
docker-compose logs backend
tail -f /var/log/traffic-analyzer/app.log

# Verify MongoDB connection
mongosh "mongodb+srv://user:pass@cluster.mongodb.net/traffic_analyzer"
```

#### High Memory Usage
```bash
# Check processes
top -p $(pgrep -f uvicorn)

# Reduce worker threads
uvicorn app.main:app --workers 2 --worker-class uvicorn.workers.UvicornWorker
```

#### Slow API Responses
```bash
# Check database indexes
db.traffic_records.getIndexes()

# Monitor slow queries
db.setProfilingLevel(1, { slowms: 100 })
db.system.profile.find().pretty()

# Use query explain
db.traffic_records.find({road_id: "R1"}).explain("executionStats")
```

#### WebSocket Connection Issues
```bash
# Check WebSocket server
netstat -an | grep 8000

# Verify CORS headers
curl -i http://localhost:8000/api/health

# Check firewall
sudo ufw status
```

#### Frontend Build Issues
```bash
# Clear cache
rm -rf node_modules dist
npm install

# Check dependencies
npm audit

# Try rebuild
npm run build --verbose
```

---

## 📋 Pre-Launch Checklist

- [ ] Environment variables configured
- [ ] Database backup strategy in place
- [ ] SSL/TLS certificate installed
- [ ] Security headers verified
- [ ] Rate limiting tested
- [ ] Logging configured and rotating
- [ ] Health checks passing
- [ ] Load testing completed
- [ ] Monitoring dashboards setup
- [ ] Incident response plan documented
- [ ] Database indexes created
- [ ] CORS properly configured
- [ ] Admin user credentials setup
- [ ] Backup and restore tested
- [ ] Documentation reviewed

---

**Last Updated:** February 24, 2026
**Status:** ✅ Production Ready

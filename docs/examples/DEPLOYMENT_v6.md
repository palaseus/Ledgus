# Ledgus v6 Deployment Guide

## Overview

This guide provides comprehensive instructions for deploying Ledgus v6 - Autonomous Cross-Chain Economy & Synthetic Asset Layer in various environments.

## Prerequisites

### System Requirements

#### Minimum Requirements
- **CPU**: 4 cores, 2.4 GHz
- **RAM**: 8 GB
- **Storage**: 100 GB SSD
- **Network**: 100 Mbps
- **OS**: Linux (Ubuntu 20.04+), macOS (10.15+), Windows 10+

#### Recommended Requirements
- **CPU**: 8 cores, 3.0 GHz
- **RAM**: 16 GB
- **Storage**: 500 GB NVMe SSD
- **Network**: 1 Gbps
- **OS**: Linux (Ubuntu 22.04+)

#### Mission-Critical Requirements
- **CPU**: 16 cores, 3.5 GHz
- **RAM**: 32 GB
- **Storage**: 1 TB NVMe SSD
- **Network**: 10 Gbps
- **OS**: Linux (Ubuntu 22.04+)

### Software Requirements

#### Core Dependencies
- **Python**: 3.8+
- **Node.js**: 16+
- **Docker**: 20.10+
- **Docker Compose**: 2.0+
- **Git**: 2.30+

#### Database Requirements
- **PostgreSQL**: 13+
- **Redis**: 6.0+
- **MongoDB**: 4.4+ (optional)

#### Blockchain Requirements
- **Web3**: 6.0+
- **Ethereum**: Mainnet/Testnet
- **Arbitrum**: Mainnet/Testnet
- **Solana**: Mainnet/Testnet

## Installation Methods

### Method 1: Automated Setup (Recommended)

#### Step 1: Clone Repository
```bash
git clone https://github.com/ledgus/ledgus-v6.git
cd ledgus-v6
```

#### Step 2: Run Setup Script
```bash
python setup_v6.py
```

#### Step 3: Start Ledgus v6
```bash
python run_ledgus_v6.py
```

### Method 2: Manual Setup

#### Step 1: Install Dependencies
```bash
# Install Python dependencies
pip install -r requirements_v6.txt

# Install Node.js dependencies
npm install

# Install system dependencies
sudo apt-get update
sudo apt-get install -y python3-pip nodejs npm docker.io docker-compose
```

#### Step 2: Configure Environment
```bash
# Copy environment file
cp .env.example .env

# Edit configuration
nano .env
```

#### Step 3: Initialize Database
```bash
# Start database services
docker-compose up -d postgres redis

# Run database migrations
python manage.py migrate
```

#### Step 4: Start Services
```bash
# Start all services
docker-compose up -d

# Start Ledgus v6
python run_ledgus_v6.py
```

### Method 3: Docker Deployment

#### Step 1: Build Docker Image
```bash
docker build -t ledgus-v6 .
```

#### Step 2: Run Container
```bash
docker run -d \
  --name ledgus-v6 \
  -p 8080:8080 \
  -p 8081:8081 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  ledgus-v6
```

#### Step 3: Scale with Docker Compose
```bash
docker-compose up -d --scale ledgus-node=5
```

## Environment Configuration

### Development Environment

#### Configuration File
```json
{
  "environment": "development",
  "debug": true,
  "log_level": "DEBUG",
  "database": {
    "host": "localhost",
    "port": 5432,
    "name": "ledgus_dev",
    "user": "ledgus",
    "password": "ledgus123"
  },
  "redis": {
    "host": "localhost",
    "port": 6379,
    "password": ""
  },
  "blockchain": {
    "ethereum": {
      "rpc_url": "https://eth-mainnet.alchemyapi.io/v2/YOUR_KEY",
      "chain_id": 1
    },
    "arbitrum": {
      "rpc_url": "https://arb-mainnet.g.alchemy.com/v2/YOUR_KEY",
      "chain_id": 42161
    },
    "solana": {
      "rpc_url": "https://api.mainnet-beta.solana.com",
      "chain_id": 101
    }
  }
}
```

#### Environment Variables
```bash
export LEDGUS_V6_ENV=development
export LEDGUS_V6_DEBUG=true
export LEDGUS_V6_LOG_LEVEL=DEBUG
export LEDGUS_V6_DATABASE_URL=postgresql://ledgus:ledgus123@localhost:5432/ledgus_dev
export LEDGUS_V6_REDIS_URL=redis://localhost:6379
```

### Staging Environment

#### Configuration File
```json
{
  "environment": "staging",
  "debug": false,
  "log_level": "INFO",
  "database": {
    "host": "staging-db.ledgus.net",
    "port": 5432,
    "name": "ledgus_staging",
    "user": "ledgus_staging",
    "password": "SECURE_PASSWORD"
  },
  "redis": {
    "host": "staging-redis.ledgus.net",
    "port": 6379,
    "password": "SECURE_PASSWORD"
  },
  "blockchain": {
    "ethereum": {
      "rpc_url": "https://eth-mainnet.alchemyapi.io/v2/STAGING_KEY",
      "chain_id": 1
    }
  }
}
```

### Mission-Critical Environment

#### Configuration File
```json
{
  "environment": "mission-critical",
  "debug": false,
  "log_level": "WARNING",
  "database": {
    "host": "prod-db.ledgus.net",
    "port": 5432,
    "name": "ledgus_prod",
    "user": "ledgus_prod",
    "password": "VERY_SECURE_PASSWORD"
  },
  "redis": {
    "host": "prod-redis.ledgus.net",
    "port": 6379,
    "password": "VERY_SECURE_PASSWORD"
  },
  "blockchain": {
    "ethereum": {
      "rpc_url": "https://eth-mainnet.alchemyapi.io/v2/PROD_KEY",
      "chain_id": 1
    }
  }
}
```

## Deployment Strategies

### Single Node Deployment

#### Configuration
```yaml
# docker-compose.yml
version: '3.8'
services:
  ledgus-v6:
    build: .
    ports:
      - "8080:8080"
    environment:
      - LEDGUS_V6_ENV=mission-critical
      - LEDGUS_V6_DEBUG=false
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    depends_on:
      - postgres
      - redis

  postgres:
    image: postgres:13
    environment:
      POSTGRES_DB: ledgus
      POSTGRES_USER: ledgus
      POSTGRES_PASSWORD: ledgus123
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:6
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

#### Deployment Commands
```bash
# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f ledgus-v6
```

### Multi-Node Deployment

#### Configuration
```yaml
# docker-compose.yml
version: '3.8'
services:
  ledgus-node-1:
    build: .
    ports:
      - "8080:8080"
    environment:
      - LEDGUS_V6_NODE_ID=node-1
      - LEDGUS_V6_ENV=mission-critical
    volumes:
      - ./data/node-1:/app/data
      - ./logs/node-1:/app/logs

  ledgus-node-2:
    build: .
    ports:
      - "8081:8080"
    environment:
      - LEDGUS_V6_NODE_ID=node-2
      - LEDGUS_V6_ENV=mission-critical
    volumes:
      - ./data/node-2:/app/data
      - ./logs/node-2:/app/logs

  ledgus-node-3:
    build: .
    ports:
      - "8082:8080"
    environment:
      - LEDGUS_V6_NODE_ID=node-3
      - LEDGUS_V6_ENV=mission-critical
    volumes:
      - ./data/node-3:/app/data
      - ./logs/node-3:/app/logs

  postgres:
    image: postgres:13
    environment:
      POSTGRES_DB: ledgus
      POSTGRES_USER: ledgus
      POSTGRES_PASSWORD: ledgus123
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:6
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

#### Deployment Commands
```bash
# Start all nodes
docker-compose up -d

# Scale specific nodes
docker-compose up -d --scale ledgus-node-1=3

# Check status
docker-compose ps
```

### Kubernetes Deployment

#### Namespace
```yaml
# namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: ledgus-v6
```

#### ConfigMap
```yaml
# configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: ledgus-v6-config
  namespace: ledgus-v6
data:
  LEDGUS_V6_ENV: "mission-critical"
  LEDGUS_V6_DEBUG: "false"
  LEDGUS_V6_LOG_LEVEL: "INFO"
```

#### Secret
```yaml
# secret.yaml
apiVersion: v1
kind: Secret
metadata:
  name: ledgus-v6-secret
  namespace: ledgus-v6
type: Opaque
data:
  database-password: <base64-encoded-password>
  redis-password: <base64-encoded-password>
  api-key: <base64-encoded-api-key>
```

#### Deployment
```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ledgus-v6
  namespace: ledgus-v6
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ledgus-v6
  template:
    metadata:
      labels:
        app: ledgus-v6
    spec:
      containers:
      - name: ledgus-v6
        image: ledgus-v6:latest
        ports:
        - containerPort: 8080
        env:
        - name: LEDGUS_V6_NODE_ID
          valueFrom:
            fieldRef:
              fieldPath: metadata.name
        envFrom:
        - configMapRef:
            name: ledgus-v6-config
        - secretRef:
            name: ledgus-v6-secret
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
```

#### Service
```yaml
# service.yaml
apiVersion: v1
kind: Service
metadata:
  name: ledgus-v6-service
  namespace: ledgus-v6
spec:
  selector:
    app: ledgus-v6
  ports:
  - port: 8080
    targetPort: 8080
  type: LoadBalancer
```

#### Ingress
```yaml
# ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ledgus-v6-ingress
  namespace: ledgus-v6
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  rules:
  - host: ledgus.net
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: ledgus-v6-service
            port:
              number: 8080
```

#### Deployment Commands
```bash
# Create namespace
kubectl apply -f namespace.yaml

# Create configmap
kubectl apply -f configmap.yaml

# Create secret
kubectl apply -f secret.yaml

# Create deployment
kubectl apply -f deployment.yaml

# Create service
kubectl apply -f service.yaml

# Create ingress
kubectl apply -f ingress.yaml

# Check status
kubectl get pods -n ledgus-v6
kubectl get services -n ledgus-v6
kubectl get ingress -n ledgus-v6
```

## Monitoring and Observability

### Prometheus Configuration

#### Prometheus Config
```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'ledgus-v6'
    static_configs:
      - targets: ['ledgus-v6:8080']
    metrics_path: '/metrics'
    scrape_interval: 5s
```

#### Grafana Dashboard
```json
{
  "dashboard": {
    "title": "Ledgus v6 Dashboard",
    "panels": [
      {
        "title": "System Status",
        "type": "stat",
        "targets": [
          {
            "expr": "ledgus_v6_system_status"
          }
        ]
      },
      {
        "title": "Synthetic Assets",
        "type": "graph",
        "targets": [
          {
            "expr": "ledgus_v6_synthetic_assets_total"
          }
        ]
      },
      {
        "title": "Node Coordination",
        "type": "graph",
        "targets": [
          {
            "expr": "ledgus_v6_node_coordination_messages_total"
          }
        ]
      }
    ]
  }
}
```

### Logging Configuration

#### Log Format
```json
{
  "timestamp": "2024-01-01T00:00:00Z",
  "level": "INFO",
  "module": "synthetic_assets",
  "message": "Synthetic asset created",
  "details": {
    "asset_id": "sETH_001",
    "symbol": "sETH",
    "collateral_ratio": 1.5
  }
}
```

#### Log Aggregation
```yaml
# fluentd.conf
<source>
  @type tail
  path /var/log/ledgus-v6/*.log
  pos_file /var/log/fluentd/ledgus-v6.log.pos
  tag ledgus-v6
  format json
</source>

<match ledgus-v6>
  @type elasticsearch
  host elasticsearch.ledgus.net
  port 9200
  index_name ledgus-v6
</match>
```

## Security Configuration

### SSL/TLS Configuration

#### Nginx SSL Config
```nginx
server {
    listen 443 ssl;
    server_name ledgus.net;

    ssl_certificate /etc/ssl/certs/ledgus.crt;
    ssl_certificate_key /etc/ssl/private/ledgus.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA384:ECDHE-RSA-AES128-GCM-SHA256;
    ssl_prefer_server_ciphers on;

    location / {
        proxy_pass http://ledgus-v6:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Firewall Configuration

#### UFW Rules
```bash
# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow Ledgus v6
sudo ufw allow 8080/tcp

# Enable firewall
sudo ufw enable
```

#### iptables Rules
```bash
# Allow established connections
iptables -A INPUT -m state --state ESTABLISHED,RELATED -j ACCEPT

# Allow SSH
iptables -A INPUT -p tcp --dport 22 -j ACCEPT

# Allow HTTP/HTTPS
iptables -A INPUT -p tcp --dport 80 -j ACCEPT
iptables -A INPUT -p tcp --dport 443 -j ACCEPT

# Allow Ledgus v6
iptables -A INPUT -p tcp --dport 8080 -j ACCEPT

# Drop all other traffic
iptables -A INPUT -j DROP
```

## Backup and Recovery

### Database Backup

#### PostgreSQL Backup
```bash
# Create backup
pg_dump -h localhost -U ledgus -d ledgus > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore backup
psql -h localhost -U ledgus -d ledgus < backup_20240101_120000.sql
```

#### Automated Backup Script
```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backups/ledgus-v6"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="ledgus_v6_backup_$DATE.sql"

# Create backup
pg_dump -h localhost -U ledgus -d ledgus > $BACKUP_DIR/$BACKUP_FILE

# Compress backup
gzip $BACKUP_DIR/$BACKUP_FILE

# Remove old backups (keep 30 days)
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete

# Upload to cloud storage
aws s3 cp $BACKUP_DIR/$BACKUP_FILE.gz s3://ledgus-backups/
```

### Application Backup

#### Data Backup
```bash
# Backup application data
tar -czf ledgus_v6_data_$(date +%Y%m%d_%H%M%S).tar.gz /app/data

# Backup logs
tar -czf ledgus_v6_logs_$(date +%Y%m%d_%H%M%S).tar.gz /app/logs
```

### Recovery Procedures

#### Database Recovery
```bash
# Stop application
docker-compose stop ledgus-v6

# Restore database
psql -h localhost -U ledgus -d ledgus < backup_20240101_120000.sql

# Start application
docker-compose start ledgus-v6
```

#### Application Recovery
```bash
# Stop application
docker-compose stop ledgus-v6

# Restore data
tar -xzf ledgus_v6_data_20240101_120000.tar.gz -C /

# Start application
docker-compose start ledgus-v6
```

## Performance Optimization

### Database Optimization

#### PostgreSQL Configuration
```sql
-- postgresql.conf
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 4MB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
```

#### Index Optimization
```sql
-- Create indexes
CREATE INDEX idx_synthetic_assets_created_at ON synthetic_assets(created_at);
CREATE INDEX idx_collateral_positions_asset_id ON collateral_positions(asset_id);
CREATE INDEX idx_coordination_tasks_status ON coordination_tasks(status);
```

### Application Optimization

#### Python Optimization
```python
# Use connection pooling
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True
)

# Use async/await
import asyncio
import aiohttp

async def fetch_data():
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.json()
```

#### Caching Strategy
```python
# Redis caching
import redis
from functools import wraps

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cache_result(expiry=300):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            cached_result = redis_client.get(cache_key)
            
            if cached_result:
                return json.loads(cached_result)
            
            result = await func(*args, **kwargs)
            redis_client.setex(cache_key, expiry, json.dumps(result))
            return result
        return wrapper
    return decorator
```

## Troubleshooting

### Common Issues

#### Database Connection Issues
```bash
# Check database status
docker-compose ps postgres

# Check database logs
docker-compose logs postgres

# Test connection
psql -h localhost -U ledgus -d ledgus -c "SELECT 1;"
```

#### Redis Connection Issues
```bash
# Check Redis status
docker-compose ps redis

# Check Redis logs
docker-compose logs redis

# Test connection
redis-cli -h localhost -p 6379 ping
```

#### Application Issues
```bash
# Check application status
docker-compose ps ledgus-v6

# Check application logs
docker-compose logs ledgus-v6

# Check system resources
docker stats ledgus-v6
```

### Performance Issues

#### High CPU Usage
```bash
# Check CPU usage
top -p $(pgrep -f ledgus-v6)

# Check process details
ps aux | grep ledgus-v6

# Check system load
uptime
```

#### High Memory Usage
```bash
# Check memory usage
free -h

# Check process memory
ps aux --sort=-%mem | head -10

# Check swap usage
swapon -s
```

#### High Disk Usage
```bash
# Check disk usage
df -h

# Check directory sizes
du -sh /app/data/*
du -sh /app/logs/*

# Clean up old logs
find /app/logs -name "*.log" -mtime +7 -delete
```

## Maintenance

### Regular Maintenance Tasks

#### Daily Tasks
- [ ] Check system status
- [ ] Review logs for errors
- [ ] Monitor performance metrics
- [ ] Backup database
- [ ] Clean up old logs

#### Weekly Tasks
- [ ] Update dependencies
- [ ] Review security logs
- [ ] Optimize database
- [ ] Test backup recovery
- [ ] Update documentation

#### Monthly Tasks
- [ ] Security audit
- [ ] Performance review
- [ ] Capacity planning
- [ ] Disaster recovery test
- [ ] Documentation update

### Update Procedures

#### Application Updates
```bash
# Stop application
docker-compose stop ledgus-v6

# Pull latest code
git pull origin main

# Build new image
docker-compose build ledgus-v6

# Start application
docker-compose start ledgus-v6
```

#### Database Updates
```bash
# Run migrations
python manage.py migrate

# Update indexes
python manage.py update_indexes

# Optimize database
python manage.py optimize_database
```

## Conclusion

This deployment guide provides comprehensive instructions for deploying Ledgus v6 in various environments. By following these guidelines, you can ensure a successful deployment with proper monitoring, security, and maintenance procedures.

For additional support, please refer to:
- [Documentation](https://docs.ledgus.net)
- [Community](https://discord.gg/ledgus)
- [Issues](https://github.com/ledgus/ledgus-v6/issues)
- [Email](support@ledgus.net)

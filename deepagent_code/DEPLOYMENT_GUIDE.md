# DeepAgent Code Web API 部署指南

## 🎯 概述

本指南将帮助您在不同环境中部署DeepAgent Code Web API服务，包括开发环境、测试环境和生产环境。

## 📋 系统要求

### 基础要求
- **Python**: 3.8 或更高版本
- **内存**: 最少 2GB RAM，推荐 4GB+
- **存储**: 最少 1GB 可用空间
- **网络**: 需要访问AI模型API端点

### 支持的操作系统
- ✅ Linux (Ubuntu 18.04+, CentOS 7+)
- ✅ macOS (10.15+)
- ✅ Windows 10/11
- ✅ Docker 容器

## 🚀 快速部署

### 方式1: 本地开发部署

```bash
# 1. 克隆项目
cd deepagents/deepagent_code

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
python config.py --interactive

# 4. 启动服务
python start_web_api.py
```

### 方式2: Docker部署

```bash
# 1. 创建Dockerfile
cat > Dockerfile << 'EOF'
FROM python:3.10-slim

WORKDIR /app

# 安装系统依赖
RUN apt-update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制文件
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["python", "start_web_api.py", "--host", "0.0.0.0", "--port", "8000"]
EOF

# 2. 构建镜像
docker build -t deepagent-web-api .

# 3. 运行容器
docker run -d \
  -p 8000:8000 \
  -e ANTHROPIC_API_KEY=your_key \
  -e OPENAI_API_KEY=your_key \
  -e OPENAI_BASE_URL=your_url \
  --name deepagent-api \
  deepagent-web-api
```

### 方式3: Docker Compose部署

```yaml
# docker-compose.yml
version: '3.8'

services:
  deepagent-api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - OPENAI_BASE_URL=${OPENAI_BASE_URL}
      - LOG_LEVEL=info
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/ssl/certs
    depends_on:
      - deepagent-api
    restart: unless-stopped
```

## ⚙️ 环境配置

### 环境变量配置

创建 `.env` 文件：

```bash
# =================================================================
# 核心AI模型配置
# =================================================================

# Anthropic Claude 模型
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key

# 统一API配置 (OpenAI/DeepSeek/Azure等)
OPENAI_API_KEY=your-unified-api-key
OPENAI_BASE_URL=https://api.your-provider.com/v1

# =================================================================
# Web服务配置
# =================================================================

# 服务器配置
HOST=0.0.0.0
PORT=8000
WORKERS=4

# 日志配置
LOG_LEVEL=info
LOG_FILE=logs/deepagent_web_api.log

# 会话配置
MAX_SESSIONS=100
SESSION_TIMEOUT=3600
SESSION_CLEANUP_INTERVAL=300

# =================================================================
# 安全配置
# =================================================================

# CORS设置
ALLOWED_ORIGINS=*
ALLOWED_METHODS=GET,POST,PUT,DELETE
ALLOWED_HEADERS=*

# API限流
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60

# =================================================================
# 数据库配置 (可选)
# =================================================================

# SQLite (开发环境)
DATABASE_URL=sqlite:///deepagent.db

# PostgreSQL (生产环境)
# DATABASE_URL=postgresql://user:password@localhost/deepagent

# Redis (缓存)
# REDIS_URL=redis://localhost:6379/0
```

### 配置验证

```bash
# 检查配置状态
python config.py --status

# 测试API连接
python -c "
from deepagent_code import auto_detect_available_models
print('可用模型:', auto_detect_available_models())
"
```

## 🔐 生产环境安全配置

### 1. HTTPS配置

```nginx
# nginx.conf
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    ssl_certificate /etc/ssl/certs/your-cert.pem;
    ssl_certificate_key /etc/ssl/private/your-key.pem;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /ws/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

### 2. API密钥认证

```python
# 在web_api.py中添加
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, HTTPException

security = HTTPBearer()

async def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    expected_key = os.getenv("API_SECRET_KEY")
    if not expected_key or credentials.credentials != expected_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return credentials

# 保护端点
@app.post("/agent/invoke", dependencies=[Depends(verify_api_key)])
async def invoke_agent_protected(request: AgentMessageRequest):
    # 原有逻辑
    pass
```

### 3. 限流配置

```python
# 安装: pip install slowapi
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(429, _rate_limit_exceeded_handler)

@app.post("/agent/invoke")
@limiter.limit("10/minute")
async def invoke_agent_limited(request: Request, data: AgentMessageRequest):
    # 原有逻辑
    pass
```

## 📊 监控和日志

### 1. 日志配置

```python
# logging_config.py
import logging
import logging.handlers
import os

def setup_logging():
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    log_file = os.getenv("LOG_FILE", "logs/deepagent_web_api.log")
    
    # 创建日志目录
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    # 配置日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 文件处理器（支持轮转）
    file_handler = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=10*1024*1024, backupCount=5
    )
    file_handler.setFormatter(formatter)
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    # 根日志器配置
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
```

### 2. 健康检查

```python
# 增强的健康检查
@app.get("/health")
async def enhanced_health_check():
    health_data = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "active_sessions": len(session_manager.sessions),
        "active_connections": len(connection_manager.active_connections),
        "system": {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage('/').percent
        },
        "models": auto_detect_available_models()
    }
    
    # 检查关键依赖
    if not any(health_data["models"].values()):
        health_data["status"] = "degraded"
        health_data["warnings"] = ["No AI models available"]
    
    return health_data
```

### 3. 指标收集

```python
# metrics.py
from prometheus_client import Counter, Histogram, Gauge
import time

# 定义指标
request_count = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint'])
request_duration = Histogram('api_request_duration_seconds', 'Request duration')
active_sessions = Gauge('active_sessions', 'Number of active sessions')

# 中间件
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    
    response = await call_next(request)
    
    # 记录指标
    request_count.labels(
        method=request.method,
        endpoint=request.url.path
    ).inc()
    
    request_duration.observe(time.time() - start_time)
    active_sessions.set(len(session_manager.sessions))
    
    return response
```

## 🚀 性能优化

### 1. 多进程部署

```bash
# 使用Gunicorn
pip install gunicorn

gunicorn -w 4 -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile - \
  web_api:app
```

### 2. 缓存策略

```python
# 安装: pip install redis
import redis
import json
from functools import wraps

redis_client = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"))

def cache_response(expire_time=300):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # 生成缓存键
            cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            
            # 尝试从缓存获取
            cached = redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
            
            # 执行函数
            result = await func(*args, **kwargs)
            
            # 存储到缓存
            redis_client.setex(cache_key, expire_time, json.dumps(result))
            
            return result
        return wrapper
    return decorator

@app.get("/config/status")
@cache_response(expire_time=60)
async def cached_config_status():
    # 原有逻辑
    pass
```

### 3. 连接池配置

```python
# 数据库连接池
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
```

## 🔄 自动化部署

### 1. GitHub Actions

```yaml
# .github/workflows/deploy.yml
name: Deploy DeepAgent Web API

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        python test_web_api.py --test all
    
    - name: Build Docker image
      run: |
        docker build -t deepagent-web-api:${{ github.sha }} .
    
    - name: Deploy to server
      run: |
        # 部署脚本
        scp docker-compose.yml user@server:/opt/deepagent/
        ssh user@server "cd /opt/deepagent && docker-compose up -d"
```

### 2. 部署脚本

```bash
#!/bin/bash
# deploy.sh

set -e

echo "🚀 开始部署DeepAgent Web API..."

# 备份当前版本
if [ -d "/opt/deepagent/current" ]; then
    echo "📦 备份当前版本..."
    cp -r /opt/deepagent/current /opt/deepagent/backup-$(date +%Y%m%d-%H%M%S)
fi

# 更新代码
echo "📥 更新代码..."
git pull origin main

# 安装依赖
echo "📦 安装依赖..."
pip install -r requirements.txt

# 运行测试
echo "🧪 运行测试..."
python test_web_api.py --test health

# 重启服务
echo "🔄 重启服务..."
systemctl restart deepagent-web-api

# 健康检查
echo "🏥 健康检查..."
sleep 5
curl -f http://localhost:8000/health || exit 1

echo "✅ 部署完成！"
```

## 🔍 故障排除

### 常见问题

1. **端口冲突**
   ```bash
   # 检查端口占用
   lsof -i :8000
   # 或者使用不同端口
   python start_web_api.py --port 8001
   ```

2. **内存不足**
   ```bash
   # 监控内存使用
   htop
   # 减少worker数量
   gunicorn -w 2 ...
   ```

3. **API连接失败**
   ```bash
   # 测试网络连接
   curl -v https://api.anthropic.com/v1/messages
   # 检查防火墙设置
   ufw status
   ```

4. **权限问题**
   ```bash
   # 检查文件权限
   ls -la /opt/deepagent/
   # 修复权限
   chown -R www-data:www-data /opt/deepagent/
   ```

### 日志分析

```bash
# 查看实时日志
tail -f logs/deepagent_web_api.log

# 过滤错误日志
grep ERROR logs/deepagent_web_api.log

# 分析访问模式
awk '{print $1}' /var/log/nginx/access.log | sort | uniq -c | sort -nr
```

## 📈 扩展部署

### 负载均衡配置

```nginx
# nginx upstream
upstream deepagent_backend {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    server 127.0.0.1:8003;
}

server {
    location / {
        proxy_pass http://deepagent_backend;
    }
}
```

### 集群部署

```yaml
# kubernetes deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: deepagent-web-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: deepagent-web-api
  template:
    metadata:
      labels:
        app: deepagent-web-api
    spec:
      containers:
      - name: api
        image: deepagent-web-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: ANTHROPIC_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: anthropic-key
```

## 🔄 维护和更新

### 定期维护任务

```bash
#!/bin/bash
# maintenance.sh

# 清理过期会话
python -c "
from web_api import session_manager
session_manager.cleanup_expired_sessions()
"

# 清理日志文件
find logs/ -name "*.log" -mtime +30 -delete

# 数据库优化
# sqlite3 deepagent.db "VACUUM;"

# 更新依赖
pip list --outdated
```

### 版本更新流程

1. **测试环境验证**
2. **生产环境备份**
3. **滚动更新**
4. **健康检查**
5. **回滚准备**

---

通过本部署指南，您可以在各种环境中成功部署和运行DeepAgent Code Web API服务。记住始终遵循安全最佳实践，并根据实际负载调整配置参数。

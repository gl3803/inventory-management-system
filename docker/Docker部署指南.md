# Docker部署指南

## 概述

本指南详细介绍如何使用Docker容器化部署库存管理系统。Docker部署可以确保环境一致性，简化部署流程，并提高系统的可移植性。

## 系统要求

- Docker 20.10+
- Docker Compose 2.0+
- 至少2GB可用内存
- 至少1GB可用磁盘空间

## 快速开始

### 方法1: 使用构建脚本（推荐）

**Windows用户:**
```bash
.\build-docker.bat
```

**Linux/Mac用户:**
```bash
chmod +x build-docker.sh
./build-docker.sh
```

### 方法2: 手动构建和部署

1. **构建Docker镜像:**
```bash
docker build -t inventory-system:latest .
```

2. **使用Docker Compose启动:**
```bash
docker-compose up -d
```

3. **查看容器状态:**
```bash
docker-compose ps
```

## 访问系统

部署成功后，可以通过以下地址访问：

- **前端界面**: http://localhost:3000
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

## Docker配置详解

### Dockerfile特性

- **基础镜像**: `python:3.12.12-slim`
- **多阶段构建**: 优化镜像大小
- **环境变量**: 自动配置Python环境
- **端口暴露**: 3000 (前端), 8000 (后端)
- **数据持久化**: 数据库文件挂载到宿主机

### Docker Compose配置

```yaml
services:
  inventory-system:
    build: .
    ports:
      - "3000:3000"  # 前端
      - "8000:8000"  # 后端
    volumes:
      - ./data:/app/data  # 数据持久化
    environment:
      - DOCKER_ENV=true
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
```

## 容器内前后端交互

### 网络配置

- 前端和后端运行在同一容器内
- 后端绑定到 `0.0.0.0:8000`
- 前端绑定到 `0.0.0.0:3000`
- 容器内通过 `localhost` 或 `0.0.0.0` 通信

### 自动API配置

系统会自动检测运行环境并配置API地址：

- **本地开发**: `http://localhost:8000/api/v1`
- **Docker容器**: `http://0.0.0.0:8000/api/v1`
- **生产环境**: `http://{hostname}:8000/api/v1`

### 环境检测

前端使用 `api-config.js` 自动检测环境：

```javascript
// 自动检测运行环境
const isDevelopment = window.location.hostname === 'localhost';
const isDocker = window.location.hostname === '0.0.0.0';

if (isDevelopment) {
    return 'http://localhost:8000/api/v1';
} else {
    return `http://${window.location.hostname}:8000/api/v1`;
}
```

## 数据管理

### 数据持久化

- 数据库文件: `./data/inventory.db`
- 日志文件: `./logs/` (可选)
- 配置文件: 容器内 `/app/config/`

### 数据备份

```bash
# 备份数据库
docker exec inventory-management cp /app/data/inventory.db /app/data/backup_$(date +%Y%m%d_%H%M%S).db

# 从容器复制数据到宿主机
docker cp inventory-management:/app/data/inventory.db ./backup/
```

### 数据恢复

```bash
# 将备份文件复制到容器
docker cp ./backup/inventory.db inventory-management:/app/data/inventory.db

# 重启容器
docker-compose restart
```

## 常用命令

### 容器管理

```bash
# 查看运行状态
docker-compose ps

# 查看实时日志
docker-compose logs -f

# 查看后端日志
docker-compose logs -f inventory-system

# 重启容器
docker-compose restart

# 停止容器
docker-compose stop

# 启动容器
docker-compose start

# 完全停止并删除容器
docker-compose down
```

### 镜像管理

```bash
# 查看镜像
docker images | grep inventory-system

# 删除旧镜像
docker rmi inventory-system:old

# 重新构建镜像
docker-compose build --no-cache
```

### 系统监控

```bash
# 查看容器资源使用
docker stats inventory-management

# 查看容器详细信息
docker inspect inventory-management

# 进入容器内部
docker exec -it inventory-management /bin/bash
```

## 故障排除

### 常见问题

1. **端口冲突**
   ```
   解决方案: 修改docker-compose.yml中的端口映射
   ports:
     - "3001:3000"  # 改变宿主机端口
     - "8001:8000"
   ```

2. **容器无法启动**
   ```bash
   # 查看详细错误日志
   docker-compose logs inventory-system

   # 检查镜像构建
   docker build -t inventory-system:debug .
   ```

3. **前后端连接失败**
   ```bash
   # 检查容器内网络
   docker exec inventory-management curl http://localhost:8000/health

   # 检查端口绑定
   docker exec inventory-management netstat -tlnp
   ```

4. **数据库问题**
   ```bash
   # 检查数据库文件权限
   docker exec inventory-management ls -la /app/data/

   # 重新初始化数据库
   docker exec inventory-management python -c "from backend.src.models.database import init_db; init_db()"
   ```

### 调试技巧

1. **启用调试模式**
   ```yaml
   environment:
     - DEBUG=true
     - LOG_LEVEL=DEBUG
   ```

2. **查看详细日志**
   ```bash
   docker-compose logs -f --tail=100
   ```

3. **实时监控**
   ```bash
   # 同时查看日志和系统状态
   docker-compose logs -f & docker stats inventory-management
   ```

## 生产环境部署

### 安全配置

1. **使用环境变量**
   ```yaml
   environment:
     - SECRET_KEY=your-secret-key
     - DEBUG=false
     - LOG_LEVEL=INFO
   ```

2. **网络安全**
   ```yaml
   networks:
     - inventory-network
   networks:
     inventory-network:
       driver: bridge
       ipam:
         config:
           - subnet: 172.20.0.0/16
   ```

3. **资源限制**
   ```yaml
   deploy:
     resources:
       limits:
         cpus: '1.0'
         memory: 1G
       reservations:
         cpus: '0.5'
         memory: 512M
   ```

### 性能优化

1. **使用Nginx反向代理**
2. **配置数据库连接池**
3. **启用缓存机制**
4. **使用多容器负载均衡**

## 更新和维护

### 版本更新

```bash
# 1. 备份数据
docker cp inventory-management:/app/data/inventory.db ./backup/

# 2. 拉取新代码
git pull

# 3. 重新构建镜像
docker-compose build

# 4. 重启服务
docker-compose up -d

# 5. 验证更新
curl http://localhost:8000/health
```

### 定期维护

```bash
# 清理无用镜像
docker image prune -f

# 清理无用容器
docker container prune -f

# 清理无用网络
docker network prune -f

# 查看磁盘使用
docker system df
```

## 支持和帮助

如果遇到问题：

1. 查看本文档的故障排除部分
2. 检查Docker和Docker Compose版本
3. 查看容器日志获取详细错误信息
4. 确保端口没有被其他服务占用

---

**更新时间**: 2025-11-06
**版本**: v1.0
**兼容性**: Docker 20.10+, Python 3.12.12
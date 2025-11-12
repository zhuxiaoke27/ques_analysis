# Zeabur 部署指南

本文档详细说明如何将问卷分析系统部署到Zeabur平台。

## 前置条件

1. 注册 [Zeabur](https://zeabur.com) 账号
2. 将项目代码推送到GitHub仓库
3. 确保项目中包含部署配置文件（`zbpack.json`）

## 部署架构

```
[前端服务]                    [后端服务]
  ↓                             ↓
Zeabur Static Site        Zeabur Python Service
  ↓                             ↓
  └─────────→ API请求 ──────────→
                                ↓
                        [PostgreSQL] [Redis]
```

## 第一步：创建Zeabur项目

1. 登录 [Zeabur Dashboard](https://dash.zeabur.com)
2. 点击 "New Project" 创建新项目
3. 给项目命名（例如：`questionnaire-analysis`）

## 第二步：部署PostgreSQL数据库

1. 在项目页面点击 "Add Service"
2. 选择 "Database" → "PostgreSQL"
3. 等待PostgreSQL服务部署完成
4. **记录连接信息**：Zeabur会自动注入`DATABASE_URL`环境变量

## 第三步：部署Redis服务

1. 在项目页面再次点击 "Add Service"
2. 选择 "Database" → "Redis"
3. 等待Redis服务部署完成
4. **记录连接信息**：Zeabur会自动注入`REDIS_URL`环境变量

## 第四步：部署后端服务

### 4.1 连接GitHub仓库

1. 在项目页面点击 "Add Service"
2. 选择 "Git" → 连接GitHub
3. 授权Zeabur访问你的GitHub账户
4. 选择包含项目代码的仓库
5. **重要**: 选择 `backend` 目录作为根目录
   - 如果Zeabur不支持子目录部署，需要将backend目录单独创建为一个仓库

### 4.2 配置构建设置

Zeabur会自动识别`zbpack.json`配置：

```json
{
  "build_command": "pip install -r requirements.txt",
  "start_command": "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}",
  "framework": "fastapi"
}
```

### 4.3 配置环境变量

在后端服务的"Variables"标签页添加以下环境变量：

#### 必需的环境变量

```env
# 前端URL（部署前端后填入）
FRONTEND_URL=https://your-frontend.zeabur.app

# 数据库（Zeabur自动注入，无需手动配置）
# DATABASE_URL=postgresql://...

# Redis（Zeabur自动注入，无需手动配置）
# REDIS_URL=redis://...

# Celery配置（使用相同的Redis）
CELERY_BROKER_URL=${REDIS_URL}/1
CELERY_RESULT_BACKEND=${REDIS_URL}/2

# 密钥加密（用于加密存储用户的API Key）
FERNET_KEY=your-fernet-key-here

# 应用配置
DEBUG=False
APP_NAME=问卷分析系统
```

#### 生成Fernet Key

在本地运行以下Python代码生成：

```python
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
```

将输出的密钥填入`FERNET_KEY`环境变量。

### 4.4 部署

1. 点击 "Deploy" 按钮
2. 等待构建和部署完成（约3-5分钟）
3. 部署成功后，Zeabur会分配一个域名（例如：`backend-xxx.zeabur.app`）
4. **记录后端域名**，在部署前端时需要使用

### 4.5 验证后端部署

访问后端域名的健康检查端点：

```
https://backend-xxx.zeabur.app/health
```

应该返回：

```json
{
  "status": "healthy"
}
```

访问API文档：

```
https://backend-xxx.zeabur.app/docs
```

## 第五步：部署前端服务

### 5.1 连接GitHub仓库

1. 在项目页面点击 "Add Service"
2. 选择 "Git" → 选择同一个仓库
3. **重要**: 选择 `frontend` 目录作为根目录

### 5.2 配置构建设置

Zeabur会自动识别`zbpack.json`配置：

```json
{
  "build_command": "npm run build",
  "install_command": "npm install",
  "output_dir": "dist",
  "framework": "vite"
}
```

### 5.3 配置环境变量

在前端服务的"Variables"标签页添加：

```env
# 后端API地址（使用第四步记录的后端域名）
VITE_API_BASE_URL=https://backend-xxx.zeabur.app

# 应用标题
VITE_APP_TITLE=问卷分析系统
```

### 5.4 部署

1. 点击 "Deploy" 按钮
2. 等待构建和部署完成（约2-3分钟）
3. 部署成功后，Zeabur会分配一个域名（例如：`frontend-yyy.zeabur.app`）

### 5.5 更新后端CORS配置

回到后端服务，更新`FRONTEND_URL`环境变量：

```env
FRONTEND_URL=https://frontend-yyy.zeabur.app
```

然后重新部署后端服务（点击 "Redeploy" 按钮）。

## 第六步：部署Celery Worker（可选）

Celery用于处理AI异步任务。如果需要异步处理，按以下步骤部署：

### 6.1 创建Worker服务

1. 在项目页面点击 "Add Service"
2. 选择 "Git" → 选择同一个仓库和backend目录
3. 命名为 "celery-worker"

### 6.2 配置启动命令

在Worker服务的配置中，修改启动命令：

```json
{
  "start_command": "celery -A app.tasks.celery_tasks worker --loglevel=info"
}
```

### 6.3 配置环境变量

复制后端服务的所有环境变量到Worker服务。

### 6.4 部署

点击 "Deploy" 部署Worker服务。

## 第七步：配置自定义域名（可选）

### 7.1 前端域名

1. 在前端服务页面，点击 "Domains"
2. 点击 "Add Domain"
3. 输入自定义域名（例如：`analysis.yourdomain.com`）
4. 按照提示在DNS提供商处添加CNAME记录

### 7.2 后端域名

1. 在后端服务页面，点击 "Domains"
2. 添加自定义域名（例如：`api.yourdomain.com`）
3. 配置DNS记录
4. **更新前端环境变量**：将`VITE_API_BASE_URL`更新为新域名

## 常见问题

### 1. 数据库连接失败

**问题**: 后端启动失败，日志显示数据库连接错误。

**解决方案**:
- 确认PostgreSQL服务已成功部署
- 检查`DATABASE_URL`环境变量是否正确
- Zeabur会自动注入该变量，通常无需手动配置

### 2. CORS错误

**问题**: 前端无法访问后端API，浏览器控制台显示CORS错误。

**解决方案**:
- 确认后端的`FRONTEND_URL`环境变量设置正确
- 确保前端域名已添加到CORS白名单
- 重新部署后端服务使配置生效

### 3. 文件上传失败

**问题**: 上传Excel或JSON文件时失败。

**解决方案**:
- 检查后端的`UPLOAD_DIR`配置
- Zeabur提供持久化存储，确保已挂载卷
- 检查文件大小是否超过`MAX_UPLOAD_SIZE`限制（默认50MB）

### 4. AI调用超时

**问题**: AI生成报告时超时或失败。

**解决方案**:
- 增加FastAPI的超时配置
- 使用Celery异步处理AI任务
- 检查API Key配置是否正确
- 确认网络可以访问AI服务

### 5. Celery Worker无法连接Redis

**问题**: Celery日志显示无法连接Redis。

**解决方案**:
- 确认Redis服务已部署
- 检查`CELERY_BROKER_URL`配置
- 使用格式：`${REDIS_URL}/1`（不同数据库编号）

## 性能优化建议

### 1. 使用CDN

- 在Zeabur中启用CDN加速静态资源
- 对于大型Excel文件，考虑使用对象存储（如S3）

### 2. 数据库优化

- 定期清理过期项目数据
- 为常用查询字段添加索引
- 使用数据库连接池

### 3. Redis缓存

- 缓存AI生成的报告（相同配置可复用）
- 缓存频繁查询的统计结果
- 设置合理的过期时间

### 4. 前端优化

- 启用Gzip压缩
- 使用虚拟滚动展示大量数据
- 图表懒加载

## 监控和日志

### 查看日志

1. 在服务页面点击 "Logs"
2. 实时查看应用日志
3. 查找错误和警告信息

### 健康检查

定期检查以下端点：

- 后端健康: `https://backend.zeabur.app/health`
- 前端访问: `https://frontend.zeabur.app/`
- API文档: `https://backend.zeabur.app/docs`

## 更新部署

### 自动部署

Zeabur支持自动部署，当GitHub仓库有新提交时：

1. 推送代码到GitHub
2. Zeabur自动检测更新
3. 自动触发构建和部署

### 手动部署

在服务页面点击 "Redeploy" 手动触发部署。

### 回滚

如果新版本有问题，可以在"Deployments"页面选择之前的版本回滚。

## 安全建议

1. **环境变量**: 永远不要将敏感信息提交到代码仓库
2. **API Key**: 使用加密存储，定期更换
3. **HTTPS**: Zeabur默认启用HTTPS，确保所有通信加密
4. **访问控制**: 考虑添加用户认证和权限管理
5. **日志**: 不要在日志中记录敏感信息

## 成本估算

Zeabur采用按量付费模式，主要费用包括：

- **计算资源**: 根据CPU和内存使用量
- **数据库**: PostgreSQL存储和连接数
- **Redis**: 内存使用量
- **流量**: 入站和出站流量

建议从免费套餐开始，根据实际使用情况升级。

## 技术支持

如遇到部署问题：

1. 查看 [Zeabur官方文档](https://zeabur.com/docs)
2. 加入 [Zeabur Discord社区](https://discord.gg/zeabur)
3. 在项目的GitHub仓库提交Issue

---

**注意**: Zeabur平台可能会更新配置方式，请以官方文档为准。本指南最后更新时间：2024年。

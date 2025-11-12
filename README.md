# 问卷分析系统

基于AI的问卷自动化分析系统，支持单选题、多选题的描述统计和交叉分析，并能自动生成分析报告。

## ✨ 功能特性

### 核心功能

- **数据上传**: 支持Excel问卷数据和JSON问卷结构上传
- **自动分析**:
  - 单选题频数统计和百分比计算
  - 多选题基数计算和选项统计
  - 交叉分析（单选×单选、单选×多选）
- **AI增强**:
  - 多模型支持（Claude、GPT-4等）
  - AI自动识别排序规则（识别"其他"等排除选项）
  - AI生成分析报告
  - 自定义Prompt模板
- **报告编辑**: 在线富文本编辑器，支持报告微调
- **数据导出**: 支持分步骤结果下载（JSON、CSV、HTML、PDF）

### 技术特性

- **前后端分离**: Vue 3 + FastAPI
- **容器化部署**: Docker + Zeabur部署
- **异步任务**: Celery + Redis处理AI调用
- **数据安全**: API Key加密存储，环境变量管理

## 📦 项目结构

```
questionnaire-analysis/
├── frontend/          # Vue 3 前端
│   ├── src/
│   │   ├── views/    # 页面组件
│   │   ├── components/ # 通用组件
│   │   ├── api/      # API封装
│   │   ├── stores/   # 状态管理
│   │   └── types/    # 类型定义
│   └── package.json
│
├── backend/           # FastAPI 后端
│   ├── app/
│   │   ├── api/      # API路由
│   │   ├── services/ # 业务逻辑
│   │   ├── models/   # 数据模型
│   │   ├── tasks/    # 异步任务
│   │   └── core/     # 核心配置
│   └── requirements.txt
│
├── docs/              # 文档
└── ques_analysis.py   # 原始分析脚本
```

## 🚀 快速开始

### 环境要求

- Node.js 18+
- Python 3.10+
- PostgreSQL 14+
- Redis 7+

### 本地开发

#### 1. 克隆项目

```bash
git clone <repository-url>
cd questionnaire-analysis
```

#### 2. 启动后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置数据库和Redis连接

# 启动服务
python -m app.main
# 或使用 uvicorn: uvicorn app.main:app --reload
```

后端将在 `http://localhost:8000` 运行，API文档访问 `http://localhost:8000/docs`

#### 3. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 配置环境变量
cp .env.example .env.development

# 启动开发服务器
npm run dev
```

前端将在 `http://localhost:5173` 运行

### 启动 Celery Worker（可选）

用于处理AI异步任务：

```bash
cd backend
celery -A app.tasks.celery_tasks worker --loglevel=info
```

## 📝 使用流程

### 1. 准备数据

#### Excel数据格式
- **单选题**: 一列存储答案（数值1-n表示选项序号）
- **多选题**: 问题列后紧跟多个选项列，每个选项列用0/1表示是否选中

#### JSON问卷结构格式
```json
{
  "survey_name": "调研名称",
  "questions": [
    {
      "question": "您的性别【单选】",
      "options": ["男", "女"]
    },
    {
      "question": "您关注的品种【多选】",
      "options": ["期货", "股票", "基金", "其他"]
    }
  ]
}
```

### 2. 系统操作流程

1. **创建项目**: 在首页创建新的分析项目
2. **上传数据**: 上传Excel数据和JSON结构文件
3. **配置分析**:
   - 配置交叉分析维度
   - 配置排序规则（手动或AI自动识别）
   - 配置AI模型和API Key
4. **执行分析**: 系统自动执行描述统计和交叉分析
5. **查看结果**: 查看图表和数据，支持分步骤下载
6. **生成报告**: AI自动生成分析报告
7. **编辑导出**: 在线编辑报告并导出

## 🌐 Zeabur部署

### 部署前准备

1. 注册 [Zeabur](https://zeabur.com) 账号
2. 将代码推送到GitHub仓库

### 部署步骤

详细部署步骤请查看: [Zeabur部署指南](./docs/DEPLOYMENT.md)

#### 快速概览

1. **创建Zeabur项目**
2. **部署后端**:
   - 连接GitHub仓库（backend目录）
   - 添加PostgreSQL服务
   - 添加Redis服务
   - 配置环境变量（FRONTEND_URL等）
3. **部署前端**:
   - 连接GitHub仓库（frontend目录）
   - 配置环境变量（VITE_API_BASE_URL指向后端）

### 环境变量配置

#### 后端环境变量

```env
FRONTEND_URL=https://your-frontend.zeabur.app
DATABASE_URL=postgresql://...  # Zeabur自动注入
REDIS_URL=redis://...          # Zeabur自动注入
FERNET_KEY=your-fernet-key     # 用于加密API Key
```

#### 前端环境变量

```env
VITE_API_BASE_URL=https://your-backend.zeabur.app
```

## 📚 API文档

启动后端服务后访问:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

主要API端点:
- `GET /api/v1/projects` - 获取项目列表
- `POST /api/v1/projects` - 创建项目
- `POST /api/v1/upload` - 上传文件
- `POST /api/v1/analysis` - 执行分析
- `GET /api/v1/results/{project_id}` - 获取分析结果
- `POST /api/v1/report` - 生成报告

## 🔐 安全说明

### API Key安全
- 前端不存储API Key，仅在当前会话传递
- 后端使用Fernet加密存储用户配置的API Key
- 环境变量通过Zeabur控制台配置，不提交到代码仓库

### 开发环境
- `.env`文件包含敏感信息，已添加到`.gitignore`
- 提供`.env.example`作为模板，不包含真实密钥
- 本地开发时复制`.env.example`并填入真实配置

## 📄 数据格式规范

详细的数据格式说明请查看: [数据格式规范](./docs/DATA_FORMAT.md)

## 🛠️ 开发说明

### 技术栈

**前端**:
- Vue 3 + TypeScript
- Element Plus UI组件库
- ECharts 图表库
- Pinia 状态管理
- Vite 构建工具

**后端**:
- FastAPI 框架
- SQLAlchemy ORM
- Celery 异步任务
- Pandas 数据处理
- OpenAI SDK AI集成

### 代码规范

- 前端使用TypeScript严格模式
- 后端使用类型提示
- 遵循RESTful API设计
- 详细的代码注释

## 📊 核心算法

### 单选题分析
1. 数值化处理
2. 剔除空值
3. 统计各选项数量
4. 计算百分比

### 多选题分析
1. 定位选项列（紧跟在问题列后）
2. 数值化处理（0/1）
3. 统计每个选项的选中数
4. 计算基数（至少选择一个选项的人数）
5. 计算百分比（基于有效响应数）

### 交叉分析
- 单选×单选: 使用pandas的crosstab功能
- 单选×多选: 对每个维度分别计算多选统计

详细算法说明请查看原始代码: `ques_analysis.py`

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📝 License

MIT License

## 📮 联系方式

如有问题，请通过以下方式联系:
- 提交 GitHub Issue
- 发送邮件至: [your-email@example.com]

---

**注意**: 本项目基于 `ques_analysis.py` 的核心分析逻辑开发，保留了原有的分析算法，并在此基础上增加了Web化、AI增强等功能。

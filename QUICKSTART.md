# 快速开始指南

本指南将帮助你快速启动和使用问卷分析系统。

## 📋 前置准备

### 环境要求
- **Node.js**: 18.0 或更高版本
- **Python**: 3.10 或更高版本
- **PostgreSQL**: 14.0 或更高版本（本地开发可选，生产环境必需）
- **Redis**: 7.0 或更高版本（可选，用于异步任务）

### 安装工具
```bash
# 检查Node.js版本
node --version

# 检查Python版本
python --version

# 安装虚拟环境工具（如果没有）
pip install virtualenv
```

## 🚀 本地开发

### 1. 启动后端服务

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Mac/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env

# 编辑.env文件，配置数据库连接（本地开发可使用SQLite）
# 如果使用SQLite，修改DATABASE_URL为：
# DATABASE_URL=sqlite:///./questionnaire.db

# 启动服务
python -m app.main
```

后端服务将在 **http://localhost:8000** 运行

访问API文档：**http://localhost:8000/docs**

### 2. 启动前端服务

```bash
# 新开一个终端，进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将在 **http://localhost:5173** 运行

## 📝 使用流程

### 步骤1：创建项目

1. 访问 http://localhost:5173
2. 点击"创建新项目"按钮
3. 输入项目名称和描述
4. 点击"确定"创建项目

### 步骤2：准备数据文件

#### Excel数据文件格式

**单选题示例：**
| 您的性别【单选】 | 您的年龄【单选】 |
|------------------|------------------|
| 1                | 3                |
| 2                | 2                |
| 1                | 1                |

说明：
- 列名为问题文本，建议以【单选】标识
- 数据值为数字1-n，表示选项序号（1=第一个选项）

**多选题示例：**
| 您关注的品种【多选】 | 螺纹钢 | 铁矿石 | 原油 | 黄金 | 其他 |
|---------------------|--------|--------|------|------|------|
|                     | 1      | 0      | 1    | 0    | 0    |
|                     | 0      | 1      | 1    | 1    | 0    |

说明：
- 问题列后紧跟选项列
- 数据值为0或1（1=选中，0=未选中）

#### JSON结构文件格式

```json
{
  "survey_name": "我的问卷调研",
  "questions": [
    {
      "question": "您的性别【单选】",
      "options": ["男", "女"]
    },
    {
      "question": "您关注的品种【多选】",
      "options": ["螺纹钢", "铁矿石", "原油", "黄金", "其他"]
    }
  ]
}
```

说明：
- `survey_name`：调研名称
- `questions`：问题数组
- 每个问题包含`question`（问题文本）和`options`（选项数组）

### 步骤3：上传文件

1. 进入项目，点击"上传数据"
2. 上传Excel数据文件
3. 上传JSON结构文件
4. 系统会自动验证数据格式

### 步骤4：配置分析

1. **配置交叉分析**：
   - 选择维度问题（question_1）：作为分组依据，必须是单选题
   - 选择分析问题（question_2）：要分析的问题，可以是单选或多选
   - 可添加多个交叉分析对

2. **配置排序规则**：
   - 系统会自动识别"其他"等排除选项
   - 也可手动指定排除选项

3. **配置AI设置**：
   - 选择AI模型（Claude、GPT-4等）
   - 输入API Key
   - 输入Base URL（如使用第三方代理）

### 步骤5：执行分析

点击"开始分析"按钮，系统将：
1. 执行描述统计分析
2. 执行交叉分析
3. 应用排序规则
4. 保存分析结果

### 步骤6：查看结果

在结果页面可以：
- 查看图表和数据表格
- 下载描述统计结果（JSON）
- 下载交叉分析结果（JSON/CSV）

### 步骤7：生成报告

1. 点击"生成AI报告"
2. 系统使用AI分析统计结果
3. 生成HTML格式的分析报告
4. 可在线编辑报告内容
5. 导出报告（HTML/PDF）

## 🔑 AI配置说明

### 支持的模型

1. **Claude Sonnet 4**（推荐）
   - 模型ID: `claude-sonnet-4-20250514`
   - 平衡性能和成本

2. **Claude Opus 4**
   - 模型ID: `claude-opus-4-20250514`
   - 最强性能

3. **GPT-4**
   - 模型ID: `gpt-4`
   - OpenAI官方模型

### API配置示例

**使用第三方Claude代理：**
```
API Key: sk-your-api-key-here
Base URL: https://api.v36.cm/v1
Model ID: claude-sonnet-4-20250514
```

**使用OpenAI官方：**
```
API Key: sk-your-openai-key
Base URL: https://api.openai.com/v1
Model ID: gpt-4
```

## 📊 示例数据

项目包含示例数据文件：

- `examples/survey_data_example.xlsx` - Excel数据示例
- `examples/survey_structure_example.json` - JSON结构示例

你可以使用这些文件进行测试。

## 🐛 常见问题

### 1. 后端启动失败

**问题**：`ModuleNotFoundError: No module named 'xxx'`

**解决**：确保已安装所有依赖
```bash
pip install -r requirements.txt
```

### 2. 数据库连接失败

**问题**：`could not connect to server`

**解决**：
- 本地开发使用SQLite，修改`.env`中的`DATABASE_URL`
- 或安装PostgreSQL并创建数据库

### 3. Excel上传失败

**问题**：列名不匹配

**解决**：
- 确保Excel列名与JSON中的`question`字段完全一致
- 包括【单选】【多选】标记

### 4. 交叉分析失败

**问题**：维度问题必须是单选题

**解决**：
- 只有单选题可以作为question_1（维度问题）
- question_2可以是单选或多选题

### 5. AI调用失败

**问题**：API Key无效或网络错误

**解决**：
- 检查API Key是否正确
- 检查Base URL是否可访问
- 确保网络可以访问AI服务

## 📚 更多文档

- [完整README](./README.md) - 项目介绍和功能说明
- [数据格式规范](./docs/DATA_FORMAT.md) - 详细的数据格式要求
- [Zeabur部署指南](./docs/DEPLOYMENT.md) - 生产环境部署步骤
- [API文档](http://localhost:8000/docs) - 后端API接口文档

## 💡 开发提示

### 后端开发

- 代码位置：`backend/app/`
- 核心服务：`backend/app/services/`
- API路由：`backend/app/api/v1/`
- 修改代码后会自动重启（debug模式）

### 前端开发

- 代码位置：`frontend/src/`
- 页面组件：`frontend/src/views/`
- API调用：`frontend/src/api/`
- 修改代码后会自动热更新

### 调试技巧

1. **查看后端日志**：终端会输出请求日志和错误信息
2. **查看API文档**：访问 http://localhost:8000/docs
3. **浏览器控制台**：查看前端请求和错误
4. **数据库工具**：使用DBeaver等工具查看数据库

## 🎯 下一步

- 尝试分析示例数据
- 导入你自己的问卷数据
- 自定义AI Prompt模板
- 部署到Zeabur生产环境

## 🤝 获取帮助

遇到问题？

1. 查看[常见问题](#常见问题)
2. 阅读[完整文档](./README.md)
3. 提交GitHub Issue
4. 查看后端日志寻找错误信息

---

祝你使用愉快！🎉

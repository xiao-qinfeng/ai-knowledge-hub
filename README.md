# 🧠 AI Knowledge Hub - 智能个人知识库管理系统

一个基于 AI 的个人知识管理系统，帮助您高效地组织、搜索和利用知识。

## ✨ 核心功能

- 📄 **智能文档解析** - 支持 PDF、Word、TXT、Markdown 等多种格式
- 🏷️ **自动分类标签** - AI 自动为内容分类和打标签
- 🔍 **语义搜索** - 基于向量相似度的智能搜索
- 💬 **智能问答** - 基于知识库的 AI 问答系统
- 📊 **知识图谱** - 可视化知识关联关系
- 🔄 **实时更新** - 支持知识库的增量更新

## 🏗️ 技术架构

```
Frontend (Streamlit/React)
     ↓
Backend (FastAPI)
     ↓
Vector Database (ChromaDB)
     ↓
AI Services (OpenAI/Claude/Ollama)
```

### AI 服务支持

系统支持三种 AI 服务：

- **OpenAI** - 配置 `OPENAI_API_KEY` 环境变量
- **Anthropic (Claude)** - 配置 `ANTHROPIC_API_KEY` 环境变量
- **Ollama** - 本地运行，配置 `OLLAMA_ENABLED=true`（详见 [Ollama 配置指南](OLLAMA_SETUP.md)）

系统会按优先级自动选择可用的服务（OpenAI > Anthropic > Ollama）。

## 🚀 快速开始

### 环境要求
- Python 3.9+
- AI 服务（三选一）：
  - OpenAI API Key
  - Anthropic API Key
  - 本地运行 Ollama（无需 API Key，详见 [Ollama 配置指南](OLLAMA_SETUP.md)）

### 安装步骤

1. 克隆项目
```bash
git clone <repository-url>
cd ai-knowledge-hub
```

2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate   # Windows
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 配置环境变量
```bash
# 创建 .env 文件（参考 .env.example 模板）
# 至少配置一个 AI 服务：
# - OPENAI_API_KEY=your_key (OpenAI)
# - ANTHROPIC_API_KEY=your_key (Anthropic)
# - OLLAMA_ENABLED=true (Ollama 本地运行，详见 OLLAMA_SETUP.md)
```

5. 初始化数据库
```bash
python scripts/init_db.py
```

6. 启动应用
```bash
# 启动后端服务
python backend/main.py

# 启动前端界面（新终端）
streamlit run frontend/app.py
```

访问 http://localhost:8501 开始使用！

## 📚 使用指南

### 1. 上传文档
- 支持拖拽上传多个文件
- 自动解析文档内容
- AI 生成摘要和标签

### 2. 搜索知识
- 自然语言搜索
- 语义相似度匹配
- 高级过滤选项

### 3. AI 问答
- 基于知识库的智能问答
- 支持多轮对话
- 引用来源追踪

### 4. 知识管理
- 手动编辑标签和分类
- 创建知识合集
- 导出和分享

## 🛠️ 开发指南

### 项目结构
```
ai-knowledge-hub/
├── backend/           # 后端 API 服务
│   ├── app/          # FastAPI 应用
│   ├── models/       # 数据模型
│   ├── services/     # 业务逻辑
│   └── utils/        # 工具函数
├── frontend/         # 前端界面
│   ├── src/          # 源代码
│   └── public/       # 静态资源
├── data/            # 数据存储
│   ├── uploads/     # 上传文件
│   └── chroma_db/   # 向量数据库
├── docs/            # 文档
└── scripts/         # 脚本工具
```

### API 文档
启动后端服务后，访问 http://localhost:8000/docs 查看完整 API 文档。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License
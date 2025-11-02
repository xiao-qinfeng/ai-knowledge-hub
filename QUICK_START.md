# 🚀 AI Knowledge Hub 快速开始指南

## 📋 项目概述

**AI Knowledge Hub** 是一个智能个人知识库管理系统，集成了：
- 📄 多格式文档解析 (PDF, Word, TXT, Markdown, HTML, CSV, Excel)
- 🤖 AI 内容分析 (摘要、关键词、分类、情感分析)
- 🔍 语义搜索和智能问答
- 📊 知识管理和可视化

## 🛠️ 环境要求

- Python 3.9+
- OpenAI API Key 或 Anthropic API Key (推荐)
- 或本地 Ollama (可选)

## ⚡ 快速启动

### 1. 安装依赖
```bash
# 克隆或进入项目目录
cd ai-knowledge-hub

# 安装依赖
pip3 install -r requirements.txt

# 或逐个安装核心依赖
pip3 install fastapi uvicorn streamlit
pip3 install chromadb sentence-transformers
pip3 install openai anthropic
pip3 install pypdf2 python-docx beautifulsoup4
```

### 2. 配置环境
```bash
# 复制环境配置文件
cp .env.example .env

# 编辑 .env 文件，添加你的 API Keys
# OPENAI_API_KEY=your_openai_key_here
# ANTHROPIC_API_KEY=your_anthropic_key_here
```

### 3. 一键启动
```bash
# 使用启动脚本（推荐）
python3 scripts/start.py

# 或手动启动
python3 scripts/init_db.py  # 初始化数据库
python3 backend/main.py     # 启动后端 (新终端)
streamlit run frontend/app.py  # 启动前端 (新终端)
```

### 4. 访问系统
- 前端界面: http://localhost:8501
- API 文档: http://localhost:8000/docs

## 🎯 核心功能使用

### 📄 文档上传和管理
1. 访问 "📄 文档管理" 页面
2. 拖拽或选择文件上传
3. 等待 AI 自动分析和处理
4. 查看分析结果和文档统计

### 🔍 智能搜索
1. 进入 "🔍 智能搜索" 页面
2. 输入自然语言查询
3. 使用高级选项筛选结果
4. 查看相关度和内容预览

### 💬 AI 问答
1. 打开 "💬 AI 问答" 页面
2. 输入基于知识库的问题
3. AI 会自动搜索相关内容并回答
4. 查看回答来源和相似度

### 📊 统计分析
1. 查看系统统计信息
2. 文件类型分布
3. 存储使用情况
4. AI 服务状态

## 🔧 配置选项

### API 服务配置
- **OpenAI**: 支持 GPT-3.5/GPT-4，推荐用于复杂分析
- **Anthropic**: Claude 系列模型，擅长长文本处理
- **本地模型**: 通过 Ollama，支持离线使用

### 向量化设置
- `CHUNK_SIZE`: 文档分块大小 (默认 1000)
- `CHUNK_OVERLAP`: 分块重叠 (默认 200)
- `EMBEDDING_MODEL`: 嵌入模型选择

### 文件支持
- PDF: PyPDF2 解析
- Word: python-docx 解析
- HTML: BeautifulSoup 清理
- Markdown: 原始格式保留
- CSV/Excel: pandas 转换

## 🚨 常见问题

### Q: 启动时提示 "模块不存在"
A: 确保已安装所有依赖，或尝试:
```bash
pip3 install -r requirements.txt
```

### Q: AI 分析功能不可用
A: 检查 .env 文件中的 API Key 配置，至少需要一个 AI 服务

### Q: 搜索结果不准确
A: 尝试:
- 调整文档分块大小
- 使用更具体的查询词
- 检查文档质量

### Q: 内存使用过高
A: 建议:
- 减小 CHUNK_SIZE
- 定期清理向量数据库
- 使用本地模型替代云端API

## 🔄 数据备份

```bash
# 备份向量数据库
cd data/chroma_db
tar -czf backup_$(date +%Y%m%d).tar.gz .

# 恢复数据库
tar -xzf backup_YYYYMMDD.tar.gz
```

## 📈 性能优化

1. **硬件要求**
   - RAM: 建议 8GB+
   - 存储: SSD 推荐
   - CPU: 多核处理器

2. **软件优化**
   - 使用 GPU 加速 (CUDA)
   - 调整并发参数
   - 缓存常用查询

3. **使用技巧**
   - 批量上传文档
   - 定期清理无用数据
   - 合理设置分块参数

## 🤝 下一步开发

### 短期计划
- [ ] 支持更多文档格式
- [ ] 添加文档版本管理
- [ ] 实现用户权限系统
- [ ] 优化搜索算法

### 长期规划
- [ ] 多用户协作功能
- [ ] 知识图谱可视化
- [ ] 移动端应用
- [ ] 企业级部署方案

## 📞 技术支持

如遇到问题，请检查:
1. 日志文件输出
2. API Key 有效性
3. 网络连接状态
4. 依赖版本兼容性

---

**享受您的智能知识管理体验！** 🧠✨
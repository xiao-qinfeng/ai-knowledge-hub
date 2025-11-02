# Ollama 集成配置指南

## 📖 简介

Ollama 是一个本地大语言模型（LLM）运行工具，可以让您在本地运行各种开源模型，无需依赖外部 API 服务。

## 🚀 安装 Ollama

### macOS

#### 方法 1：使用 Homebrew（推荐）
```bash
brew install ollama
```

#### 方法 2：直接下载
访问 [Ollama 官网](https://ollama.com/download) 下载 macOS 安装包

### Linux
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### Windows
访问 [Ollama 官网](https://ollama.com/download) 下载 Windows 安装包

## 🏃 启动 Ollama 服务

安装完成后，Ollama 服务通常会自动启动。如果没有，可以手动启动：

```bash
ollama serve
```

默认情况下，Ollama API 运行在 `http://localhost:11434`

## 📥 下载模型

在首次使用之前，需要下载模型：

```bash
# 推荐的通用模型
ollama pull llama2      # 平衡性能和资源占用
ollama pull llama3      # 较新版本，性能更好
ollama pull mistral     # 高质量开源模型

# 代码专用模型
ollama pull codellama   # 专为代码生成和理解优化

# 轻量级模型（适合低配置机器）
ollama pull phi         # 轻量级模型
ollama pull gemma        # Google 轻量级模型
```

### 查看已安装的模型
```bash
ollama list
```

### 删除模型
```bash
ollama rm <model_name>
```

## ⚙️ 配置环境变量

在项目的 `.env` 文件中添加以下配置：

```bash
# 启用 Ollama
OLLAMA_ENABLED=true

# Ollama API 地址（默认：http://localhost:11434）
OLLAMA_BASE_URL=http://localhost:11434

# 使用的模型名称（默认：llama2）
OLLAMA_MODEL=llama2
```

### 完整配置示例

```bash
# 如果使用 OpenAI，配置 OPENAI_API_KEY
OPENAI_API_KEY=sk-...

# 如果使用 Anthropic，配置 ANTHROPIC_API_KEY
ANTHROPIC_API_KEY=sk-ant-...

# Ollama 配置（本地运行）
OLLAMA_ENABLED=true
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
```

## 🔄 AI 服务优先级

系统会按以下优先级选择 AI 服务：

1. **OpenAI** - 如果配置了 `OPENAI_API_KEY`
2. **Anthropic** - 如果配置了 `ANTHROPIC_API_KEY`
3. **Ollama** - 如果启用了 `OLLAMA_ENABLED=true`

如果配置了多个服务，系统会优先使用优先级高的服务。

## 🧪 测试 Ollama

### 1. 测试 Ollama 服务是否运行

```bash
# 检查 Ollama 服务
curl http://localhost:11434/api/tags
```

### 2. 测试模型生成

```bash
curl http://localhost:11434/api/generate -d '{
  "model": "llama2",
  "prompt": "你好，请用中文回答",
  "stream": false
}'
```

### 3. 使用 Ollama CLI 测试

```bash
ollama run llama2
# 然后输入问题测试
```

## 📊 模型推荐

根据您的需求选择合适的模型：

| 模型 | 推荐场景 | 内存要求 | 特点 |
|------|---------|---------|------|
| **llama2** | 通用场景 | 8GB+ | 平衡性能和资源占用 |
| **llama3** | 高质量需求 | 12GB+ | 更新的版本，性能更好 |
| **mistral** | 高质量文本 | 12GB+ | 高质量开源模型 |
| **codellama** | 代码相关 | 12GB+ | 专为代码优化 |
| **phi** | 轻量级 | 4GB+ | 资源占用低 |
| **gemma** | 轻量级 | 4GB+ | Google 轻量级模型 |

## 🔧 故障排除

### 问题 1：无法连接到 Ollama 服务

**症状**：`无法连接到 Ollama 服务: http://localhost:11434`

**解决方案**：
1. 确保 Ollama 服务正在运行：
   ```bash
   ollama serve
   ```
2. 检查端口是否正确（默认 11434）
3. 如果使用了自定义端口，更新 `OLLAMA_BASE_URL`

### 问题 2：模型不存在

**症状**：`model 'xxx' not found`

**解决方案**：
```bash
# 下载缺失的模型
ollama pull <model_name>
```

### 问题 3：响应速度慢

**可能原因和解决方案**：
- **CPU 模式**：Ollama 在 CPU 上运行较慢，建议至少 16GB RAM
- **模型太大**：尝试使用更小的模型（如 `phi` 或 `gemma`）
- **系统负载**：关闭其他占用资源的程序

### 问题 4：内存不足

**解决方案**：
- 使用更小的模型
- 增加系统内存
- 关闭其他应用程序

### 问题 5：配置未生效

**解决方案**：
1. 确认 `.env` 文件在项目根目录
2. 重启后端服务
3. 检查环境变量是否正确加载：
   ```python
   import os
   print(os.getenv("OLLAMA_ENABLED"))
   ```

## 📝 使用示例

### Python 代码中直接调用

```python
import httpx

async def call_ollama(prompt: str):
    async with httpx.AsyncClient(timeout=300.0) as client:
        response = await client.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama2",
                "prompt": prompt,
                "stream": False
            }
        )
        return response.json()["response"]
```

### 在项目中使用

配置好环境变量后，系统会自动使用 Ollama：

1. **文档分析**：上传文档后，AI 分析功能会使用 Ollama
2. **智能问答**：问答功能会使用 Ollama 生成回答
3. **内容摘要**：摘要生成会使用 Ollama

## 🔒 安全性说明

- Ollama 在本地运行，数据不会上传到外部服务器
- 适合处理敏感数据
- 无需 API Key，完全免费使用

## 📚 更多资源

- [Ollama 官网](https://ollama.com)
- [Ollama GitHub](https://github.com/ollama/ollama)
- [可用模型列表](https://ollama.com/library)
- [API 文档](https://github.com/ollama/ollama/blob/main/docs/api.md)

## 💡 最佳实践

1. **选择合适的模型**：根据任务需求选择模型，不要盲目使用大模型
2. **优化提示词**：清晰、具体的提示词能获得更好的结果
3. **批量处理**：对于大量文档，考虑使用批量处理以减少调用次数
4. **监控资源**：注意 CPU 和内存使用情况，避免系统过载
5. **模型管理**：定期清理不需要的模型以节省磁盘空间

---

**提示**：如果在使用过程中遇到问题，请查看项目日志或提交 Issue。


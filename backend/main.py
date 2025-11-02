"""
AI Knowledge Hub 主应用
FastAPI 后端服务
"""

import os
import sys
import asyncio
from typing import List, Dict, Any, Optional
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

# 添加项目路径
sys.path.append(str(Path(__file__).parent))

from services.document_processor import DocumentProcessor
from services.ai_analyzer import AIAnalyzer
from services.vector_store import VectorStore

# 初始化 FastAPI 应用
app = FastAPI(
    title="AI Knowledge Hub API",
    description="智能个人知识库管理系统",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局服务实例
doc_processor = None
ai_analyzer = None
vector_store = None

# 数据模型
class DocumentAnalysis(BaseModel):
    filename: str
    summary: str
    keywords: List[str]
    classification: Dict[str, Any]
    tags: List[str]
    entities: Dict[str, List[str]]
    sentiment: Dict[str, float]

class SearchRequest(BaseModel):
    query: str
    n_results: int = 5
    filters: Optional[Dict[str, Any]] = None

class SearchResponse(BaseModel):
    results: List[Dict[str, Any]]
    total_results: int
    query_time: float

# 启动事件
@app.on_event("startup")
async def startup_event():
    """应用启动时初始化服务"""
    global doc_processor, ai_analyzer, vector_store

    try:
        print("🚀 正在启动 AI Knowledge Hub...")

        # 初始化服务
        print("📄 初始化文档处理器...")
        doc_processor = DocumentProcessor()

        print("🤖 初始化 AI 分析器...")
        ai_analyzer = AIAnalyzer()

        print("🗄️ 初始化向量数据库...")
        vector_store = VectorStore()

        # 确保数据目录存在
        os.makedirs("data/uploads", exist_ok=True)
        os.makedirs("data/chroma_db", exist_ok=True)

        print("✅ 所有服务初始化完成！")
        print("🌐 API 文档: http://localhost:8000/docs")
        print("🎯 前端界面: http://localhost:8501")

    except Exception as e:
        print(f"❌ 启动失败: {str(e)}")
        raise

# 健康检查
@app.get("/")
async def root():
    """根路径 - 服务状态"""
    return {
        "status": "running",
        "service": "AI Knowledge Hub",
        "version": "1.0.0",
        "message": "🧠 智能个人知识库管理系统正在运行"
    }

@app.get("/health")
async def health_check():
    """健康检查接口"""
    try:
        # 检查各个服务的状态
        services_status = {
            "document_processor": doc_processor is not None,
            "ai_analyzer": ai_analyzer is not None,
            "vector_store": vector_store is not None
        }

        # 获取向量数据库统计
        vector_stats = {}
        if vector_store:
            vector_stats = await vector_store.get_stats()

        return {
            "status": "healthy",
            "services": services_status,
            "vector_db_stats": vector_stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"健康检查失败: {str(e)}")

# 文档上传和处理
@app.post("/upload")
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """上传并处理文档"""
    try:
        # 检查文件类型
        allowed_extensions = {'.pdf', '.docx', '.txt', '.md', '.html', '.csv', '.xlsx'}
        file_ext = Path(file.filename).suffix.lower()

        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的文件类型。支持的类型: {', '.join(allowed_extensions)}"
            )

        # 保存上传的文件
        upload_path = Path("data/uploads") / file.filename
        with open(upload_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        # 异步处理文档
        def process_document_async():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(process_document(str(upload_path)))
            finally:
                loop.close()

        background_tasks.add_task(process_document_async)

        return {
            "message": "文件上传成功，正在后台处理...",
            "filename": file.filename,
            "file_path": str(upload_path),
            "file_size": len(content)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")

async def process_document(file_path: str):
    """处理文档的内部函数"""
    try:
        print(f"🔄 开始处理文档: {file_path}")

        # 1. 解析文档
        doc_result = await doc_processor.process_file(file_path)
        print(f"📄 文档解析完成，生成 {doc_result['total_chunks']} 个块")

        # 2. AI 分析
        analysis = await ai_analyzer.analyze_document(
            doc_result['documents'][0].page_content if doc_result['documents'] else "",
            doc_result['metadata']['filename']
        )
        print("🤖 AI 分析完成")

        # 3. 存储到向量数据库
        # 为每个文档块添加 AI 分析结果到元数据
        enhanced_documents = []
        for doc in doc_result['documents']:
            enhanced_metadata = {
                **doc.metadata,
                "ai_analysis": analysis,
                "processed_time": doc_result['processing_time']
            }
            enhanced_documents.append(
                doc.__class__(page_content=doc.page_content, metadata=enhanced_metadata)
            )

        await vector_store.add_documents(enhanced_documents)
        print(f"🗄️ 文档已存储到向量数据库")

        print(f"✅ 文档处理完成: {file_path}")

    except Exception as e:
        print(f"❌ 文档处理失败 {file_path}: {str(e)}")

# 文档搜索
@app.post("/search", response_model=SearchResponse)
async def search_documents(request: SearchRequest):
    """搜索文档"""
    try:
        import time
        start_time = time.time()

        results = await vector_store.search(
            query=request.query,
            n_results=request.n_results,
            filter_dict=request.filters
        )

        search_time = time.time() - start_time

        return SearchResponse(
            results=results,
            total_results=len(results),
            query_time=search_time
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")

# 获取文档详情
@app.get("/document/{doc_id}")
async def get_document(doc_id: str):
    """根据ID获取文档详情"""
    try:
        document = await vector_store.get_document_by_id(doc_id)
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")

        return document

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取文档失败: {str(e)}")

# 删除文档
@app.delete("/document/{doc_id}")
async def delete_document(doc_id: str):
    """删除文档"""
    try:
        await vector_store.delete_document(doc_id)
        return {"message": "文档删除成功"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除文档失败: {str(e)}")

# 批量删除
@app.delete("/documents/batch")
async def delete_documents_batch(filters: Dict[str, Any]):
    """根据过滤条件批量删除文档"""
    try:
        await vector_store.delete_by_filter(filters)
        return {"message": "批量删除成功"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"批量删除失败: {str(e)}")

# 获取统计信息
@app.get("/stats")
async def get_statistics():
    """获取知识库统计信息"""
    try:
        stats = await vector_store.get_stats()

        # 添加额外的统计信息
        stats.update({
            "supported_file_types": ['.pdf', '.docx', '.txt', '.md', '.html', '.csv', '.xlsx'],
            "ai_services": {
                "openai_available": bool(os.getenv("OPENAI_API_KEY")),
                "anthropic_available": bool(os.getenv("ANTHROPIC_API_KEY")),
                "ollama_available": os.getenv("OLLAMA_ENABLED", "false").lower() == "true",
                "ollama_base_url": os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
                "ollama_model": os.getenv("OLLAMA_MODEL", "llama2")
            }
        })

        return stats

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")

# AI 问答
@app.post("/ask")
async def ask_question(question: str, n_results: int = 3):
    """基于知识库的 AI 问答"""
    try:
        # 1. 搜索相关文档
        search_results = await vector_store.search(question, n_results)

        if not search_results:
            return {
                "answer": "抱歉，我在知识库中没有找到相关信息来回答您的问题。",
                "sources": []
            }

        # 2. 构建上下文
        context = "\n\n".join([result["content"] for result in search_results])

        # 3. 调用 AI 生成回答
        prompt = f"""
基于以下知识库内容回答用户问题：

知识库内容：
{context}

用户问题：{question}

请基于提供的内容给出准确、简洁的回答。如果信息不足以回答，请说明需要更多信息。
"""

        answer = await ai_analyzer._call_ai(prompt, temperature=0.3)

        return {
            "answer": answer,
            "sources": [
                {
                    "id": result["id"],
                    "filename": result["metadata"].get("filename", "unknown"),
                    "similarity": result.get("similarity_score", 0)
                }
                for result in search_results
            ]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI 问答失败: {str(e)}")

# 获取所有文件列表
@app.get("/files")
async def get_files():
    """获取知识库中的所有文件"""
    try:
        # 获取所有文档，然后按文件名分组
        all_docs = await vector_store.get_documents_by_filter({})
        files = {}

        for doc in all_docs:
            filename = doc["metadata"].get("filename", "unknown")
            if filename not in files:
                files[filename] = {
                    "filename": filename,
                    "file_type": doc["metadata"].get("file_type", ""),
                    "upload_time": doc["metadata"].get("created_time", ""),
                    "chunk_count": 0,
                    "analysis": doc["metadata"].get("ai_analysis", {})
                }
            files[filename]["chunk_count"] += 1

        return {"files": list(files.values())}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取文件列表失败: {str(e)}")

if __name__ == "__main__":
    print("🧠 启动 AI Knowledge Hub 后端服务...")

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
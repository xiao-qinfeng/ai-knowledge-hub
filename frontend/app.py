"""
AI Knowledge Hub 前端界面
使用 Streamlit 构建的 Web 应用
"""

import os
import sys
import time
import requests
from pathlib import Path
from typing import List, Dict, Any
import json

import streamlit as st
import pandas as pd

# 添加后端路径
sys.path.append(str(Path(__file__).parent.parent / "backend"))

# 页面配置
st.set_page_config(
    page_title="🧠 AI Knowledge Hub",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }

    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        text-align: center;
    }

    .search-result {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #4a90e2;
    }

    .upload-area {
        border: 2px dashed #4a90e2;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

# 配置
API_BASE_URL = "http://localhost:8000"

def init_session_state():
    """初始化会话状态"""
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'home'
    if 'search_history' not in st.session_state:
        st.session_state.search_history = []
    if 'upload_status' not in st.session_state:
        st.session_state.upload_status = []

def api_request(endpoint: str, method: str = "GET", data: Dict = None, files: Dict = None):
    """API 请求封装"""
    url = f"{API_BASE_URL}{endpoint}"

    try:
        if method == "GET":
            response = requests.get(url, timeout=10)
        elif method == "POST":
            if files:
                response = requests.post(url, files=files, timeout=30)
            else:
                response = requests.post(url, json=data, timeout=10)
        elif method == "DELETE":
            response = requests.delete(url, json=data, timeout=10)

        response.raise_for_status()
        return response.json()

    except requests.exceptions.ConnectionError:
        st.error("❌ 无法连接到后端服务，请确保服务正在运行")
        return None
    except requests.exceptions.RequestException as e:
        st.error(f"❌ 请求失败: {str(e)}")
        return None

def render_header():
    """渲染页面头部"""
    st.markdown("""
    <div class="main-header">
        <h1>🧠 AI Knowledge Hub</h1>
        <p>智能个人知识库管理系统</p>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar():
    """渲染侧边栏"""
    st.sidebar.title("🧠 导航菜单")

    # 页面导航
    page = st.sidebar.selectbox(
        "选择功能页面",
        [
            "🏠 首页",
            "📄 文档管理",
            "🔍 智能搜索",
            "💬 AI 问答",
            "📊 统计信息",
            "⚙️ 系统设置"
        ]
    )

    # 页面映射
    page_map = {
        "🏠 首页": "home",
        "📄 文档管理": "documents",
        "🔍 智能搜索": "search",
        "💬 AI 问答": "chat",
        "📊 统计信息": "stats",
        "⚙️ 系统设置": "settings"
    }

    st.session_state.current_page = page_map.get(page, "home")

    # 快速统计
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 快速统计")

    stats = api_request("/stats")
    if stats:
        st.sidebar.metric("📄 总文档数", stats.get("total_documents", 0))
        st.sidebar.metric("📁 总文件数", stats.get("total_files", 0))

def render_home():
    """渲染首页"""
    st.markdown("## 🌟 欢迎使用 AI Knowledge Hub")

    # 系统状态检查
    col1, col2, col3, col4 = st.columns(4)

    health = api_request("/health")
    if health:
        with col1:
            st.metric("🟢 系统状态", "正常" if health.get("status") == "healthy" else "异常")
        with col2:
            st.metric("🤖 AI 服务", "可用" if health.get("services", {}).get("ai_analyzer") else "不可用")
        with col3:
            st.metric("🗄️ 向量数据库", "正常" if health.get("services", {}).get("vector_store") else "异常")
        with col4:
            st.metric("📄 文档处理", "正常" if health.get("services", {}).get("document_processor") else "异常")

    # 功能介绍
    st.markdown("## ✨ 核心功能")

    feature_col1, feature_col2, feature_col3 = st.columns(3)

    with feature_col1:
        st.markdown("""
        ### 📄 智能文档管理
        - 支持多种文档格式
        - AI 自动分析和分类
        - 智能标签和摘要
        """)

    with feature_col2:
        st.markdown("""
        ### 🔍 语义搜索
        - 自然语言搜索
        - 向量相似度匹配
        - 上下文理解
        """)

    with feature_col3:
        st.markdown("""
        ### 💬 AI 智能问答
        - 基于知识库回答
        - 多轮对话支持
        - 引用来源追踪
        """)

    # 最近活动
    st.markdown("## 📈 最近活动")

    if st.session_state.upload_status:
        st.write("最近上传的文件：")
        for status in st.session_state.upload_status[-5:]:  # 显示最近5个
            st.write(f"✅ {status['filename']} ({status['file_size']} bytes)")

def render_documents():
    """渲染文档管理页面"""
    st.markdown("## 📄 文档管理")

    tab1, tab2 = st.tabs(["📤 上传文档", "📋 文档列表"])

    with tab1:
        st.markdown("### 上传新文档")

        uploaded_files = st.file_uploader(
            "选择文档文件",
            type=['pdf', 'docx', 'txt', 'md', 'html', 'csv', 'xlsx'],
            accept_multiple_files=True,
            help="支持 PDF, Word, 文本, Markdown, HTML, CSV, Excel 格式"
        )

        if uploaded_files:
            if st.button("🚀 开始上传", type="primary"):
                for uploaded_file in uploaded_files:
                    files = {"file": uploaded_file}
                    result = api_request("/upload", method="POST", files=files)

                    if result:
                        st.success(f"✅ {uploaded_file.name} 上传成功！")
                        st.session_state.upload_status.append({
                            "filename": uploaded_file.name,
                            "file_size": uploaded_file.size,
                            "upload_time": time.time()
                        })
                    else:
                        st.error(f"❌ {uploaded_file.name} 上传失败")

    with tab2:
        st.markdown("### 知识库文档列表")

        files_data = api_request("/files")
        if files_data and files_data.get("files"):
            files = files_data["files"]

            if files:
                # 创建数据框
                df = pd.DataFrame(files)

                # 显示统计信息
                st.metric("📁 总文件数", len(files))

                # 按文件类型统计
                file_types = df['file_type'].value_counts()
                st.bar_chart(file_types)

                # 文件列表
                for file_info in files:
                    with st.expander(f"📄 {file_info['filename']}"):
                        col1, col2 = st.columns([3, 1])

                        with col1:
                            st.write(f"**文件类型**: {file_info['file_type']}")
                            st.write(f"**上传时间**: {file_info['upload_time']}")
                            st.write(f"**文档块数**: {file_info['chunk_count']}")

                        with col2:
                            if st.button("🗑️ 删除", key=f"delete_{file_info['filename']}"):
                                # 根据文件名删除（这里可能需要后端支持按文件名删除）
                                st.warning("删除功能待实现")

                        # 显示AI分析结果
                        analysis = file_info.get('analysis', {})
                        if analysis:
                            st.write("**AI 分析结果**:")
                            st.write(f"- 摘要: {analysis.get('summary', 'N/A')[:100]}...")
                            if analysis.get('keywords'):
                                st.write(f"- 关键词: {', '.join(analysis['keywords'][:5])}")
            else:
                st.info("📭 知识库中暂无文档，请先上传一些文档")
        else:
            st.error("❌ 无法获取文档列表")

def render_search():
    """渲染搜索页面"""
    st.markdown("## 🔍 智能搜索")

    # 搜索表单
    col1, col2 = st.columns([4, 1])

    with col1:
        search_query = st.text_input(
            "💡 输入搜索关键词或问题",
            placeholder="例如：人工智能的发展历史",
            help="使用自然语言搜索，AI 会理解语义并找到相关内容"
        )

    with col2:
        n_results = st.number_input("结果数量", min_value=1, max_value=20, value=5)

    # 搜索选项
    with st.expander("🔧 高级搜索选项"):
        col1, col2 = st.columns(2)

        with col1:
            file_type_filter = st.selectbox(
                "文件类型筛选",
                ["全部", ".pdf", ".docx", ".txt", ".md", ".html", ".csv", ".xlsx"]
            )

        with col2:
            sort_by = st.selectbox("排序方式", ["相关性", "时间", "文件名"])

    if st.button("🔍 开始搜索", type="primary") and search_query:
        with st.spinner("🤖 AI 正在搜索..."):
            search_data = {
                "query": search_query,
                "n_results": n_results
            }

            # 添加文件类型过滤
            if file_type_filter != "全部":
                search_data["filters"] = {"file_type": file_type_filter}

            result = api_request("/search", method="POST", data=search_data)

            if result:
                results = result.get("results", [])
                query_time = result.get("query_time", 0)

                st.success(f"✅ 找到 {len(results)} 个相关结果 (用时 {query_time:.2f}s)")

                # 保存搜索历史
                st.session_state.search_history.append({
                    "query": search_query,
                    "results_count": len(results),
                    "timestamp": time.time()
                })

                # 显示搜索结果
                for i, search_result in enumerate(results):
                    with st.expander(f"📄 结果 {i+1}: {search_result.get('metadata', {}).get('filename', 'Unknown')}"):
                        metadata = search_result.get("metadata", {})

                        col1, col2 = st.columns([4, 1])

                        with col1:
                            st.markdown(f"**文件名**: {metadata.get('filename', 'Unknown')}")
                            st.markdown(f"**文件类型**: {metadata.get('file_type', 'Unknown')}")
                            st.markdown(f"**相似度**: {search_result.get('similarity_score', 0):.2f}")

                        with col2:
                            if st.button("🗑️ 删除", key=f"delete_result_{i}"):
                                delete_result = api_request(f"/document/{search_result['id']}", method="DELETE")
                                if delete_result:
                                    st.success("删除成功")
                                    st.experimental_rerun()

                        st.markdown("**内容预览**:")
                        st.write(search_result.get('content', 'No content')[:500] + "...")
            else:
                st.error("❌ 搜索失败，请稍后重试")

    # 搜索历史
    if st.session_state.search_history:
        st.markdown("### 🔍 搜索历史")

        history_df = pd.DataFrame(st.session_state.search_history[-10:])  # 最近10次
        if not history_df.empty:
            history_df['时间'] = pd.to_datetime(history_df['timestamp'], unit='s').dt.strftime('%H:%M:%S')
            history_df = history_df[['时间', 'query', 'results_count']]
            history_df.columns = ['搜索时间', '查询', '结果数']
            st.dataframe(history_df, use_container_width=True)

def render_chat():
    """渲染AI问答页面"""
    st.markdown("## 💬 AI 智能问答")

    st.markdown("""
    💡 **提示**: 基于你的知识库内容回答问题。如果没有相关内容，AI会告诉你需要更多信息。
    """)

    # 聊天历史
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # 显示聊天历史
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message["role"] == "assistant" and "sources" in message:
                with st.expander("📚 参考来源"):
                    for source in message["sources"]:
                        st.write(f"📄 {source['filename']} (相似度: {source['similarity']:.2f})")

    # 用户输入
    if prompt := st.chat_input("💭 请输入你的问题..."):
        # 添加用户消息
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # AI 回答
        with st.chat_message("assistant"):
            with st.spinner("🤖 AI 正在思考..."):
                result = api_request("/ask", method="POST", data={"question": prompt, "n_results": 3})

                if result:
                    answer = result.get("answer", "抱歉，无法回答这个问题。")
                    sources = result.get("sources", [])

                    st.markdown(answer)

                    # 显示来源
                    if sources:
                        with st.expander("📚 参考来源"):
                            for source in sources:
                                st.write(f"📄 {source['filename']} (相似度: {source['similarity']:.2f})")

                    # 保存到聊天历史
                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })
                else:
                    st.error("❌ AI 回答失败，请稍后重试")

    # 清空聊天按钮
    if st.session_state.chat_messages and st.button("🗑️ 清空聊天记录"):
        st.session_state.chat_messages = []

def render_stats():
    """渲染统计信息页面"""
    st.markdown("## 📊 系统统计信息")

    stats = api_request("/stats")
    if not stats:
        st.error("❌ 无法获取统计信息")
        return

    # 基础统计
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("📄 总文档数", stats.get("total_documents", 0))

    with col2:
        st.metric("📁 总文件数", stats.get("total_files", 0))

    with col3:
        st.metric("💾 存储路径", stats.get("storage_path", ""))

    with col4:
        st.metric("🕐 最后更新", stats.get("last_updated", ""))

    # 文件类型分布
    file_types = stats.get("file_types", {})
    if file_types:
        st.markdown("### 📈 文件类型分布")

        df_file_types = pd.DataFrame(list(file_types.items()), columns=['文件类型', '数量'])
        st.bar_chart(df_file_types.set_index('文件类型'))

    # AI 服务状态
    st.markdown("### 🤖 AI 服务状态")
    ai_services = stats.get("ai_services", {})

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"**OpenAI**: {'✅ 可用' if ai_services.get('openai_available') else '❌ 不可用'}")

    with col2:
        st.markdown(f"**Anthropic**: {'✅ 可用' if ai_services.get('anthropic_available') else '❌ 不可用'}")

    with col3:
        ollama_status = ai_services.get('ollama_available', False)
        ollama_model = ai_services.get('ollama_model', 'N/A')
        st.markdown(f"**Ollama**: {'✅ 可用' if ollama_status else '❌ 不可用'}")
        if ollama_status:
            st.markdown(f"*模型: {ollama_model}*")

    # 支持的文件类型
    st.markdown("### 📋 支持的文件类型")
    supported_types = stats.get("supported_file_types", [])
    if supported_types:
        st.write(", ".join(supported_types))

def render_settings():
    """渲染设置页面"""
    st.markdown("## ⚙️ 系统设置")

    st.markdown("### 🔗 API 配置")
    st.info("""
    请在环境变量中配置以下 API Keys:
    - `OPENAI_API_KEY`: OpenAI API 密钥
    - `ANTHROPIC_API_KEY`: Anthropic API 密钥
    - `OLLAMA_ENABLED`: 设置为 `true` 启用 Ollama（需要本地运行 Ollama 服务）
    - `OLLAMA_BASE_URL`: Ollama API 地址（默认: http://localhost:11434）
    - `OLLAMA_MODEL`: 使用的模型名称（默认: llama2）
    """)

    st.markdown("### 📁 数据目录")
    st.code("""
    data/
    ├── uploads/        # 上传的文件
    ├── chroma_db/      # 向量数据库
    └── embeddings_cache/  # 嵌入模型缓存
    """)

    st.markdown("### 🔄 系统管理")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔄 重启后端服务", type="secondary"):
            st.warning("重启功能待实现")

    with col2:
        if st.button("🗑️ 清空知识库", type="secondary"):
            if st.checkbox("确认清空所有数据"):
                st.warning("清空功能待实现")

def main():
    """主函数"""
    init_session_state()
    render_header()
    render_sidebar()

    # 根据选择的页面渲染对应内容
    if st.session_state.current_page == "home":
        render_home()
    elif st.session_state.current_page == "documents":
        render_documents()
    elif st.session_state.current_page == "search":
        render_search()
    elif st.session_state.current_page == "chat":
        render_chat()
    elif st.session_state.current_page == "stats":
        render_stats()
    elif st.session_state.current_page == "settings":
        render_settings()

if __name__ == "__main__":
    main()
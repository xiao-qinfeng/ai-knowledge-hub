#!/usr/bin/env python3
"""
AI Knowledge Hub 简化后端服务
不需要外部依赖，提供基础的 API 功能
"""

import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from urllib.parse import parse_qs
import http.server
import socketserver
import threading

# 导入我们的简化模块
from demo_simple import SimpleKnowledgeBase

class SimpleAPIHandler(http.server.SimpleHTTPRequestHandler):
    """简化的 API 请求处理器"""

    def __init__(self, *args, **kwargs):
        # 初始化知识库
        if not hasattr(SimpleAPIHandler, 'kb'):
            SimpleAPIHandler.kb = SimpleKnowledgeBase()

        super().__init__(*args, **kwargs)

    def do_GET(self):
        """处理 GET 请求"""
        if self.path == '/':
            self.send_json_response({
                "status": "running",
                "service": "AI Knowledge Hub (简化版)",
                "version": "1.0.0-simple",
                "message": "🧠 智能个人知识库管理系统正在运行 (简化版)"
            })

        elif self.path == '/health':
            self.send_json_response({
                "status": "healthy",
                "services": {
                    "document_processor": True,
                    "ai_analyzer": True,
                    "vector_store": False,  # 简化版不支持
                    "knowledge_base": True
                },
                "vector_db_stats": self.kb.get_stats()
            })

        elif self.path == '/stats':
            self.send_json_response(self.kb.get_stats())

        elif self.path.startswith('/documents'):
            docs = []
            for doc in self.kb.documents:
                docs.append({
                    'id': doc['id'],
                    'filename': doc['filename'],
                    'category': doc['analysis']['category'],
                    'word_count': doc['processed_data']['word_count'],
                    'added_time': doc['added_time']
                })
            self.send_json_response({"documents": docs})

        else:
            self.send_404()

    def do_POST(self):
        """处理 POST 请求"""
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        try:
            if self.path == '/upload':
                # 简化的文档上传
                data = json.loads(post_data.decode('utf-8'))
                content = data.get('content', '')
                filename = data.get('filename', 'document.txt')

                if content.strip():
                    doc_id = self.kb.add_document(content, filename)
                    self.send_json_response({
                        "message": "文档添加成功",
                        "document_id": doc_id,
                        "filename": filename,
                        "word_count": len(content.split())
                    })
                else:
                    self.send_error_response(400, "文档内容不能为空")

            elif self.path == '/search':
                data = json.loads(post_data.decode('utf-8'))
                query = data.get('query', '')
                n_results = data.get('n_results', 5)

                if query.strip():
                    results = self.kb.search(query)
                    formatted_results = []

                    for result in results[:n_results]:
                        doc = result['document']
                        formatted_results.append({
                            'id': doc['id'],
                            'content': doc['content'][:200] + "...",
                            'filename': doc['filename'],
                            'metadata': doc['metadata'] if 'metadata' in doc else {},
                            'similarity_score': result['score']
                        })

                    self.send_json_response({
                        'results': formatted_results,
                        'total_results': len(results),
                        'query': query
                    })
                else:
                    self.send_error_response(400, "搜索查询不能为空")

            elif self.path == '/ask':
                data = json.loads(post_data.decode('utf-8'))
                question = data.get('question', '')

                if question.strip():
                    results = self.kb.search(question)

                    if results:
                        best_result = results[0]
                        doc = best_result['document']

                        # 生成简单的回答
                        answer = f"根据 {doc['filename']}，{doc['analysis']['summary']}"

                        self.send_json_response({
                            'answer': answer,
                            'sources': [{
                                'id': doc['id'],
                                'filename': doc['filename'],
                                'similarity': best_result['score']
                            }],
                            'question': question
                        })
                    else:
                        self.send_json_response({
                            'answer': "抱歉，我在知识库中没有找到相关信息来回答您的问题。",
                            'sources': [],
                            'question': question
                        })
                else:
                    self.send_error_response(400, "问题不能为空")

            else:
                self.send_404()

        except json.JSONDecodeError:
            self.send_error_response(400, "无效的 JSON 数据")
        except Exception as e:
            self.send_error_response(500, f"服务器错误: {str(e)}")

    def do_DELETE(self):
        """处理 DELETE 请求"""
        if self.path.startswith('/document/'):
            doc_id = self.path.split('/')[-1]
            # 删除文档（简化版）
            original_count = len(self.kb.documents)
            self.kb.documents = [doc for doc in self.kb.documents if doc['id'] != doc_id]

            if len(self.kb.documents) < original_count:
                self.send_json_response({"message": "文档删除成功"})
            else:
                self.send_404()
        else:
            self.send_404()

    def send_json_response(self, data: Dict[str, Any], status_code: int = 200):
        """发送 JSON 响应"""
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()

        response_data = json.dumps(data, ensure_ascii=False, indent=2)
        self.wfile.write(response_data.encode('utf-8'))

    def send_error_response(self, status_code: int, message: str):
        """发送错误响应"""
        self.send_json_response({
            "error": True,
            "message": message,
            "status_code": status_code
        }, status_code)

    def send_404(self):
        """发送 404 错误"""
        self.send_error_response(404, "接口不存在")

    def log_message(self, format, *args):
        """自定义日志格式"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}")

def start_simple_server(port: int = 8001):
    """启动简化服务器"""
    handler = SimpleAPIHandler

    with socketserver.TCPServer(("", port), handler) as httpd:
        print(f"🚀 AI Knowledge Hub 简化服务器启动")
        print(f"🌐 服务地址: http://localhost:{port}")
        print(f"📚 API 文档:")
        print(f"   GET  http://localhost:{port}/")
        print(f"   GET  http://localhost:{port}/health")
        print(f"   GET  http://localhost:{port}/stats")
        print(f"   GET  http://localhost:{port}/documents")
        print(f"   POST http://localhost:{port}/upload")
        print(f"   POST http://localhost:{port}/search")
        print(f"   POST http://localhost:{port}/ask")
        print("\n按 Ctrl+C 停止服务器")

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 服务器已停止")

def main():
    """主函数"""
    print("🧠 AI Knowledge Hub 简化版服务器")
    print("=" * 50)

    # 检查知识库状态
    kb = SimpleKnowledgeBase()
    stats = kb.get_stats()

    print(f"📊 当前知识库状态:")
    print(f"   📄 文档数: {stats['total_documents']}")
    print(f"   📝 总字数: {stats['total_words']}")
    print(f"   🏷️ 分类: {', '.join(stats['categories'])}")

    print("\n🚀 启动服务器...")
    start_simple_server()

if __name__ == "__main__":
    main()
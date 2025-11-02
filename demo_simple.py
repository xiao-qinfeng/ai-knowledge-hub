#!/usr/bin/env python3
"""
AI Knowledge Hub 简化演示版本
不需要外部依赖，展示核心概念和功能
"""

import os
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime
import re

class SimpleDocumentProcessor:
    """简化版文档处理器"""

    def __init__(self):
        self.chunk_size = 500
        self.chunk_overlap = 100

    def process_text(self, text: str) -> Dict[str, Any]:
        """处理文本内容"""
        # 基础统计
        words = text.split()
        sentences = re.split(r'[.!?]+', text)
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

        # 分块
        chunks = []
        for i in range(0, len(text), self.chunk_size - self.chunk_overlap):
            chunk = text[i:i + self.chunk_size]
            if chunk.strip():
                chunks.append(chunk.strip())

        # 关键词提取（简化版）
        word_freq = {}
        for word in words:
            word = word.lower().strip('.,!?;:()[]{}"\'')
            if len(word) > 2:  # 过滤短词
                word_freq[word] = word_freq.get(word, 0) + 1

        keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]

        return {
            'word_count': len(words),
            'sentence_count': len([s for s in sentences if s.strip()]),
            'paragraph_count': len(paragraphs),
            'char_count': len(text),
            'chunks': chunks,
            'keywords': [word for word, count in keywords],
            'reading_time': len(words) / 200  # 假设每分钟200词
        }

class SimpleAIAnalyzer:
    """简化版AI分析器"""

    def analyze_content(self, text: str) -> Dict[str, Any]:
        """分析内容（简化版）"""
        # 摘要生成（取前100字）
        summary = text[:100] + "..." if len(text) > 100 else text

        # 情感分析（基于关键词）
        positive_words = ['好', '优秀', '完美', '成功', '高效', '智能', '准确']
        negative_words = ['坏', '失败', '错误', '慢', '差', '问题', '困难']

        pos_count = sum(1 for word in positive_words if word in text)
        neg_count = sum(1 for word in negative_words if word in text)

        if pos_count > neg_count:
            sentiment = "积极"
            score = min(0.8, pos_count / 10)
        elif neg_count > pos_count:
            sentiment = "消极"
            score = max(-0.8, -neg_count / 10)
        else:
            sentiment = "中性"
            score = 0

        # 分类（基于关键词）
        categories = {
            "技术文档": ['技术', '系统', '代码', '算法', '数据库'],
            "商业文档": ['商业', '市场', '客户', '销售', '收入'],
            "学术文档": ['研究', '分析', '理论', '实验', '结论'],
            "个人笔记": ['个人', '想法', '笔记', '计划', '总结']
        }

        best_category = "其他"
        best_score = 0

        for category, keywords in categories.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > best_score:
                best_score = score
                best_category = category

        return {
            'summary': summary,
            'sentiment': {
                'label': sentiment,
                'score': score
            },
            'category': best_category,
            'confidence': min(0.9, best_score / 5),
            'complexity': "复杂" if len(text) > 1000 else "简单"
        }

class SimpleKnowledgeBase:
    """简化版知识库"""

    def __init__(self):
        self.documents = []
        self.doc_processor = SimpleDocumentProcessor()
        self.ai_analyzer = SimpleAIAnalyzer()

    def add_document(self, content: str, filename: str = "") -> str:
        """添加文档"""
        doc_id = hashlib.md5(f"{filename}{content}{datetime.now()}".encode()).hexdigest()

        # 处理文档
        processed = self.doc_processor.process_text(content)
        analyzed = self.ai_analyzer.analyze_content(content)

        document = {
            'id': doc_id,
            'filename': filename,
            'content': content,
            'processed_data': processed,
            'analysis': analyzed,
            'added_time': datetime.now().isoformat()
        }

        self.documents.append(document)
        return doc_id

    def search(self, query: str) -> List[Dict]:
        """搜索文档"""
        query_words = query.lower().split()
        results = []

        for doc in self.documents:
            content = doc['content'].lower()

            # 简单的词频匹配
            matches = sum(1 for word in query_words if word in content)

            if matches > 0:
                score = matches / len(query_words)
                results.append({
                    'document': doc,
                    'score': score,
                    'matches': matches
                })

        # 按相关性排序
        results.sort(key=lambda x: x['score'], reverse=True)
        return results

    def get_stats(self) -> Dict:
        """获取统计信息"""
        return {
            'total_documents': len(self.documents),
            'total_words': sum(doc['processed_data']['word_count'] for doc in self.documents),
            'categories': list(set(doc['analysis']['category'] for doc in self.documents)),
            'avg_reading_time': sum(doc['processed_data']['reading_time'] for doc in self.documents) / max(len(self.documents), 1)
        }

def demo():
    """演示功能"""
    print("🧠 AI Knowledge Hub 简化演示")
    print("=" * 50)

    # 创建知识库
    kb = SimpleKnowledgeBase()

    # 添加示例文档
    print("\n📄 添加示例文档...")

    doc1_content = """
    AI Knowledge Hub 介绍

    AI Knowledge Hub 是一个智能个人知识库管理系统。
    它帮助用户高效地管理和检索文档信息。
    主要功能包括文档解析、智能分析和语义搜索。
    """

    doc2_content = """
    技术架构设计

    系统采用微服务架构，包括：
    1. 文档处理服务 - 解析各种格式的文档
    2. AI 分析服务 - 提供智能内容分析
    3. 向量存储服务 - 支持语义搜索
    4. 用户界面 - 直观的 Web 管理界面
    """

    doc3_content = """
    使用指南

    开始使用 AI Knowledge Hub：
    1. 上传文档到系统
    2. 等待 AI 自动分析
    3. 使用智能搜索功能
    4. 基于 AI 进行问答

    这个系统非常适合个人知识管理和团队协作。
    """

    # 添加文档
    doc1_id = kb.add_document(doc1_content, "介绍.md")
    doc2_id = kb.add_document(doc2_content, "架构.md")
    doc3_id = kb.add_document(doc3_content, "指南.md")

    print(f"✅ 已添加 3 个文档")

    # 显示分析结果
    print("\n🤖 AI 分析结果示例:")
    doc1 = next(doc for doc in kb.documents if doc['id'] == doc1_id)
    analysis = doc1['analysis']

    print(f"📋 摘要: {analysis['summary']}")
    print(f"😊 情感: {analysis['sentiment']['label']} (评分: {analysis['sentiment']['score']:.2f})")
    print(f"📂 分类: {analysis['category']} (置信度: {analysis['confidence']:.2f})")
    print(f"🔧 复杂度: {analysis['complexity']}")

    # 搜索演示
    print("\n🔍 搜索演示:")
    queries = ["智能", "技术架构", "使用"]

    for query in queries:
        results = kb.search(query)
        print(f"\n查询: '{query}' -> 找到 {len(results)} 个结果")

        for i, result in enumerate(results[:3], 1):
            doc = result['document']
            print(f"  {i}. {doc['filename']} (相关性: {result['score']:.2f})")
            print(f"     {doc['analysis']['summary'][:50]}...")

    # 统计信息
    print("\n📊 知识库统计:")
    stats = kb.get_stats()
    print(f"📄 总文档数: {stats['total_documents']}")
    print(f"📝 总字数: {stats['total_words']}")
    print(f"🏷️ 文档分类: {', '.join(stats['categories'])}")
    print(f"⏱️ 平均阅读时间: {stats['avg_reading_time']:.1f} 分钟")

    # 问答演示
    print("\n💬 问答演示:")
    questions = [
        "这个系统有什么功能？",
        "技术架构如何设计？",
        "如何使用这个系统？"
    ]

    for question in questions:
        results = kb.search(question)
        if results:
            best_result = results[0]
            doc = best_result['document']
            print(f"\n❓ 问题: {question}")
            print(f"💡 回答 (基于 {doc['filename']}):")
            print(f"   {doc['analysis']['summary']}")
            print(f"   📖 更多信息: {doc['content'][:100]}...")
        else:
            print(f"\n❓ 问题: {question}")
            print("❌ 未找到相关信息")

    print("\n🎉 演示完成！")
    print("\n💡 这个简化版本展示了系统的核心概念：")
    print("   ✅ 文档处理和分块")
    print("   ✅ 基础内容分析")
    print("   ✅ 关键词提取")
    print("   ✅ 简单搜索功能")
    print("   ✅ 统计信息")
    print("   ✅ 问答演示")

    print("\n🚀 完整版本将包含：")
    print("   🤖 真实的 AI 服务集成")
    print("   🔍 向量化语义搜索")
    print("   📊 Web 用户界面")
    print("   🔄 实时文档处理")
    print("   💾 持久化存储")

if __name__ == "__main__":
    demo()
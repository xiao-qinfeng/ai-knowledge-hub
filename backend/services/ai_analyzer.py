"""
AI 分析服务
提供文档的智能分析、摘要生成、标签分类等功能
"""

import os
import asyncio
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
import json

# AI 服务
import openai
from anthropic import Anthropic
import httpx

logger = logging.getLogger(__name__)

class AIAnalyzer:
    """AI 分析服务类"""

    def __init__(self):
        # 初始化 AI 客户端
        self.openai_client = openai.OpenAI(
            api_key=os.getenv("OPENAI_API_KEY")
        ) if os.getenv("OPENAI_API_KEY") else None

        self.anthropic_client = Anthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY")
        ) if os.getenv("ANTHROPIC_API_KEY") else None

        # Ollama 配置
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama2")
        self.ollama_enabled = os.getenv("OLLAMA_ENABLED", "false").lower() == "true"
        
        # 检测可用的服务（优先级：OpenAI > Anthropic > Ollama）
        if self.openai_client:
            self.default_provider = "openai"
        elif self.anthropic_client:
            self.default_provider = "anthropic"
        elif self.ollama_enabled:
            self.default_provider = "ollama"
        else:
            self.default_provider = None
            logger.warning("没有配置任何 AI 服务（OpenAI、Anthropic 或 Ollama）")

    async def analyze_document(self, content: str, filename: str = "") -> Dict[str, Any]:
        """
        全面分析文档内容
        """
        try:
            # 并行执行多个分析任务
            tasks = [
                self.generate_summary(content),
                self.extract_keywords(content),
                self.classify_document(content, filename),
                self.generate_tags(content),
                self.extract_entities(content),
                self.analyze_sentiment(content)
            ]

            results = await asyncio.gather(*tasks, return_exceptions=True)

            analysis = {
                "filename": filename,
                "analysis_time": datetime.now().isoformat(),
                "ai_provider": self.default_provider,
                "content_length": len(content),
                "summary": results[0] if not isinstance(results[0], Exception) else "分析失败",
                "keywords": results[1] if not isinstance(results[1], Exception) else [],
                "classification": results[2] if not isinstance(results[2], Exception) else {"category": "未分类", "confidence": 0},
                "tags": results[3] if not isinstance(results[3], Exception) else [],
                "entities": results[4] if not isinstance(results[4], Exception) else [],
                "sentiment": results[5] if not isinstance(results[5], Exception) else {"polarity": 0, "subjectivity": 0}
            }

            return analysis

        except Exception as e:
            logger.error(f"文档分析失败: {str(e)}")
            return {
                "error": str(e),
                "filename": filename,
                "analysis_time": datetime.now().isoformat()
            }

    async def generate_summary(self, content: str, max_length: int = 300) -> str:
        """生成文档摘要"""
        prompt = f"""
请对以下文档内容生成一个简洁的摘要，要求：
1. 长度控制在{max_length}字以内
2. 提取核心观点和关键信息
3. 保持逻辑清晰，语言流畅
4. 使用中文输出

文档内容：
{content[:4000]}  # 限制输入长度
"""

        return await self._call_ai(prompt, temperature=0.3)

    async def extract_keywords(self, content: str, max_keywords: int = 15) -> List[str]:
        """提取关键词"""
        prompt = f"""
从以下文本中提取{max_keywords}个最重要的关键词，要求：
1. 按重要性排序
2. 包含专业术语和核心概念
3. 关键词要简洁明确
4. 使用中文，每个关键词2-6个字
5. 直接输出关键词列表，每行一个

文本内容：
{content[:3000]}
"""

        response = await self._call_ai(prompt, temperature=0.2)
        keywords = [kw.strip() for kw in response.split('\n') if kw.strip()]
        return keywords[:max_keywords]

    async def classify_document(self, content: str, filename: str = "") -> Dict[str, Any]:
        """文档分类"""
        prompt = f"""
请对以下文档进行分类，返回JSON格式：

{{
  "category": "主要分类",
  "subcategory": "子分类",
  "confidence": 0.85,
  "description": "分类说明"
}}

分类选项：
- 技术文档 (编程、技术规范、API文档)
- 商业文档 (合同、报告、商业计划)
- 学术文档 (论文、研究、学术资料)
- 新闻资讯 (新闻、文章、博客)
- 个人笔记 (日记、备忘录、个人思考)
- 教育资料 (教程、课程、学习材料)
- 其他

文档内容：
{content[:2000]}

文件名：{filename}
"""

        response = await self._call_ai(prompt, temperature=0.1)

        try:
            # 尝试解析JSON响应
            classification = json.loads(response)
            return classification
        except:
            # 如果解析失败，返回默认分类
            return {
                "category": "未分类",
                "subcategory": "其他",
                "confidence": 0.5,
                "description": "AI分类失败"
            }

    async def generate_tags(self, content: str, max_tags: int = 10) -> List[str]:
        """生成标签"""
        prompt = f"""
为以下内容生成{max_tags}个标签，要求：
1. 标签要简洁明了
2. 涵盖内容的主要方面
3. 便于搜索和分类
4. 每个标签2-8个字
5. 用逗号分隔，如：人工智能, 机器学习, 算法

内容：
{content[:2500]}
"""

        response = await self._call_ai(prompt, temperature=0.3)
        tags = [tag.strip() for tag in response.split(',') if tag.strip()]
        return tags[:max_tags]

    async def extract_entities(self, content: str) -> Dict[str, List[str]]:
        """实体提取"""
        prompt = f"""
从以下文本中提取重要实体，按类别组织：

{{
  "persons": ["人名1", "人名2"],
  "organizations": ["机构名1", "机构名2"],
  "locations": ["地点1", "地点2"],
  "technologies": ["技术1", "技术2"],
  "products": ["产品1", "产品2"],
  "dates": ["日期1", "日期2"],
  "numbers": ["数字1", "数字2"]
}}

文本内容：
{content[:3000]}
"""

        response = await self._call_ai(prompt, temperature=0.1)

        try:
            entities = json.loads(response)
            return entities
        except:
            return {
                "persons": [],
                "organizations": [],
                "locations": [],
                "technologies": [],
                "products": [],
                "dates": [],
                "numbers": []
            }

    async def analyze_sentiment(self, content: str) -> Dict[str, float]:
        """情感分析"""
        prompt = f"""
分析以下文本的情感倾向，返回JSON格式：

{{
  "polarity": 0.8,  // 情感极性：-1(负面) 到 1(正面)
  "subjectivity": 0.7,  // 主观性：0(客观) 到 1(主观)
  "emotion": "积极",  // 主要情感
  "confidence": 0.85  // 置信度
}}

文本内容：
{content[:2000]}
"""

        response = await self._call_ai(prompt, temperature=0.1)

        try:
            sentiment = json.loads(response)
            return sentiment
        except:
            return {
                "polarity": 0,
                "subjectivity": 0,
                "emotion": "中性",
                "confidence": 0
            }

    async def generate_questions(self, content: str, num_questions: int = 5) -> List[Dict[str, Any]]:
        """生成相关问题"""
        prompt = f"""
基于以下文档内容，生成{num_questions}个有深度的问题，帮助理解文档内容：

每个问题包含：
- question: 问题描述
- difficulty: 难度等级(简单/中等/困难)
- answer_hint: 答案提示
- relevant_section: 相关内容段落

返回JSON格式：
[
  {{
    "question": "问题1",
    "difficulty": "中等",
    "answer_hint": "答案提示1",
    "relevant_section": "相关段落1"
  }}
]

文档内容：
{content[:3000]}
"""

        response = await self._call_ai(prompt, temperature=0.3)

        try:
            questions = json.loads(response)
            return questions
        except:
            return []

    async def _call_ollama(self, prompt: str, temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """调用 Ollama API"""
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(
                    f"{self.ollama_base_url}/api/generate",
                    json={
                        "model": self.ollama_model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": temperature,
                            "num_predict": max_tokens
                        }
                    }
                )
                response.raise_for_status()
                result = response.json()
                return result.get("response", "").strip()
                
        except httpx.RequestError as e:
            logger.error(f"Ollama 请求失败: {str(e)}")
            raise Exception(f"无法连接到 Ollama 服务: {self.ollama_base_url}")
        except Exception as e:
            logger.error(f"Ollama 调用失败: {str(e)}")
            raise

    async def _call_ai(self, prompt: str, temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """调用AI服务"""
        try:
            if self.default_provider == "openai" and self.openai_client:
                response = self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content.strip()

            elif self.default_provider == "anthropic" and self.anthropic_client:
                response = self.anthropic_client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=max_tokens,
                    temperature=temperature,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text.strip()
            
            elif self.default_provider == "ollama" and self.ollama_enabled:
                return await self._call_ollama(prompt, temperature, max_tokens)

            else:
                raise Exception("没有可用的AI服务配置。请配置 OPENAI_API_KEY、ANTHROPIC_API_KEY 或启用 OLLAMA_ENABLED")

        except Exception as e:
            logger.error(f"AI调用失败: {str(e)}")
            return f"AI分析失败: {str(e)}"

# 使用示例
if __name__ == "__main__":
    async def test_analyzer():
        analyzer = AIAnalyzer()

        test_content = """
        人工智能（AI）是计算机科学的一个分支，它致力于创建能够执行通常需要人类智能的任务的系统。
        这包括学习、推理、问题解决、感知和语言理解等能力。机器学习是AI的一个子集，
        它使计算机能够在没有明确编程的情况下学习和改进。深度学习是机器学习的一个分支，
        使用人工神经网络来模拟人脑的工作方式。
        """

        if analyzer.default_provider:
            result = await analyzer.analyze_document(test_content, "test.txt")
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print("请配置 OPENAI_API_KEY、ANTHROPIC_API_KEY 或启用 OLLAMA_ENABLED")

    # 运行测试
    asyncio.run(test_analyzer())
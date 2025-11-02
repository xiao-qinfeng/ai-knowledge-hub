"""
文档处理服务
支持多种格式的文档解析和预处理
"""

import os
import asyncio
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging
from datetime import datetime

# 文档处理库
import PyPDF2
from docx import Document
import markdown
from bs4 import BeautifulSoup
import pandas as pd

# AI 相关
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document as LangchainDocument
import tiktoken

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """文档处理服务类"""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""]
        )
        # 计算token数量的编码器
        self.tokenizer = tiktoken.get_encoding("cl100k_base")

        # 支持的文件类型
        self.supported_extensions = {
            '.pdf': self._extract_pdf,
            '.docx': self._extract_docx,
            '.txt': self._extract_txt,
            '.md': self._extract_markdown,
            '.html': self._extract_html,
            '.csv': self._extract_csv,
            '.xlsx': self._extract_excel
        }

    async def process_file(self, file_path: str) -> Dict[str, Any]:
        """
        处理单个文件
        返回包含元数据和处理结果的字典
        """
        try:
            file_path = Path(file_path)

            # 检查文件类型
            if file_path.suffix.lower() not in self.supported_extensions:
                raise ValueError(f"不支持的文件类型: {file_path.suffix}")

            # 提取文本内容
            extractor = self.supported_extensions[file_path.suffix.lower()]
            raw_text = await extractor(file_path)

            if not raw_text.strip():
                raise ValueError("文件内容为空")

            # 生成基本信息
            metadata = self._generate_metadata(file_path, raw_text)

            # 分块处理
            chunks = self.text_splitter.split_text(raw_text)
            documents = [
                LangchainDocument(
                    page_content=chunk,
                    metadata={
                        **metadata,
                        "chunk_index": i,
                        "total_chunks": len(chunks)
                    }
                )
                for i, chunk in enumerate(chunks)
            ]

            # 生成摘要（这里可以调用AI服务）
            summary = await self._generate_summary(raw_text)

            result = {
                "file_path": str(file_path),
                "metadata": metadata,
                "documents": documents,
                "summary": summary,
                "total_chunks": len(chunks),
                "processing_time": datetime.now().isoformat()
            }

            logger.info(f"成功处理文件: {file_path.name}, 生成 {len(chunks)} 个块")
            return result

        except Exception as e:
            logger.error(f"处理文件失败 {file_path}: {str(e)}")
            raise

    def _generate_metadata(self, file_path: Path, content: str) -> Dict[str, Any]:
        """生成文件元数据"""
        stats = file_path.stat()

        return {
            "filename": file_path.name,
            "file_type": file_path.suffix.lower(),
            "file_size": stats.st_size,
            "created_time": datetime.fromtimestamp(stats.st_ctime).isoformat(),
            "modified_time": datetime.fromtimestamp(stats.st_mtime).isoformat(),
            "content_length": len(content),
            "token_count": len(self.tokenizer.encode(content)),
            "estimated_reading_time": len(self.tokenizer.encode(content)) // 200  # 假设每分钟200个token
        }

    async def _extract_pdf(self, file_path: Path) -> str:
        """提取PDF文件内容"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text.strip():
                        text += f"\n--- 第 {page_num + 1} 页 ---\n{page_text}\n"
        except Exception as e:
            logger.error(f"PDF解析失败: {str(e)}")
            raise
        return text

    async def _extract_docx(self, file_path: Path) -> str:
        """提取Word文档内容"""
        try:
            doc = Document(file_path)
            text = ""

            # 提取段落文本
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"

            # 提取表格内容
            for table in doc.tables:
                text += "\n--- 表格 ---\n"
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells)
                    text += row_text + "\n"

        except Exception as e:
            logger.error(f"DOCX解析失败: {str(e)}")
            raise
        return text

    async def _extract_txt(self, file_path: Path) -> str:
        """提取文本文件内容"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # 尝试其他编码
            try:
                with open(file_path, 'r', encoding='gbk') as file:
                    return file.read()
            except:
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()

    async def _extract_markdown(self, file_path: Path) -> str:
        """提取Markdown文件内容"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                md_content = file.read()
                # 可以选择转换为HTML或保留原始格式
                return md_content
        except Exception as e:
            logger.error(f"Markdown解析失败: {str(e)}")
            raise

    async def _extract_html(self, file_path: Path) -> str:
        """提取HTML文件内容"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                html_content = file.read()

            soup = BeautifulSoup(html_content, 'html.parser')

            # 移除脚本和样式标签
            for script in soup(["script", "style"]):
                script.decompose()

            # 提取纯文本
            text = soup.get_text()
            # 清理多余的空白字符
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)

            return text
        except Exception as e:
            logger.error(f"HTML解析失败: {str(e)}")
            raise

    async def _extract_csv(self, file_path: Path) -> str:
        """提取CSV文件内容"""
        try:
            df = pd.read_csv(file_path)
            # 转换为文本格式
            text = f"CSV文件: {file_path.name}\n"
            text += f"列名: {', '.join(df.columns.tolist())}\n"
            text += f"行数: {len(df)}\n\n"

            # 转换为文本格式
            text += df.to_string(index=False)
            return text
        except Exception as e:
            logger.error(f"CSV解析失败: {str(e)}")
            raise

    async def _extract_excel(self, file_path: Path) -> str:
        """提取Excel文件内容"""
        try:
            text = f"Excel文件: {file_path.name}\n"

            # 读取所有工作表
            excel_file = pd.ExcelFile(file_path)
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                text += f"\n--- 工作表: {sheet_name} ---\n"
                text += f"列名: {', '.join(df.columns.tolist())}\n"
                text += f"行数: {len(df)}\n\n"
                text += df.to_string(index=False) + "\n"

            return text
        except Exception as e:
            logger.error(f"Excel解析失败: {str(e)}")
            raise

    async def _generate_summary(self, content: str) -> str:
        """生成文档摘要（这里可以集成AI服务）"""
        # 简单的摘要策略：取前500个字符
        if len(content) <= 500:
            return content

        summary = content[:500] + "..."
        return summary

    async def batch_process(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        """批量处理文件"""
        results = []
        semaphore = asyncio.Semaphore(5)  # 限制并发数

        async def process_with_semaphore(file_path):
            async with semaphore:
                return await self.process_file(file_path)

        tasks = [process_with_semaphore(path) for path in file_paths]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 处理异常结果
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"文件 {file_paths[i]} 处理失败: {str(result)}")
                processed_results.append({
                    "file_path": file_paths[i],
                    "error": str(result),
                    "status": "failed"
                })
            else:
                processed_results.append(result)

        return processed_results

# 使用示例
if __name__ == "__main__":
    async def test_processor():
        processor = DocumentProcessor()

        # 测试处理一个文本文件
        test_file = "test.txt"
        if os.path.exists(test_file):
            result = await processor.process_file(test_file)
            print(f"处理结果: {result}")
        else:
            print(f"测试文件 {test_file} 不存在")

    # 运行测试
    asyncio.run(test_processor())
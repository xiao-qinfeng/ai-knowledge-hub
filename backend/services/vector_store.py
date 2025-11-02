"""
向量数据库服务
使用 ChromaDB 存储和检索文档向量
"""

import os
import uuid
from typing import List, Dict, Any, Optional, Tuple
import logging
from datetime import datetime

import chromadb
from chromadb.config import Settings
from langchain.docstore.document import Document as LangchainDocument
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma

logger = logging.getLogger(__name__)

class VectorStore:
    """向量数据库服务类"""

    def __init__(self, persist_directory: str = "./data/chroma_db"):
        self.persist_directory = persist_directory
        self.client = None
        self.collection = None
        self.embeddings = None

        # 确保目录存在
        os.makedirs(persist_directory, exist_ok=True)

        self._initialize_client()
        self._initialize_embeddings()

    def _initialize_client(self):
        """初始化 ChromaDB 客户端"""
        try:
            self.client = chromadb.PersistentClient(path=self.persist_directory)

            # 创建或获取集合
            self.collection = self.client.get_or_create_collection(
                name="knowledge_base",
                metadata={"description": "个人知识库向量存储"}
            )

            logger.info(f"ChromaDB 客户端初始化成功，存储路径: {self.persist_directory}")

        except Exception as e:
            logger.error(f"ChromaDB 初始化失败: {str(e)}")
            raise

    def _initialize_embeddings(self):
        """初始化嵌入模型"""
        try:
            if os.getenv("OPENAI_API_KEY"):
                self.embeddings = OpenAIEmbeddings(
                    model="text-embedding-ada-002"
                )
                logger.info("使用 OpenAI 嵌入模型")
            else:
                # 使用 HuggingFace 的免费嵌入模型
                from langchain.embeddings import HuggingFaceEmbeddings
                self.embeddings = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2",
                    cache_folder="./data/embeddings_cache"
                )
                logger.info("使用 HuggingFace 嵌入模型")

        except Exception as e:
            logger.error(f"嵌入模型初始化失败: {str(e)}")
            raise

    async def add_documents(self, documents: List[LangchainDocument], batch_size: int = 100) -> List[str]:
        """
        批量添加文档到向量数据库
        返回文档ID列表
        """
        try:
            document_ids = []

            # 分批处理文档
            for i in range(0, len(documents), batch_size):
                batch_docs = documents[i:i + batch_size]
                batch_ids = []

                # 为每个文档生成唯一ID
                for doc in batch_docs:
                    doc_id = str(uuid.uuid4())
                    batch_ids.append(doc_id)

                    # 准备元数据
                    metadata = {
                        "source": doc.metadata.get("source", ""),
                        "filename": doc.metadata.get("filename", ""),
                        "file_type": doc.metadata.get("file_type", ""),
                        "chunk_index": doc.metadata.get("chunk_index", 0),
                        "total_chunks": doc.metadata.get("total_chunks", 1),
                        "created_time": doc.metadata.get("created_time", datetime.now().isoformat()),
                        "token_count": doc.metadata.get("token_count", 0)
                    }

                    # 添加文档
                    self.collection.add(
                        documents=[doc.page_content],
                        metadatas=[metadata],
                        ids=[doc_id]
                    )

                document_ids.extend(batch_ids)
                logger.info(f"批次 {i//batch_size + 1}: 添加了 {len(batch_docs)} 个文档")

            # 持久化
            self.client.persist()
            logger.info(f"成功添加 {len(documents)} 个文档到向量数据库")

            return document_ids

        except Exception as e:
            logger.error(f"添加文档失败: {str(e)}")
            raise

    async def search(
        self,
        query: str,
        n_results: int = 5,
        filter_dict: Optional[Dict] = None,
        include_distances: bool = True
    ) -> List[Dict[str, Any]]:
        """
        语义搜索
        """
        try:
            # 准备查询参数
            query_params = {
                "query_texts": [query],
                "n_results": n_results
            }

            # 添加过滤条件
            if filter_dict:
                query_params["where"] = filter_dict

            # 设置返回内容
            include_content = ["documents", "metadatas"]
            if include_distances:
                include_content.append("distances")

            query_params["include"] = include_content

            # 执行搜索
            results = self.collection.query(**query_params)

            # 格式化结果
            formatted_results = []
            for i in range(len(results["ids"][0])):
                result = {
                    "id": results["ids"][0][i],
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i]
                }

                if include_distances and "distances" in results:
                    result["similarity_score"] = 1 - results["distances"][0][i]  # 转换为相似度

                formatted_results.append(result)

            logger.info(f"搜索查询 '{query}' 返回 {len(formatted_results)} 个结果")
            return formatted_results

        except Exception as e:
            logger.error(f"搜索失败: {str(e)}")
            raise

    async def get_document_by_id(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """根据ID获取文档"""
        try:
            results = self.collection.get(
                ids=[doc_id],
                include=["documents", "metadatas"]
            )

            if results["ids"]:
                return {
                    "id": results["ids"][0],
                    "content": results["documents"][0],
                    "metadata": results["metadatas"][0]
                }
            return None

        except Exception as e:
            logger.error(f"获取文档失败: {str(e)}")
            raise

    async def get_documents_by_filter(
        self,
        filter_dict: Dict[str, Any],
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """根据过滤条件获取文档"""
        try:
            query_params = {
                "where": filter_dict,
                "include": ["documents", "metadatas"]
            }

            if limit:
                query_params["n_results"] = limit

            results = self.collection.query(**query_params)

            formatted_results = []
            for i in range(len(results["ids"][0])):
                result = {
                    "id": results["ids"][0][i],
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0]
                }
                formatted_results.append(result)

            return formatted_results

        except Exception as e:
            logger.error(f"过滤查询失败: {str(e)}")
            raise

    async def update_document(self, doc_id: str, new_content: str, new_metadata: Dict[str, Any]):
        """更新文档内容"""
        try:
            self.collection.update(
                ids=[doc_id],
                documents=[new_content],
                metadatas=[new_metadata]
            )

            self.client.persist()
            logger.info(f"文档 {doc_id} 更新成功")

        except Exception as e:
            logger.error(f"更新文档失败: {str(e)}")
            raise

    async def delete_document(self, doc_id: str):
        """删除文档"""
        try:
            self.collection.delete(ids=[doc_id])
            self.client.persist()
            logger.info(f"文档 {doc_id} 删除成功")

        except Exception as e:
            logger.error(f"删除文档失败: {str(e)}")
            raise

    async def delete_by_filter(self, filter_dict: Dict[str, Any]):
        """根据过滤条件删除文档"""
        try:
            # 先找到要删除的文档ID
            docs_to_delete = await self.get_documents_by_filter(filter_dict)
            doc_ids = [doc["id"] for doc in docs_to_delete]

            if doc_ids:
                self.collection.delete(ids=doc_ids)
                self.client.persist()
                logger.info(f"根据过滤条件删除了 {len(doc_ids)} 个文档")

        except Exception as e:
            logger.error(f"批量删除失败: {str(e)}")
            raise

    async def get_stats(self) -> Dict[str, Any]:
        """获取数据库统计信息"""
        try:
            count = self.collection.count()

            # 获取所有不同的文件名
            all_docs = self.collection.get(include=["metadatas"])
            filenames = set()
            file_types = {}

            for metadata in all_docs["metadatas"]:
                filename = metadata.get("filename", "unknown")
                file_type = metadata.get("file_type", "unknown")

                filenames.add(filename)
                file_types[file_type] = file_types.get(file_type, 0) + 1

            return {
                "total_documents": count,
                "total_files": len(filenames),
                "file_types": file_types,
                "storage_path": self.persist_directory,
                "last_updated": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"获取统计信息失败: {str(e)}")
            raise

    async def backup_database(self, backup_path: str):
        """备份数据库"""
        try:
            import shutil
            shutil.make_archive(backup_path, 'zip', self.persist_directory)
            logger.info(f"数据库备份完成: {backup_path}.zip")

        except Exception as e:
            logger.error(f"数据库备份失败: {str(e)}")
            raise

    async def clear_database(self):
        """清空数据库（谨慎使用）"""
        try:
            self.client.delete_collection("knowledge_base")
            self.collection = self.client.get_or_create_collection(
                name="knowledge_base",
                metadata={"description": "个人知识库向量存储"}
            )
            logger.warning("数据库已清空")

        except Exception as e:
            logger.error(f"清空数据库失败: {str(e)}")
            raise

# 使用示例
if __name__ == "__main__":
    async def test_vector_store():
        store = VectorStore()

        # 创建测试文档
        test_docs = [
            LangchainDocument(
                page_content="人工智能是计算机科学的一个分支",
                metadata={"source": "test1.txt", "filename": "test1.txt"}
            ),
            LangchainDocument(
                page_content="机器学习是人工智能的子集",
                metadata={"source": "test2.txt", "filename": "test2.txt"}
            )
        ]

        # 添加文档
        doc_ids = await store.add_documents(test_docs)
        print(f"添加文档ID: {doc_ids}")

        # 搜索
        results = await store.search("什么是AI？")
        print(f"搜索结果: {results}")

        # 获取统计信息
        stats = await store.get_stats()
        print(f"统计信息: {stats}")

    import asyncio
    asyncio.run(test_vector_store())
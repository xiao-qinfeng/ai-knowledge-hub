"""
数据库初始化脚本
"""
import os
import sys
from pathlib import Path

# 添加项目路径
sys.path.append(str(Path(__file__).parent.parent))
sys.path.append(str(Path(__file__).parent.parent / "backend"))

from services.vector_store import VectorStore

async def init_database():
    """初始化数据库"""
    print("🗄️ 正在初始化数据库...")

    # 确保数据目录存在
    os.makedirs("data/uploads", exist_ok=True)
    os.makedirs("data/chroma_db", exist_ok=True)

    try:
        # 初始化向量数据库
        vector_store = VectorStore()
        stats = await vector_store.get_stats()

        print("✅ 数据库初始化成功！")
        print(f"📊 当前统计: {stats}")

    except Exception as e:
        print(f"❌ 数据库初始化失败: {str(e)}")
        raise

if __name__ == "__main__":
    import asyncio
    asyncio.run(init_database())
"""
AI Knowledge Hub 启动脚本
"""
import os
import sys
import subprocess
import time
from pathlib import Path

def check_requirements():
    """检查依赖是否安装"""
    print("🔍 检查依赖...")
    try:
        import fastapi
        import streamlit
        import chromadb
        import openai
        print("✅ 主要依赖已安装")
        return True
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def check_env_config():
    """检查环境配置"""
    print("🔍 检查环境配置...")

    if not os.path.exists(".env"):
        print("❌ .env 文件不存在")
        print("请复制 .env.example 为 .env 并配置 API Keys")
        return False

    # 检查是否有至少一个 AI 服务配置
    openai_key = os.getenv("OPENAI_API_KEY")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")

    if not openai_key and not anthropic_key:
        print("⚠️  警告: 未配置任何 AI API Key")
        print("建议配置至少一个 AI 服务以获得完整功能")
        return True  # 继续运行，但功能受限

    print("✅ 环境配置检查通过")
    return True

def init_database():
    """初始化数据库"""
    print("🗄️ 初始化数据库...")
    try:
        result = subprocess.run([sys.executable, "scripts/init_db.py"],
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ 数据库初始化成功")
            return True
        else:
            print(f"❌ 数据库初始化失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ 数据库初始化异常: {e}")
        return False

def start_backend():
    """启动后端服务"""
    print("🚀 启动后端服务...")
    try:
        # 使用后台进程启动
        process = subprocess.Popen([
            sys.executable, "backend/main.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        # 等待服务启动
        time.sleep(3)

        if process.poll() is None:  # 进程还在运行
            print("✅ 后端服务启动成功")
            print("🌐 API 文档: http://localhost:8000/docs")
            return process
        else:
            stdout, stderr = process.communicate()
            print(f"❌ 后端服务启动失败")
            print(f"错误输出: {stderr.decode()}")
            return None

    except Exception as e:
        print(f"❌ 启动后端服务异常: {e}")
        return None

def start_frontend():
    """启动前端服务"""
    print("🎨 启动前端服务...")
    try:
        # Streamlit 会自动打开浏览器
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            "frontend/app.py",
            "--server.port=8501",
            "--server.address=0.0.0.0"
        ])
    except Exception as e:
        print(f"❌ 启动前端服务异常: {e}")

def main():
    """主函数"""
    print("🧠 AI Knowledge Hub 启动器")
    print("=" * 50)

    # 切换到项目目录
    os.chdir(Path(__file__).parent.parent)

    # 检查步骤
    if not check_requirements():
        return

    if not check_env_config():
        return

    if not init_database():
        return

    # 启动服务
    print("\n" + "=" * 50)
    print("🚀 正在启动服务...")

    backend_process = start_backend()
    if not backend_process:
        return

    try:
        print("\n🎉 所有服务启动完成！")
        print("🌐 前端界面: http://localhost:8501")
        print("📚 API 文档: http://localhost:8000/docs")
        print("\n按 Ctrl+C 停止服务")

        # 启动前端（这会阻塞）
        start_frontend()

    except KeyboardInterrupt:
        print("\n🛑 正在停止服务...")
        if backend_process:
            backend_process.terminate()
        print("✅ 服务已停止")

if __name__ == "__main__":
    main()
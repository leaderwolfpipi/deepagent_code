#!/usr/bin/env python3
"""
DeepAgent Code Web API 启动脚本
正确处理模块导入并启动FastAPI服务
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    """启动Web API服务"""
    try:
        # 导入并启动API
        from deepagent_code.web_api import app
        import uvicorn
        
        print("🚀 启动 DeepAgent Code Web API...")
        print("📍 API文档地址: http://localhost:8000/docs")
        print("🎯 交互界面: http://localhost:8000/static/enhanced_ui.html")
        print("⏹️  按 Ctrl+C 停止服务")
        
        # 启动服务
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
        
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        print("💡 请确保已安装所有依赖:")
        print("   pip install fastapi uvicorn langchain-anthropic langchain-openai langgraph")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
DeepAgent Code Web API 启动脚本
"""

import sys
import os
import argparse
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

def check_dependencies():
    """检查必要的依赖项"""
    required_packages = [
        'fastapi',
        'uvicorn',
        'websockets',
        'pydantic'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ 缺少以下依赖包:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\n请运行以下命令安装:")
        print(f"pip install {' '.join(missing_packages)}")
        return False
    
    return True

def check_configuration():
    """检查配置状态"""
    from config import config_manager
    
    print("🔍 检查配置状态...")
    config_manager.print_config_status()
    
    status = config_manager.check_env_config()
    if status["missing_vars"]:
        print("\n⚠️ 配置不完整，某些功能可能受限")
        print("💡 提示: 运行以下命令进行配置:")
        print("  python config.py --interactive")
        print("  或者创建 .env 文件并设置环境变量")
        return False
    
    print("✅ 配置检查完成")
    return True

def main():
    parser = argparse.ArgumentParser(description="DeepAgent Code Web API 启动器")
    parser.add_argument("--host", default="0.0.0.0", help="服务器地址 (默认: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000, help="服务器端口 (默认: 8000)")
    parser.add_argument("--reload", action="store_true", help="开发模式 - 自动重载")
    parser.add_argument("--no-config-check", action="store_true", help="跳过配置检查")
    parser.add_argument("--log-level", default="info", choices=['debug', 'info', 'warning', 'error'], help="日志级别")
    
    args = parser.parse_args()
    
    print("🚀 DeepAgent Code Web API 启动器")
    print("=" * 50)
    
    # 检查依赖
    print("\n1. 检查依赖项...")
    if not check_dependencies():
        sys.exit(1)
    print("✅ 依赖项检查完成")
    
    # 检查配置
    if not args.no_config_check:
        print("\n2. 检查配置...")
        config_ok = check_configuration()
        if not config_ok:
            print("\n⚠️ 配置有问题，但将继续启动服务...")
    
    # 启动服务
    print(f"\n3. 启动Web服务...")
    print(f"   地址: http://{args.host}:{args.port}")
    print(f"   API文档: http://{args.host}:{args.port}/docs")
    print(f"   WebUI: http://{args.host}:{args.port}/")
    print(f"   重载模式: {'开启' if args.reload else '关闭'}")
    print(f"   日志级别: {args.log_level}")
    
    try:
        import uvicorn
        
        # 导入web_api模块
        from web_api import app
        
        # 启动服务器
        uvicorn.run(
            "web_api:app",
            host=args.host,
            port=args.port,
            reload=args.reload,
            log_level=args.log_level,
            access_log=True
        )
        
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

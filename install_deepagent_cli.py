#!/usr/bin/env python3
"""
DeepAgent CLI 安装脚本
自动设置命令行工具
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def create_executable():
    """创建可执行的deepagent命令"""
    current_dir = Path(__file__).parent
    
    # 创建启动脚本
    launcher_content = f'''#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, "{current_dir}")

if __name__ == "__main__":
    from deepagent import main
    main()
'''
    
    # 在用户本地bin目录创建可执行文件
    local_bin = Path.home() / ".local" / "bin"
    local_bin.mkdir(parents=True, exist_ok=True)
    
    executable_path = local_bin / "deepagent"
    
    try:
        with open(executable_path, 'w') as f:
            f.write(launcher_content)
        
        # 设置可执行权限
        os.chmod(executable_path, 0o755)
        
        print(f"✅ DeepAgent CLI 已安装到: {executable_path}")
        
        # 检查PATH
        path_env = os.environ.get('PATH', '')
        if str(local_bin) not in path_env:
            print(f"\n⚠️  请将以下路径添加到您的 PATH 环境变量:")
            print(f"   export PATH=\"{local_bin}:$PATH\"")
            print(f"\n您可以将上述命令添加到 ~/.bashrc 或 ~/.zshrc 中")
        else:
            print(f"✅ PATH 配置正确")
        
        return True
        
    except Exception as e:
        print(f"❌ 安装失败: {e}")
        return False

def install_dependencies():
    """安装必要的依赖"""
    print("📦 检查依赖包...")
    
    required_packages = [
        "langchain-anthropic",
        "langchain-openai", 
        "langgraph",
        "pydantic"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} (未安装)")
    
    if missing_packages:
        print(f"\n🔧 安装缺失的依赖包...")
        try:
            cmd = [sys.executable, "-m", "pip", "install"] + missing_packages
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ 依赖包安装成功")
                return True
            else:
                print(f"❌ 依赖包安装失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ 安装依赖包时出错: {e}")
            return False
    else:
        print("✅ 所有依赖包已安装")
        return True

def test_installation():
    """测试安装是否成功"""
    print("\n🧪 测试安装...")
    
    try:
        # 测试导入
        current_dir = Path(__file__).parent
        sys.path.insert(0, str(current_dir))
        
        from deepagent_cli import DeepAgentCLI
        print("✅ DeepAgent CLI 模块导入成功")
        
        # 测试基本功能
        cli = DeepAgentCLI()
        print("✅ DeepAgent CLI 初始化成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def main():
    """主安装流程"""
    print("🚀 DeepAgent CLI 安装程序")
    print("=" * 50)
    
    # 检查Python版本
    if sys.version_info < (3, 8):
        print("❌ 需要Python 3.8或更高版本")
        print(f"当前版本: {sys.version}")
        sys.exit(1)
    
    print(f"✅ Python版本: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    
    # 安装依赖
    if not install_dependencies():
        print("❌ 依赖安装失败，安装中止")
        sys.exit(1)
    
    # 创建可执行文件
    if not create_executable():
        print("❌ 可执行文件创建失败，安装中止")
        sys.exit(1)
    
    # 测试安装
    if not test_installation():
        print("❌ 安装测试失败")
        sys.exit(1)
    
    print("\n🎉 DeepAgent CLI 安装成功！")
    print("\n📋 下一步:")
    print("1. 配置API密钥: deepagent configure")
    print("2. 启动CLI: deepagent")
    print("3. 查看帮助: deepagent help")
    
    # 询问是否立即配置
    try:
        choice = input("\n是否现在配置API密钥? (Y/n): ").strip().lower()
        if choice in ['', 'y', 'yes']:
            from deepagent_configure import setup_environment
            setup_environment()
    except KeyboardInterrupt:
        print("\n\n👋 安装完成，您可以稍后运行 'deepagent configure' 配置API密钥")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
快速测试CLI功能
"""

import os
import sys
import subprocess
from pathlib import Path

def test_cli_initialization():
    """测试CLI初始化"""
    print("🧪 测试CLI初始化...")
    
    # 首先加载环境变量
    result = subprocess.run([
        sys.executable, "setup_env.py", "load"
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ 环境变量加载成功")
    else:
        print("⚠️ 环境变量加载可能有问题")
    
    # 现在测试CLI导入
    print("\n🔍 测试CLI模块导入...")
    
    try:
        # 设置环境变量
        env = os.environ.copy()
        
        # 尝试导入CLI模块
        test_script = '''
import sys
import os
from pathlib import Path

# 添加路径
current_dir = Path.cwd()
sys.path.insert(0, str(current_dir))

try:
    from deepagent_cli import DeepAgentCLI, DEEPAGENT_AVAILABLE, CONFIG_MANAGER_AVAILABLE
    print(f"✅ CLI模块导入成功")
    print(f"✅ DEEPAGENT_AVAILABLE: {DEEPAGENT_AVAILABLE}")
    print(f"✅ CONFIG_MANAGER_AVAILABLE: {CONFIG_MANAGER_AVAILABLE}")
    
    # 尝试创建CLI实例
    cli = DeepAgentCLI()
    print(f"✅ CLI实例创建成功")
    print(f"✅ 智能体状态: {'已初始化' if cli.agent else '未初始化'}")
    
    if cli.agent:
        print("🎉 CLI完全初始化成功！")
    else:
        print("⚠️ CLI初始化了但智能体未就绪")
        
except Exception as e:
    print(f"❌ CLI测试失败: {e}")
    import traceback
    traceback.print_exc()
'''
        
        result = subprocess.run([
            sys.executable, "-c", test_script
        ], env=env, capture_output=True, text=True, cwd=os.getcwd())
        
        print("测试输出:")
        print(result.stdout)
        if result.stderr:
            print("错误输出:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"❌ 测试执行失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 DeepAgent CLI 快速测试")
    print("=" * 50)
    
    success = test_cli_initialization()
    
    if success:
        print("\n🎉 CLI基本功能正常！")
        print("\n💡 现在可以运行:")
        print("python deepagent_cli.py")
        print("或者")
        print("bash start_deepagent_cli.sh")
    else:
        print("\n❌ CLI仍有问题，需要进一步调试")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

#!/usr/bin/env python3
"""
测试修复后的 start_with_env 功能
"""

import os
import sys

def test_start_with_env():
    """测试 start_with_env 功能"""
    print("🧪 测试修复后的 start_with_env 功能")
    print("=" * 50)
    
    try:
        # 导入修复后的函数
        from setup_env import start_with_env, test_model_availability
        
        print("✅ 成功导入 start_with_env 和 test_model_availability")
        
        # 显示当前环境变量
        print("\n🔍 当前环境变量:")
        env_vars = ['OPENAI_API_KEY', 'OPENAI_BASE_URL', 'MODEL_NAME', 'ANTHROPIC_API_KEY']
        for var in env_vars:
            value = os.getenv(var)
            if value:
                if 'key' in var.lower():
                    masked = value[:10] + "..." + value[-4:] if len(value) > 14 else "***"
                    print(f"  {var}: {masked}")
                else:
                    print(f"  {var}: {value}")
            else:
                print(f"  {var}: 未设置")
        
        # 测试模型可用性检测
        print("\n🧪 测试模型可用性检测...")
        available = test_model_availability()
        
        if available:
            available_count = sum(available.values()) if available else 0
            print(f"✅ 检测完成，发现 {available_count} 个可用提供商")
        else:
            print("⚠️ 模型检测返回空结果")
        
        print("\n" + "="*50)
        print("🚀 现在可以运行以下命令测试完整启动:")
        print("python setup_env.py start")
        print("python setup_env.py quick")
        
        return True
        
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

if __name__ == "__main__":
    success = test_start_with_env()
    sys.exit(0 if success else 1)


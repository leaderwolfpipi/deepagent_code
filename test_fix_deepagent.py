#!/usr/bin/env python3
"""
测试修复后的DeepAgent CLI
验证'function' object is not a mapping错误已经修复
"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_deepagent_fix():
    """测试DeepAgent修复"""
    print("🧪 测试修复后的DeepAgent CLI...")
    
    try:
        # 导入修复后的CLI
        from enhanced_deepagent_cli import EnhancedDeepAgentCLI
        
        # 创建CLI实例
        cli = EnhancedDeepAgentCLI()
        
        # 尝试初始化智能体
        print("📦 初始化智能体...")
        success = cli.initialize_agent()
        
        if not success:
            print("❌ 智能体初始化失败")
            return False
            
        print("✅ 智能体初始化成功")
        
        # 测试简单的调用
        print("🤖 测试智能体调用...")
        test_input = "你好，请回复一个简单的问候"
        
        # 使用smart_invoke方法测试
        result = cli.smart_invoke(test_input)
        
        if result and 'messages' in result:
            print("✅ 智能体调用成功")
            print(f"📤 响应: {cli.extract_response(result)[:100]}...")
            return True
        else:
            print("❌ 智能体调用失败 - 无效的响应格式")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_ecommerce_request():
    """测试电商系统设计请求"""
    print("\n🛒 测试电商系统设计请求...")
    
    try:
        from enhanced_deepagent_cli import EnhancedDeepAgentCLI
        
        cli = EnhancedDeepAgentCLI()
        success = cli.initialize_agent()
        
        if not success:
            print("❌ 智能体初始化失败")
            return False
            
        # 测试电商系统设计请求（和用户问题相同）
        test_input = "帮我设计一个大型的鞋帽电子商务系统"
        
        result = cli.smart_invoke(test_input)
        
        if result and 'messages' in result:
            response = cli.extract_response(result)
            print("✅ 电商系统设计请求成功")
            print(f"📋 任务规划: {response[:200]}...")
            
            # 检查是否包含任务完成标记
            if '[TASK_COMPLETED]' in response:
                print("✅ 检测到任务完成标记")
            
            return True
        else:
            print("❌ 电商系统设计请求失败")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 DeepAgent 修复验证测试")
    print("=" * 60)
    
    # 运行基础测试
    basic_test = test_deepagent_fix()
    
    # 运行电商系统测试
    ecommerce_test = test_ecommerce_request()
    
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    print(f"基础功能测试: {'✅ 通过' if basic_test else '❌ 失败'}")
    print(f"电商系统测试: {'✅ 通过' if ecommerce_test else '❌ 失败'}")
    
    if basic_test and ecommerce_test:
        print("\n🎉 所有测试通过！'function' object is not a mapping 错误已修复！")
        sys.exit(0)
    else:
        print("\n❌ 部分测试失败，需要进一步调试")
        sys.exit(1)

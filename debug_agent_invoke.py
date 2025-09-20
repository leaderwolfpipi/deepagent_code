#!/usr/bin/env python3
"""
调试agent invoke问题
"""

import sys
from pathlib import Path

# 添加当前目录到路径
current_dir = Path.cwd()
sys.path.insert(0, str(current_dir))

try:
    from deepagent_code.agent import create_deep_code_agent
    
    # 创建智能体
    print("创建智能体...")
    agent = create_deep_code_agent()
    print(f"智能体类型: {type(agent)}")
    print(f"智能体.agent类型: {type(agent.agent)}")
    
    # 测试基本调用
    print("\n测试DeepCodeAgent.invoke()...")
    try:
        response = agent.invoke("你好")
        print("✅ 调用成功")
        print(f"响应类型: {type(response)}")
        
        # 检查响应结构
        if isinstance(response, dict):
            print("响应包含的键:", list(response.keys()))
            if 'messages' in response:
                print(f"消息数量: {len(response['messages'])}")
        else:
            print(f"响应内容: {str(response)[:100]}...")
            
    except Exception as e:
        print(f"❌ 调用失败: {e}")
        import traceback
        traceback.print_exc()
        
        # 尝试检查内部agent
        print(f"\n内部agent类型: {type(agent.agent)}")
        print(f"内部agent方法: {dir(agent.agent)}")
        
        # 检查invoke方法
        invoke_method = getattr(agent.agent, 'invoke', None)
        print(f"invoke方法类型: {type(invoke_method)}")
        
except Exception as e:
    print(f"初始化失败: {e}")
    import traceback
    traceback.print_exc()

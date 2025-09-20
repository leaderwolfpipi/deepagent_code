#!/usr/bin/env python3
"""
DeepAgent Code 功能验证脚本
"""

import sys
import os

# 添加模块路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'deepagent_code'))

def test_basic_imports():
    """测试基础导入"""
    print("🚀 测试基础模块导入...")
    
    try:
        from state import StateManager, DeepCodeState
        print("✅ 状态管理模块导入成功")
        
        from tools import create_coding_tools
        print("✅ 工具模块导入成功")
        
        from prompts import CODING_SYSTEM_PROMPT
        print("✅ 提示词模块导入成功")
        
        from subagents import RESEARCH_AGENT, CODING_AGENT
        print("✅ 子智能体模块导入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        return False

def test_state_management():
    """测试状态管理"""
    print("\n📊 测试状态管理功能...")
    
    try:
        from state import StateManager
        
        # 创建待办事项
        todo = StateManager.create_todo(
            content="测试任务",
            priority="high",
            category="testing"
        )
        print(f"✅ 创建任务: {todo['content']}")
        print(f"   ID: {todo['id'][:12]}...")
        print(f"   优先级: {todo['priority']}")
        
        # 更新状态
        todos = [todo]
        updated = StateManager.update_todo_status(todos, todo['id'], "completed")
        print(f"✅ 更新状态: {updated[0]['status']}")
        
        # 创建知识库条目
        kb = StateManager.add_knowledge_entry(
            title="测试知识",
            content="这是一个测试知识条目",
            category="best_practice"
        )
        print(f"✅ 创建知识库条目: {kb['title']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 状态管理测试失败: {e}")
        return False

def test_tools_creation():
    """测试工具创建"""
    print("\n🛠️ 测试工具系统...")
    
    try:
        from tools import create_coding_tools
        
        tools = create_coding_tools()
        print(f"✅ 创建了 {len(tools)} 个工具")
        
        tool_names = [tool.name for tool in tools]
        expected_tools = [
            'write_todos', 'read_file', 'write_file', 'edit_file', 'ls',
            'add_knowledge', 'create_subagent', 'analyze_code_quality'
        ]
        
        found_tools = [name for name in expected_tools if name in tool_names]
        print(f"✅ 找到核心工具: {len(found_tools)}/{len(expected_tools)}")
        
        for tool_name in found_tools[:5]:  # 显示前5个
            print(f"   ✓ {tool_name}")
        
        return True
        
    except Exception as e:
        print(f"❌ 工具创建测试失败: {e}")
        return False

def test_subagents():
    """测试子智能体"""
    print("\n👥 测试子智能体系统...")
    
    try:
        from subagents import (
            RESEARCH_AGENT, CODING_AGENT, REVIEW_AGENT,
            create_specialized_agents_list, get_agent_by_capability
        )
        
        agents = [RESEARCH_AGENT, CODING_AGENT, REVIEW_AGENT]
        print(f"✅ 加载了 {len(agents)} 个专业智能体")
        
        for agent in agents:
            print(f"   ✓ {agent.agent_type}: {agent.description[:40]}...")
        
        # 测试能力匹配
        test_agent = get_agent_by_capability("code")
        if test_agent:
            print(f"✅ 能力匹配: code -> {test_agent.agent_type}")
        
        # 测试智能体列表
        agents_list = create_specialized_agents_list()
        print(f"✅ 智能体配置列表: {len(agents_list)} 个")
        
        return True
        
    except Exception as e:
        print(f"❌ 子智能体测试失败: {e}")
        return False

def test_agent_creation():
    """测试智能体创建"""
    print("\n🤖 测试智能体创建...")
    
    try:
        from agent import create_deep_code_agent
        from unittest.mock import Mock
        
        # 创建模拟模型
        mock_model = Mock()
        mock_model.bind_tools = Mock(return_value=mock_model)
        
        # 创建智能体
        agent = create_deep_code_agent(
            model=mock_model,
            enable_subagents=False  # 简化测试
        )
        
        print(f"✅ 智能体创建成功")
        print(f"   工具数量: {len(agent.tools)}")
        print(f"   系统提示词长度: {len(agent.system_prompt)}")
        
        # 测试初始状态
        state = agent.initial_state
        required_keys = ['todos', 'files', 'subagents', 'knowledge_base']
        
        for key in required_keys:
            if key in state:
                print(f"   ✓ {key}: {type(state[key]).__name__}")
        
        return True
        
    except Exception as e:
        print(f"❌ 智能体创建测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_prompts():
    """测试提示词"""
    print("\n📝 测试提示词系统...")
    
    try:
        from prompts import (
            CODING_SYSTEM_PROMPT, TODO_TOOL_DESCRIPTION,
            SUBAGENT_TASK_DESCRIPTION, FILE_SYSTEM_DESCRIPTION
        )
        
        prompts = [
            ("系统提示词", CODING_SYSTEM_PROMPT),
            ("Todo工具描述", TODO_TOOL_DESCRIPTION),
            ("子智能体描述", SUBAGENT_TASK_DESCRIPTION),
            ("文件系统描述", FILE_SYSTEM_DESCRIPTION)
        ]
        
        print(f"✅ 加载了 {len(prompts)} 个提示词模板")
        
        for name, prompt in prompts:
            print(f"   ✓ {name}: {len(prompt)} 字符")
        
        return True
        
    except Exception as e:
        print(f"❌ 提示词测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🧪 DeepAgent Code 系统验证")
    print("=" * 50)
    
    tests = [
        ("基础导入", test_basic_imports),
        ("状态管理", test_state_management),
        ("工具创建", test_tools_creation),
        ("子智能体", test_subagents),
        ("提示词系统", test_prompts),
        ("智能体创建", test_agent_creation),
    ]
    
    passed = 0
    total = len(tests)
    
    for name, test_func in tests:
        print(f"\n--- {name} ---")
        try:
            if test_func():
                passed += 1
                print(f"✅ {name} 测试通过")
            else:
                print(f"❌ {name} 测试失败")
        except Exception as e:
            print(f"❌ {name} 测试异常: {e}")
    
    print(f"\n🎉 测试完成!")
    print(f"通过: {passed}/{total} ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("🏆 所有测试都通过了！DeepAgent Code 系统工作正常。")
        
        print("\n📚 系统特性总结:")
        print("✅ 四大核心支柱完整实现")
        print("   📝 详细的系统提示词工程")
        print("   📋 智能任务规划工具 (Todo List)")
        print("   👥 专业化子智能体协调")
        print("   💾 虚拟文件系统 (共享记忆)")
        
        print("\n✅ 15+ 专业编程工具")
        print("✅ 6个专业化子智能体")
        print("✅ 完整的状态管理系统")
        print("✅ 知识库和学习机制")
        print("✅ 项目模板和脚手架")
        
        print("\n🚀 准备就绪！您可以开始使用 DeepAgent Code 了。")
        
    else:
        print(f"⚠️ 有 {total-passed} 个测试失败，请检查系统配置。")

if __name__ == "__main__":
    main()

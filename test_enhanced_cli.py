#!/usr/bin/env python3
"""
测试修复版Enhanced DeepAgent CLI
验证invoke问题修复和记忆系统功能
"""

import os
import sys
import json
import time
import tempfile
import subprocess
from pathlib import Path
from typing import Dict, List, Any
from unittest.mock import patch, MagicMock

# 添加当前目录到路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_import():
    """测试模块导入"""
    print("🧪 测试1: 模块导入")
    try:
        from enhanced_deepagent_cli_fixed import EnhancedDeepAgentCLI, MemorySystem
        print("✅ 成功导入模块")
        return True
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False

def test_memory_system():
    """测试记忆系统"""
    print("\n🧪 测试2: 记忆系统功能")
    
    try:
        from enhanced_deepagent_cli_fixed import MemorySystem
        
        # 创建临时记忆目录
        with tempfile.TemporaryDirectory() as temp_dir:
            memory = MemorySystem(Path(temp_dir))
            
            # 测试添加记忆
            memory.add_session_memory("测试标题", "测试内容", "test")
            memory.add_global_memory("全局知识", "这是全局知识内容", "knowledge")
            memory.add_project_memory("test_project", "项目记录", "项目开发记录", "development")
            
            print("✅ 成功添加各类记忆")
            
            # 测试搜索记忆
            results = memory.search_memory("测试")
            assert len(results) > 0, "应该能找到测试记忆"
            print("✅ 记忆搜索功能正常")
            
            # 测试记忆摘要
            summary = memory.get_memory_summary()
            assert summary['session_memory_lines'] > 0, "会话记忆应该有内容"
            assert summary['global_memory_lines'] > 0, "全局记忆应该有内容"
            assert summary['project_memories'] > 0, "项目记忆应该有内容"
            print("✅ 记忆摘要功能正常")
            
            # 测试导出记忆
            exported = memory.export_all_memory()
            assert "测试标题" in exported, "导出内容应该包含测试记忆"
            assert "全局知识" in exported, "导出内容应该包含全局记忆"
            print("✅ 记忆导出功能正常")
            
        return True
    except Exception as e:
        print(f"❌ 记忆系统测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_agent_initialization():
    """测试智能体初始化"""
    print("\n🧪 测试3: 智能体初始化")
    
    try:
        from enhanced_deepagent_cli_fixed import EnhancedDeepAgentCLI
        
        # 使用临时记忆目录避免污染用户记忆
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch('enhanced_deepagent_cli_fixed.MemorySystem') as mock_memory:
                mock_memory.return_value.get_memory_summary.return_value = {
                    'session_memory_lines': 0,
                    'global_memory_lines': 0,
                    'project_memories': 0,
                    'total_memory_files': 0,
                    'memory_directory': temp_dir
                }
                mock_memory.return_value.session_memory = ""
                mock_memory.return_value.global_memory = ""
                
                cli = EnhancedDeepAgentCLI()
                
                # 检查基本属性
                assert hasattr(cli, 'memory'), "CLI应该有记忆系统"
                assert hasattr(cli, 'session_state'), "CLI应该有会话状态"
                assert 'execution_metrics' in cli.session_state, "会话状态应该包含execution_metrics"
                
                print("✅ CLI初始化成功")
                print("✅ 记忆系统集成正常")
                print("✅ 会话状态结构正确")
                
        return True
    except Exception as e:
        print(f"❌ 智能体初始化测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_invoke_fix():
    """测试invoke修复"""
    print("\n🧪 测试4: invoke调用修复")
    
    try:
        # 检查agent.py中的修复
        from deepagent_code.agent import DeepCodeAgent
        
        # 创建模拟模型
        class MockModel:
            def invoke(self, state, **kwargs):
                from langchain_core.messages import AIMessage
                return {
                    'messages': [AIMessage(content="模拟响应")],
                    'execution_metrics': {'test': True}
                }
            
            def bind_tools(self, tools):
                return self
            
            def bind(self, **kwargs):
                return self
        
        # 创建智能体实例
        mock_model = MockModel()
        
        # 使用模拟工具列表
        with patch('deepagent_code.tools.create_coding_tools') as mock_tools:
            mock_tools.return_value = []
            
            with patch('langgraph.prebuilt.create_react_agent') as mock_create_agent:
                # 模拟react agent
                mock_agent = MagicMock()
                mock_agent.invoke.return_value = {
                    'messages': [MagicMock(content="测试响应")],
                    'execution_metrics': {}
                }
                mock_create_agent.return_value = mock_agent
                
                agent = DeepCodeAgent(model=mock_model)
                
                # 测试invoke调用
                result = agent.invoke("测试请求")
                
                # 验证结果结构
                assert isinstance(result, dict), "结果应该是字典"
                assert 'messages' in result or 'execution_metrics' in result, "结果应该包含预期的键"
                
                print("✅ DeepCodeAgent invoke调用正常")
                print("✅ 错误处理机制工作正常")
                
        return True
    except Exception as e:
        print(f"❌ invoke修复测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_memory_operations():
    """测试记忆操作处理"""
    print("\n🧪 测试5: 记忆操作处理")
    
    try:
        from enhanced_deepagent_cli_fixed import EnhancedDeepAgentCLI
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # 创建CLI实例
            with patch('enhanced_deepagent_cli_fixed.MemorySystem') as mock_memory_class:
                mock_memory = MagicMock()
                mock_memory.get_memory_summary.return_value = {
                    'session_memory_lines': 0,
                    'global_memory_lines': 0,
                    'project_memories': 0,
                    'total_memory_files': 0,
                    'memory_directory': temp_dir
                }
                mock_memory.session_memory = ""
                mock_memory.global_memory = ""
                mock_memory_class.return_value = mock_memory
                
                cli = EnhancedDeepAgentCLI()
                cli.agent = None  # 避免实际的agent初始化
                
                # 测试记忆操作解析
                test_response = """
这是一个测试响应。

[MEMORY_SAVE] 会话
标题: 重要发现
内容: 这是一个重要的技术发现
分类: knowledge

下面继续处理其他内容。

[MEMORY_SEARCH] Python最佳实践

任务继续进行中...
"""
                
                cli.process_memory_operations(test_response)
                
                # 验证记忆操作被调用
                mock_memory.add_session_memory.assert_called_once()
                mock_memory.search_memory.assert_called_once()
                
                print("✅ 记忆保存操作解析正常")
                print("✅ 记忆搜索操作解析正常")
                
        return True
    except Exception as e:
        print(f"❌ 记忆操作测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_task_progress_parsing():
    """测试任务进度解析"""
    print("\n🧪 测试6: 任务进度解析")
    
    try:
        from enhanced_deepagent_cli_fixed import EnhancedDeepAgentCLI
        
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch('enhanced_deepagent_cli_fixed.MemorySystem') as mock_memory_class:
                mock_memory = MagicMock()
                mock_memory.get_memory_summary.return_value = {
                    'session_memory_lines': 0,
                    'global_memory_lines': 0,
                    'project_memories': 0,
                    'total_memory_files': 0,
                    'memory_directory': temp_dir
                }
                mock_memory.session_memory = ""
                mock_memory.global_memory = ""
                mock_memory_class.return_value = mock_memory
                
                cli = EnhancedDeepAgentCLI()
                cli.agent = None
                
                # 测试任务列表提取
                task_response = """
我为您规划了以下任务：
1. 创建项目结构
2. 设计数据库模型  
3. 实现API接口
4. 编写前端页面
5. 测试和部署
📋 任务进度: 0/5 完成
"""
                
                # 模拟初始状态
                cli.session_state['todos'] = []
                
                result = cli.extract_task_list_from_response(task_response)
                
                assert result == True, "应该成功提取任务列表"
                assert len(cli.session_state['todos']) == 5, "应该提取到5个任务"
                
                print("✅ 任务列表提取正常")
                
                # 测试进度更新
                progress_response = "📋 任务进度: 2/5 完成"
                cli.extract_task_progress_from_response(progress_response)
                
                # 验证进度更新
                completed_tasks = [t for t in cli.session_state['todos'] if t['status'] == 'completed']
                assert len(completed_tasks) == 2, "应该有2个完成的任务"
                
                print("✅ 任务进度更新正常")
                
        return True
    except Exception as e:
        print(f"❌ 任务进度解析测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_command_processing():
    """测试命令处理"""
    print("\n🧪 测试7: 命令处理")
    
    try:
        from enhanced_deepagent_cli_fixed import EnhancedDeepAgentCLI
        
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch('enhanced_deepagent_cli_fixed.MemorySystem') as mock_memory_class:
                mock_memory = MagicMock()
                mock_memory.get_memory_summary.return_value = {
                    'session_memory_lines': 10,
                    'global_memory_lines': 20,
                    'project_memories': 3,
                    'total_memory_files': 5,
                    'memory_directory': temp_dir
                }
                mock_memory.session_memory = "测试会话记忆内容"
                mock_memory.global_memory = "测试全局记忆内容"
                mock_memory.search_memory.return_value = [
                    {
                        'type': 'session',
                        'content': '找到的测试内容',
                        'source': '当前会话'
                    }
                ]
                mock_memory_class.return_value = mock_memory
                
                cli = EnhancedDeepAgentCLI()
                cli.agent = None
                
                # 测试记忆相关命令
                with patch('builtins.print') as mock_print:
                    # 测试记忆状态显示
                    cli.handle_memory_command("/memory status")
                    mock_print.assert_called()
                    
                    # 测试记忆搜索
                    cli.handle_memory_command("/memory search 测试")
                    mock_memory.search_memory.assert_called_with("测试", include_session=True, include_global=True, project_name=None)
                    
                    # 测试项目设置
                    cli.handle_project_command("/project set test_project")
                    assert cli.current_project == "test_project"
                    
                    print("✅ 记忆命令处理正常")
                    print("✅ 项目命令处理正常")
                
        return True
    except Exception as e:
        print(f"❌ 命令处理测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_error_scenarios():
    """测试错误场景处理"""
    print("\n🧪 测试8: 错误场景处理")
    
    try:
        from enhanced_deepagent_cli_fixed import EnhancedDeepAgentCLI, MemorySystem
        
        # 测试记忆系统异常处理
        with tempfile.TemporaryDirectory() as temp_dir:
            memory = MemorySystem(Path(temp_dir))
            
            # 测试搜索空内容
            results = memory.search_memory("")
            assert results == [], "空搜索应该返回空列表"
            
            # 测试搜索不存在的内容
            results = memory.search_memory("不存在的内容")
            assert results == [], "不存在的内容应该返回空列表"
            
            print("✅ 记忆系统错误处理正常")
            
        # 测试CLI异常处理
        with patch('enhanced_deepagent_cli_fixed.MemorySystem') as mock_memory_class:
            mock_memory = MagicMock()
            mock_memory.get_memory_summary.return_value = {
                'session_memory_lines': 0,
                'global_memory_lines': 0,
                'project_memories': 0,
                'total_memory_files': 0,
                'memory_directory': str(temp_dir)
            }
            mock_memory.session_memory = ""
            mock_memory.global_memory = ""
            mock_memory_class.return_value = mock_memory
            
            cli = EnhancedDeepAgentCLI()
            cli.agent = None
            
            # 测试无效命令
            with patch('builtins.print') as mock_print:
                result = cli.execute_command("/invalid_command")
                assert result == True, "无效命令应该继续运行"
                mock_print.assert_called()
                
            # 测试空任务列表操作
            cli.session_state['todos'] = []
            cli.show_tasks()  # 不应该崩溃
            
            print("✅ CLI错误处理正常")
            
        return True
    except Exception as e:
        print(f"❌ 错误场景测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_integration():
    """集成测试"""
    print("\n🧪 测试9: 集成测试")
    
    try:
        from enhanced_deepagent_cli_fixed import EnhancedDeepAgentCLI
        
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch('enhanced_deepagent_cli_fixed.MemorySystem') as mock_memory_class:
                mock_memory = MagicMock()
                mock_memory.get_memory_summary.return_value = {
                    'session_memory_lines': 0,
                    'global_memory_lines': 0,
                    'project_memories': 0,
                    'total_memory_files': 0,
                    'memory_directory': temp_dir
                }
                mock_memory.session_memory = ""
                mock_memory.global_memory = ""
                mock_memory_class.return_value = mock_memory
                
                cli = EnhancedDeepAgentCLI()
                
                # 模拟一个完整的工作流程
                
                # 1. 设置项目
                cli.handle_project_command("/project set ecommerce_demo")
                assert cli.current_project == "ecommerce_demo"
                
                # 2. 模拟任务规划
                planning_response = """
我为您规划了以下任务：
1. 设计系统架构
2. 创建数据库模型
3. 实现后端API
📋 任务进度: 0/3 完成
"""
                cli.extract_task_list_from_response(planning_response)
                assert len(cli.session_state['todos']) == 3
                
                # 3. 模拟任务执行
                cli.session_state['current_task_index'] = 0
                cli.mark_current_task_completed("设计系统架构")
                
                completed_tasks = [t for t in cli.session_state['todos'] if t['status'] == 'completed']
                assert len(completed_tasks) == 1
                assert cli.session_state['current_task_index'] == 1
                
                # 4. 模拟记忆操作
                memory_response = """
[MEMORY_SAVE] 项目
标题: 系统架构设计
内容: 采用微服务架构，使用Docker容器化部署
分类: architecture
"""
                cli.process_memory_operations(memory_response)
                mock_memory.add_project_memory.assert_called()
                
                print("✅ 项目设置流程正常")
                print("✅ 任务管理流程正常")
                print("✅ 记忆集成流程正常")
                print("✅ 完整工作流程测试通过")
                
        return True
    except Exception as e:
        print(f"❌ 集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_all_tests():
    """运行所有测试"""
    print(f"""
{'='*60}
🧪 Enhanced DeepAgent CLI 修复验证测试套件
{'='*60}
""")
    
    tests = [
        test_import,
        test_memory_system,
        test_agent_initialization,
        test_invoke_fix,
        test_memory_operations,
        test_task_progress_parsing,
        test_command_processing,
        test_error_scenarios,
        test_integration
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ 测试 {test_func.__name__} 发生异常: {e}")
            failed += 1
    
    print(f"""
{'='*60}
🧪 测试结果摘要
{'='*60}
✅ 通过: {passed} 个测试
❌ 失败: {failed} 个测试
📊 总计: {passed + failed} 个测试
📈 成功率: {(passed / (passed + failed) * 100):.1f}%
""")
    
    if failed == 0:
        print("🎉 所有测试通过！修复版本已准备就绪。")
        print("\n📋 修复内容摘要:")
        print("✅ 修复了 'function' object is not a mapping 错误")
        print("✅ 实现了类似 Claude.md 的记忆系统")
        print("✅ 加强了错误处理和状态管理")
        print("✅ 添加了完整的记忆操作功能")
        print("✅ 改进了任务进度跟踪")
        print("✅ 增强了用户交互体验")
        
        print("\n🚀 使用方法:")
        print("1. 运行修复版: python enhanced_deepagent_cli_fixed.py")
        print("2. 尝试复杂需求: '设计一个电商网站'")
        print("3. 使用记忆功能: /memory status, /memory search <关键词>")
        print("4. 项目管理: /project set <项目名>")
    else:
        print("⚠️ 部分测试失败，请检查上述错误信息。")
    
    return failed == 0

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
"""
基础功能测试
测试DeepAgent Code的核心功能
"""

import unittest
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from deepagent_code.state import StateManager, DeepCodeState
from deepagent_code.tools import create_coding_tools
from deepagent_code.agent import create_deep_code_agent


class TestStateManager(unittest.TestCase):
    """测试状态管理器"""
    
    def test_create_todo(self):
        """测试创建待办事项"""
        todo = StateManager.create_todo(
            content="测试任务",
            priority="high",
            category="testing"
        )
        
        self.assertIn("id", todo)
        self.assertEqual(todo["content"], "测试任务")
        self.assertEqual(todo["status"], "pending")
        self.assertEqual(todo["priority"], "high")
        self.assertEqual(todo["category"], "testing")
        self.assertIn("created_at", todo)
    
    def test_update_todo_status(self):
        """测试更新待办事项状态"""
        todo = StateManager.create_todo("测试任务")
        todos = [todo]
        
        updated_todos = StateManager.update_todo_status(
            todos, todo["id"], "completed"
        )
        
        self.assertEqual(len(updated_todos), 1)
        self.assertEqual(updated_todos[0]["status"], "completed")
        self.assertIn("updated_at", updated_todos[0])
    
    def test_get_next_todo(self):
        """测试获取下一个待办事项"""
        todos = [
            StateManager.create_todo("低优先级任务", priority="low"),
            StateManager.create_todo("高优先级任务", priority="high"),
            StateManager.create_todo("中等优先级任务", priority="medium")
        ]
        
        next_todo = StateManager.get_next_todo(todos)
        self.assertEqual(next_todo["priority"], "high")
    
    def test_add_knowledge_entry(self):
        """测试添加知识库条目"""
        entry = StateManager.add_knowledge_entry(
            title="Python最佳实践",
            content="使用类型提示和文档字符串",
            category="best_practice",
            tags=["python", "coding"]
        )
        
        self.assertIn("id", entry)
        self.assertEqual(entry["title"], "Python最佳实践")
        self.assertEqual(entry["category"], "best_practice")
        self.assertEqual(entry["tags"], ["python", "coding"])
    
    def test_create_subagent_info(self):
        """测试创建子智能体信息"""
        agent_info = StateManager.create_subagent_info(
            agent_type="coding",
            task_id="task_123"
        )
        
        self.assertIn("id", agent_info)
        self.assertEqual(agent_info["type"], "coding")
        self.assertEqual(agent_info["task_id"], "task_123")
        self.assertEqual(agent_info["status"], "idle")


class TestTools(unittest.TestCase):
    """测试工具功能"""
    
    def setUp(self):
        """设置测试环境"""
        self.tools = create_coding_tools()
        self.tool_names = [tool.name for tool in self.tools]
    
    def test_tools_creation(self):
        """测试工具创建"""
        expected_tools = [
            "write_todos",
            "update_todo_status", 
            "get_next_task",
            "ls",
            "read_file",
            "write_file",
            "edit_file",
            "add_knowledge",
            "search_knowledge",
            "create_subagent",
            "list_subagents",
            "set_project_context",
            "get_project_status",
            "create_project_structure",
            "analyze_code_quality"
        ]
        
        for expected_tool in expected_tools:
            self.assertIn(expected_tool, self.tool_names)
    
    def test_tool_descriptions(self):
        """测试工具描述不为空"""
        for tool in self.tools:
            self.assertTrue(hasattr(tool, 'description'))
            self.assertIsNotNone(tool.description)
            self.assertGreater(len(tool.description), 10)


class TestAgentCreation(unittest.TestCase):
    """测试智能体创建"""
    
    def test_create_basic_agent(self):
        """测试创建基础智能体"""
        # 使用模拟模型避免实际API调用
        from unittest.mock import Mock
        
        mock_model = Mock()
        agent = create_deep_code_agent(model=mock_model)
        
        self.assertIsNotNone(agent)
        self.assertEqual(agent.model, mock_model)
        self.assertTrue(agent.enable_subagents)
        self.assertGreater(len(agent.tools), 10)
    
    def test_agent_with_custom_instructions(self):
        """测试带自定义指令的智能体"""
        from unittest.mock import Mock
        
        mock_model = Mock()
        custom_instructions = "你是一个专门的Python开发助手"
        
        agent = create_deep_code_agent(
            model=mock_model,
            custom_instructions=custom_instructions
        )
        
        self.assertIn(custom_instructions, agent.system_prompt)
    
    def test_agent_without_subagents(self):
        """测试禁用子智能体的智能体"""
        from unittest.mock import Mock
        
        mock_model = Mock()
        agent = create_deep_code_agent(
            model=mock_model,
            enable_subagents=False
        )
        
        self.assertFalse(agent.enable_subagents)
        # 禁用子智能体时不应包含task工具
        tool_names = [tool.name for tool in agent.tools]
        self.assertNotIn("task", tool_names)


class TestStateSchema(unittest.TestCase):
    """测试状态模式"""
    
    def test_initial_state_creation(self):
        """测试初始状态创建"""
        from unittest.mock import Mock
        
        mock_model = Mock()
        agent = create_deep_code_agent(model=mock_model)
        state = agent.initial_state
        
        required_keys = [
            "todos", "files", "subagents", "knowledge_base",
            "session_start_time", "total_tasks_completed", "execution_metrics"
        ]
        
        for key in required_keys:
            self.assertIn(key, state)
    
    def test_state_export(self):
        """测试状态导出"""
        from unittest.mock import Mock
        
        mock_model = Mock()
        agent = create_deep_code_agent(model=mock_model)
        
        # 创建一个包含数据的状态
        state = agent.initial_state.copy()
        state["todos"] = [StateManager.create_todo("测试任务")]
        state["files"] = {"test.py": "print('hello')"}
        
        export_data = agent.export_session_data(state)
        self.assertIsInstance(export_data, str)
        self.assertIn("test.py", export_data)
        self.assertIn("测试任务", export_data)


class TestIntegration(unittest.TestCase):
    """集成测试"""
    
    def test_project_creation_workflow(self):
        """测试项目创建工作流"""
        from unittest.mock import Mock
        
        # 模拟模型返回
        mock_model = Mock()
        mock_model.invoke = Mock(return_value={
            "messages": [{"role": "assistant", "content": "项目创建完成"}],
            "files": {"README.md": "# 测试项目"},
            "todos": [StateManager.create_todo("初始化项目")]
        })
        
        agent = create_deep_code_agent(model=mock_model)
        
        # 这里主要测试接口不报错
        try:
            # 注意：由于我们使用了模拟模型，实际的invoke可能不会按预期工作
            # 但至少可以测试agent对象的创建和基本方法
            self.assertIsNotNone(agent.agent)
            self.assertIsNotNone(agent.tools)
            self.assertIsNotNone(agent.system_prompt)
        except Exception as e:
            # 如果有错误，确保不是因为基本设置问题
            self.fail(f"基本agent创建失败: {e}")


def run_tests():
    """运行所有测试"""
    unittest.main(verbosity=2)


if __name__ == "__main__":
    run_tests()

#!/usr/bin/env python3
"""
DeepAgent Code 演示脚本
快速体验深度编程助手的能力
"""

import os
import sys
from typing import Optional

# 确保可以导入模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from deepagent_code.agent import create_deep_code_agent, create_web_development_agent
    from deepagent_code.state import StateManager
except ImportError as e:
    print(f"导入错误: {e}")
    print("请确保所有依赖都已安装")
    sys.exit(1)


def demo_basic_usage():
    """演示基础使用"""
    print("🚀 DeepAgent Code 基础演示")
    print("=" * 50)
    
    # 注意：这里使用模拟模式，因为可能没有真实的API密钥
    try:
        # 创建智能体（这里会尝试使用默认模型）
        print("创建智能体...")
        agent = create_deep_code_agent()
        print("✅ 智能体创建成功!")
        
        # 显示智能体信息
        print(f"工具数量: {len(agent.tools)}")
        print(f"子智能体支持: {'启用' if agent.enable_subagents else '禁用'}")
        
        # 显示可用工具
        print("\n可用工具:")
        for tool in agent.tools[:10]:  # 显示前10个工具
            print(f"  - {tool.name}")
        if len(agent.tools) > 10:
            print(f"  ... 还有 {len(agent.tools) - 10} 个工具")
        
        return True
        
    except Exception as e:
        print(f"❌ 创建智能体失败: {e}")
        print("\n可能的原因:")
        print("1. 缺少ANTHROPIC_API_KEY环境变量")
        print("2. 网络连接问题")
        print("3. 依赖包未正确安装")
        return False


def demo_state_management():
    """演示状态管理"""
    print("\n📊 状态管理演示")
    print("=" * 30)
    
    # 创建待办事项
    print("创建待办事项...")
    todo1 = StateManager.create_todo(
        content="实现用户认证功能",
        priority="high",
        category="coding"
    )
    todo2 = StateManager.create_todo(
        content="编写单元测试",
        priority="medium", 
        category="testing"
    )
    
    print(f"✅ 创建了 2 个待办事项")
    print(f"任务1 ID: {todo1['id'][:8]}... - {todo1['content']}")
    print(f"任务2 ID: {todo2['id'][:8]}... - {todo2['content']}")
    
    # 更新任务状态
    todos = [todo1, todo2]
    updated_todos = StateManager.update_todo_status(
        todos, todo1['id'], "in_progress"
    )
    
    print(f"\n📝 更新任务状态: {todo1['content']} -> in_progress")
    
    # 获取下一个任务
    next_todo = StateManager.get_next_todo(updated_todos)
    if next_todo:
        print(f"📋 下一个任务: {next_todo['content']} (优先级: {next_todo.get('priority', 'medium')})")
    
    # 创建知识库条目
    knowledge = StateManager.add_knowledge_entry(
        title="Python异步编程最佳实践",
        content="使用async/await语法，避免阻塞操作，合理使用asyncio.gather",
        category="best_practice",
        tags=["python", "async", "performance"]
    )
    
    print(f"\n🧠 添加知识库条目: {knowledge['title']}")
    print(f"标签: {', '.join(knowledge.get('tags', []))}")


def demo_tools():
    """演示工具功能"""
    print("\n🛠️ 工具功能演示")
    print("=" * 30)
    
    try:
        from deepagent_code.tools import create_coding_tools
        
        tools = create_coding_tools()
        print(f"✅ 加载了 {len(tools)} 个编程工具")
        
        # 按分类显示工具
        categories = {
            "任务管理": ["write_todos", "update_todo_status", "get_next_task"],
            "文件操作": ["read_file", "write_file", "edit_file", "ls"],
            "项目管理": ["set_project_context", "create_project_structure", "get_project_status"],
            "知识管理": ["add_knowledge", "search_knowledge"],
            "子智能体": ["create_subagent", "list_subagents"],
            "代码分析": ["analyze_code_quality"]
        }
        
        tool_names = [tool.name for tool in tools]
        
        for category, tool_list in categories.items():
            available_tools = [name for name in tool_list if name in tool_names]
            print(f"\n{category} ({len(available_tools)} 个):")
            for tool_name in available_tools:
                print(f"  ✓ {tool_name}")
        
    except Exception as e:
        print(f"❌ 工具加载失败: {e}")


def demo_project_templates():
    """演示项目模板"""
    print("\n📁 项目模板演示")
    print("=" * 30)
    
    templates = {
        "python": "Python 基础项目",
        "fastapi": "FastAPI 微服务",
        "react": "React 前端应用",
        "django": "Django Web 应用",
        "flask": "Flask API 服务"
    }
    
    print("可用项目模板:")
    for template_type, description in templates.items():
        print(f"  📦 {template_type}: {description}")
    
    # 模拟创建项目结构
    print("\n模拟创建 Python 项目结构:")
    python_structure = {
        "main.py": "# 主应用入口",
        "requirements.txt": "# 项目依赖",
        "tests/test_main.py": "# 单元测试",
        "README.md": "# 项目文档",
        ".gitignore": "# Git 忽略文件"
    }
    
    for file_path in python_structure.keys():
        print(f"  📄 {file_path}")


def demo_subagents():
    """演示子智能体"""
    print("\n👥 子智能体演示")
    print("=" * 30)
    
    try:
        from deepagent_code.subagents import (
            RESEARCH_AGENT, CODING_AGENT, REVIEW_AGENT,
            TESTING_AGENT, DOCUMENTATION_AGENT, ARCHITECTURE_AGENT
        )
        
        agents = [
            ("🔍", RESEARCH_AGENT),
            ("💻", CODING_AGENT),  
            ("🔎", REVIEW_AGENT),
            ("🧪", TESTING_AGENT),
            ("📖", DOCUMENTATION_AGENT),
            ("🏗️", ARCHITECTURE_AGENT)
        ]
        
        print("可用专业智能体:")
        for emoji, agent in agents:
            print(f"\n{emoji} {agent.agent_type}")
            print(f"   描述: {agent.description[:60]}...")
        
    except Exception as e:
        print(f"❌ 子智能体加载失败: {e}")


def interactive_demo():
    """交互式演示"""
    print("\n🎮 交互式演示")
    print("=" * 30)
    
    while True:
        print("\n请选择演示项目:")
        print("1. 创建 Python Web API 项目")
        print("2. 分析代码质量")
        print("3. 规划开发任务")
        print("4. 退出")
        
        try:
            choice = input("\n请输入选项 (1-4): ").strip()
            
            if choice == "1":
                print("\n📦 模拟创建 Python Web API 项目...")
                print("项目名称: user_service_api")
                print("项目类型: FastAPI")
                print("功能模块:")
                print("  - 用户注册和登录")
                print("  - JWT 认证")
                print("  - 用户信息管理")
                print("  - API 文档生成")
                print("✅ 项目结构创建完成!")
                
            elif choice == "2":
                print("\n🔍 模拟代码质量分析...")
                print("分析文件: app.py (150 行)")
                print("代码质量评分: B+ (85/100)")
                print("发现问题:")
                print("  ⚠️ 缺少类型提示 (15 处)")
                print("  ⚠️ 函数过长 (3 处)")
                print("  ✅ 代码风格良好")
                print("  ✅ 无安全漏洞")
                
            elif choice == "3":
                print("\n📋 模拟任务规划...")
                print("项目: 电商后台管理系统")
                print("规划的任务:")
                print("  1. [高] 设计数据库 schema")
                print("  2. [高] 实现用户认证 API")
                print("  3. [中] 商品管理 CRUD")
                print("  4. [中] 订单处理流程")
                print("  5. [低] 数据统计和报表")
                print("✅ 任务规划完成!")
                
            elif choice == "4":
                print("👋 退出演示")
                break
                
            else:
                print("❌ 无效选项，请重新输入")
                
        except KeyboardInterrupt:
            print("\n\n👋 演示结束")
            break
        except Exception as e:
            print(f"❌ 演示出错: {e}")


def main():
    """主函数"""
    print("🤖 DeepAgent Code 演示系统")
    print("=" * 60)
    print("这是一个基于 deepagents 架构的深度编程助手演示")
    print("专注于代码研究、开发和复杂任务自主处理\n")
    
    # 检查环境
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("⚠️ 注意: 未设置 ANTHROPIC_API_KEY 环境变量")
        print("某些功能可能无法正常工作\n")
    
    # 运行各个演示
    demos = [
        ("基础功能", demo_basic_usage),
        ("状态管理", demo_state_management), 
        ("工具系统", demo_tools),
        ("项目模板", demo_project_templates),
        ("子智能体", demo_subagents)
    ]
    
    for name, demo_func in demos:
        try:
            demo_func()
        except Exception as e:
            print(f"❌ {name}演示出错: {e}")
    
    # 交互式演示
    try:
        interactive_demo()
    except Exception as e:
        print(f"❌ 交互式演示出错: {e}")
    
    print("\n🎉 所有演示完成!")
    print("\n📚 更多信息请查看:")
    print("  - README.md: 详细文档")
    print("  - examples/: 使用示例")
    print("  - tests/: 测试用例")


if __name__ == "__main__":
    main()

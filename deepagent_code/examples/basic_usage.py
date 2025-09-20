"""
DeepAgent Code 基础使用示例
演示如何使用深度编程助手进行各种开发任务
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from deepagent_code import create_deep_code_agent
from deepagent_code.agent import create_web_development_agent, create_data_science_agent


def example_1_basic_coding_task():
    """示例1: 基础编程任务"""
    print("=== 示例1: 基础编程任务 ===")
    
    # 创建智能体
    agent = create_deep_code_agent()
    
    # 执行简单的编程任务
    request = """
    创建一个Python函数来计算斐波那契数列的第n项。
    要求：
    1. 使用递归和迭代两种方法实现
    2. 包含完整的错误处理
    3. 添加单元测试
    4. 包含性能比较
    """
    
    result = agent.invoke(request)
    
    # 显示结果
    print(f"任务完成! 生成了 {len(result.get('files', {}))} 个文件")
    print(f"完成了 {len([t for t in result.get('todos', []) if t['status'] == 'completed'])} 个待办事项")
    
    # 显示生成的文件
    for file_path, content in result.get("files", {}).items():
        print(f"\n--- {file_path} ---")
        print(content[:300] + "..." if len(content) > 300 else content)


def example_2_web_development_project():
    """示例2: Web开发项目"""
    print("\n=== 示例2: Web开发项目 ===")
    
    # 创建专门的Web开发智能体
    agent = create_web_development_agent()
    
    # 创建Todo应用项目
    result = agent.create_project(
        project_name="todo_app",
        project_type="react",
        description="一个现代化的Todo应用，支持用户注册、任务管理和实时同步",
        requirements=[
            "用户认证和授权",
            "任务的增删改查",
            "任务分类和标签",
            "响应式设计",
            "实时数据同步",
            "离线支持"
        ]
    )
    
    print(f"项目创建完成! 生成了 {len(result.get('files', {}))} 个文件")
    print(f"计划了 {len(result.get('todos', []))} 个开发任务")
    
    # 显示项目结构
    files = list(result.get("files", {}).keys())
    print("\n项目文件结构:")
    for file_path in sorted(files):
        print(f"  {file_path}")


def example_3_code_analysis():
    """示例3: 代码分析"""
    print("\n=== 示例3: 代码分析 ===")
    
    agent = create_deep_code_agent()
    
    # 模拟一个需要分析的代码库
    sample_codebase = {
        "main.py": """
import requests
import json

def get_user_data(user_id):
    url = f"https://api.example.com/users/{user_id}"
    response = requests.get(url)
    return json.loads(response.text)

def process_users():
    for i in range(1, 100):
        data = get_user_data(i)
        print(data['name'])

if __name__ == "__main__":
    process_users()
        """,
        "utils.py": """
def calculate_total(items):
    total = 0
    for item in items:
        total += item['price']
    return total

def format_currency(amount):
    return f"${amount:.2f}"
        """,
        "config.py": """
API_KEY = "secret123"
DATABASE_URL = "postgresql://user:pass@localhost/db"
DEBUG = True
        """
    }
    
    # 分析代码库
    result = agent.analyze_codebase(sample_codebase, analysis_scope="full")
    
    print("代码分析完成!")
    
    # 显示分析报告
    for file_path, content in result.get("files", {}).items():
        if "analysis" in file_path.lower() or "report" in file_path.lower():
            print(f"\n--- {file_path} ---")
            print(content[:500] + "..." if len(content) > 500 else content)


def example_4_subagent_coordination():
    """示例4: 子智能体协调"""
    print("\n=== 示例4: 子智能体协调 ===")
    
    agent = create_deep_code_agent(enable_subagents=True)
    
    # 复杂的多阶段开发任务
    request = """
    设计并实现一个RESTful API服务用于图书管理系统。
    
    需求：
    1. 图书的增删改查API
    2. 用户认证和授权
    3. 图书搜索和过滤功能
    4. 借阅记录管理
    5. 数据库设计
    6. API文档
    7. 单元测试和集成测试
    
    请协调不同的专业智能体来完成这个项目。
    """
    
    result = agent.invoke(request)
    
    print("多智能体协作完成!")
    print(f"协调了 {len(result.get('subagents', []))} 个子智能体")
    print(f"生成了 {len(result.get('files', {}))} 个文件")
    
    # 显示子智能体工作摘要
    for subagent in result.get("subagents", []):
        print(f"\n{subagent['type']} 智能体:")
        print(f"  状态: {subagent['status']}")
        if subagent.get('output_summary'):
            print(f"  输出摘要: {subagent['output_summary']}")


def example_5_knowledge_management():
    """示例5: 知识管理"""
    print("\n=== 示例5: 知识管理 ===")
    
    agent = create_deep_code_agent()
    
    # 执行一些任务并积累知识
    requests = [
        "研究Python异步编程的最佳实践",
        "分析不同数据库的性能特点",
        "学习React Hooks的使用模式"
    ]
    
    state = agent.initial_state.copy()
    
    for request in requests:
        result = agent.invoke(request, state)
        state = result
    
    print(f"积累了 {len(state.get('knowledge_base', []))} 条知识条目")
    
    # 搜索知识
    final_result = agent.invoke("搜索关于异步编程的知识", state)
    
    print("知识搜索完成!")


def example_6_project_templates():
    """示例6: 项目模板"""
    print("\n=== 示例6: 项目模板 ===")
    
    # 不同类型的项目模板
    templates = [
        ("python", "data_analysis_tool"),
        ("fastapi", "user_service_api"),
        ("react", "dashboard_app")
    ]
    
    agent = create_deep_code_agent()
    
    for project_type, project_name in templates:
        result = agent.invoke(f"创建一个 {project_type} 项目结构，项目名称是 {project_name}")
        
        print(f"\n{project_type} 项目 '{project_name}' 创建完成!")
        print(f"包含 {len(result.get('files', {}))} 个文件")
        
        # 显示主要文件
        main_files = [f for f in result.get("files", {}).keys() 
                     if any(name in f for name in ["main", "app", "index", "README"])]
        print("主要文件:", main_files)


def example_7_continuous_development():
    """示例7: 持续开发流程"""
    print("\n=== 示例7: 持续开发流程 ===")
    
    agent = create_web_development_agent()
    
    # 模拟一个持续开发的流程
    development_phases = [
        "创建一个基础的Express.js API服务器",
        "添加用户认证中间件",
        "实现数据库连接和模型",
        "添加API端点和路由",
        "实现错误处理和日志记录",
        "添加单元测试和集成测试",
        "创建API文档"
    ]
    
    state = agent.initial_state.copy()
    
    for i, phase in enumerate(development_phases, 1):
        print(f"\n阶段 {i}: {phase}")
        result = agent.invoke(phase, state)
        state = result
        
        # 显示当前进度
        completed_todos = len([t for t in state.get('todos', []) if t['status'] == 'completed'])
        total_files = len(state.get('files', {}))
        print(f"  完成任务: {completed_todos}, 文件数: {total_files}")
    
    # 最终状态
    status = agent.get_agent_status(state)
    print(f"\n项目开发完成!")
    print(f"总文件数: {status['file_summary']['total_files']}")
    print(f"完成任务数: {status['task_summary']['completed_todos']}")


def main():
    """运行所有示例"""
    print("DeepAgent Code 使用示例演示")
    print("=" * 50)
    
    examples = [
        example_1_basic_coding_task,
        example_2_web_development_project,
        example_3_code_analysis,
        example_4_subagent_coordination,
        example_5_knowledge_management,
        example_6_project_templates,
        example_7_continuous_development
    ]
    
    for i, example_func in enumerate(examples, 1):
        print(f"\n运行示例 {i}...")
        try:
            example_func()
        except Exception as e:
            print(f"示例 {i} 执行出错: {e}")
        
        input("\n按回车继续下一个示例...")
    
    print("\n所有示例演示完成!")


if __name__ == "__main__":
    # 可以运行单个示例或所有示例
    import sys
    
    if len(sys.argv) > 1:
        example_num = int(sys.argv[1])
        examples = [
            example_1_basic_coding_task,
            example_2_web_development_project,
            example_3_code_analysis,
            example_4_subagent_coordination,
            example_5_knowledge_management,
            example_6_project_templates,
            example_7_continuous_development
        ]
        
        if 1 <= example_num <= len(examples):
            examples[example_num - 1]()
        else:
            print(f"示例编号应该在 1-{len(examples)} 之间")
    else:
        main()

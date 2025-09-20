"""
Claude Code 级别的架构和代码生成演示
展示如何使用 deepagent_code 实现类似 Claude Code 的功能
"""

import sys
import os
import json
from datetime import datetime

# 添加 deepagent_code 到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from deepagent_code import create_deep_code_agent
from deepagent_code.multi_model_agents import MultiModelAgentFactory


def demo_1_intelligent_architecture_planning():
    """演示1: 智能架构规划和分析"""
    print("=" * 60)
    print("🏗️  演示1: 智能架构规划和分析")
    print("=" * 60)
    
    # 创建智能体
    agent = create_deep_code_agent(enable_subagents=True)
    
    # 复杂项目需求
    requirements = """
    创建一个现代化的电商平台系统，包含以下功能：
    
    用户管理：
    - 用户注册、登录、个人资料管理
    - 用户角色和权限管理
    - 社交登录集成
    
    商品管理：
    - 商品目录和分类管理
    - 商品搜索和筛选
    - 商品评价和推荐系统
    
    订单系统：
    - 购物车和结算流程
    - 订单状态跟踪
    - 支付集成
    
    管理后台：
    - 商家管理界面
    - 订单管理和统计
    - 财务报表
    
    技术要求：
    - 高并发支持 (10万+ 日活用户)
    - 响应时间 < 200ms
    - 99.9% 可用性
    - 移动端友好
    - 国际化支持
    """
    
    print("📋 项目需求:")
    print(requirements)
    print("\n🤖 开始智能分析...")
    
    # 第一步：需求分析
    result = agent.invoke(f"""
    请使用 analyze_project_requirements 工具分析以下电商平台项目需求：
    
    {requirements}
    
    请提供详细的技术建议和架构推荐。
    """)
    
    print("✅ 需求分析完成!")
    print(f"📊 知识库条目: {len(result.get('knowledge_base', []))}")
    
    # 第二步：创建项目蓝图
    result = agent.invoke("""
    基于刚才的需求分析，请使用 create_project_blueprint 工具创建名为 "ecommerce_platform" 的项目蓝图。
    
    请确保包含：
    1. 微服务架构设计
    2. 现代化技术栈选择
    3. 详细的实施计划
    4. 完整的文档规划
    """, state=result)
    
    print("✅ 项目蓝图创建完成!")
    print(f"📁 生成文件: {len(result.get('files', {}))}")
    print(f"📋 规划任务: {len(result.get('todos', []))}")
    
    # 显示关键文件
    for filename, content in result.get("files", {}).items():
        if "blueprint" in filename or "summary" in filename:
            print(f"\n📄 {filename}:")
            print(content[:500] + "..." if len(content) > 500 else content)
    
    return result


def demo_2_intelligent_code_generation():
    """演示2: 智能代码生成"""
    print("\n" + "=" * 60)
    print("⚡ 演示2: 智能代码生成")
    print("=" * 60)
    
    # 使用不同的模型进行代码生成
    print("🔄 尝试使用最佳可用模型...")
    
    # 自动选择最佳模型
    agent = MultiModelAgentFactory.create_agent_auto_select(
        custom_instructions="你是一个专业的全栈开发专家，擅长创建高质量的生产级代码。",
        enable_subagents=True
    )
    
    print(f"🤖 使用模型: {type(agent.model).__name__}")
    
    # 从项目蓝图生成完整代码
    result = agent.invoke("""
    我需要为一个微服务架构的用户服务生成完整的代码框架。
    
    请使用以下步骤：
    
    1. 首先分析用户服务的需求：
       - 用户注册和认证
       - 用户资料管理
       - 权限控制
       - JWT token管理
    
    2. 创建项目蓝图，项目名称为 "user_service"
    
    3. 生成完整的项目代码，包括：
       - FastAPI 后端服务
       - 数据库模型
       - API路由
       - 认证中间件
       - 测试用例
       - Docker 配置
       - API 文档
    
    请确保代码遵循最佳实践，并且可以直接运行。
    """)
    
    print("✅ 代码生成完成!")
    
    # 统计生成的文件
    files = result.get("files", {})
    print(f"📁 总计生成 {len(files)} 个文件:")
    
    file_types = {}
    for filepath in files.keys():
        if "." in filepath:
            ext = filepath.split(".")[-1]
            file_types[ext] = file_types.get(ext, 0) + 1
    
    for ext, count in file_types.items():
        print(f"   - {ext}: {count} 个文件")
    
    # 显示核心文件
    core_files = ["main.py", "models.py", "requirements.txt", "README.md"]
    for core_file in core_files:
        for filepath, content in files.items():
            if core_file in filepath:
                print(f"\n📄 {filepath}:")
                print(content[:300] + "..." if len(content) > 300 else content)
                break
    
    # 显示任务完成情况
    todos = result.get("todos", [])
    completed_todos = [t for t in todos if t.get("status") == "completed"]
    pending_todos = [t for t in todos if t.get("status") == "pending"]
    
    print(f"\n📋 任务状态:")
    print(f"   ✅ 已完成: {len(completed_todos)} 个")
    print(f"   ⏳ 待处理: {len(pending_todos)} 个")
    
    return result


def demo_3_advanced_refactoring():
    """演示3: 高级重构和架构优化"""
    print("\n" + "=" * 60)
    print("🔧 演示3: 高级重构和架构优化")
    print("=" * 60)
    
    # 创建专门的架构专家智能体
    agent = MultiModelAgentFactory.create_specialized_coding_agent(
        task_type="systems_programming",
        provider="auto"
    )
    
    # 模拟一个需要重构的代码文件
    legacy_code = '''"""
Legacy user management system
"""
import sqlite3
import hashlib

class UserManager:
    def __init__(self):
        self.conn = sqlite3.connect("users.db")
        self.setup_db()
    
    def setup_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT,
                password TEXT,
                email TEXT
            )
        """)
    
    def create_user(self, username, password, email):
        hashed = hashlib.md5(password.encode()).hexdigest()
        self.conn.execute(
            "INSERT INTO users (username, password, email) VALUES (?, ?, ?)",
            (username, hashed, email)
        )
        self.conn.commit()
        return True
    
    def verify_user(self, username, password):
        hashed = hashlib.md5(password.encode()).hexdigest()
        cursor = self.conn.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, hashed)
        )
        return cursor.fetchone() is not None
    
    def get_user(self, username):
        cursor = self.conn.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        )
        return cursor.fetchone()
'''
    
    # 首先创建一个包含遗留代码的状态
    initial_state = agent.initial_state.copy()
    initial_state["files"] = {"legacy_user_manager.py": legacy_code}
    
    print("📄 原始遗留代码已加载")
    print("🔍 开始重构分析...")
    
    # 分析并重构代码
    result = agent.invoke("""
    我有一个遗留的用户管理系统代码，存在以下问题：
    1. 使用了不安全的MD5哈希
    2. 直接使用SQLite连接，没有ORM
    3. 缺乏错误处理
    4. 没有输入验证
    5. 代码结构不清晰
    
    请使用 refactor_code_architecture 工具分析这个文件并提供重构建议：
    - 目标文件: ["legacy_user_manager.py"]
    - 重构类型: "add_layer" 
    - 原因: "提升安全性、可维护性和代码质量"
    
    然后请提供现代化的重构方案。
    """, state=initial_state)
    
    print("✅ 重构分析完成!")
    
    # 显示重构报告
    files = result.get("files", {})
    for filename, content in files.items():
        if "refactoring_analysis" in filename:
            print(f"\n📊 {filename}:")
            print(content[:800] + "..." if len(content) > 800 else content)
    
    # 执行重构
    result = agent.invoke("""
    基于重构分析报告，请创建一个现代化的用户管理系统，包括：
    
    1. 使用SQLAlchemy ORM
    2. 使用bcrypt进行密码哈希
    3. 添加适当的异常处理
    4. 实现数据验证
    5. 分层架构设计
    6. 添加类型提示
    7. 包含完整的测试用例
    
    请生成完整的重构后代码。
    """, state=result)
    
    print("✅ 重构实施完成!")
    
    # 显示重构结果
    refactored_files = [f for f in result.get("files", {}).keys() 
                       if f.endswith('.py') and 'user' in f and 'refactoring' not in f]
    
    print(f"📁 生成了 {len(refactored_files)} 个重构后的文件:")
    for filename in refactored_files:
        print(f"   - {filename}")
    
    return result


def demo_4_multi_model_comparison():
    """演示4: 多模型协作和比较"""
    print("\n" + "=" * 60)
    print("🤖 演示4: 多模型协作和比较")
    print("=" * 60)
    
    # 测试不同模型的代码生成能力
    from deepagent_code.multi_model_agents import create_model_comparison_agent, list_available_models
    
    # 获取可用模型
    available = list_available_models()
    print("📊 可用模型信息:")
    for provider, available_status in available["available_providers"].items():
        status = "✅" if available_status else "❌"
        print(f"   {status} {provider}")
    
    # 比较不同模型
    providers_to_test = [p for p, available in available["available_providers"].items() if available]
    
    if len(providers_to_test) > 1:
        print(f"\n🔄 测试 {len(providers_to_test)} 个可用模型...")
        
        comparison_task = "创建一个Python装饰器，用于自动重试失败的函数调用，支持指数退避"
        
        results = create_model_comparison_agent(providers_to_test, comparison_task)
        
        print("\n📊 模型比较结果:")
        for provider, result in results.items():
            status = "✅" if result["status"] == "ready" else "❌"
            print(f"   {status} {provider}: {result.get('model', 'N/A')}")
            if result["status"] == "ready":
                print(f"      工具数量: {result['tools_count']}")
                print(f"      初始化时间: {result['setup_time']:.2f}s")
    
    # 使用最佳模型进行复杂任务
    print("\n🎯 使用最佳模型执行复杂任务...")
    
    best_agent = MultiModelAgentFactory.create_agent_auto_select(
        custom_instructions="你是一个高级系统架构师，专注于创建可扩展和可维护的解决方案。"
    )
    
    result = best_agent.invoke("""
    请设计并实现一个分布式任务调度系统，包含以下特性：
    
    1. 任务队列管理
    2. 工作节点负载均衡
    3. 失败重试机制
    4. 任务优先级
    5. 监控和度量
    6. 水平扩展支持
    
    请提供：
    1. 系统架构设计
    2. 核心代码实现
    3. 部署配置
    4. 使用示例
    
    使用现代Python技术栈（FastAPI、Redis、Celery等）。
    """)
    
    print("✅ 复杂系统设计完成!")
    
    files = result.get("files", {})
    print(f"📁 生成了 {len(files)} 个文件")
    
    # 显示系统架构
    for filename, content in files.items():
        if "architecture" in filename.lower() or filename.endswith("README.md"):
            print(f"\n📄 {filename}:")
            print(content[:400] + "..." if len(content) > 400 else content)
    
    return result


def demo_5_continuous_development():
    """演示5: 持续开发和迭代"""
    print("\n" + "=" * 60)
    print("🔄 演示5: 持续开发和迭代")
    print("=" * 60)
    
    # 创建长期开发智能体
    agent = create_deep_code_agent(enable_subagents=True)
    
    # 模拟多阶段开发流程
    print("🎯 开始多阶段项目开发...")
    
    # 阶段1: 项目初始化
    print("\n📅 阶段1: 项目初始化")
    result = agent.invoke("""
    创建一个现代化的博客系统项目 "modern_blog"：
    
    1. 分析需求：个人博客平台，支持文章发布、评论、标签、搜索
    2. 创建项目蓝图
    3. 生成基础代码框架
    
    使用 FastAPI + React 技术栈。
    """)
    
    print(f"✅ 阶段1完成 - 生成了 {len(result.get('files', {}))} 个文件")
    
    # 阶段2: 核心功能开发
    print("\n📅 阶段2: 核心功能开发")
    result = agent.invoke("""
    基于现有的项目结构，继续开发核心功能：
    
    1. 实现文章管理API（CRUD操作）
    2. 添加用户认证和授权
    3. 实现评论系统
    4. 添加搜索功能
    5. 创建对应的测试用例
    
    请更新现有文件并添加新功能。
    """, state=result)
    
    print(f"✅ 阶段2完成 - 当前项目有 {len(result.get('files', {}))} 个文件")
    
    # 阶段3: 优化和部署
    print("\n📅 阶段3: 优化和部署")
    result = agent.invoke("""
    完善项目并准备部署：
    
    1. 添加数据库迁移
    2. 配置Docker容器化
    3. 添加CI/CD配置
    4. 性能优化
    5. 安全加固
    6. 生成部署文档
    
    请使用 create_advanced_architecture_diagram 创建部署架构图。
    """, state=result)
    
    print(f"✅ 阶段3完成 - 最终项目包含 {len(result.get('files', {}))} 个文件")
    
    # 项目总结
    todos = result.get("todos", [])
    completed = len([t for t in todos if t.get("status") == "completed"])
    total = len(todos)
    
    print(f"\n📊 项目开发总结:")
    print(f"   📁 总文件数: {len(result.get('files', {}))}")
    print(f"   ✅ 完成任务: {completed}/{total}")
    print(f"   📚 知识积累: {len(result.get('knowledge_base', []))} 条")
    print(f"   ⏱️  开发时间: 模拟多阶段开发流程")
    
    # 显示关键项目文件
    key_files = ["README.md", "main.py", "docker-compose.yml"]
    for key_file in key_files:
        for filepath, content in result.get("files", {}).items():
            if key_file in filepath:
                print(f"\n📄 {filepath}:")
                print(content[:300] + "..." if len(content) > 300 else content)
                break
    
    return result


def main():
    """主演示程序"""
    print("🚀 Claude Code 级别功能演示")
    print("=" * 60)
    print("本演示将展示 deepagent_code 如何实现类似 Claude Code 的")
    print("深度架构规划和智能代码生成功能")
    print("=" * 60)
    
    demos = [
        ("1", "智能架构规划和分析", demo_1_intelligent_architecture_planning),
        ("2", "智能代码生成", demo_2_intelligent_code_generation),
        ("3", "高级重构和架构优化", demo_3_advanced_refactoring),
        ("4", "多模型协作和比较", demo_4_multi_model_comparison),
        ("5", "持续开发和迭代", demo_5_continuous_development)
    ]
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        demo_num = sys.argv[1]
        for num, name, func in demos:
            if num == demo_num:
                print(f"🎯 运行演示 {num}: {name}")
                try:
                    result = func()
                    print(f"\n🎉 演示 {num} 成功完成!")
                    return result
                except Exception as e:
                    print(f"\n❌ 演示 {num} 执行失败: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    return None
        print(f"❌ 未找到演示 {demo_num}")
        return None
    
    # 运行所有演示
    print("🎬 开始运行所有演示...")
    results = {}
    
    for num, name, func in demos:
        print(f"\n🎯 运行演示 {num}: {name}")
        try:
            result = func()
            results[num] = result
            print(f"✅ 演示 {num} 完成!")
        except Exception as e:
            print(f"❌ 演示 {num} 失败: {str(e)}")
            import traceback
            traceback.print_exc()
            results[num] = None
    
    # 最终总结
    print("\n" + "=" * 60)
    print("🎉 所有演示完成!")
    print("=" * 60)
    
    successful = len([r for r in results.values() if r is not None])
    total = len(results)
    
    print(f"📊 演示结果: {successful}/{total} 成功")
    
    for num, name, _ in demos:
        status = "✅" if results.get(num) else "❌"
        print(f"   {status} 演示 {num}: {name}")
    
    if successful == total:
        print("\n🎉 恭喜！您的 deepagent_code 已经具备了 Claude Code 级别的")
        print("   架构规划和代码生成功能！")
    else:
        print(f"\n⚠️  有 {total - successful} 个演示未成功运行。")
        print("   请检查环境配置和API密钥设置。")
    
    return results


if __name__ == "__main__":
    # 设置环境变量提示
    required_env_vars = ["ANTHROPIC_API_KEY"]
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    
    if missing_vars:
        print("⚠️  请设置以下环境变量:")
        for var in missing_vars:
            print(f"   export {var}='your-api-key'")
        print("\n可选的环境变量:")
        print("   export OPENAI_API_KEY='your-openai-key'")
        print("   export DEEPSEEK_API_KEY='your-deepseek-key'")
        print("\n设置完成后重新运行演示。")
        sys.exit(1)
    
    # 运行演示
    main()

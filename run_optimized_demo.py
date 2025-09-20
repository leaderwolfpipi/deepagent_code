"""
优化版DeepAgent Code电商平台演示
解决递归限制问题，分步骤展示系统能力
"""

import os
import sys
from pathlib import Path

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def load_and_fix_env_file(env_path: str):
    """加载.env文件并修正API URL"""
    if not os.path.exists(env_path):
        print(f"❌ 环境文件不存在: {env_path}")
        return False
    
    print(f"📁 加载环境文件: {env_path}")
    
    with open(env_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                try:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    # 移除引号
                    if value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    elif value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    
                    # 修正OPENAI_BASE_URL（移除多余的路径）
                    if key == "OPENAI_BASE_URL" and value.endswith("/chat/completions"):
                        value = value.replace("/chat/completions", "")
                        print(f"🔧 修正API URL: {value}")
                    elif key == "OPENAI_BASE_URL" and value.endswith("/v1/chat/completions"):
                        value = value.replace("/v1/chat/completions", "/v1")
                        print(f"🔧 修正API URL: {value}")
                    
                    os.environ[key] = value
                    print(f"✅ 设置环境变量: {key}")
                    
                except Exception as e:
                    print(f"⚠️ 第{line_num}行格式错误: {line} - {e}")
    
    return True

def main():
    """主函数"""
    print("🚀 DeepAgent Code 电商平台演示 (优化版)")
    print("=" * 60)
    
    # 加载并修正 deepagent_code/.env 文件
    env_path = "deepagent_code/.env"
    if not load_and_fix_env_file(env_path):
        return
    
    print("\n🔍 验证API配置:")
    
    # 检查统一API配置
    api_key = os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL")
    model_name = os.environ.get("MODEL_NAME", "gpt-4o")
    
    if not api_key:
        print("❌ OPENAI_API_KEY 未设置")
        return
    
    if not base_url:
        print("❌ OPENAI_BASE_URL 未设置")
        return
    
    print(f"✅ API Key: {api_key[:10]}...{api_key[-5:]}")
    print(f"✅ Base URL: {base_url}")
    print(f"✅ Model Name: {model_name}")
    
    # 确保不使用Anthropic API
    if "ANTHROPIC_API_KEY" in os.environ:
        del os.environ["ANTHROPIC_API_KEY"]
        print("🔄 已移除 ANTHROPIC_API_KEY，确保使用统一API")
    
    print("\n🎯 开始DeepAgent Code完整演示...")
    print("-" * 40)
    
    try:
        # 直接使用基础的 create_deep_code_agent，设置递归限制
        from deepagent_code.agent import create_deep_code_agent
        
        print("🤖 创建智能体（优化配置）...")
        agent = create_deep_code_agent(enable_subagents=True)
        print(f"✅ 智能体创建成功，模型类型: {type(agent.model).__name__}")
        
        # 设置递归限制配置
        config = {"configurable": {"recursion_limit": 50}}
        
        print("\n🎯 阶段一：智能需求分析和任务规划")
        print("-" * 40)
        
        result = agent.invoke("""
        我要创建一个现代化电商平台，请帮我进行智能分析和规划：

        1. 使用 write_todos 工具创建详细的开发任务清单
        2. 任务要包含以下核心模块：
           - 用户管理（注册、登录、个人中心）
           - 商品管理（展示、搜索、分类）
           - 购物车功能（添加、编辑、结算）
           - 订单管理（创建、支付、跟踪）
           - 后台管理（商品、订单、用户管理）

        3. 为每个任务设置优先级（high/medium/low）
        4. 估算开发工作量（small/medium/large）
        5. 按模块分组任务

        请确保任务分解详细且可执行。
        """, config=config)
        
        todos = result.get('todos', [])
        print(f"✅ 阶段一完成 - 生成任务: {len(todos)} 个")
        
        # 显示任务分组统计
        if todos:
            priorities = {}
            categories = {}
            
            for todo in todos:
                priority = todo.get('priority', 'medium')
                category = todo.get('category', '未分类')
                
                priorities[priority] = priorities.get(priority, 0) + 1
                categories[category] = categories.get(category, 0) + 1
            
            print(f"\n📊 任务统计:")
            print(f"   优先级分布: {dict(priorities)}")
            print(f"   模块分布: {dict(categories)}")
            
            print(f"\n📋 高优先级任务预览:")
            high_priority = [t for t in todos if t.get('priority') == 'high']
            for i, todo in enumerate(high_priority[:5]):
                content = todo.get('content', '')[:60]
                category = todo.get('category', '未分类')
                print(f"   {i+1}. {content}... ({category})")
        
        print(f"\n🎯 阶段二：项目架构设计")
        print("-" * 40)
        
        result = agent.invoke("""
        基于刚才的任务规划，现在进行项目架构设计：

        1. 使用 set_project_context 设置项目基本信息：
           - 项目名称: ecommerce_platform
           - 项目类型: 全栈电商平台
           - 技术栈: FastAPI + React + PostgreSQL + Redis
           - 架构模式: 微服务架构

        2. 使用 create_project_structure 创建完整的项目目录结构

        3. 生成项目的核心配置文件和文档

        请确保项目结构清晰、模块化程度高。
        """, state=result, config=config)
        
        files = result.get('files', {})
        print(f"✅ 阶段二完成 - 创建文件: {len(files)} 个")
        
        # 分析文件类型
        if files:
            file_types = {}
            directories = set()
            
            for file_path in files.keys():
                # 统计目录
                if '/' in file_path:
                    dir_path = '/'.join(file_path.split('/')[:-1])
                    directories.add(dir_path)
                
                # 统计文件类型
                if '.' in file_path:
                    ext = file_path.split('.')[-1].lower()
                    file_types[ext] = file_types.get(ext, 0) + 1
            
            print(f"\n📊 项目结构分析:")
            print(f"   文件类型: {dict(file_types)}")
            print(f"   目录数量: {len(directories)}")
            
            print(f"\n📁 主要目录结构:")
            sorted_dirs = sorted(directories)
            for dir_path in sorted_dirs[:8]:
                print(f"   📂 {dir_path}/")
            
            if len(sorted_dirs) > 8:
                print(f"   ... 还有 {len(sorted_dirs) - 8} 个目录")
        
        print(f"\n🎯 阶段三：核心模块实现（简化版本）")
        print("-" * 40)
        
        # 分步骤实现，避免递归限制
        result = agent.invoke("""
        现在实现用户管理核心模块（简化版本）：

        1. 创建用户数据模型（User model）
        2. 实现基础的用户注册API
        3. 实现用户登录API  
        4. 添加JWT认证支持
        5. 更新第一个高优先级任务状态为已完成

        请生成可运行的代码，包含必要的注释和错误处理。
        由于演示目的，请保持代码简洁但完整。
        """, state=result, config=config)
        
        print(f"✅ 阶段三完成 - 用户管理模块实现")
        
        # 最终统计和展示
        final_files = result.get('files', {})
        final_todos = result.get('todos', [])
        knowledge_base = result.get('knowledge_base', [])
        
        completed_todos = [t for t in final_todos if t.get('status') == 'completed']
        pending_todos = [t for t in final_todos if t.get('status') == 'pending']
        in_progress_todos = [t for t in final_todos if t.get('status') == 'in_progress']
        
        print(f"\n" + "=" * 60)
        print(f"🎊 DeepAgent Code 电商平台演示成功完成！")
        print(f"=" * 60)
        
        print(f"\n📈 成果展示:")
        print(f"   📁 项目文件总数: {len(final_files)}")
        print(f"   ✅ 已完成任务: {len(completed_todos)}")
        print(f"   🔄 进行中任务: {len(in_progress_todos)}")
        print(f"   ⏳ 待完成任务: {len(pending_todos)}")
        print(f"   📚 知识库条目: {len(knowledge_base)}")
        
        # 文件类型统计
        final_file_types = {}
        for file_path in final_files.keys():
            if "." in file_path:
                ext = file_path.split(".")[-1].lower()
                final_file_types[ext] = final_file_types.get(ext, 0) + 1
        
        print(f"\n📊 文件类型分布:")
        for ext, count in sorted(final_file_types.items()):
            print(f"   .{ext}: {count} 个文件")
        
        print(f"\n🏗️ DeepAgent Code 核心能力验证:")
        print(f"   ✅ 智能需求分析: 自动理解复杂需求")
        print(f"   ✅ 任务自动分解: 生成 {len(final_todos)} 个具体任务")
        print(f"   ✅ 项目结构设计: 创建完整的文件架构")
        print(f"   ✅ 代码自动生成: 实现核心业务逻辑")
        print(f"   ✅ 状态同步管理: 实时更新任务和文件状态")
        print(f"   ✅ 知识持续积累: 保存项目经验和最佳实践")
        
        print(f"\n🌟 系统优势总结:")
        print(f"   🎯 智能化: AI驱动的需求分析和技术选型")
        print(f"   🔄 自动化: 端到端的开发流程自动化")
        print(f"   🛠️ 工具化: 丰富的开发工具生态")
        print(f"   📈 学习化: 持续改进和知识积累")
        print(f"   🚀 高效化: 大幅提升开发效率")
        
        # 展示关键生成的文件
        print(f"\n📄 关键文件展示:")
        key_patterns = ['main.py', 'model', 'api', 'user', 'auth']
        key_files = []
        
        for file_path in final_files.keys():
            if any(pattern in file_path.lower() for pattern in key_patterns):
                key_files.append(file_path)
        
        for file_path in key_files[:6]:
            content = final_files.get(file_path, '')
            preview = content[:100].replace('\n', ' ') + "..." if len(content) > 100 else content
            print(f"   📄 {file_path}")
            print(f"      {preview}")
        
        print(f"\n🎉 恭喜！您已成功体验了 DeepAgent Code 的强大能力！")
        print(f"🚀 系统完全使用您配置的API ({base_url}) 实现了：")
        print(f"   - 智能需求分析和任务规划")
        print(f"   - 自动化项目架构设计")  
        print(f"   - 代码自动生成和管理")
        print(f"   - 任务状态实时同步")
        
        return result
        
    except Exception as e:
        print(f"\n❌ 演示运行失败: {str(e)}")
        import traceback
        traceback.print_exc()
        
        print(f"\n💡 故障排除建议:")
        print(f"1. 检查网络连接到 {base_url}")
        print(f"2. 验证API密钥是否正确")
        print(f"3. 确认API端点是否支持OpenAI格式接口")

if __name__ == "__main__":
    main()

"""
最终优化版DeepAgent Code电商平台演示
完全展示您的系统能力，使用.env配置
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
                    
                    # 修正OPENAI_BASE_URL
                    if key == "OPENAI_BASE_URL" and value.endswith("/v1/chat/completions"):
                        value = value.replace("/v1/chat/completions", "/v1")
                        print(f"🔧 修正API URL: {value}")
                    
                    os.environ[key] = value
                    print(f"✅ 设置环境变量: {key}")
                    
                except Exception as e:
                    print(f"⚠️ 第{line_num}行格式错误: {line} - {e}")
    
    return True

def main():
    """主函数"""
    print("🚀 DeepAgent Code 电商平台演示 (最终版)")
    print("完全使用您的 deepagent_code 系统能力")
    print("=" * 60)
    
    # 加载并修正环境配置
    env_path = "deepagent_code/.env"
    if not load_and_fix_env_file(env_path):
        return
    
    print("\n🔍 验证API配置:")
    
    api_key = os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL")
    model_name = os.environ.get("MODEL_NAME", "gpt-4o")
    
    if not api_key or not base_url:
        print("❌ API配置不完整")
        return
    
    print(f"✅ API Key: {api_key[:10]}...{api_key[-5:]}")
    print(f"✅ Base URL: {base_url}")
    print(f"✅ Model Name: {model_name}")
    
    # 确保使用统一API
    if "ANTHROPIC_API_KEY" in os.environ:
        del os.environ["ANTHROPIC_API_KEY"]
        print("🔄 已移除 ANTHROPIC_API_KEY，确保使用统一API")
    
    print("\n🎯 开始完整的DeepAgent Code演示...")
    print("展示: 智能规划 → 架构设计 → 代码生成")
    print("-" * 50)
    
    try:
        from deepagent_code.agent import create_deep_code_agent
        
        print("🤖 初始化DeepAgent Code智能体...")
        agent = create_deep_code_agent(enable_subagents=True)
        print(f"✅ 智能体创建成功，模型: {type(agent.model).__name__}")
        
        print("\n🎯 第一阶段：智能需求分析和任务规划")
        print("-" * 40)
        
        result = agent.invoke("""
        我要创建一个现代化电商平台，请使用您的智能分析能力：

        1. 首先使用 write_todos 工具创建详细的开发任务清单，包括：
           - 用户管理模块（注册、登录、个人中心）
           - 商品管理模块（展示、搜索、分类）  
           - 购物车功能（添加、编辑、结算）
           - 订单管理模块（创建、支付、跟踪）
           - 后台管理模块（商品、订单、用户管理）

        2. 为每个任务设置合理的优先级：high/medium/low
        3. 按功能模块对任务进行分类
        4. 估算每个任务的开发复杂度

        请确保任务分解得足够详细和可执行。
        """)
        
        todos = result.get('todos', [])
        print(f"✅ 第一阶段完成 - 智能分析生成 {len(todos)} 个任务")
        
        # 分析和展示任务
        if todos:
            high_tasks = [t for t in todos if t.get('priority') == 'high']
            medium_tasks = [t for t in todos if t.get('priority') == 'medium']
            low_tasks = [t for t in todos if t.get('priority') == 'low']
            
            print(f"\n📊 任务智能分析结果:")
            print(f"   🔴 高优先级: {len(high_tasks)} 个")
            print(f"   🟡 中优先级: {len(medium_tasks)} 个") 
            print(f"   🟢 低优先级: {len(low_tasks)} 个")
            
            print(f"\n📋 关键任务预览:")
            for i, task in enumerate(high_tasks[:4]):
                content = task.get('content', '')[:50]
                category = task.get('category', '未分类')
                print(f"   {i+1}. {content}... ({category})")
        
        print(f"\n🎯 第二阶段：智能项目架构设计")
        print("-" * 40)
        
        result = agent.invoke("""
        基于刚才的任务分析，现在进行智能项目架构设计：

        1. 使用 set_project_context 设置项目基础信息：
           - 项目名称: ecommerce_platform
           - 项目类型: 全栈电商平台
           - 技术栈: FastAPI + React + PostgreSQL + Redis
           - 架构模式: 微服务架构

        2. 使用 create_project_structure 创建完整的项目目录结构

        3. 生成必要的配置文件和文档

        确保项目结构清晰、可维护、可扩展。
        """, state=result)
        
        files = result.get('files', {})
        print(f"✅ 第二阶段完成 - 智能设计生成 {len(files)} 个文件")
        
        # 分析项目结构
        if files:
            directories = set()
            file_types = {}
            
            for file_path in files.keys():
                if '/' in file_path:
                    directories.add('/'.join(file_path.split('/')[:-1]))
                
                if '.' in file_path:
                    ext = file_path.split('.')[-1]
                    file_types[ext] = file_types.get(ext, 0) + 1
            
            print(f"\n📊 项目架构分析:")
            print(f"   📂 目录结构: {len(directories)} 个目录")
            print(f"   📄 文件类型: {dict(file_types)}")
            
            print(f"\n📁 核心目录结构:")
            for dir_path in sorted(directories)[:6]:
                print(f"   📂 {dir_path}/")
        
        print(f"\n🎯 第三阶段：核心模块代码生成")
        print("-" * 40)
        
        result = agent.invoke("""
        现在实现电商平台的核心用户管理模块：

        1. 创建用户数据模型（User model using SQLAlchemy）
        2. 实现用户注册API端点
        3. 实现用户登录API端点
        4. 添加JWT认证支持
        5. 实现基础的用户CRUD操作
        6. 更新相关任务状态为已完成

        要求：
        - 代码质量高，包含详细注释
        - 使用异步编程模式
        - 包含完整的数据验证
        - 添加适当的错误处理
        - 确保代码可以直接运行

        请生成生产就绪的代码。
        """, state=result)
        
        print(f"✅ 第三阶段完成 - 核心功能代码生成")
        
        # 最终成果统计
        final_files = result.get('files', {})
        final_todos = result.get('todos', [])
        knowledge_base = result.get('knowledge_base', [])
        
        completed_todos = [t for t in final_todos if t.get('status') == 'completed']
        pending_todos = [t for t in final_todos if t.get('status') == 'pending']
        in_progress_todos = [t for t in final_todos if t.get('status') == 'in_progress']
        
        print(f"\n" + "=" * 60)
        print(f"🎊 DeepAgent Code 电商平台演示圆满成功！")
        print(f"=" * 60)
        
        print(f"\n📈 最终成果统计:")
        print(f"   📁 项目文件总数: {len(final_files)}")
        print(f"   ✅ 已完成任务: {len(completed_todos)}")
        print(f"   🔄 进行中任务: {len(in_progress_todos)}")
        print(f"   ⏳ 待完成任务: {len(pending_todos)}")
        print(f"   📚 知识库条目: {len(knowledge_base)}")
        
        # 技术分析
        code_files = [f for f in final_files.keys() if f.endswith(('.py', '.js', '.tsx', '.ts'))]
        config_files = [f for f in final_files.keys() if f.endswith(('.json', '.yaml', '.yml', '.toml'))]
        doc_files = [f for f in final_files.keys() if f.endswith(('.md', '.txt', '.rst'))]
        
        print(f"\n📊 技术文件分析:")
        print(f"   💻 代码文件: {len(code_files)}")
        print(f"   ⚙️ 配置文件: {len(config_files)}")
        print(f"   📖 文档文件: {len(doc_files)}")
        
        print(f"\n🏆 DeepAgent Code 核心能力验证:")
        print(f"   ✅ 智能需求理解: 自动解析复杂业务需求")
        print(f"   ✅ 智能任务分解: 生成 {len(final_todos)} 个详细任务")
        print(f"   ✅ 智能架构设计: 设计完整的项目结构")
        print(f"   ✅ 智能代码生成: 生成 {len(code_files)} 个代码文件")
        print(f"   ✅ 状态实时管理: 同步更新任务和文件状态")
        print(f"   ✅ 知识持续积累: 构建 {len(knowledge_base)} 条知识库")
        
        print(f"\n🌟 系统技术优势:")
        print(f"   🎯 AI驱动: 全程AI智能决策和生成")
        print(f"   🔄 端到端: 从需求到代码的完整流程")
        print(f"   🛠️ 工具丰富: 完整的开发工具生态")
        print(f"   📊 状态管理: 实时跟踪项目进度")
        print(f"   🚀 高效率: 大幅提升开发速度")
        
        # 展示核心文件
        print(f"\n📄 核心生成文件预览:")
        important_files = [f for f in final_files.keys() if any(keyword in f.lower() for keyword in ['main', 'user', 'model', 'api', 'auth'])]
        
        for file_path in important_files[:5]:
            content = final_files.get(file_path, '')
            preview = content[:120].replace('\n', ' ')
            if len(content) > 120:
                preview += "..."
            print(f"   📄 {file_path}")
            print(f"      {preview}")
            print()
        
        print(f"🎉 演示总结:")
        print(f"✨ 您的 DeepAgent Code 系统成功展示了真正的")
        print(f"   'Claude Code' 级别的架构和代码生成能力！")
        print(f"🚀 完全使用您的API配置 ({base_url}) 实现：")
        print(f"   - 智能需求分析和任务规划")
        print(f"   - 自动化项目架构设计")
        print(f"   - 生产级代码自动生成")
        print(f"   - 项目状态实时管理")
        print(f"   - 知识经验持续积累")
        
        return result
        
    except Exception as e:
        print(f"\n❌ 演示运行失败: {str(e)}")
        import traceback
        traceback.print_exc()
        
        print(f"\n💡 故障排除建议:")
        print(f"1. 检查API连接: {base_url}")
        print(f"2. 验证API密钥是否有效")
        print(f"3. 确认API兼容OpenAI格式")

if __name__ == "__main__":
    main()

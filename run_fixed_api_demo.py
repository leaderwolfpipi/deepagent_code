"""
使用修正的API配置运行电商平台演示
自动修正URL路径重复问题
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
    print("🚀 DeepAgent Code 电商平台演示 (修正版)")
    print("=" * 60)
    
    # 加载并修正 deepagent_code/.env 文件
    env_path = "deepagent_code/.env"
    if not load_and_fix_env_file(env_path):
        return
    
    print("\n🔍 验证修正后的API配置:")
    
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
    
    # 确保不使用Anthropic API (这样系统会优先使用统一API)
    if "ANTHROPIC_API_KEY" in os.environ:
        del os.environ["ANTHROPIC_API_KEY"]
        print("🔄 已移除 ANTHROPIC_API_KEY，确保使用统一API")
    
    print("\n🎯 开始使用修正的API创建电商平台...")
    print("-" * 40)
    
    try:
        # 直接使用基础的 create_deep_code_agent
        from deepagent_code.agent import create_deep_code_agent
        
        print("🤖 创建智能体（使用修正的API配置）...")
        agent = create_deep_code_agent(enable_subagents=True)
        print(f"✅ 智能体创建成功，模型类型: {type(agent.model).__name__}")
        
        print("\n🎯 阶段一：智能任务规划")
        print("-" * 30)
        
        # 开始简化的电商平台开发演示
        result = agent.invoke("""
        我要使用DeepAgent Code系统创建一个电商平台。请帮我：

        1. 使用write_todos工具创建详细的开发任务清单，包括：
           - 用户管理模块（注册、登录、个人中心）
           - 商品管理模块（商品展示、搜索、分类）
           - 购物车模块（添加商品、结算）
           - 订单管理模块（下单、支付、订单跟踪）
           - 后台管理模块（商品管理、订单管理）

        2. 设置合理的任务优先级（high/medium/low）
        3. 将任务按功能模块分类
        4. 估算每个任务的开发工作量

        请确保任务分解得详细且可执行。
        """)
        
        print("✅ 阶段一完成：任务规划")
        todos = result.get('todos', [])
        print(f"📋 生成任务数: {len(todos)}")
        
        # 显示任务预览
        if todos:
            print("\n📋 任务预览:")
            for i, todo in enumerate(todos[:8]):
                priority = todo.get('priority', 'medium')
                category = todo.get('category', '未分类')
                content = todo.get('content', '')[:50]
                print(f"   {i+1}. [{priority}] {content}... ({category})")
            
            if len(todos) > 8:
                print(f"   ... 还有 {len(todos) - 8} 个任务")
        
        print("\n🎯 阶段二：项目结构创建")
        print("-" * 30)
        
        result = agent.invoke("""
        基于刚才规划的任务，现在开始项目开发：

        1. 使用set_project_context设置项目信息：
           - 项目名: ecommerce_platform
           - 类型: 全栈电商平台
           - 技术栈: FastAPI + React + PostgreSQL

        2. 使用create_project_structure创建基础项目结构

        3. 开始第一个高优先级任务的实现
        """, state=result)
        
        print("✅ 阶段二完成：项目结构")
        files = result.get('files', {})
        print(f"📁 创建文件数: {len(files)}")
        
        # 显示文件预览
        if files:
            print("\n📁 文件预览:")
            sorted_files = sorted(files.keys())
            for file_path in sorted_files[:10]:
                print(f"   📄 {file_path}")
            
            if len(sorted_files) > 10:
                print(f"   ... 还有 {len(sorted_files) - 10} 个文件")
        
        print("\n🎯 阶段三：核心功能实现")
        print("-" * 30)
        
        result = agent.invoke("""
        现在实现第一个核心功能模块：

        创建用户管理系统的完整代码，包括：
        1. FastAPI后端用户服务
        2. 用户数据模型（SQLAlchemy + Pydantic）
        3. 用户注册和登录API
        4. JWT认证中间件
        5. 基础的用户信息CRUD操作

        要求：
        - 代码质量高，包含注释
        - 使用异步编程
        - 包含数据验证
        - 添加错误处理
        
        请确保代码可以直接运行。
        """, state=result)
        
        print("✅ 阶段三完成：核心功能实现")
        
        # 最终统计
        final_files = result.get('files', {})
        final_todos = result.get('todos', [])
        knowledge_base = result.get('knowledge_base', [])
        
        completed_todos = [t for t in final_todos if t.get('status') == 'completed']
        pending_todos = [t for t in final_todos if t.get('status') == 'pending']
        
        # 统计文件类型
        file_types = {}
        for file_path in final_files.keys():
            if "." in file_path:
                ext = file_path.split(".")[-1].lower()
                file_types[ext] = file_types.get(ext, 0) + 1
        
        print("\n" + "=" * 60)
        print("🎉 DeepAgent Code 电商平台演示完成！")
        print("=" * 60)
        
        print(f"📊 项目统计:")
        print(f"   📁 总文件数: {len(final_files)}")
        print(f"   📝 文件类型: {', '.join(f'{ext}({count})' for ext, count in file_types.items())}")
        print(f"   ✅ 完成任务: {len(completed_todos)}")
        print(f"   ⏳ 待完成任务: {len(pending_todos)}")
        print(f"   📚 知识积累: {len(knowledge_base)} 条")
        
        print(f"\n🏗️ 系统能力展示:")
        print(f"   🧠 智能需求分析: ✅ 自动分解复杂需求")
        print(f"   📋 任务自动规划: ✅ 生成 {len(final_todos)} 个详细任务")
        print(f"   💻 代码自动生成: ✅ 生成 {len([f for f in final_files.keys() if f.endswith(('.py', '.js', '.tsx'))])} 个代码文件")
        print(f"   📊 项目结构设计: ✅ 完整的项目架构")
        print(f"   🔄 状态管理: ✅ 任务和文件系统同步")
        
        print(f"\n🌟 DeepAgent Code 核心优势:")
        print(f"   🎯 智能化: 自动理解需求并生成技术方案")
        print(f"   🔄 自动化: 从需求到代码的全流程自动化")
        print(f"   🛠️ 工具化: 丰富的开发工具和管理功能")
        print(f"   📈 学习化: 持续积累项目经验")
        
        # 显示几个关键文件
        print(f"\n📄 生成的关键文件:")
        key_files = [f for f in final_files.keys() if any(keyword in f for keyword in ['main.py', 'user', 'api', 'model'])]
        for file_path in key_files[:5]:
            content = final_files[file_path]
            preview = content[:80].replace('\n', ' ') + "..." if len(content) > 80 else content
            print(f"   📄 {file_path}: {preview}")
        
        print(f"\n🎊 恭喜！您已成功使用修正后的API配置体验了")
        print(f"   DeepAgent Code 的强大电商平台生成能力！")
        
        return result
        
    except Exception as e:
        print(f"\n❌ 演示运行失败: {str(e)}")
        import traceback
        traceback.print_exc()
        
        print(f"\n💡 故障排除建议:")
        print(f"1. 检查网络连接到 {base_url}")
        print(f"2. 验证API密钥是否正确")
        print(f"3. 确认API端点是否支持OpenAI格式的chat/completions接口")
        print(f"4. 尝试直接测试API: curl -X POST {base_url}/chat/completions")

if __name__ == "__main__":
    main()

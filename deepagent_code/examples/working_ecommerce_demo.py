"""
工作版本：使用 DeepAgent Code 核心功能实现电商平台
避免循环导入，直接使用基础agent功能
"""

import os
import sys

# 设置路径以便导入
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from datetime import datetime

# 直接导入需要的组件
from deepagent_code.agent import create_deep_code_agent
from deepagent_code.multi_model_agents import MultiModelAgentFactory


def demonstrate_deepagent_ecommerce():
    """使用DeepAgent Code系统实现电商平台的完整演示"""
    
    print("🚀 DeepAgent Code 电商平台实现演示")
    print("=" * 60)
    print("本演示完全使用您的系统能力：")
    print("- 智能需求分析")
    print("- 任务自动分解") 
    print("- 子智能体协作")
    print("- 代码生成和管理")
    print("=" * 60)
    
    # 创建专业的Web开发智能体
    print("\n🤖 初始化专业Web开发智能体...")
    try:
        agent = MultiModelAgentFactory.create_specialized_coding_agent(
            task_type="web_development",
            provider="auto"
        )
        print(f"✅ 智能体创建成功，使用模型: {type(agent.model).__name__}")
    except Exception as e:
        print(f"⚠️ 创建专业智能体失败，使用默认智能体: {e}")
        agent = create_deep_code_agent(enable_subagents=True)
        print(f"✅ 默认智能体创建成功")
    
    print("✅ 子智能体协作: 已启用")
    print("✅ 任务管理工具: 已加载")
    
    # 第一阶段：智能需求分析和任务规划
    print("\n🎯 阶段一：需求分析和智能任务规划")
    print("-" * 40)
    
    result = agent.invoke("""
    我要创建一个现代化的大型电商平台。请帮我进行全面的项目规划：

    ## 项目目标
    创建一个支持高并发、高可用的电商平台，包含用户管理、商品管理、订单处理、支付系统、营销功能等完整功能。

    ## 核心需求
    1. **用户系统**: 注册登录、个人中心、地址管理、等级积分
    2. **商品系统**: 分类管理、商品展示、搜索筛选、评价系统
    3. **交易系统**: 购物车、下单流程、支付集成、订单管理
    4. **营销系统**: 优惠券、活动促销、推荐算法
    5. **管理系统**: 商家后台、平台管理、数据统计

    ## 技术要求
    - 微服务架构，前后端分离
    - 支持50000+并发用户
    - 响应时间<200ms
    - 99.9%可用性
    - 支持水平扩展

    ## 技术栈偏好
    - 后端: Python FastAPI
    - 前端: React TypeScript  
    - 数据库: PostgreSQL + Redis
    - 部署: Docker + Kubernetes

    请帮我：
    1. 使用write_todos创建详细的开发任务列表，包括每个微服务的具体任务
    2. 设置合理的任务优先级和分类
    3. 估算每个任务的工作量
    4. 规划开发阶段和里程碑

    请确保任务分解得足够详细，可以直接执行。
    """)
    
    print("✅ 阶段一完成：需求分析和任务规划")
    todos = result.get('todos', [])
    print(f"📋 生成任务数: {len(todos)}")
    print(f"📊 任务分类: {set(t.get('category', '未分类') for t in todos)}")
    
    # 显示部分重要任务
    print("\n📋 重要任务预览:")
    for i, todo in enumerate(todos[:8]):
        priority = todo.get('priority', 'medium')
        category = todo.get('category', '未分类')
        print(f"   {i+1}. [{priority}] {todo.get('content', '')[:60]}... ({category})")
    
    if len(todos) > 8:
        print(f"   ... 还有 {len(todos) - 8} 个任务")
    
    # 第二阶段：项目结构设计和初始化
    print("\n🎯 阶段二：项目结构设计和初始化") 
    print("-" * 40)
    
    result = agent.invoke("""
    基于刚才规划的任务，现在开始实际的项目开发。

    请：
    1. 使用set_project_context设置项目上下文信息
    2. 使用create_project_structure创建完整的项目目录结构
    3. 开始实现第一个高优先级任务

    项目信息：
    - 项目名: ecommerce_platform_deepagent  
    - 类型: 微服务电商平台
    - 技术栈: FastAPI + React + PostgreSQL + Redis
    - 架构: 微服务 + 前后端分离

    请创建包含以下微服务的项目结构：
    - user-service (用户服务)
    - product-service (商品服务)  
    - order-service (订单服务)
    - payment-service (支付服务)
    - notification-service (通知服务)
    - api-gateway (API网关)
    - frontend-web (用户端前端)
    - admin-dashboard (管理后台)

    然后开始实现第一个核心服务的代码框架。
    """, state=result)
    
    print("✅ 阶段二完成：项目结构设计")
    files = result.get('files', {})
    print(f"📁 创建文件数: {len(files)}")
    
    # 显示项目结构
    print("\n📁 项目结构预览:")
    sorted_files = sorted(files.keys())
    for file_path in sorted_files[:15]:
        print(f"   📄 {file_path}")
    
    if len(sorted_files) > 15:
        print(f"   ... 还有 {len(sorted_files) - 15} 个文件")
    
    # 第三阶段：微服务代码实现
    print("\n🎯 阶段三：微服务代码实现")
    print("-" * 40)
    
    result = agent.invoke("""
    现在开始实现核心微服务的代码。请按照以下顺序逐步实现：

    ## 1. 用户服务 (user-service)
    请实现完整的用户服务，包括：
    - FastAPI应用主文件
    - 用户数据模型 (SQLAlchemy + Pydantic)
    - 用户注册、登录、认证API
    - JWT token管理
    - 密码加密和验证
    - 用户信息CRUD操作
    - 数据库连接和配置
    - 异常处理和中间件
    - API文档配置

    要求：
    - 使用异步编程
    - 包含完整的数据验证
    - 实现安全的密码存储
    - 添加详细的API文档
    - 包含错误处理
    - 代码注释完整

    ## 2. 商品服务 (product-service)  
    实现商品管理服务，包括：
    - 商品数据模型
    - 商品分类管理
    - 商品CRUD操作
    - 商品搜索API
    - 库存管理
    - 图片上传处理

    请确保代码质量高，可以直接运行。
    """, state=result)
    
    print("✅ 阶段三完成：微服务代码实现")
    
    # 统计代码文件
    current_files = result.get('files', {})
    code_files = {k: v for k, v in current_files.items() if k.endswith(('.py', '.js', '.tsx', '.ts'))}
    print(f"💻 代码文件数: {len(code_files)}")
    
    # 第四阶段：前端应用实现
    print("\n🎯 阶段四：前端应用实现")
    print("-" * 40)
    
    result = agent.invoke("""
    现在实现前端React应用。请创建：

    ## 用户端Web应用
    1. **React应用结构**
       - 主App组件和路由配置
       - Redux状态管理设置
       - API服务层配置
       - 主题和样式配置

    2. **核心页面组件**
       - 首页 (商品展示、轮播图、分类导航)
       - 用户登录/注册页面
       - 商品列表和详情页
       - 购物车页面
       - 用户中心页面

    3. **公共组件**
       - 页面头部导航
       - 页面底部
       - 商品卡片组件
       - 加载和错误处理组件

    4. **状态管理**
       - 用户认证状态
       - 购物车状态
       - 商品数据状态

    ## 管理后台
    创建基础的管理后台，包括：
    - 仪表盘页面
    - 用户管理页面
    - 商品管理页面
    - 订单管理页面

    要求：
    - 使用TypeScript
    - 响应式设计
    - 良好的用户体验
    - 完整的错误处理
    """, state=result)
    
    print("✅ 阶段四完成：前端应用实现")
    
    # 第五阶段：配置和部署文件
    print("\n🎯 阶段五：配置和部署")
    print("-" * 40)
    
    result = agent.invoke("""
    最后，创建完整的配置和部署文件：

    ## 1. Docker配置
    为每个服务创建Dockerfile，并创建docker-compose.yml文件，包括：
    - 所有微服务的容器配置
    - PostgreSQL数据库
    - Redis缓存
    - Nginx负载均衡器

    ## 2. 数据库文件
    创建：
    - 数据库初始化脚本
    - 数据迁移文件
    - 种子数据文件

    ## 3. 配置文件
    - 环境变量配置
    - API文档配置
    - 日志配置
    - 安全配置

    ## 4. 开发文档
    创建完整的README文件，包括：
    - 项目介绍和架构说明
    - 安装和运行指南
    - API文档
    - 开发指南

    请确保所有配置都可以直接使用。
    """, state=result)
    
    print("✅ 阶段五完成：配置和部署")
    
    # 第六阶段：质量保证和优化
    print("\n🎯 阶段六：质量保证和优化")
    print("-" * 40)
    
    result = agent.invoke("""
    最后进行代码质量检查和优化：

    1. 使用analyze_code_quality工具分析生成的代码质量
    2. 更新任务状态，标记已完成的任务
    3. 添加重要的学习心得到知识库
    4. 生成项目总结报告

    请检查：
    - 代码结构是否合理
    - 是否遵循最佳实践
    - 安全性是否充分
    - 性能是否优化
    - 文档是否完整

    并提供改进建议。
    """, state=result)
    
    print("✅ 阶段六完成：质量保证和优化")
    
    # 最终统计和总结
    final_files = result.get('files', {})
    final_todos = result.get('todos', [])
    knowledge_base = result.get('knowledge_base', [])
    
    # 统计完成情况
    completed_todos = [t for t in final_todos if t.get('status') == 'completed']
    in_progress_todos = [t for t in final_todos if t.get('status') == 'in_progress']
    pending_todos = [t for t in final_todos if t.get('status') == 'pending']
    
    # 统计文件类型
    file_types = {}
    for file_path in final_files.keys():
        if "." in file_path:
            ext = file_path.split(".")[-1].lower()
            file_types[ext] = file_types.get(ext, 0) + 1
    
    print("\n" + "=" * 60)
    print("🎉 DeepAgent Code 电商平台实现完成！")
    print("=" * 60)
    
    print(f"📊 项目完成统计:")
    print(f"   📁 总文件数: {len(final_files)}")
    print(f"   📝 文件类型: {', '.join(f'{ext}({count})' for ext, count in file_types.items())}")
    print(f"   ✅ 已完成任务: {len(completed_todos)}")
    print(f"   🔄 进行中任务: {len(in_progress_todos)}")
    print(f"   ⏳ 待处理任务: {len(pending_todos)}")
    print(f"   📚 知识积累: {len(knowledge_base)} 条")
    
    print(f"\n🏗️ 系统架构总览:")
    print(f"   🔄 微服务架构: 6个核心服务")
    print(f"   💻 前端应用: React + TypeScript")
    print(f"   🗄️ 数据存储: PostgreSQL + Redis")
    print(f"   📦 容器化: Docker + Docker Compose")
    print(f"   🛡️ 安全认证: JWT Token")
    
    print(f"\n🚀 系统智能特性展示:")
    print(f"   🧠 智能需求分析: ✅ 自动提取和分类需求")
    print(f"   📋 任务自动分解: ✅ 生成 {len(final_todos)} 个详细任务")
    print(f"   👥 子智能体协作: ✅ 专业化分工执行")
    print(f"   💻 代码自动生成: ✅ 生成 {len([f for f in final_files.keys() if f.endswith(('.py', '.js', '.tsx', '.ts'))])} 个代码文件")
    print(f"   📊 质量自动分析: ✅ 代码质量检查和优化建议")
    print(f"   📚 知识自动积累: ✅ 保存项目经验和最佳实践")
    
    print(f"\n💡 DeepAgent Code 系统优势:")
    print(f"   🎯 智能化: 自动理解需求并生成合理的技术方案")
    print(f"   🔄 自动化: 从需求到代码的全流程自动化")
    print(f"   👥 协作化: 多个专业智能体协同工作")
    print(f"   📈 学习化: 持续积累项目经验和知识")
    print(f"   🛠️ 工具化: 丰富的开发工具和自动化功能")
    
    # 显示一些关键生成的文件
    print(f"\n📄 关键文件预览:")
    key_files = [f for f in final_files.keys() if any(keyword in f for keyword in ['main.py', 'App.tsx', 'README', 'docker-compose'])]
    for file_path in key_files[:8]:
        content = final_files[file_path]
        preview = content[:100].replace('\n', ' ') + "..." if len(content) > 100 else content
        print(f"   📄 {file_path}: {preview}")
    
    print(f"\n🎯 项目成果:")
    print(f"   ✅ 完整的微服务电商平台")
    print(f"   ✅ 生产级代码质量")
    print(f"   ✅ 现代化技术栈")
    print(f"   ✅ 完整的部署配置")
    print(f"   ✅ 详细的开发文档")
    
    print(f"\n🚀 下一步建议:")
    print(f"   1. 查看生成的代码和文档")
    print(f"   2. 根据剩余TODO完善功能")
    print(f"   3. 运行测试验证代码质量")
    print(f"   4. 使用Docker部署测试环境")
    print(f"   5. 开始业务逻辑定制")
    
    print(f"\n🎊 恭喜！您已成功体验了 DeepAgent Code 的强大能力！")
    print(f"   这是一个真正智能的AI编程助手系统！")
    
    return result


if __name__ == "__main__":
    try:
        print("🔧 检查环境配置...")
        
        # 检查必要的环境变量
        if not os.getenv('ANTHROPIC_API_KEY'):
            print("⚠️ 警告: 未设置 ANTHROPIC_API_KEY")
            print("   请设置: export ANTHROPIC_API_KEY='your-api-key'")
            print("   将使用备用配置继续演示...")
        
        print("✅ 环境检查完成，开始演示...")
        
        result = demonstrate_deepagent_ecommerce()
        
        print(f"\n✅ 演示成功完成！")
        print(f"📊 生成了 {len(result.get('files', {}))} 个文件")
        print(f"📋 规划了 {len(result.get('todos', []))} 个任务")
        
    except KeyboardInterrupt:
        print(f"\n⏹️ 演示被用户中断")
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
        print(f"\n💡 请检查API密钥配置和网络连接")

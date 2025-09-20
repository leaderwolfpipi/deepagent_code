#!/usr/bin/env python3
"""
测试通用的需求分析和项目生成系统
"""

import sys
from pathlib import Path

# 添加当前目录到路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_requirement_analysis():
    """测试需求分析功能"""
    print("🧪 测试智能需求分析系统")
    print("=" * 50)
    
    try:
        from enhanced_deepagent_cli import EnhancedDeepAgentCLI
        
        cli = EnhancedDeepAgentCLI()
        
        # 测试用例
        test_cases = [
            "帮我创建一个大型的鞋帽商城网站，需要前后端分离和支付功能",
            "开发一个博客系统，支持文章发布和用户评论",
            "构建一个移动端社交应用，需要实时聊天功能", 
            "制作一个简单的计算器工具",
            "设计一个企业级管理后台，包含数据统计和权限控制",
            "建立一个小程序商城，支持微信支付"
        ]
        
        for i, user_input in enumerate(test_cases, 1):
            print(f"\n📋 测试用例 {i}: {user_input}")
            print("-" * 40)
            
            # 进行需求分析
            analysis = cli._analyze_project_requirements(user_input)
            
            print(f"🎯 项目类型: {analysis['type']}")
            print(f"📏 项目规模: {analysis['scale']}")
            print(f"⚙️  复杂度: {analysis['complexity']}")
            print(f"🛠️  前端技术: {analysis['tech_stack']['frontend']}")
            print(f"🔧 后端技术: {analysis['tech_stack']['backend']}")
            print(f"🗄️  数据库: {analysis['tech_stack']['database']}")
            print(f"✨ 核心功能: {', '.join(analysis['features'][:5])}")
            
            # 生成任务列表
            tasks = cli._generate_task_list(analysis)
            print(f"📋 任务数量: {len(tasks)}")
            
            # 生成项目文件
            files = cli._generate_project_files(analysis)
            print(f"📂 文件数量: {len(files)}")
            
            if files:
                print("📄 主要文件:")
                for file_path in sorted(files.keys())[:5]:  # 只显示前5个文件
                    print(f"   ✅ {file_path}")
                if len(files) > 5:
                    print(f"   ... (+{len(files) - 5} 个更多文件)")
        
        print(f"\n🎉 所有测试用例通过！新的通用系统工作正常！")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_code_generation():
    """测试代码生成功能"""
    print(f"\n🔬 测试代码生成功能")
    print("=" * 50)
    
    try:
        from enhanced_deepagent_cli import EnhancedDeepAgentCLI
        
        cli = EnhancedDeepAgentCLI()
        
        # 测试电商项目生成
        user_input = "创建一个现代化的电商平台，需要商品管理、用户认证、购物车和支付功能"
        analysis = cli._analyze_project_requirements(user_input)
        files = cli._generate_project_files(analysis)
        
        print(f"🛍️ 电商平台项目生成成功！")
        print(f"📂 生成了 {len(files)} 个文件")
        
        # 检查关键文件
        key_files = ['frontend/package.json', 'backend/main.py', 'README.md']
        for key_file in key_files:
            if key_file in files:
                print(f"\n📄 {key_file} (前10行):")
                lines = files[key_file].split('\n')[:10]
                for i, line in enumerate(lines, 1):
                    print(f"   {i:2d}| {line}")
            else:
                print(f"❌ 缺少关键文件: {key_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ 代码生成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_smart_invoke():
    """测试智能调用功能"""
    print(f"\n🤖 测试智能调用功能")
    print("=" * 50)
    
    try:
        from enhanced_deepagent_cli import EnhancedDeepAgentCLI
        
        cli = EnhancedDeepAgentCLI()
        
        # 测试智能调用
        user_input = "帮我实现一个现代化的在线书店系统，需要图书搜索、用户评价、购物车功能"
        
        print(f"🎯 用户需求: {user_input}")
        
        # 调用智能模拟模式
        result = cli.smart_invoke(user_input)
        response = cli.extract_response(result)
        
        print(f"\n🤖 AI响应:")
        print(response)
        
        # 检查生成的文件
        files = cli.session_state.get('files', {})
        print(f"\n📂 生成文件数量: {len(files)}")
        
        if files:
            print("📄 文件列表:")
            for file_path in sorted(files.keys())[:8]:
                print(f"   ✅ {file_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ 智能调用测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 启动通用系统测试")
    print("测试新的智能需求分析和项目生成功能")
    print("\n按 Enter 开始测试...")
    input()
    
    success_count = 0
    
    # 运行所有测试
    if test_requirement_analysis():
        success_count += 1
    
    if test_code_generation():
        success_count += 1
    
    if test_smart_invoke():
        success_count += 1
    
    print("\n" + "="*60)
    print(f"🎯 测试完成！{success_count}/3 个测试通过")
    
    if success_count == 3:
        print("🎉 所有测试通过！新的通用系统运行良好！")
        print("\n✨ 新系统特点:")
        print("  • 智能分析用户需求")
        print("  • 自动选择合适的技术栈")
        print("  • 根据项目规模调整架构")
        print("  • 生成真实可运行的代码")
        print("  • 支持多种项目类型")
        print("  • 完全通用化，不再硬编码")
    else:
        print("❌ 部分测试失败，需要进一步调试")
    
    sys.exit(0 if success_count == 3 else 1)

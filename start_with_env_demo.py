#!/usr/bin/env python3
"""
start_with_env 功能演示
展示如何使用新创建的 start_with_env 函数来快速启动 DeepAgent
"""

import os
import sys

def demo_start_with_env():
    """演示 start_with_env 功能"""
    print("🚀 start_with_env 功能演示")
    print("=" * 50)
    
    print("\n📋 新增的 start_with_env 功能包括:")
    print("1. 自动加载 .env 环境变量")
    print("2. 检查和验证 API 密钥配置")
    print("3. 测试模型可用性")
    print("4. 启动 DeepAgent 核心服务")
    print("5. 提供多种启动方式选择")
    
    print("\n💡 使用方法:")
    print("# 方法 1: 直接启动")
    print("python setup_env.py start")
    
    print("\n# 方法 2: 快速启动（包含启动方式选择）")
    print("python setup_env.py quick")
    
    print("\n# 方法 3: 交互式菜单")
    print("python setup_env.py")
    print("# 然后选择选项 6 或 7")
    
    print("\n# 方法 4: 在代码中调用")
    print("from setup_env import start_with_env")
    print("success = start_with_env()")
    
    print("\n🔧 start_with_env 函数特性:")
    print("✅ 自动检测并加载 .env 文件")
    print("✅ 如果没有配置，提供快速配置选项")
    print("✅ 验证环境变量和 API 密钥")
    print("✅ 测试各个 AI 提供商的可用性")
    print("✅ 自动选择最佳可用模型")
    print("✅ 创建测试智能体实例验证")
    print("✅ 提供详细的状态反馈")
    
    print("\n🎯 quick_start 函数额外功能:")
    print("✅ 启动后提供 CLI/Web API/集成 模式选择")
    print("✅ 可以直接启动命令行界面")
    print("✅ 可以直接启动 Web API 服务")
    print("✅ 提供集成使用的代码示例")

def test_import():
    """测试导入 start_with_env 函数"""
    print("\n🧪 测试导入 start_with_env 函数...")
    
    try:
        # 添加当前路径
        current_dir = os.path.dirname(os.path.abspath(__file__))
        if current_dir not in sys.path:
            sys.path.insert(0, current_dir)
        
        from setup_env import start_with_env, quick_start
        
        print("✅ 成功导入 start_with_env 函数")
        print("✅ 成功导入 quick_start 函数")
        
        print("\n📚 函数文档:")
        print(f"start_with_env: {start_with_env.__doc__}")
        print(f"quick_start: {quick_start.__doc__}")
        
        return True
        
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        return False

def show_workflow():
    """展示 start_with_env 的工作流程"""
    print("\n🔄 start_with_env 工作流程:")
    print("=" * 40)
    
    workflow_steps = [
        "1. 🔍 尝试加载 .env 文件",
        "   ├─ 如果不存在或无效 → 提供配置选项",
        "   └─ 加载成功 → 继续下一步",
        "",
        "2. 🔍 验证环境配置",
        "   ├─ 检查 ANTHROPIC_API_KEY",
        "   ├─ 检查 OPENAI_API_KEY", 
        "   └─ 检查 OPENAI_BASE_URL",
        "",
        "3. 🧪 检测可用模型",
        "   ├─ 测试 Anthropic 连接",
        "   ├─ 测试 OpenAI 连接",
        "   ├─ 测试 DeepSeek 连接",
        "   └─ 测试其他提供商",
        "",
        "4. 🎯 启动 DeepAgent 核心",
        "   ├─ 导入 deepagent_code 模块",
        "   ├─ 验证配置管理器",
        "   ├─ 选择最佳可用模型",
        "   ├─ 创建测试智能体实例",
        "   └─ 提供使用示例代码",
        "",
        "5. ✅ 启动完成或报告错误"
    ]
    
    for step in workflow_steps:
        print(step)

def main():
    """主演示函数"""
    demo_start_with_env()
    
    # 测试导入
    import_success = test_import()
    
    if import_success:
        # 显示工作流程
        show_workflow()
        
        print("\n🎉 start_with_env 功能创建完成!")
        print("\n🚀 现在你可以使用以下命令启动 DeepAgent:")
        print("python setup_env.py start")
        print("python setup_env.py quick")
        
    else:
        print("\n⚠️ 导入测试失败，请检查文件路径")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
DeepAgent CLI 使用演示
展示CLI工具的各种功能和使用方法
"""

import os
import time
import subprocess
from pathlib import Path

def print_section(title):
    """打印章节标题"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def print_step(step_num, description):
    """打印步骤"""
    print(f"\n🔸 步骤 {step_num}: {description}")
    print("-" * 40)

def demo_help_and_version():
    """演示帮助和版本信息"""
    print_section("1. 基础命令演示")
    
    print_step(1, "查看帮助信息")
    print("$ ./deepagent help")
    subprocess.run(["./deepagent", "help"])
    time.sleep(2)
    
    print_step(2, "查看版本信息")
    print("$ ./deepagent version")
    subprocess.run(["./deepagent", "version"])
    time.sleep(2)

def demo_configuration():
    """演示配置功能"""
    print_section("2. 配置管理演示")
    
    print_step(1, "测试当前配置")
    print("$ ./deepagent test")
    result = subprocess.run(["./deepagent", "test"], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("错误输出:", result.stderr)
    time.sleep(2)

def demo_file_structure():
    """展示文件结构"""
    print_section("3. 项目文件结构")
    
    print_step(1, "查看CLI工具文件")
    files = [
        "deepagent",
        "deepagent_cli.py", 
        "deepagent_configure.py",
        "install_deepagent_cli.py",
        "DEEPAGENT_CLI_README.md"
    ]
    
    for file in files:
        if Path(file).exists():
            size = Path(file).stat().st_size
            print(f"  ✅ {file:<25} ({size:,} bytes)")
        else:
            print(f"  ❌ {file:<25} (不存在)")
    
    time.sleep(2)

def demo_features():
    """演示主要功能"""
    print_section("4. 主要功能特性")
    
    features = [
        "🎯 Claude Code风格的交互体验",
        "🛠️ 强大的编程功能",
        "🔧 专业工具集成",
        "📋 丰富的命令系统",
        "🎨 语法高亮和格式化",
        "💾 会话管理和持久化",
        "🤖 多模型AI支持",
        "👥 子智能体协作",
        "📊 项目状态跟踪",
        "🔍 智能代码分析"
    ]
    
    print("DeepAgent CLI 核心特性:")
    for i, feature in enumerate(features, 1):
        print(f"  {i:2d}. {feature}")
        time.sleep(0.3)

def demo_command_examples():
    """演示命令示例"""
    print_section("5. 命令使用示例")
    
    examples = [
        ("基础对话", "直接输入: 你好，请帮我创建一个Python项目"),
        ("项目管理", "/project init my_app"),
        ("文件操作", "/files list"),
        ("配置查看", "/config show"),
        ("会话保存", "/save my_session"),
        ("获取帮助", "/help"),
        ("多行输入", "请实现一个函数:\\ (续行输入)"),
        ("退出程序", "/quit")
    ]
    
    print("常用命令示例:")
    for i, (category, command) in enumerate(examples, 1):
        print(f"  {i}. {category:<12} → {command}")
        time.sleep(0.5)

def demo_usage_tips():
    """演示使用技巧"""
    print_section("6. 使用技巧和最佳实践")
    
    tips = [
        "💡 使用 \\ 进行多行输入，空行结束",
        "💡 Ctrl+C 可以中断当前操作",
        "💡 使用 Tab 键尝试命令补全",
        "💡 上下箭头浏览命令历史",
        "💡 重要项目记得用 /save 保存会话",
        "💡 可以随时用 /status 查看当前状态",
        "💡 /reset 可以清除当前会话重新开始",
        "💡 /config 命令管理个人偏好设置"
    ]
    
    print("使用技巧:")
    for tip in tips:
        print(f"  {tip}")
        time.sleep(0.4)

def demo_installation_recap():
    """安装回顾"""
    print_section("7. 安装和启动回顾")
    
    steps = [
        "1. 运行安装脚本: python3 install_deepagent_cli.py",
        "2. 配置API密钥: ./deepagent configure", 
        "3. 测试配置: ./deepagent test",
        "4. 启动CLI: ./deepagent",
        "5. 查看帮助: ./deepagent help"
    ]
    
    print("安装和启动步骤:")
    for step in steps:
        print(f"  {step}")
        time.sleep(0.5)

def main():
    """主演示函数"""
    print("🚀 DeepAgent CLI 功能演示")
    print("这是一个类似Claude Code的AI编程助手命令行工具演示")
    
    # 检查是否在正确的目录
    if not Path("deepagent").exists():
        print("❌ 错误: 请在包含deepagent脚本的目录中运行此演示")
        return
    
    try:
        # 各个演示部分
        demo_help_and_version()
        demo_configuration() 
        demo_file_structure()
        demo_features()
        demo_command_examples()
        demo_usage_tips()
        demo_installation_recap()
        
        # 结束语
        print_section("演示完成")
        print("🎉 DeepAgent CLI 演示完成！")
        print("\n📋 下一步:")
        print("  1. 如果还未配置，运行: ./deepagent configure")
        print("  2. 启动CLI开始使用: ./deepagent")
        print("  3. 查看详细文档: DEEPAGENT_CLI_README.md")
        print("\n💡 提示: 这是一个完全基于deepagent_code框架实现的专业AI编程助手!")
        print("🤖 开始您的AI编程之旅吧！")
        
    except KeyboardInterrupt:
        print(f"\n\n⏹️ 演示被中断")
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {e}")

if __name__ == "__main__":
    main()


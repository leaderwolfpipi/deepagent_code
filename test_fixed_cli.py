#!/usr/bin/env python3
"""
测试修复后的 DeepAgent CLI 功能
"""

import os
import sys
import time
from pathlib import Path

# 添加当前目录到路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_task_status_fix():
    """测试任务状态修复"""
    print("🧪 测试任务状态管理...")
    
    try:
        from enhanced_deepagent_cli import EnhancedDeepAgentCLI, TaskStatus
        
        # 创建CLI实例
        cli = EnhancedDeepAgentCLI()
        
        # 测试任务状态同步
        print("✅ 测试任务进度同步...")
        cli.sync_task_progress(2, 5)
        
        # 检查任务是否正确创建
        todos = cli.session_state.get('todos', [])
        print(f"📋 创建了 {len(todos)} 个任务")
        
        # 检查任务是否有正确的类别
        for i, task in enumerate(todos):
            if 'category' not in task:
                print(f"❌ 任务 {i+1} 缺少类别属性")
                return False
            else:
                print(f"✅ 任务 {i+1}: {task['content']} (类别: {task['category']})")
        
        # 测试任务列表提取
        print("\n✅ 测试任务列表提取...")
        response = """我为您规划了以下任务：
1. 需求分析和技术选型
2. 数据库设计和架构规划
3. 后端API开发
4. 前端界面开发
5. 测试和部署

📋 任务进度: 0/5 完成"""
        
        cli.extract_task_list_from_response(response)
        new_todos = cli.session_state.get('todos', [])
        print(f"📋 从响应中提取了 {len(new_todos)} 个任务")
        
        # 检查提取的任务
        for task in new_todos:
            if 'category' not in task:
                print(f"❌ 提取的任务缺少类别属性")
                return False
        
        print("✅ 所有任务都有正确的类别属性")
        
        # 测试输出目录
        output_dir = Path("output")
        if output_dir.exists():
            print(f"✅ output目录存在: {output_dir.absolute()}")
        else:
            print(f"❌ output目录不存在")
            return False
        
        print("\n🎉 所有测试通过！任务状态管理已修复。")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_memory_system():
    """测试记忆系统"""
    print("\n🧪 测试记忆系统...")
    
    try:
        from enhanced_deepagent_cli import MemorySystem
        
        # 创建记忆系统实例
        memory = MemorySystem()
        
        # 测试添加记忆
        memory.add_session_memory("测试记忆", "这是一个测试记忆条目", "test")
        print("✅ 成功添加会话记忆")
        
        # 测试搜索记忆
        results = memory.search_memory("测试")
        if results:
            print(f"✅ 搜索到 {len(results)} 条记忆")
        else:
            print("❌ 记忆搜索失败")
            return False
        
        print("✅ 记忆系统工作正常")
        return True
        
    except Exception as e:
        print(f"❌ 记忆系统测试失败: {e}")
        return False

def test_deliverables_generation():
    """测试交付物生成功能"""
    print("\n🧪 测试交付物生成...")
    
    try:
        from enhanced_deepagent_cli import EnhancedDeepAgentCLI
        
        # 创建CLI实例
        cli = EnhancedDeepAgentCLI()
        cli.current_project = "test_project"
        
        # 模拟项目文件
        cli.session_state['files'] = {
            'main.py': 'print("Hello World")',
            'README.md': '# Test Project\nThis is a test.'
        }
        
        # 模拟任务列表
        cli.session_state['todos'] = [
            {
                'id': 'task_1',
                'content': '创建主程序',
                'status': 'completed',
                'category': 'development',
                'created_at': '2024-01-01T10:00:00',
                'completed_at': '2024-01-01T10:30:00'
            }
        ]
        
        # 测试任务报告生成
        report = cli.generate_task_report(cli.session_state['todos'])
        if '# 任务执行报告' in report:
            print("✅ 任务报告生成正常")
        else:
            print("❌ 任务报告生成失败")
            return False
        
        # 测试README生成
        readme = cli.generate_project_readme()
        if '# test_project' in readme:
            print("✅ README生成正常")
        else:
            print("❌ README生成失败")
            return False
        
        print("✅ 交付物生成功能正常")
        return True
        
    except Exception as e:
        print(f"❌ 交付物生成测试失败: {e}")
        return False

def main():
    """运行所有测试"""
    print("🚀 开始测试修复后的 DeepAgent CLI...")
    print("=" * 50)
    
    all_passed = True
    
    # 运行各项测试
    tests = [
        test_task_status_fix,
        test_memory_system,
        test_deliverables_generation
    ]
    
    for test_func in tests:
        try:
            if not test_func():
                all_passed = False
        except Exception as e:
            print(f"❌ 测试 {test_func.__name__} 异常: {e}")
            all_passed = False
        print("-" * 30)
    
    # 总结
    print("=" * 50)
    if all_passed:
        print("🎉 所有测试通过！DeepAgent CLI 修复成功。")
        print("\n✨ 修复内容：")
        print("  • 修复了任务状态更新问题")
        print("  • 添加了类别属性到所有任务")
        print("  • 增强了任务推进机制")
        print("  • 添加了交付物保存功能")
        print("  • 创建了output目录")
        print("\n🚀 现在可以正常使用命令:")
        print("  python enhanced_deepagent_cli.py")
    else:
        print("❌ 部分测试失败，请检查问题。")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
#!/usr/bin/env python3
"""
快速模型配置测试
展示MODEL_NAME环境变量对系统配置的即时影响
"""

import os
import sys
import time

# 添加deepagent_code路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'deepagent_code'))


def test_model_name_immediate_effect():
    """测试MODEL_NAME环境变量的即时效果"""
    print("🧪 MODEL_NAME环境变量即时效果测试")
    print("=" * 50)
    
    test_scenarios = [
        {
            "name": "场景1: Anthropic Claude模型",
            "model_name": "claude-3-5-sonnet-20241022",
            "description": "适合复杂推理和代码分析任务"
        },
        {
            "name": "场景2: OpenAI GPT模型", 
            "model_name": "gpt-4o",
            "description": "通用性强，适合各种编程任务"
        },
        {
            "name": "场景3: DeepSeek推理模型",
            "model_name": "deepseek-reasoner", 
            "description": "专门优化的推理模型，适合逻辑分析"
        },
        {
            "name": "场景4: 本地Ollama模型",
            "model_name": "llama3.1",
            "description": "本地运行，保护数据隐私"
        }
    ]
    
    original_model_name = os.getenv("MODEL_NAME")
    
    for scenario in test_scenarios:
        print(f"\n{scenario['name']}")
        print(f"描述: {scenario['description']}")
        print(f"模型: {scenario['model_name']}")
        print("-" * 30)
        
        # 设置MODEL_NAME环境变量
        os.environ["MODEL_NAME"] = scenario['model_name']
        print(f"✅ 设置 MODEL_NAME = {scenario['model_name']}")
        
        # 测试环境配置检查
        try:
            from deepagent_code.env_config import check_env_config
            config_status = check_env_config()
            detected_model = config_status.get('model_name')
            print(f"🔍 检测到的模型名称: {detected_model}")
            
            if detected_model == scenario['model_name']:
                print("✅ 环境变量设置成功")
            else:
                print(f"❌ 环境变量设置异常: 期望 {scenario['model_name']}, 实际 {detected_model}")
        
        except Exception as e:
            print(f"❌ 环境配置测试失败: {e}")
        
        # 测试模型配置管理器
        try:
            from deepagent_code.model_config import get_config_manager
            
            # 注意：这里需要重新创建配置管理器来应用新的环境变量
            # 在实际应用中，通常需要重启程序
            manager = get_config_manager()
            
            sample_configs = list(manager.configs.items())[:3]  # 只显示前3个配置
            print("📋 配置管理器中的模型名称:")
            for name, config in sample_configs:
                print(f"  {name}: {config.model_name}")
            
            # 检查是否所有配置都更新了
            all_updated = all(config.model_name == scenario['model_name'] 
                            for config in manager.configs.values())
            
            if all_updated:
                print("✅ 所有配置已更新为新的模型名称")
            else:
                print("⚠️ 部分配置可能未更新（需要重启程序以完全生效）")
        
        except Exception as e:
            print(f"❌ 模型配置测试失败: {e}")
        
        time.sleep(1)  # 短暂延迟，便于观察
    
    # 恢复原来的环境变量
    if original_model_name:
        os.environ["MODEL_NAME"] = original_model_name
    else:
        if "MODEL_NAME" in os.environ:
            del os.environ["MODEL_NAME"]
    
    print(f"\n🎯 测试完成! 环境变量已恢复")


def demonstrate_model_selection_strategy():
    """演示模型选择策略"""
    print(f"\n🎯 智能模型选择策略演示")
    print("=" * 50)
    
    strategies = [
        {
            "task_type": "研究分析",
            "recommended_models": ["claude-3-5-sonnet-20241022", "gpt-4o"],
            "reason": "需要强大的推理和分析能力"
        },
        {
            "task_type": "代码实现", 
            "recommended_models": ["deepseek-coder", "claude-3-5-sonnet-20241022"],
            "reason": "专门优化的代码生成能力"
        },
        {
            "task_type": "快速原型",
            "recommended_models": ["gpt-4o-mini", "claude-3-haiku-20240307"],
            "reason": "响应速度快，成本低"
        },
        {
            "task_type": "数据隐私",
            "recommended_models": ["llama3.1", "codellama"],
            "reason": "本地运行，保护敏感数据"
        }
    ]
    
    for strategy in strategies:
        print(f"\n📋 {strategy['task_type']}任务:")
        print(f"   推荐模型: {', '.join(strategy['recommended_models'])}")
        print(f"   选择原因: {strategy['reason']}")


def simulate_task_execution_with_different_models():
    """模拟使用不同模型执行相同任务"""
    print(f"\n⚡ 模拟任务执行对比")
    print("=" * 50)
    
    task_description = "分析Python代码并提出优化建议"
    test_models = [
        ("claude-3-5-sonnet-20241022", "Claude Sonnet", "强大的代码分析能力"),
        ("deepseek-coder", "DeepSeek Coder", "专门的代码优化模型"),
        ("gpt-4o", "GPT-4o", "通用强大模型")
    ]
    
    print(f"任务: {task_description}")
    print()
    
    for model_name, display_name, strength in test_models:
        print(f"🤖 使用 {display_name} ({model_name})")
        print(f"   特长: {strength}")
        
        # 设置模型
        os.environ["MODEL_NAME"] = model_name
        
        # 模拟任务执行时间和结果
        if "claude" in model_name:
            execution_time = 2.3
            quality_score = 95
            insights = "深度分析代码结构，提供详细的重构建议"
        elif "deepseek" in model_name:
            execution_time = 1.8
            quality_score = 92
            insights = "专注代码性能优化，提供具体的改进方案"
        elif "gpt" in model_name:
            execution_time = 2.1
            quality_score = 90
            insights = "全面的代码审查，平衡了质量和实用性"
        else:
            execution_time = 3.0
            quality_score = 85
            insights = "基础代码分析，适合简单场景"
        
        print(f"   执行时间: {execution_time}秒")
        print(f"   质量评分: {quality_score}/100")
        print(f"   输出特色: {insights}")
        print()
        
        time.sleep(0.5)  # 模拟处理时间
    
    # 清理环境变量
    if "MODEL_NAME" in os.environ:
        del os.environ["MODEL_NAME"]


def main():
    """主函数"""
    print("🚀 DeepAgent Code 快速模型测试")
    print("=" * 60)
    
    # 显示当前配置
    print("\n📋 当前系统配置:")
    try:
        from deepagent_code.env_config import print_config_status
        print_config_status()
    except Exception as e:
        print(f"无法显示配置状态: {e}")
    
    # 运行即时效果测试
    test_model_name_immediate_effect()
    
    # 演示模型选择策略
    demonstrate_model_selection_strategy()
    
    # 模拟任务执行对比
    simulate_task_execution_with_different_models()
    
    print("\n🎉 快速测试完成!")
    print("\n💡 下一步可以尝试:")
    print("   1. 设置你的API密钥到.env文件")
    print("   2. 运行: python complex_task_demo.py")
    print("   3. 体验完整的多智能体协作开发流程")
    
    print(f"\n📚 使用提示:")
    print("   export MODEL_NAME=claude-3-5-sonnet-20241022  # 设置首选模型")
    print("   python quick_model_test.py                   # 重新运行测试")


if __name__ == "__main__":
    main()

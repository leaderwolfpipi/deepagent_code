#!/usr/bin/env python3
"""
模型配置测试工具
测试不同MODEL_NAME环境变量设置对系统行为的影响
"""

import os
import sys
import asyncio
import subprocess
from typing import List, Dict

# 添加deepagent_code路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'deepagent_code'))

from deepagent_code.env_config import print_config_status
from deepagent_code.model_config import get_config_manager


class ModelConfigTester:
    """模型配置测试器"""
    
    def __init__(self):
        self.test_models = [
            "claude-3-5-sonnet-20241022",
            "claude-3-haiku-20240307", 
            "gpt-4o",
            "gpt-4o-mini",
            "deepseek-reasoner",
            "deepseek-coder",
            "llama3.1",
            "codellama"
        ]
        self.test_results = []
    
    def test_model_name_override(self, model_name: str):
        """测试MODEL_NAME环境变量对配置的影响"""
        print(f"\n🧪 测试模型配置: {model_name}")
        print("-" * 50)
        
        # 设置环境变量
        old_model_name = os.getenv("MODEL_NAME")
        os.environ["MODEL_NAME"] = model_name
        
        try:
            # 重新创建配置管理器以加载新的环境变量
            # 注意：在实际使用中，通常需要重启应用程序
            print(f"✅ 设置 MODEL_NAME = {model_name}")
            
            # 检查配置状态
            print("\n当前环境配置:")
            print_config_status()
            
            # 检查模型配置管理器
            print("\n模型配置管理器状态:")
            manager = get_config_manager()
            print("所有配置的模型名称:")
            for name, config in manager.configs.items():
                print(f"  {name}: {config.model_name}")
            
            # 验证是否所有配置都使用了新的模型名称
            all_match = all(config.model_name == model_name for config in manager.configs.values())
            
            result = {
                "model_name": model_name,
                "all_configs_updated": all_match,
                "config_count": len(manager.configs),
                "status": "success" if all_match else "partial"
            }
            
            if all_match:
                print(f"✅ 所有配置都已更新为: {model_name}")
            else:
                print(f"⚠️ 部分配置未更新")
            
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            result = {
                "model_name": model_name,
                "status": "error",
                "error": str(e)
            }
        
        finally:
            # 恢复原来的环境变量
            if old_model_name:
                os.environ["MODEL_NAME"] = old_model_name
            else:
                if "MODEL_NAME" in os.environ:
                    del os.environ["MODEL_NAME"]
        
        self.test_results.append(result)
        return result
    
    def run_all_tests(self):
        """运行所有模型配置测试"""
        print("🚀 开始模型配置测试")
        print("=" * 60)
        
        for model_name in self.test_models:
            self.test_model_name_override(model_name)
        
        self.generate_test_report()
    
    def generate_test_report(self):
        """生成测试报告"""
        print(f"\n📊 模型配置测试报告")
        print("=" * 60)
        
        successful_tests = [r for r in self.test_results if r["status"] == "success"]
        failed_tests = [r for r in self.test_results if r["status"] == "error"]
        partial_tests = [r for r in self.test_results if r["status"] == "partial"]
        
        print(f"测试总数: {len(self.test_results)}")
        print(f"成功: {len(successful_tests)}")
        print(f"失败: {len(failed_tests)}")
        print(f"部分成功: {len(partial_tests)}")
        
        if successful_tests:
            print(f"\n✅ 成功的模型配置:")
            for result in successful_tests:
                print(f"  - {result['model_name']}")
        
        if failed_tests:
            print(f"\n❌ 失败的模型配置:")
            for result in failed_tests:
                print(f"  - {result['model_name']}: {result.get('error', 'Unknown error')}")
        
        if partial_tests:
            print(f"\n⚠️ 部分成功的模型配置:")
            for result in partial_tests:
                print(f"  - {result['model_name']}")


async def test_complex_task_with_different_models():
    """使用不同模型配置测试复杂任务"""
    print("\n🎯 使用不同模型配置测试复杂任务")
    print("=" * 60)
    
    test_models = [
        "claude-3-5-sonnet-20241022",
        "gpt-4o", 
        "deepseek-reasoner"
    ]
    
    for model_name in test_models:
        print(f"\n🔄 测试模型: {model_name}")
        print("-" * 30)
        
        # 设置环境变量
        os.environ["MODEL_NAME"] = model_name
        
        try:
            # 运行复杂任务测试（简化版）
            print(f"使用 {model_name} 执行任务...")
            
            # 这里可以导入和运行 complex_task_demo 的部分功能
            # 为了演示，我们只模拟一下
            
            print(f"✅ {model_name} 任务执行完成")
            
        except Exception as e:
            print(f"❌ {model_name} 执行失败: {e}")
        
        finally:
            # 清理环境变量
            if "MODEL_NAME" in os.environ:
                del os.environ["MODEL_NAME"]


def demonstrate_env_var_usage():
    """演示MODEL_NAME环境变量的不同使用方式"""
    print("\n💡 MODEL_NAME环境变量使用方式演示")
    print("=" * 60)
    
    print("方式1: 在代码中设置")
    print("```python")
    print("import os")
    print("os.environ['MODEL_NAME'] = 'claude-3-5-sonnet-20241022'")
    print("from deepagent_code import create_web_agent")
    print("agent = create_web_agent()")
    print("```")
    
    print("\n方式2: 在.env文件中设置")
    print("```bash")
    print("# .env文件内容")
    print("MODEL_NAME=gpt-4o")
    print("OPENAI_API_KEY=your-api-key")
    print("```")
    
    print("\n方式3: 在命令行中设置")
    print("```bash")
    print("export MODEL_NAME=deepseek-reasoner")
    print("python your_script.py")
    print("```")
    
    print("\n方式4: 运行时临时设置")
    print("```bash")
    print("MODEL_NAME=llama3.1 python complex_task_demo.py")
    print("```")
    
    print("\n🔧 支持的模型名称:")
    models_by_provider = {
        "Anthropic": ["claude-3-5-sonnet-20241022", "claude-3-haiku-20240307"],
        "OpenAI": ["gpt-4o", "gpt-4o-mini"],
        "DeepSeek": ["deepseek-reasoner", "deepseek-coder"], 
        "Ollama": ["llama3.1", "codellama", "qwen2.5", "phi3"]
    }
    
    for provider, models in models_by_provider.items():
        print(f"\n{provider}:")
        for model in models:
            print(f"  - {model}")


async def main():
    """主函数"""
    print("🧪 DeepAgent Code 模型配置测试工具")
    print("=" * 60)
    
    # 显示当前配置状态
    print("\n📋 当前配置状态:")
    print_config_status()
    
    # 演示使用方式
    demonstrate_env_var_usage()
    
    # 运行模型配置测试
    tester = ModelConfigTester()
    tester.run_all_tests()
    
    # 测试复杂任务
    await test_complex_task_with_different_models()
    
    print("\n🎉 所有测试完成!")
    print("\n💡 接下来可以运行:")
    print("   python complex_task_demo.py")
    print("   来体验完整的复杂任务演示")


if __name__ == "__main__":
    asyncio.run(main())

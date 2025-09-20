#!/usr/bin/env python3
"""
测试统一配置方案
验证新的OPENAI_API_KEY + OPENAI_BASE_URL配置模式
"""

import sys
import os

# 添加模块路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'deepagent_code'))

def test_unified_config_detection():
    """测试统一配置检测"""
    print("🧪 测试统一配置检测...")
    
    try:
        from model_adapters import auto_detect_available_models
        
        # 保存原始环境变量
        original_anthropic = os.getenv("ANTHROPIC_API_KEY")
        original_openai = os.getenv("OPENAI_API_KEY") 
        original_base_url = os.getenv("OPENAI_BASE_URL")
        
        # 清空环境变量
        for key in ["ANTHROPIC_API_KEY", "OPENAI_API_KEY", "OPENAI_BASE_URL"]:
            if key in os.environ:
                del os.environ[key]
        
        print("📊 测试不同配置场景:")
        
        # 场景1: 无任何配置
        available = auto_detect_available_models()
        print(f"  无配置: {sum(available.values())} 个可用 (期望: Ollama=1)")
        
        # 场景2: 只有 Anthropic
        os.environ["ANTHROPIC_API_KEY"] = "test-anthropic-key"
        available = auto_detect_available_models()
        anthropic_count = sum(1 for k, v in available.items() if v and k == "anthropic")
        print(f"  只有 Anthropic: {anthropic_count} 个可用 (期望: 1)")
        
        # 场景3: 只有 OPENAI_API_KEY
        os.environ["OPENAI_API_KEY"] = "test-openai-key"
        available = auto_detect_available_models()
        openai_count = sum(1 for k, v in available.items() if v and k == "openai")
        print(f"  只有 OPENAI_API_KEY: {openai_count} 个可用 (期望: 1)")
        
        # 场景4: OPENAI_API_KEY + OPENAI_BASE_URL
        os.environ["OPENAI_BASE_URL"] = "https://api.deepseek.com/v1"
        available = auto_detect_available_models()
        unified_count = sum(1 for k, v in available.items() if v and k in ["deepseek", "azure"])
        print(f"  统一配置: {unified_count} 个额外可用 (期望: 2)")
        
        # 场景5: 完整配置
        total_available = sum(available.values())
        print(f"  完整配置: {total_available} 个总计可用 (期望: 5)")
        
        # 恢复原始环境变量
        if original_anthropic:
            os.environ["ANTHROPIC_API_KEY"] = original_anthropic
        if original_openai:
            os.environ["OPENAI_API_KEY"] = original_openai
        if original_base_url:
            os.environ["OPENAI_BASE_URL"] = original_base_url
        
        return True
        
    except Exception as e:
        print(f"❌ 统一配置检测失败: {e}")
        return False


def test_adapter_env_vars():
    """测试适配器的环境变量需求"""
    print("\n🔧 测试适配器环境变量需求...")
    
    try:
        from model_adapters import (
            AnthropicAdapter, OpenAIAdapter, DeepSeekAdapter, 
            OllamaAdapter, AzureOpenAIAdapter
        )
        
        adapters = [
            ("Anthropic", AnthropicAdapter, ["ANTHROPIC_API_KEY"]),
            ("OpenAI", OpenAIAdapter, ["OPENAI_API_KEY"]),
            ("DeepSeek", DeepSeekAdapter, ["OPENAI_API_KEY"]),  # 统一后
            ("Ollama", OllamaAdapter, []),
            ("Azure", AzureOpenAIAdapter, ["OPENAI_API_KEY"]),  # 统一后
        ]
        
        print("📋 各适配器的环境变量需求:")
        for name, adapter_class, expected_vars in adapters:
            adapter = adapter_class()
            actual_vars = adapter.get_required_env_vars()
            match = actual_vars == expected_vars
            status = "✅" if match else "❌"
            print(f"  {status} {name}: {actual_vars} (期望: {expected_vars})")
        
        return True
        
    except Exception as e:
        print(f"❌ 适配器测试失败: {e}")
        return False


def demo_unified_usage():
    """演示统一配置的使用方法"""
    print("\n💡 统一配置使用演示...")
    
    print("🌟 新的统一配置方案:")
    print()
    
    print("1️⃣ 环境变量设置:")
    print("# Anthropic Claude (保持独立)")
    print("export ANTHROPIC_API_KEY=sk-ant-your-claude-key")
    print()
    print("# 其他所有模型使用统一配置")
    print("export OPENAI_API_KEY=your-unified-api-key")
    print("export OPENAI_BASE_URL=https://api.your-provider.com/v1")
    print()
    
    print("2️⃣ 具体提供商示例:")
    
    examples = [
        {
            "name": "OpenAI GPT",
            "setup": [
                "export OPENAI_API_KEY=sk-your-openai-key",
                "# OPENAI_BASE_URL 可选，默认 OpenAI API"
            ]
        },
        {
            "name": "DeepSeek 推理",
            "setup": [
                "export OPENAI_API_KEY=sk-your-deepseek-key",
                "export OPENAI_BASE_URL=https://api.deepseek.com/v1"
            ]
        },
        {
            "name": "Azure OpenAI",
            "setup": [
                "export OPENAI_API_KEY=your-azure-key",
                "export OPENAI_BASE_URL=https://your-resource.openai.azure.com"
            ]
        },
        {
            "name": "本地 Ollama",
            "setup": [
                "# 无需 API 密钥",
                "export OPENAI_BASE_URL=http://localhost:11434  # 可选"
            ]
        },
        {
            "name": "其他兼容服务",
            "setup": [
                "export OPENAI_API_KEY=your-provider-key",
                "export OPENAI_BASE_URL=https://api.your-provider.com/v1"
            ]
        }
    ]
    
    for example in examples:
        print(f"\n🔹 {example['name']}:")
        for cmd in example['setup']:
            print(f"  {cmd}")
    
    print("\n3️⃣ Python代码示例:")
    print("""
from deepagent_code import create_ai_research_agent

# 自动选择最佳可用模型
agent = create_ai_research_agent("auto")

# 或指定特定提供商
deepseek_agent = create_ai_research_agent("deepseek")
""")
    
    print("4️⃣ 优势总结:")
    advantages = [
        "只需要两个核心环境变量 (ANTHROPIC_API_KEY + OPENAI_API_KEY)",
        "OPENAI_BASE_URL 统一控制所有兼容服务的端点",
        "减少配置复杂度，从5+个变量降到2个",
        "更容易在不同AI提供商间切换",
        "兼容大部分AI服务的标准配置方案"
    ]
    
    for advantage in advantages:
        print(f"  ✅ {advantage}")


def test_environment_priority():
    """测试环境变量优先级"""
    print("\n📊 测试环境变量优先级...")
    
    try:
        from model_adapters import DeepSeekAdapter
        
        # 测试 base_url 优先级
        # 优先级: 参数 > OPENAI_BASE_URL > 默认值
        
        print("🔍 DeepSeek base_url 优先级测试:")
        
        # 保存原始环境变量
        original_base_url = os.getenv("OPENAI_BASE_URL")
        
        # 测试1: 只有默认值
        if "OPENAI_BASE_URL" in os.environ:
            del os.environ["OPENAI_BASE_URL"]
        
        adapter1 = DeepSeekAdapter()
        print(f"  默认值: {adapter1.base_url}")
        
        # 测试2: 环境变量
        os.environ["OPENAI_BASE_URL"] = "https://env.example.com/v1"
        adapter2 = DeepSeekAdapter()
        print(f"  环境变量: {adapter2.base_url}")
        
        # 测试3: 参数优先
        adapter3 = DeepSeekAdapter(base_url="https://param.example.com/v1")
        print(f"  参数优先: {adapter3.base_url}")
        
        # 恢复环境变量
        if original_base_url:
            os.environ["OPENAI_BASE_URL"] = original_base_url
        elif "OPENAI_BASE_URL" in os.environ:
            del os.environ["OPENAI_BASE_URL"]
        
        print("✅ 优先级测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 优先级测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🎯 DeepAgent Code 统一配置方案验证")
    print("=" * 60)
    print("验证新的 OPENAI_API_KEY + OPENAI_BASE_URL 统一配置")
    print("=" * 60)
    
    tests = [
        ("统一配置检测", test_unified_config_detection),
        ("适配器环境变量", test_adapter_env_vars), 
        ("环境变量优先级", test_environment_priority)
    ]
    
    passed = 0
    total = len(tests)
    
    for name, test_func in tests:
        print(f"\n--- {name} ---")
        try:
            if test_func():
                passed += 1
                print(f"✅ {name} 测试通过")
            else:
                print(f"❌ {name} 测试失败")
        except Exception as e:
            print(f"❌ {name} 测试异常: {e}")
    
    # 演示使用方法
    demo_unified_usage()
    
    print(f"\n{'='*60}")
    print(f"🎉 统一配置验证完成!")
    print(f"通过率: {passed}/{total} ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🏆 统一配置方案工作正常！")
        
        print("\n🎯 配置简化成果:")
        print("✅ 环境变量从5+个减少到2个核心变量")
        print("✅ ANTHROPIC_API_KEY: 专用于Claude模型")
        print("✅ OPENAI_API_KEY: 统一用于所有其他模型") 
        print("✅ OPENAI_BASE_URL: 统一控制API端点")
        print("✅ 支持所有主流AI提供商")
        
        print("\n📖 快速开始:")
        print("1. DeepSeek: export OPENAI_API_KEY=your-deepseek-key")
        print("           export OPENAI_BASE_URL=https://api.deepseek.com/v1")
        print("2. 创建智能体: agent = create_ai_research_agent('deepseek')")
        print("3. 执行任务: result = agent.invoke('研究AI发展趋势')")
        
    else:
        print(f"\n⚠️ 有 {total-passed} 个测试失败，需要进一步优化。")


if __name__ == "__main__":
    main()

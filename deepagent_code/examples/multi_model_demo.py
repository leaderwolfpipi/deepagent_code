#!/usr/bin/env python3
"""
多模型DeepAgent Code使用示例
展示如何使用不同的AI模型提供商
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from multi_model_agents import (
    MultiModelAgentFactory,
    list_available_models,
    create_model_comparison_agent,
    create_web_agent,
    create_data_science_agent,
    create_ai_research_agent
)
from model_config import (
    setup_model_config,
    load_preset_config,
    get_config_manager,
    PRESET_CONFIGS
)
from model_adapters import auto_detect_available_models


def demo_model_detection():
    """演示模型检测功能"""
    print("🔍 检测可用的AI模型...")
    
    available = auto_detect_available_models()
    
    print(f"✅ 模型可用性检测结果:")
    for provider, is_available in available.items():
        status = "✅ 可用" if is_available else "❌ 不可用"
        print(f"   {provider}: {status}")
    
    if not any(available.values()):
        print("\n⚠️ 没有检测到可用的API密钥")
        print("请设置以下环境变量之一:")
        print("- ANTHROPIC_API_KEY (Anthropic Claude)")
        print("- OPENAI_API_KEY (OpenAI GPT)")
        print("- DEEPSEEK_API_KEY (DeepSeek)")
        print("- 或运行本地Ollama服务")
    
    return available


def demo_model_configurations():
    """演示模型配置管理"""
    print("\n⚙️ 模型配置管理演示...")
    
    # 显示预设配置
    print(f"📋 可用的预设配置 ({len(PRESET_CONFIGS)}个):")
    for name, config in PRESET_CONFIGS.items():
        print(f"   {name}: {config['description']}")
    
    # 获取配置管理器
    manager = get_config_manager()
    
    # 显示当前配置
    print(f"\n📊 当前加载的配置:")
    configs = manager.list_configs()
    for name, description in configs.items():
        print(f"   {name}: {description}")
    
    # 演示加载预设配置
    try:
        claude_config = load_preset_config("claude_sonnet")
        print(f"\n✅ 加载Claude配置成功: {claude_config.model_name}")
    except Exception as e:
        print(f"\n⚠️ 加载配置失败: {e}")


def demo_create_agents_with_different_models():
    """演示使用不同模型创建智能体"""
    print("\n🤖 使用不同模型创建智能体演示...")
    
    available = auto_detect_available_models()
    agents_created = []
    
    # 尝试创建Anthropic智能体
    if available.get("anthropic", False):
        try:
            agent = MultiModelAgentFactory.create_agent_with_anthropic(
                model_name="claude-3-5-sonnet-20241022",
                custom_instructions="你是一个专业的Python开发助手"
            )
            agents_created.append(("Anthropic Claude", agent))
            print("✅ Anthropic Claude智能体创建成功")
        except Exception as e:
            print(f"❌ Anthropic智能体创建失败: {e}")
    
    # 尝试创建OpenAI智能体
    if available.get("openai", False):
        try:
            agent = MultiModelAgentFactory.create_agent_with_openai(
                model_name="gpt-4o",
                custom_instructions="你是一个专业的前端开发助手"
            )
            agents_created.append(("OpenAI GPT-4o", agent))
            print("✅ OpenAI GPT-4o智能体创建成功")
        except Exception as e:
            print(f"❌ OpenAI智能体创建失败: {e}")
    
    # 尝试创建DeepSeek智能体
    if available.get("deepseek", False):
        try:
            agent = MultiModelAgentFactory.create_agent_with_deepseek(
                model_name="deepseek-reasoner",
                custom_instructions="你是一个专业的算法研究助手"
            )
            agents_created.append(("DeepSeek Reasoner", agent))
            print("✅ DeepSeek Reasoner智能体创建成功")
        except Exception as e:
            print(f"❌ DeepSeek智能体创建失败: {e}")
    
    # 尝试创建Ollama智能体（如果可用）
    if available.get("ollama", False):
        try:
            agent = MultiModelAgentFactory.create_agent_with_ollama(
                model_name="llama3.1",
                custom_instructions="你是一个本地运行的编程助手"
            )
            agents_created.append(("Ollama Llama3.1", agent))
            print("✅ Ollama Llama3.1智能体创建成功")
        except Exception as e:
            print(f"❌ Ollama智能体创建失败: {e}")
    
    print(f"\n📊 总共创建了 {len(agents_created)} 个智能体")
    
    for name, agent in agents_created:
        print(f"   📱 {name}: {len(agent.tools)} 个工具, 子智能体支持: {agent.enable_subagents}")
    
    return agents_created


def demo_specialized_agents():
    """演示专业化智能体创建"""
    print("\n🎯 专业化智能体创建演示...")
    
    specializations = [
        ("Web开发智能体", create_web_agent),
        ("数据科学智能体", create_data_science_agent), 
        ("AI研究智能体", create_ai_research_agent)
    ]
    
    for name, creator_func in specializations:
        try:
            agent = creator_func("auto")  # 自动选择最佳模型
            print(f"✅ {name}创建成功")
            print(f"   模型: {type(agent.model).__name__}")
            print(f"   工具数: {len(agent.tools)}")
            
            # 显示部分系统提示词
            prompt_preview = agent.system_prompt[:100].replace('\n', ' ')
            print(f"   提示词预览: {prompt_preview}...")
            
        except Exception as e:
            print(f"❌ {name}创建失败: {e}")


def demo_auto_model_selection():
    """演示自动模型选择"""
    print("\n🎲 自动模型选择演示...")
    
    try:
        # 自动选择最佳可用模型
        agent = MultiModelAgentFactory.create_agent_auto_select(
            custom_instructions="你是一个通用编程助手",
            preferences=["deepseek", "anthropic", "openai", "ollama"]
        )
        
        print("✅ 自动模型选择成功")
        print(f"   选中模型: {type(agent.model).__name__}")
        print(f"   工具数量: {len(agent.tools)}")
        print(f"   子智能体支持: {agent.enable_subagents}")
        
        # 尝试获取模型信息（如果可能）
        if hasattr(agent.model, 'model_name'):
            print(f"   模型名称: {agent.model.model_name}")
        
    except Exception as e:
        print(f"❌ 自动模型选择失败: {e}")


def demo_model_comparison():
    """演示模型比较"""
    print("\n⚖️ 模型比较演示...")
    
    available = auto_detect_available_models()
    available_providers = [provider for provider, is_available in available.items() if is_available]
    
    if not available_providers:
        print("❌ 没有可用的模型提供商进行比较")
        return
    
    print(f"📊 比较 {len(available_providers)} 个可用模型...")
    
    try:
        comparison_results = create_model_comparison_agent(
            providers=available_providers,
            task="创建一个计算器类"
        )
        
        print("✅ 模型比较完成:")
        for provider, result in comparison_results.items():
            status = "✅" if result.get("agent_created", False) else "❌"
            print(f"   {status} {provider}: {result.get('status', 'unknown')}")
            
            if result.get("agent_created", False):
                print(f"     模型类型: {result.get('model', 'unknown')}")
                print(f"     工具数: {result.get('tools_count', 0)}")
                print(f"     设置时间: {result.get('setup_time', 0):.3f}秒")
            
            if result.get("error"):
                print(f"     错误: {result['error']}")
        
    except Exception as e:
        print(f"❌ 模型比较失败: {e}")


def demo_configuration_setup():
    """演示配置设置"""
    print("\n🔧 配置设置演示...")
    
    # 演示快速配置（不保存真实密钥）
    print("📝 快速配置示例（仅演示，不会保存真实密钥）:")
    
    example_keys = {
        "anthropic": "sk-ant-example123...",
        "openai": "sk-example123...", 
        "deepseek": "sk-example123..."
    }
    
    for provider, example_key in example_keys.items():
        print(f"   {provider.upper()}_API_KEY={example_key}")
    
    print("\n💡 实际使用时，可以这样设置:")
    print("```python")
    print("from deepagent_code.model_config import setup_model_config")
    print("")
    print("# 设置API密钥")
    print("setup_model_config(")
    print("    anthropic_key='your-anthropic-key',")
    print("    openai_key='your-openai-key',")
    print("    deepseek_key='your-deepseek-key',")
    print("    save_to_file=True  # 保存到配置文件")
    print(")")
    print("```")


def demo_environment_setup():
    """演示环境设置指南"""
    print("\n🌍 环境设置指南...")
    
    print("📋 支持的模型提供商和设置方法:")
    
    providers_info = [
        {
            "name": "Anthropic Claude",
            "env_var": "ANTHROPIC_API_KEY (独立)",
            "website": "https://console.anthropic.com/",
            "models": ["claude-3-5-sonnet-20241022", "claude-3-haiku-20240307"],
            "description": "强大的对话和编程能力",
            "setup": "export ANTHROPIC_API_KEY=sk-ant-your-key"
        },
        {
            "name": "OpenAI GPT",
            "env_var": "OPENAI_API_KEY (统一)", 
            "website": "https://platform.openai.com/",
            "models": ["gpt-4o", "gpt-4o-mini"],
            "description": "通用性强的AI模型",
            "setup": "export OPENAI_API_KEY=sk-your-openai-key"
        },
        {
            "name": "DeepSeek",
            "env_var": "OPENAI_API_KEY + OPENAI_BASE_URL (统一)",
            "website": "https://platform.deepseek.com/",
            "models": ["deepseek-reasoner", "deepseek-coder"],
            "description": "擅长推理和编程的模型",
            "setup": "export OPENAI_API_KEY=sk-your-deepseek-key\nexport OPENAI_BASE_URL=https://api.deepseek.com/v1"
        },
        {
            "name": "Ollama (本地)",
            "env_var": "OPENAI_BASE_URL (可选)",
            "website": "https://ollama.ai/",
            "models": ["llama3.1", "codellama"],
            "description": "本地运行，数据隐私保护",
            "setup": "export OPENAI_BASE_URL=http://localhost:11434  # 可选"
        }
    ]
    
    for info in providers_info:
        print(f"\n🔹 {info['name']}")
        print(f"   环境变量: {info['env_var']}")
        print(f"   官网: {info['website']}")
        print(f"   推荐模型: {', '.join(info['models'])}")
        print(f"   特点: {info['description']}")
        print(f"   设置命令: {info['setup']}")
    
    print("\n🎯 统一配置方案的优势:")
    print("✅ 只需要两个环境变量: ANTHROPIC_API_KEY 和 OPENAI_API_KEY")
    print("✅ OPENAI_BASE_URL 统一控制所有兼容OpenAI API的服务")
    print("✅ 简化配置管理，减少环境变量数量")
    print("✅ 更容易在不同提供商间切换")
    
    print("\n📖 设置步骤:")
    print("1. 选择一个或多个AI模型提供商")
    print("2. 注册账号并获取API密钥")
    print("3. 使用统一的环境变量设置")
    print("4. 安装相应的依赖包")
    print("5. 开始使用DeepAgent Code!")


def main():
    """主演示函数"""
    print("🚀 DeepAgent Code 多模型支持演示")
    print("=" * 60)
    print("支持 Anthropic、OpenAI、DeepSeek、Ollama 等多种AI模型")
    print("=" * 60)
    
    demos = [
        ("模型检测", demo_model_detection),
        ("配置管理", demo_model_configurations),
        ("多模型智能体创建", demo_create_agents_with_different_models),
        ("专业化智能体", demo_specialized_agents),
        ("自动模型选择", demo_auto_model_selection),
        ("模型比较", demo_model_comparison),
        ("配置设置", demo_configuration_setup),
        ("环境设置指南", demo_environment_setup)
    ]
    
    for name, demo_func in demos:
        print(f"\n{'='*20} {name} {'='*20}")
        try:
            demo_func()
        except Exception as e:
            print(f"❌ {name}演示出错: {e}")
    
    print(f"\n{'='*60}")
    print("🎉 多模型演示完成!")
    
    print("\n💡 快速开始指南:")
    print("1. 设置API密钥: export ANTHROPIC_API_KEY=your-key")
    print("2. 创建智能体: agent = create_web_agent('anthropic')")
    print("3. 执行任务: result = agent.invoke('创建一个React组件')")
    
    print("\n📚 更多信息:")
    print("- 查看 model_adapters.py 了解所有支持的模型")
    print("- 查看 model_config.py 了解配置管理")
    print("- 查看 multi_model_agents.py 了解智能体工厂")


if __name__ == "__main__":
    main()

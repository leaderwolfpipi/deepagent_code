"""
多模型智能体工厂
支持使用不同AI模型创建DeepAgent Code实例
"""

from typing import Optional, Dict, Any, List
from .agent import DeepCodeAgent
from .model_adapters import (
    ModelFactory, 
    create_anthropic_model,
    create_openai_model, 
    create_deepseek_model,
    create_ollama_model,
    auto_detect_available_models,
    RECOMMENDED_MODELS
)


class MultiModelAgentFactory:
    """多模型智能体工厂"""
    
    @staticmethod
    def create_agent_with_anthropic(
        model_name: str = "claude-3-5-sonnet-20241022",
        api_key: Optional[str] = None,
        custom_instructions: str = "",
        enable_subagents: bool = True,
        **kwargs
    ) -> DeepCodeAgent:
        """使用Anthropic模型创建智能体"""
        model = create_anthropic_model(
            model_name=model_name,
            api_key=api_key,
            **kwargs
        )
        
        return DeepCodeAgent(
            model=model,
            custom_instructions=custom_instructions + "\n\n# 使用Anthropic Claude模型",
            enable_subagents=enable_subagents
        )
    
    @staticmethod
    def create_agent_with_openai(
        model_name: str = "gpt-4o",
        api_key: Optional[str] = None,
        custom_instructions: str = "",
        enable_subagents: bool = True,
        **kwargs
    ) -> DeepCodeAgent:
        """使用OpenAI模型创建智能体"""
        model = create_openai_model(
            model_name=model_name,
            api_key=api_key,
            **kwargs
        )
        
        return DeepCodeAgent(
            model=model,
            custom_instructions=custom_instructions + "\n\n# 使用OpenAI GPT模型",
            enable_subagents=enable_subagents
        )
    
    @staticmethod
    def create_agent_with_deepseek(
        model_name: str = "deepseek-reasoner",
        api_key: Optional[str] = None,
        custom_instructions: str = "",
        enable_subagents: bool = True,
        **kwargs
    ) -> DeepCodeAgent:
        """使用DeepSeek模型创建智能体"""
        model = create_deepseek_model(
            model_name=model_name,
            api_key=api_key,
            **kwargs
        )
        
        # DeepSeek特别适合推理和编程任务
        deepseek_instructions = """
        # 使用DeepSeek模型 - 专注于深度推理和编程

        作为使用DeepSeek模型的智能体，你具有强大的推理能力，请：
        1. 进行深入的逻辑分析和推理
        2. 提供详细的思考过程
        3. 在编程任务中展现出色的代码理解和生成能力
        4. 利用推理能力解决复杂问题
        """
        
        return DeepCodeAgent(
            model=model,
            custom_instructions=custom_instructions + deepseek_instructions,
            enable_subagents=enable_subagents
        )
    
    @staticmethod
    def create_agent_with_ollama(
        model_name: str = "llama3.1",
        base_url: str = "http://localhost:11434",
        custom_instructions: str = "",
        enable_subagents: bool = True,
        **kwargs
    ) -> DeepCodeAgent:
        """使用Ollama本地模型创建智能体"""
        model = create_ollama_model(
            model_name=model_name,
            base_url=base_url,
            **kwargs
        )
        
        # 本地模型的特殊配置
        local_instructions = """
        # 使用Ollama本地模型 - 隐私保护的本地AI

        作为本地运行的AI助手，你的优势是：
        1. 完全的数据隐私保护
        2. 无需网络连接
        3. 可自定义模型配置
        4. 适合敏感代码项目

        请注意本地模型的响应可能相对较慢，但能保证数据安全。
        """
        
        return DeepCodeAgent(
            model=model,
            custom_instructions=custom_instructions + local_instructions,
            enable_subagents=enable_subagents
        )
    
    @staticmethod
    def create_agent_auto_select(
        custom_instructions: str = "",
        enable_subagents: bool = True,
        preferences: Optional[List[str]] = None
    ) -> DeepCodeAgent:
        """自动选择最佳可用模型创建智能体"""
        if preferences is None:
            preferences = ["anthropic", "deepseek", "openai", "ollama"]
        
        available = auto_detect_available_models()
        
        for provider in preferences:
            if available.get(provider, False):
                try:
                    if provider == "anthropic":
                        return MultiModelAgentFactory.create_agent_with_anthropic(
                            custom_instructions=custom_instructions,
                            enable_subagents=enable_subagents
                        )
                    elif provider == "deepseek":
                        return MultiModelAgentFactory.create_agent_with_deepseek(
                            custom_instructions=custom_instructions,
                            enable_subagents=enable_subagents
                        )
                    elif provider == "openai":
                        return MultiModelAgentFactory.create_agent_with_openai(
                            custom_instructions=custom_instructions,
                            enable_subagents=enable_subagents
                        )
                    elif provider == "ollama":
                        return MultiModelAgentFactory.create_agent_with_ollama(
                            custom_instructions=custom_instructions,
                            enable_subagents=enable_subagents
                        )
                except Exception as e:
                    print(f"⚠️ 创建{provider}模型失败: {e}")
                    continue
        
        # 如果都失败了，使用默认创建方式
        print("⚠️ 所有首选模型都不可用，使用默认配置")
        return DeepCodeAgent(
            custom_instructions=custom_instructions,
            enable_subagents=enable_subagents
        )
    
    @staticmethod
    def create_specialized_coding_agent(
        task_type: str = "general",
        provider: Optional[str] = None,
        **kwargs
    ) -> DeepCodeAgent:
        """创建专门的编程智能体"""
        
        # 根据任务类型选择最适合的配置
        task_configs = {
            "web_development": {
                "instructions": """
                你是一个Web开发专家，擅长：
                - 前端: React, Vue, Angular, TypeScript
                - 后端: Node.js, Python, Go
                - 全栈架构和最佳实践
                """,
                "preferred_models": ["deepseek", "anthropic", "openai"]
            },
            "data_science": {
                "instructions": """
                你是一个数据科学专家，擅长：
                - Python数据处理: pandas, numpy, scipy
                - 机器学习: scikit-learn, tensorflow, pytorch
                - 数据可视化和分析
                """,
                "preferred_models": ["openai", "anthropic", "deepseek"]
            },
            "systems_programming": {
                "instructions": """
                你是一个系统编程专家，擅长：
                - 底层编程: C, C++, Rust
                - 系统架构和性能优化
                - 并发和分布式系统
                """,
                "preferred_models": ["deepseek", "anthropic", "ollama"]
            },
            "ai_research": {
                "instructions": """
                你是一个AI研究专家，擅长：
                - 深度学习模型设计
                - 算法研究和实现
                - 论文分析和代码复现
                """,
                "preferred_models": ["deepseek", "anthropic", "openai"]
            }
        }
        
        config = task_configs.get(task_type, {
            "instructions": "你是一个通用编程助手，能够处理各种编程任务。",
            "preferred_models": ["anthropic", "deepseek", "openai", "ollama"]
        })
        
        # 如果指定了提供商，优先使用
        if provider:
            preferred_providers = [provider] + config["preferred_models"]
        else:
            preferred_providers = config["preferred_models"]
        
        return MultiModelAgentFactory.create_agent_auto_select(
            custom_instructions=config["instructions"],
            preferences=preferred_providers,
            **kwargs
        )


def list_available_models() -> Dict[str, Any]:
    """列出所有可用的模型和配置"""
    available = auto_detect_available_models()
    
    result = {
        "available_providers": available,
        "recommended_models": RECOMMENDED_MODELS,
        "provider_info": {}
    }
    
    for provider in ModelFactory.get_available_providers():
        try:
            info = ModelFactory.get_model_info(provider)
            result["provider_info"][provider] = info
        except Exception as e:
            result["provider_info"][provider] = {"error": str(e)}
    
    return result


def create_model_comparison_agent(
    providers: List[str], 
    task: str = "编写一个Python函数计算斐波那契数列"
) -> Dict[str, Any]:
    """创建多个不同模型的智能体进行比较测试"""
    results = {}
    
    for provider in providers:
        try:
            if provider == "anthropic":
                agent = MultiModelAgentFactory.create_agent_with_anthropic()
            elif provider == "openai":
                agent = MultiModelAgentFactory.create_agent_with_openai()
            elif provider == "deepseek":
                agent = MultiModelAgentFactory.create_agent_with_deepseek()
            elif provider == "ollama":
                agent = MultiModelAgentFactory.create_agent_with_ollama()
            else:
                continue
            
            # 执行测试任务
            import time
            start_time = time.time()
            
            # 这里只是创建智能体，实际的比较需要真实的API调用
            results[provider] = {
                "agent_created": True,
                "model": type(agent.model).__name__,
                "tools_count": len(agent.tools),
                "setup_time": time.time() - start_time,
                "status": "ready"
            }
            
        except Exception as e:
            results[provider] = {
                "agent_created": False,
                "error": str(e),
                "status": "failed"
            }
    
    return results


# 便捷函数
def create_web_agent(provider: str = "auto") -> DeepCodeAgent:
    """创建Web开发智能体"""
    return MultiModelAgentFactory.create_specialized_coding_agent("web_development", provider)


def create_data_science_agent(provider: str = "auto") -> DeepCodeAgent:
    """创建数据科学智能体"""
    return MultiModelAgentFactory.create_specialized_coding_agent("data_science", provider)


def create_ai_research_agent(provider: str = "auto") -> DeepCodeAgent:
    """创建AI研究智能体"""
    return MultiModelAgentFactory.create_specialized_coding_agent("ai_research", provider)


def create_systems_agent(provider: str = "auto") -> DeepCodeAgent:
    """创建系统编程智能体"""
    return MultiModelAgentFactory.create_specialized_coding_agent("systems_programming", provider)

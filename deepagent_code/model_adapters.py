"""
多模型适配器系统
支持不同AI模型提供商的统一接口
"""

from typing import Optional, Dict, Any, List
import os
from abc import ABC, abstractmethod
from langchain_core.language_models import LanguageModelLike


class ModelAdapter(ABC):
    """模型适配器基类"""
    
    def __init__(self, api_key: Optional[str] = None, **kwargs):
        self.api_key = api_key
        self.kwargs = kwargs
    
    @abstractmethod
    def create_model(self) -> LanguageModelLike:
        """创建模型实例"""
        pass
    
    @abstractmethod
    def get_required_env_vars(self) -> List[str]:
        """获取必需的环境变量"""
        pass
    
    def validate_api_key(self) -> bool:
        """验证API密钥"""
        required_vars = self.get_required_env_vars()
        for var in required_vars:
            if not os.getenv(var) and not self.api_key:
                return False
        return True


class AnthropicAdapter(ModelAdapter):
    """Anthropic Claude 模型适配器"""
    
    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022", api_key: Optional[str] = None, **kwargs):
        super().__init__(api_key, **kwargs)
        self.model_name = model_name
        
        # 默认参数
        self.default_params = {
            "max_tokens": 64000,
            "temperature": 0.1,
            **kwargs
        }
    
    def create_model(self) -> LanguageModelLike:
        """创建Anthropic模型"""
        try:
            from langchain_anthropic import ChatAnthropic
            
            api_key = self.api_key or os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY is required")
            
            return ChatAnthropic(
                model_name=self.model_name,
                anthropic_api_key=api_key,
                **self.default_params
            )
        except ImportError:
            raise ImportError("langchain_anthropic is required for Anthropic models. Install with: pip install langchain-anthropic")
    
    def get_required_env_vars(self) -> List[str]:
        return ["ANTHROPIC_API_KEY"]


class OpenAIAdapter(ModelAdapter):
    """OpenAI GPT 模型适配器"""
    
    def __init__(self, model_name: str = "gpt-4o", api_key: Optional[str] = None, base_url: Optional[str] = None, **kwargs):
        super().__init__(api_key, **kwargs)
        self.model_name = model_name
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL")
        
        # 默认参数
        self.default_params = {
            "max_tokens": 4096,
            "temperature": 0.1,
            **kwargs
        }
    
    def create_model(self) -> LanguageModelLike:
        """创建OpenAI模型"""
        try:
            from langchain_openai import ChatOpenAI
            
            api_key = self.api_key or os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY is required")
            
            params = {
                "model_name": self.model_name,
                "openai_api_key": api_key,
                **self.default_params
            }
            
            # 如果指定了base_url，添加到参数中
            if self.base_url:
                params["openai_api_base"] = self.base_url
            
            return ChatOpenAI(**params)
        except ImportError:
            raise ImportError("langchain_openai is required for OpenAI models. Install with: pip install langchain-openai")
    
    def get_required_env_vars(self) -> List[str]:
        return ["OPENAI_API_KEY"]


class DeepSeekAdapter(ModelAdapter):
    """DeepSeek 模型适配器 - 使用统一的OPENAI_API_KEY和OPENAI_BASE_URL"""
    
    def __init__(self, model_name: str = "deepseek-reasoner", api_key: Optional[str] = None, base_url: Optional[str] = None, **kwargs):
        super().__init__(api_key, **kwargs)
        self.model_name = model_name
        
        # DeepSeek API配置 - 优先使用OPENAI_BASE_URL，然后是参数，最后是默认值
        self.base_url = (
            base_url or 
            os.getenv("OPENAI_BASE_URL") or 
            "https://api.deepseek.com/v1"
        )
        
        # 默认参数
        self.default_params = {
            "max_tokens": 4096,
            "temperature": 0.1,
            **kwargs
        }
    
    def create_model(self) -> LanguageModelLike:
        """创建DeepSeek模型"""
        try:
            from langchain_openai import ChatOpenAI
            
            # 使用统一的OPENAI_API_KEY
            api_key = self.api_key or os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY is required for DeepSeek models")
            
            return ChatOpenAI(
                model_name=self.model_name,
                openai_api_key=api_key,
                openai_api_base=self.base_url,
                **self.default_params
            )
        except ImportError:
            raise ImportError("langchain_openai is required for DeepSeek models. Install with: pip install langchain-openai")
    
    def get_required_env_vars(self) -> List[str]:
        return ["OPENAI_API_KEY"]


class OllamaAdapter(ModelAdapter):
    """Ollama 本地模型适配器 - 也可以使用统一的OPENAI_BASE_URL配置"""
    
    def __init__(self, model_name: str = "llama3.1", base_url: Optional[str] = None, **kwargs):
        super().__init__(**kwargs)
        self.model_name = model_name
        
        # Ollama配置 - 优先使用OPENAI_BASE_URL，然后是参数，最后是默认值
        self.base_url = (
            base_url or 
            os.getenv("OPENAI_BASE_URL") or 
            "http://localhost:11434"
        )
        
        # 默认参数
        self.default_params = {
            "temperature": 0.1,
            **kwargs
        }
    
    def create_model(self) -> LanguageModelLike:
        """创建Ollama模型"""
        try:
            from langchain_ollama import ChatOllama
            
            return ChatOllama(
                model=self.model_name,
                base_url=self.base_url,
                **self.default_params
            )
        except ImportError:
            raise ImportError("langchain_ollama is required for Ollama models. Install with: pip install langchain-ollama")
    
    def get_required_env_vars(self) -> List[str]:
        return []  # Ollama通常不需要API密钥


class AzureOpenAIAdapter(ModelAdapter):
    """Azure OpenAI 模型适配器 - 使用统一的OPENAI_API_KEY和OPENAI_BASE_URL"""
    
    def __init__(self, model_name: str = "gpt-4o", deployment_name: Optional[str] = None, api_key: Optional[str] = None, **kwargs):
        super().__init__(api_key, **kwargs)
        self.model_name = model_name
        self.deployment_name = deployment_name or model_name
        
        # Azure配置 - 使用OPENAI_BASE_URL作为Azure endpoint
        self.azure_endpoint = (
            kwargs.get("azure_endpoint") or 
            os.getenv("OPENAI_BASE_URL") or 
            os.getenv("AZURE_OPENAI_ENDPOINT")
        )
        self.api_version = kwargs.get("api_version", "2024-02-15-preview")
        
        # 默认参数
        self.default_params = {
            "max_tokens": 4096,
            "temperature": 0.1,
            **{k: v for k, v in kwargs.items() if k not in ["azure_endpoint", "api_version"]}
        }
    
    def create_model(self) -> LanguageModelLike:
        """创建Azure OpenAI模型"""
        try:
            from langchain_openai import AzureChatOpenAI
            
            # 使用统一的OPENAI_API_KEY
            api_key = self.api_key or os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY is required for Azure OpenAI models")
            
            if not self.azure_endpoint:
                raise ValueError("OPENAI_BASE_URL (Azure endpoint) is required")
            
            return AzureChatOpenAI(
                deployment_name=self.deployment_name,
                openai_api_key=api_key,
                azure_endpoint=self.azure_endpoint,
                openai_api_version=self.api_version,
                **self.default_params
            )
        except ImportError:
            raise ImportError("langchain_openai is required for Azure OpenAI models. Install with: pip install langchain-openai")
    
    def get_required_env_vars(self) -> List[str]:
        return ["OPENAI_API_KEY"]


class ModelFactory:
    """模型工厂类，统一管理所有模型适配器"""
    
    _adapters = {
        "anthropic": AnthropicAdapter,
        "openai": OpenAIAdapter,
        "deepseek": DeepSeekAdapter,
        "ollama": OllamaAdapter,
        "azure": AzureOpenAIAdapter,
    }
    
    @classmethod
    def get_available_providers(cls) -> List[str]:
        """获取支持的模型提供商列表"""
        return list(cls._adapters.keys())
    
    @classmethod
    def register_adapter(cls, name: str, adapter_class: type):
        """注册新的模型适配器"""
        cls._adapters[name] = adapter_class
    
    @classmethod
    def create_model(cls, provider: str, **kwargs) -> LanguageModelLike:
        """创建指定提供商的模型"""
        if provider not in cls._adapters:
            raise ValueError(f"Unsupported provider: {provider}. Available: {list(cls._adapters.keys())}")
        
        adapter_class = cls._adapters[provider]
        adapter = adapter_class(**kwargs)
        
        if not adapter.validate_api_key():
            required_vars = adapter.get_required_env_vars()
            raise ValueError(f"Missing required environment variables for {provider}: {required_vars}")
        
        return adapter.create_model()
    
    @classmethod
    def get_model_info(cls, provider: str) -> Dict[str, Any]:
        """获取模型提供商信息"""
        if provider not in cls._adapters:
            raise ValueError(f"Unknown provider: {provider}")
        
        adapter_class = cls._adapters[provider]
        adapter = adapter_class()
        
        return {
            "provider": provider,
            "adapter_class": adapter_class.__name__,
            "required_env_vars": adapter.get_required_env_vars(),
            "supports_api_key": bool(adapter.get_required_env_vars())
        }


# 预定义的模型配置
RECOMMENDED_MODELS = {
    "anthropic": {
        "claude-3-5-sonnet": {
            "model_name": "claude-3-5-sonnet-20241022",
            "max_tokens": 64000,
            "description": "最新的Claude模型，适合复杂编程任务"
        },
        "claude-3-haiku": {
            "model_name": "claude-3-haiku-20240307", 
            "max_tokens": 4096,
            "description": "快速响应的Claude模型，适合简单任务"
        }
    },
    "openai": {
        "gpt-4o": {
            "model_name": "gpt-4o",
            "max_tokens": 4096,
            "description": "最新的GPT-4模型，平衡性能和成本"
        },
        "gpt-4o-mini": {
            "model_name": "gpt-4o-mini",
            "max_tokens": 4096,
            "description": "轻量级GPT-4模型，快速且经济"
        }
    },
    "deepseek": {
        "deepseek-reasoner": {
            "model_name": "deepseek-reasoner",
            "max_tokens": 4096,
            "description": "DeepSeek推理模型，擅长逻辑推理"
        },
        "deepseek-coder": {
            "model_name": "deepseek-coder",
            "max_tokens": 4096,
            "description": "DeepSeek编程专用模型"
        }
    },
    "ollama": {
        "llama3.1": {
            "model_name": "llama3.1",
            "description": "本地运行的Llama模型"
        },
        "codellama": {
            "model_name": "codellama",
            "description": "本地编程专用模型"
        }
    }
}


def create_model_from_config(config: Dict[str, Any]) -> LanguageModelLike:
    """从配置字典创建模型"""
    provider = config.get("provider")
    if not provider:
        raise ValueError("Provider must be specified in config")
    
    model_config = config.copy()
    del model_config["provider"]
    
    return ModelFactory.create_model(provider, **model_config)


def auto_detect_available_models() -> Dict[str, bool]:
    """自动检测可用的模型提供商"""
    results = {}
    
    # 检查统一的环境变量
    has_anthropic_key = bool(os.getenv("ANTHROPIC_API_KEY"))
    has_openai_key = bool(os.getenv("OPENAI_API_KEY"))
    has_openai_base_url = bool(os.getenv("OPENAI_BASE_URL"))
    
    for provider in ModelFactory.get_available_providers():
        try:
            if provider == "anthropic":
                # Anthropic仍然使用自己的API密钥
                results[provider] = has_anthropic_key
            elif provider == "openai":
                # OpenAI只需要API密钥，如果有自定义base_url也算有效
                results[provider] = has_openai_key
            elif provider in ["deepseek", "azure"]:
                # DeepSeek和Azure需要API密钥和Base URL
                results[provider] = has_openai_key and has_openai_base_url
            elif provider == "custom":
                # 自定义OpenAI兼容API
                results[provider] = has_openai_key
            elif provider == "ollama":
                # Ollama不需要API密钥，但检查是否有自定义base_url
                results[provider] = True  # 总是可用，假设本地服务正在运行
            else:
                results[provider] = False
        except Exception:
            results[provider] = False
    
    return results


def get_default_model() -> LanguageModelLike:
    """获取默认模型（自动选择可用的最佳模型）"""
    available = auto_detect_available_models()
    
    # 按优先级顺序尝试
    priority_order = ["anthropic", "openai", "deepseek", "ollama", "azure"]
    
    for provider in priority_order:
        if available.get(provider, False):
            try:
                if provider == "anthropic":
                    return ModelFactory.create_model("anthropic", model_name="claude-3-5-sonnet-20241022")
                elif provider == "openai":
                    # 检查是否有自定义base_url，如果有则使用自定义配置
                    base_url = os.getenv("OPENAI_BASE_URL")
                    model_name = os.getenv("MODEL_NAME", "gpt-4o")
                    
                    if base_url:
                        # 使用自定义OpenAI兼容API
                        from langchain_openai import ChatOpenAI
                        return ChatOpenAI(
                            model=model_name,
                            openai_api_key=os.getenv("OPENAI_API_KEY"),
                            openai_api_base=base_url,
                            max_tokens=4096,
                            temperature=0.1
                        )
                    else:
                        # 使用标准OpenAI API
                        return ModelFactory.create_model("openai", model_name=model_name)
                elif provider == "deepseek":
                    return ModelFactory.create_model("deepseek", model_name="deepseek-reasoner")
                elif provider == "ollama":
                    return ModelFactory.create_model("ollama", model_name="llama3.1")
            except Exception:
                continue
    
    # 如果没有可用的模型，返回一个模拟模型用于测试
    from unittest.mock import Mock
    from langchain_core.messages import AIMessage
    from langchain_core.runnables import Runnable
    from langchain_core.language_models.base import BaseLanguageModel
    
    class MockLanguageModel(BaseLanguageModel, Runnable):
        """模拟语言模型类，兼容LangGraph和LangChain"""
        
        def __init__(self):
            super().__init__()
            self.name = "mock_model"
        
        def _generate(self, messages, stop=None, run_manager=None, **kwargs):
            """实现BaseLanguageModel的抽象方法"""
            from langchain_core.outputs import LLMResult, Generation
            
            if messages:
                last_msg = messages[-1]
                if hasattr(last_msg, 'content'):
                    content = last_msg.content
                else:
                    content = str(last_msg)
            else:
                content = "empty"
            
            response = f"这是对'{content[:50]}...'的模拟回复"
            generation = Generation(text=response)
            return LLMResult(generations=[[generation]])
        
        def _llm_type(self):
            """返回模型类型"""
            return "mock"
        
        async def _agenerate(self, messages, stop=None, run_manager=None, **kwargs):
            """异步生成方法"""
            return self._generate(messages, stop, run_manager, **kwargs)
        
        def generate_prompt(self, prompts, stop=None, callbacks=None, **kwargs):
            """生成提示的方法"""
            from langchain_core.outputs import LLMResult, Generation
            generations = []
            for prompt in prompts:
                response = f"这是对'{str(prompt)[:50]}...'的模拟回复"
                generation = Generation(text=response)
                generations.append([generation])
            return LLMResult(generations=generations)
        
        async def agenerate_prompt(self, prompts, stop=None, callbacks=None, **kwargs):
            """异步生成提示的方法"""
            return self.generate_prompt(prompts, stop, callbacks, **kwargs)
        
        def predict(self, text, stop=None, **kwargs):
            """预测方法"""
            return f"这是对'{text[:50]}...'的模拟回复"
        
        def predict_messages(self, messages, stop=None, **kwargs):
            """预测消息方法"""
            if messages:
                last_msg = messages[-1]
                if hasattr(last_msg, 'content'):
                    content = last_msg.content
                else:
                    content = str(last_msg)
            else:
                content = "empty"
            return AIMessage(content=f"这是对'{content[:50]}...'的模拟回复")
        
        async def apredict(self, text, stop=None, **kwargs):
            """异步预测方法"""
            return self.predict(text, stop, **kwargs)
        
        async def apredict_messages(self, messages, stop=None, **kwargs):
            """异步预测消息方法"""
            return self.predict_messages(messages, stop, **kwargs)
        
        def invoke(self, input_data, config=None):
            """模拟调用返回"""
            if isinstance(input_data, str):
                content = input_data
            elif isinstance(input_data, list) and input_data:
                # 处理消息列表
                last_msg = input_data[-1]
                if hasattr(last_msg, 'content'):
                    content = last_msg.content
                else:
                    content = str(last_msg)
            else:
                content = str(input_data)
            
            return AIMessage(content=f"这是对'{content[:50]}...'的模拟回复")
        
        def bind_tools(self, tools):
            """绑定工具的模拟实现"""
            return self
        
        def bind(self, **kwargs):
            """绑定参数的模拟实现"""
            return self
    
    mock_model = MockLanguageModel()
    print("⚠️ 没有检测到可用的AI模型，使用模拟模型进行测试")
    return mock_model


# 便捷函数
def create_anthropic_model(model_name: str = "claude-3-5-sonnet-20241022", **kwargs) -> LanguageModelLike:
    """创建Anthropic模型的便捷函数"""
    return ModelFactory.create_model("anthropic", model_name=model_name, **kwargs)


def create_openai_model(model_name: str = "gpt-4o", **kwargs) -> LanguageModelLike:
    """创建OpenAI模型的便捷函数"""
    return ModelFactory.create_model("openai", model_name=model_name, **kwargs)


def create_deepseek_model(model_name: str = "deepseek-reasoner", **kwargs) -> LanguageModelLike:
    """创建DeepSeek模型的便捷函数"""
    return ModelFactory.create_model("deepseek", model_name=model_name, **kwargs)


def create_ollama_model(model_name: str = "llama3.1", **kwargs) -> LanguageModelLike:
    """创建Ollama模型的便捷函数"""
    return ModelFactory.create_model("ollama", model_name=model_name, **kwargs)

"""
模型配置管理
支持从配置文件、环境变量和代码中配置多种AI模型
"""

import os
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass
from .model_adapters import ModelFactory


@dataclass
class ModelConfig:
    """模型配置数据类"""
    provider: str
    model_name: str
    api_key: Optional[str] = None
    max_tokens: Optional[int] = None
    temperature: Optional[float] = None
    base_url: Optional[str] = None
    extra_params: Optional[Dict[str, Any]] = None


class ModelConfigManager:
    """模型配置管理器"""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or "deepagent_models.json"
        self.configs: Dict[str, ModelConfig] = {}
        self.load_configs()
    
    def load_configs(self):
        """加载配置"""
        # 1. 加载默认配置
        self._load_default_configs()
        
        # 2. 加载文件配置
        if os.path.exists(self.config_file):
            self._load_file_configs()
        
        # 3. 加载环境变量配置
        self._load_env_configs()
    
    def _load_default_configs(self):
        """加载默认配置"""
        defaults = {
            "anthropic_default": ModelConfig(
                provider="anthropic",
                model_name="claude-3-5-sonnet-20241022",
                max_tokens=64000,
                temperature=0.1
            ),
            "openai_default": ModelConfig(
                provider="openai",
                model_name="gpt-4o",
                max_tokens=4096,
                temperature=0.1
            ),
            "deepseek_default": ModelConfig(
                provider="deepseek",
                model_name="deepseek-reasoner",
                max_tokens=4096,
                temperature=0.1,
                base_url="https://api.deepseek.com/v1"
            ),
            "ollama_default": ModelConfig(
                provider="ollama",
                model_name="llama3.1",
                temperature=0.1,
                base_url="http://localhost:11434"
            )
        }
        
        self.configs.update(defaults)
    
    def _load_file_configs(self):
        """从文件加载配置"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                file_configs = json.load(f)
            
            for name, config_data in file_configs.items():
                self.configs[name] = ModelConfig(**config_data)
                
        except Exception as e:
            print(f"⚠️ 加载配置文件失败: {e}")
    
    def _load_env_configs(self):
        """从环境变量加载配置"""
        # 统一的环境变量映射
        # Anthropic仍使用自己的API密钥，其他都使用OPENAI_API_KEY
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")
        openai_base_url = os.getenv("OPENAI_BASE_URL")
        model_name = os.getenv("MODEL_NAME")
        
        # 设置Anthropic配置
        if anthropic_key and "anthropic_default" in self.configs:
            self.configs["anthropic_default"].api_key = anthropic_key
        
        # 设置其他提供商配置（都使用OPENAI_API_KEY）
        if openai_key:
            for config_name in ["openai_default", "deepseek_default", "azure_default"]:
                if config_name in self.configs:
                    self.configs[config_name].api_key = openai_key
        
        # 设置base_url配置
        if openai_base_url:
            for config_name in ["deepseek_default", "azure_default", "ollama_default"]:
                if config_name in self.configs:
                    self.configs[config_name].base_url = openai_base_url
        
        # 设置模型名称配置 - 如果环境变量中指定了MODEL_NAME，则覆盖所有默认配置的模型名称
        if model_name:
            for config_name in self.configs:
                self.configs[config_name].model_name = model_name
            print(f"✅ 已从环境变量设置模型名称: {model_name}")
    
    def get_config(self, name: str) -> Optional[ModelConfig]:
        """获取指定配置"""
        return self.configs.get(name)
    
    def add_config(self, name: str, config: ModelConfig):
        """添加新配置"""
        self.configs[name] = config
    
    def save_configs(self):
        """保存配置到文件"""
        try:
            config_data = {}
            for name, config in self.configs.items():
                config_data[name] = {
                    "provider": config.provider,
                    "model_name": config.model_name,
                    "api_key": config.api_key,
                    "max_tokens": config.max_tokens,
                    "temperature": config.temperature,
                    "base_url": config.base_url,
                    "extra_params": config.extra_params
                }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            print(f"⚠️ 保存配置文件失败: {e}")
    
    def create_model_from_config(self, config_name: str):
        """从配置创建模型"""
        config = self.get_config(config_name)
        if not config:
            raise ValueError(f"配置 '{config_name}' 不存在")
        
        params = {
            "model_name": config.model_name,
            "api_key": config.api_key,
        }
        
        if config.max_tokens:
            params["max_tokens"] = config.max_tokens
        if config.temperature is not None:
            params["temperature"] = config.temperature
        if config.base_url:
            params["base_url"] = config.base_url
        if config.extra_params:
            params.update(config.extra_params)
        
        return ModelFactory.create_model(config.provider, **params)
    
    def list_configs(self) -> Dict[str, str]:
        """列出所有配置"""
        return {
            name: f"{config.provider}:{config.model_name}"
            for name, config in self.configs.items()
        }


# 全局配置管理器实例
_config_manager = None


def get_config_manager() -> ModelConfigManager:
    """获取全局配置管理器"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ModelConfigManager()
    return _config_manager


def create_model_from_name(config_name: str):
    """从配置名称创建模型"""
    manager = get_config_manager()
    return manager.create_model_from_config(config_name)


def setup_model_config(
    anthropic_key: Optional[str] = None,
    openai_key: Optional[str] = None, 
    openai_base_url: Optional[str] = None,
    model_name: Optional[str] = None,
    save_to_file: bool = False
):
    """快速设置模型配置 - 使用统一的环境变量"""
    manager = get_config_manager()
    
    # Anthropic使用自己的密钥
    if anthropic_key:
        manager.configs["anthropic_default"].api_key = anthropic_key
    
    # 其他提供商都使用OPENAI_API_KEY
    if openai_key:
        for config_name in ["openai_default", "deepseek_default", "azure_default"]:
            if config_name in manager.configs:
                manager.configs[config_name].api_key = openai_key
    
    # 设置base_url
    if openai_base_url:
        for config_name in ["deepseek_default", "azure_default", "ollama_default"]:
            if config_name in manager.configs:
                manager.configs[config_name].base_url = openai_base_url
    
    # 设置模型名称
    if model_name:
        for config_name in manager.configs:
            manager.configs[config_name].model_name = model_name
        print(f"✅ 已设置所有配置的模型名称为: {model_name}")
    
    if save_to_file:
        manager.save_configs()
        print("✅ 配置已保存到文件")


def create_custom_model_config(
    name: str,
    provider: str,
    model_name: str,
    api_key: Optional[str] = None,
    **kwargs
) -> ModelConfig:
    """创建自定义模型配置"""
    config = ModelConfig(
        provider=provider,
        model_name=model_name,
        api_key=api_key,
        **kwargs
    )
    
    manager = get_config_manager()
    manager.add_config(name, config)
    
    return config


# 预定义的推荐配置
PRESET_CONFIGS = {
    "claude_sonnet": {
        "provider": "anthropic",
        "model_name": "claude-3-5-sonnet-20241022",
        "max_tokens": 64000,
        "temperature": 0.1,
        "description": "最新Claude模型，适合复杂编程任务"
    },
    "claude_haiku": {
        "provider": "anthropic", 
        "model_name": "claude-3-haiku-20240307",
        "max_tokens": 4096,
        "temperature": 0.1,
        "description": "快速响应的Claude模型"
    },
    "gpt4o": {
        "provider": "openai",
        "model_name": "gpt-4o",
        "max_tokens": 4096,
        "temperature": 0.1,
        "description": "最新GPT-4模型"
    },
    "gpt4o_mini": {
        "provider": "openai",
        "model_name": "gpt-4o-mini", 
        "max_tokens": 4096,
        "temperature": 0.1,
        "description": "轻量级GPT-4模型"
    },
    "deepseek_reasoner": {
        "provider": "deepseek",
        "model_name": "deepseek-reasoner",
        "max_tokens": 4096,
        "temperature": 0.1,
        "base_url": "https://api.deepseek.com/v1",
        "description": "DeepSeek推理模型，擅长逻辑推理"
    },
    "deepseek_coder": {
        "provider": "deepseek",
        "model_name": "deepseek-coder",
        "max_tokens": 4096,
        "temperature": 0.1,
        "base_url": "https://api.deepseek.com/v1",
        "description": "DeepSeek编程专用模型"
    },
    "llama_local": {
        "provider": "ollama",
        "model_name": "llama3.1",
        "temperature": 0.1,
        "base_url": "http://localhost:11434",
        "description": "本地Llama模型"
    },
    "codellama_local": {
        "provider": "ollama",
        "model_name": "codellama",
        "temperature": 0.1,
        "base_url": "http://localhost:11434", 
        "description": "本地编程专用模型"
    }
}


def load_preset_config(preset_name: str) -> ModelConfig:
    """加载预设配置"""
    if preset_name not in PRESET_CONFIGS:
        raise ValueError(f"未知的预设配置: {preset_name}")
    
    preset = PRESET_CONFIGS[preset_name]
    config = ModelConfig(**{k: v for k, v in preset.items() if k != "description"})
    
    manager = get_config_manager()
    manager.add_config(preset_name, config)
    
    return config

"""
DeepAgent Code - 深度编程助手框架

专注于代码研究、开发和复杂任务自主处理的深度智能体系统
类似Claude Code，但具有更强的自主性和协作能力

核心特性:
1. 详细的系统提示词工程 (基于deepagents设计)
2. 智能任务规划工具 (Todo List管理)
3. 子智能体协调系统 (专业化任务分工)
4. 虚拟文件系统 (共享记忆与协作空间)
"""

# 导入基础组件
from .agent import DeepCodeAgent

# 导入统一智能体工厂（新的推荐方式）
# 注意：临时注释掉不存在的agent_factory模块
# from .agent_factory import (
#     AgentFactory,
#     create_deep_code_agent,
#     create_web_development_agent,
#     create_data_science_agent,
#     create_mobile_development_agent,
#     create_ai_research_agent,
#     create_systems_agent,
#     create_web_agent,
#     create_devops_agent,
#     create_security_agent,
#     list_all_agents
# )

# 从agent.py直接导入这些函数
from .agent import (
    create_deep_code_agent,
    create_web_development_agent,
    create_data_science_agent,
    create_mobile_development_agent
)
from .state import DeepCodeState, StateManager
from .tools import create_coding_tools
from .prompts import CODING_SYSTEM_PROMPT
from .subagents import create_specialized_agents_list

# 导入配置管理（新的统一配置）
from .config import (
    ConfigManager,
    config_manager,
    create_env_template,
    load_env_file,
    quick_setup_deepseek,
    quick_setup_openai,
    quick_setup_anthropic,
    interactive_setup
)

# 多模型支持
from .model_adapters import (
    ModelFactory,
    create_anthropic_model,
    create_openai_model,
    create_deepseek_model,
    create_ollama_model,
    auto_detect_available_models
)
from .model_config import (
    setup_model_config,
    load_preset_config,
    get_config_manager
)

__version__ = "1.0.0"
__all__ = [
    # 基础组件
    "DeepCodeAgent", 
    "DeepCodeState", 
    "StateManager",
    "create_coding_tools", 
    "CODING_SYSTEM_PROMPT",
    "create_specialized_agents_list",
    
    # 统一智能体工厂（推荐使用）
    "AgentFactory",
    "create_deep_code_agent",
    "create_web_development_agent", 
    "create_data_science_agent",
    "create_mobile_development_agent",
    "create_ai_research_agent",
    "create_systems_agent",
    "create_web_agent",
    "create_devops_agent",
    "create_security_agent",
    "list_all_agents",
    
    # 统一配置管理（推荐使用）
    "ConfigManager",
    "config_manager",
    "create_env_template",
    "load_env_file",
    "quick_setup_deepseek",
    "quick_setup_openai", 
    "quick_setup_anthropic",
    "interactive_setup",
    
    # 多模型支持
    "ModelFactory",
    "create_anthropic_model",
    "create_openai_model", 
    "create_deepseek_model",
    "create_ollama_model",
    "auto_detect_available_models",
    
    # 配置管理（兼容性保留）
    "setup_model_config",
    "load_preset_config",
    "get_config_manager"
]

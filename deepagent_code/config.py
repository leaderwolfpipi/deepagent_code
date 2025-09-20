#!/usr/bin/env python3
"""
DeepAgent Code 统一配置管理器
合并了 env_config.py 和 setup_env.py 的功能
提供环境变量配置、模型配置和项目配置的统一管理
"""

import os
import sys
import json
from typing import Dict, Optional, List, Any
from pathlib import Path


class ConfigManager:
    """统一配置管理器"""
    
    def __init__(self):
        self.config_dir = Path(__file__).parent
        self.env_file = self.config_dir / ".env"
    
    # =============================================================================
    # 环境变量配置 (原 env_config.py 功能)
    # =============================================================================
    
    def create_env_template(self, file_path: Optional[str] = None) -> None:
        """创建环境变量模板文件"""
        if file_path is None:
            file_path = str(self.env_file)
        
        template_content = """# DeepAgent Code 环境变量配置
# 复制此文件为 .env 并填入你的实际API密钥

# =================================================================
# 🎯 统一配置方案 - 只需要两个核心环境变量
# =================================================================

# 1. Anthropic Claude 模型 (独立配置)
ANTHROPIC_API_KEY=sk-ant-your-anthropic-api-key-here

# 2. 其他所有模型的统一配置
OPENAI_API_KEY=your-unified-api-key-here
OPENAI_BASE_URL=https://api.your-provider.com/v1

# =================================================================
# 🚀 具体提供商配置示例
# =================================================================

# OpenAI GPT 模型
# OPENAI_API_KEY=sk-your-openai-api-key
# OPENAI_BASE_URL 可选，默认使用 OpenAI 官方 API

# DeepSeek 推理模型 (推荐用于编程任务)
# OPENAI_API_KEY=sk-your-deepseek-api-key
# OPENAI_BASE_URL=https://api.deepseek.com/v1

# Azure OpenAI
# OPENAI_API_KEY=your-azure-openai-api-key
# OPENAI_BASE_URL=https://your-resource.openai.azure.com

# 本地 Ollama (无需API密钥)
# OPENAI_BASE_URL=http://localhost:11434

# 其他兼容 OpenAI API 的服务
# OPENAI_API_KEY=your-provider-api-key
# OPENAI_BASE_URL=https://api.your-provider.com/v1

# =================================================================
# 📊 模型选择优先级 (可选配置)
# =================================================================

# 默认模型提供商优先级: anthropic > deepseek > openai > ollama
# 你可以通过代码中的 preferences 参数自定义优先级

# =================================================================
# 🔧 高级配置 (可选)
# =================================================================

# 默认模型名称 (可选，覆盖提供商的默认模型)
# MODEL_NAME=claude-3-5-sonnet-20241022  # 对于Anthropic
# MODEL_NAME=gpt-4o                      # 对于OpenAI
# MODEL_NAME=deepseek-reasoner           # 对于DeepSeek

# 日志级别
LOG_LEVEL=INFO

# 模型配置文件路径 (可选)
# MODEL_CONFIG_PATH=./model_configs.json

# 缓存目录 (可选)
# CACHE_DIR=./cache

# =================================================================
# 💡 使用说明
# =================================================================

# 1. 根据你要使用的AI提供商，取消注释相应的配置行
# 2. 填入你的实际API密钥
# 3. 对于DeepSeek、Azure等，确保同时设置 OPENAI_API_KEY 和 OPENAI_BASE_URL
# 4. 本地Ollama只需要设置 OPENAI_BASE_URL (可选)
# 5. 重启你的Python程序以加载新的环境变量

# 快速测试命令:
# python -c "from deepagent_code import auto_detect_available_models; print(auto_detect_available_models())"
"""
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(template_content)
        
        print(f"✅ 环境变量模板已创建: {file_path}")
        print("📝 请编辑此文件并填入你的API密钥")
    
    def load_env_file(self, file_path: Optional[str] = None) -> Dict[str, str]:
        """从文件加载环境变量"""
        if file_path is None:
            file_path = str(self.env_file)
            
        env_vars = {}
        
        if not os.path.exists(file_path):
            print(f"⚠️ 环境变量文件不存在: {file_path}")
            return env_vars
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        
                        # 移除引号
                        if value.startswith('"') and value.endswith('"'):
                            value = value[1:-1]
                        elif value.startswith("'") and value.endswith("'"):
                            value = value[1:-1]
                        
                        env_vars[key] = value
            
            print(f"✅ 从 {file_path} 加载了 {len(env_vars)} 个环境变量")
            return env_vars
            
        except Exception as e:
            print(f"❌ 加载环境变量文件失败: {e}")
            return {}
    
    def set_env_vars(self, env_vars: Dict[str, str]) -> None:
        """设置环境变量到当前进程"""
        for key, value in env_vars.items():
            os.environ[key] = value
        print(f"✅ 已设置 {len(env_vars)} 个环境变量")
    
    def check_env_config(self) -> Dict[str, Any]:
        """检查当前环境变量配置状态"""
        config_status = {
            "anthropic": bool(os.getenv("ANTHROPIC_API_KEY")),
            "openai_key": bool(os.getenv("OPENAI_API_KEY")),
            "openai_base_url": bool(os.getenv("OPENAI_BASE_URL")),
            "model_name": os.getenv("MODEL_NAME"),
            "unified_providers": [],
            "missing_vars": []
        }
        
        # 检查统一配置支持的提供商
        if config_status["openai_key"]:
            config_status["unified_providers"].append("openai")
            
            if config_status["openai_base_url"]:
                config_status["unified_providers"].extend(["deepseek", "azure"])
        
        # 检查缺失的配置
        if not config_status["anthropic"]:
            config_status["missing_vars"].append("ANTHROPIC_API_KEY")
        
        if not config_status["openai_key"]:
            config_status["missing_vars"].append("OPENAI_API_KEY")
        
        return config_status
    
    def print_config_status(self) -> None:
        """打印配置状态"""
        status = self.check_env_config()
        
        print("🔍 当前环境变量配置状态:")
        print("=" * 50)
        
        # Anthropic配置
        anthropic_status = "✅" if status["anthropic"] else "❌"
        print(f"{anthropic_status} Anthropic Claude: ANTHROPIC_API_KEY")
        
        # 统一配置状态
        openai_key_status = "✅" if status["openai_key"] else "❌"  
        openai_url_status = "✅" if status["openai_base_url"] else "❌"
        model_name_status = "✅" if status["model_name"] else "❌"
        print(f"{openai_key_status} 统一API密钥: OPENAI_API_KEY")
        print(f"{openai_url_status} 统一端点: OPENAI_BASE_URL")
        print(f"{model_name_status} 模型名称: MODEL_NAME ({status['model_name'] or '未设置'})")
        
        # 支持的提供商
        print(f"\n🚀 可用的AI提供商:")
        all_providers = ["anthropic", "openai", "deepseek", "azure", "ollama"]
        
        for provider in all_providers:
            if provider == "anthropic":
                available = status["anthropic"]
            elif provider == "ollama":
                available = True  # Ollama总是可用
            else:
                available = provider in status["unified_providers"]
            
            status_icon = "✅" if available else "❌"
            print(f"  {status_icon} {provider}")
        
        # 缺失的配置
        if status["missing_vars"]:
            print(f"\n⚠️ 缺失的环境变量:")
            for var in status["missing_vars"]:
                print(f"  - {var}")
            print("\n💡 请运行 create_env_template() 创建配置模板")
        else:
            print("\n🎉 环境变量配置完整!")
    
    # =============================================================================
    # 快速配置方法 (原 setup_env.py 功能)
    # =============================================================================
    
    def quick_setup_anthropic(self, api_key: str) -> None:
        """快速设置Anthropic配置"""
        os.environ["ANTHROPIC_API_KEY"] = api_key
        print("✅ Anthropic配置已设置")
        print("🧪 测试命令: from deepagent_code import create_ai_research_agent; agent = create_ai_research_agent('anthropic')")
    
    def quick_setup_openai(self, api_key: str) -> None:
        """快速设置OpenAI配置"""
        os.environ["OPENAI_API_KEY"] = api_key
        # 清除BASE_URL，使用默认的OpenAI端点
        if "OPENAI_BASE_URL" in os.environ:
            del os.environ["OPENAI_BASE_URL"]
        print("✅ OpenAI配置已设置")
        print("🧪 测试命令: from deepagent_code import create_web_agent; agent = create_web_agent('openai')")
    
    def quick_setup_deepseek(self, api_key: str) -> None:
        """快速设置DeepSeek配置"""
        os.environ["OPENAI_API_KEY"] = api_key
        os.environ["OPENAI_BASE_URL"] = "https://api.deepseek.com/v1"
        print("✅ DeepSeek配置已设置")
        print("🧪 测试命令: from deepagent_code import create_ai_research_agent; agent = create_ai_research_agent('deepseek')")
    
    def setup_multiple_providers(
        self,
        anthropic_key: Optional[str] = None,
        openai_key: Optional[str] = None,
        base_url: Optional[str] = None
    ) -> None:
        """设置多个提供商的配置"""
        if anthropic_key:
            os.environ["ANTHROPIC_API_KEY"] = anthropic_key
            print("✅ Anthropic配置已设置")
        
        if openai_key:
            os.environ["OPENAI_API_KEY"] = openai_key
            print("✅ 统一API密钥已设置")
        
        if base_url:
            os.environ["OPENAI_BASE_URL"] = base_url
            print(f"✅ API端点已设置: {base_url}")
        
        print("\n🎯 配置完成! 可用的AI提供商:")
        self.print_config_status()
    
    # 预定义的常用配置
    PROVIDER_CONFIGS = {
        "deepseek": {
            "name": "DeepSeek",
            "base_url": "https://api.deepseek.com/v1",
            "description": "强大的推理和编程能力",
            "models": ["deepseek-reasoner", "deepseek-coder"]
        },
        "openai": {
            "name": "OpenAI",
            "base_url": None,  # 使用默认
            "description": "通用性强的AI模型",
            "models": ["gpt-4o", "gpt-4o-mini"]
        },
        "azure": {
            "name": "Azure OpenAI",
            "base_url": "https://your-resource.openai.azure.com",
            "description": "企业级AI服务",
            "models": ["gpt-4o", "gpt-35-turbo"]
        },
        "ollama": {
            "name": "Ollama",
            "base_url": "http://localhost:11434",
            "description": "本地私有部署",
            "models": ["llama3.1", "codellama"]
        }
    }
    
    def setup_provider(self, provider: str, api_key: str) -> None:
        """根据提供商名称快速设置配置"""
        if provider not in self.PROVIDER_CONFIGS:
            print(f"❌ 不支持的提供商: {provider}")
            print(f"✅ 支持的提供商: {list(self.PROVIDER_CONFIGS.keys())}")
            return
        
        config = self.PROVIDER_CONFIGS[provider]
        
        if provider == "anthropic":
            os.environ["ANTHROPIC_API_KEY"] = api_key
        else:
            os.environ["OPENAI_API_KEY"] = api_key
            if config["base_url"]:
                os.environ["OPENAI_BASE_URL"] = config["base_url"]
        
        print(f"✅ {config['name']} 配置已设置")
        print(f"📝 特点: {config['description']}")
        print(f"🎯 推荐模型: {', '.join(config['models'])}")
    
    def interactive_setup(self) -> None:
        """交互式环境变量设置"""
        print("🎯 DeepAgent Code 交互式配置工具")
        print("=" * 50)
        
        print("\n📋 支持的AI提供商:")
        for i, (key, config) in enumerate(self.PROVIDER_CONFIGS.items(), 1):
            print(f"{i}. {config['name']} - {config['description']}")
        
        print("\n💡 推荐配置:")
        print("- 开发学习: DeepSeek (性价比高，编程能力强)")
        print("- 商业应用: OpenAI 或 Anthropic (稳定可靠)")
        print("- 数据隐私: Ollama (本地部署)")
        
        print("\n🔧 你可以选择配置一个或多个提供商")
        print("请根据需要输入相应的API密钥，不需要的直接回车跳过")
        
        # Anthropic配置
        anthropic_key = input("\n🤖 Anthropic API Key (sk-ant-...): ").strip()
        if anthropic_key:
            self.quick_setup_anthropic(anthropic_key)
        
        # 统一配置
        openai_key = input("\n🔑 统一 API Key (用于OpenAI/DeepSeek/Azure): ").strip()
        if openai_key:
            os.environ["OPENAI_API_KEY"] = openai_key
            
            # 选择提供商
            print("\n📡 请选择API端点:")
            print("1. OpenAI (默认)")
            print("2. DeepSeek")  
            print("3. Azure OpenAI")
            print("4. 自定义")
            
            choice = input("选择 (1-4): ").strip()
            
            if choice == "2":
                os.environ["OPENAI_BASE_URL"] = "https://api.deepseek.com/v1"
                print("✅ 已配置 DeepSeek API")
            elif choice == "3":
                azure_endpoint = input("Azure OpenAI Endpoint: ").strip()
                if azure_endpoint:
                    os.environ["OPENAI_BASE_URL"] = azure_endpoint
                    print("✅ 已配置 Azure OpenAI")
            elif choice == "4":
                custom_url = input("自定义API端点: ").strip()
                if custom_url:
                    os.environ["OPENAI_BASE_URL"] = custom_url
                    print(f"✅ 已配置自定义端点: {custom_url}")
            else:
                print("✅ 使用 OpenAI 默认端点")
        
        print("\n🎉 配置完成!")
        self.print_config_status()
        
        # 测试建议
        print("\n🧪 快速测试建议:")
        print("python -c \"from deepagent_code import auto_detect_available_models; print(auto_detect_available_models())\"")
    
    # =============================================================================
    # 自动加载配置 (新增功能)
    # =============================================================================
    
    def auto_load_config(self) -> bool:
        """自动加载配置文件"""
        try:
            # 1. 尝试加载 .env 文件
            if self.env_file.exists():
                env_vars = self.load_env_file()
                if env_vars:
                    self.set_env_vars(env_vars)
                    return True
            
            # 2. 检查是否有环境变量已设置
            status = self.check_env_config()
            if not status["missing_vars"]:
                print("✅ 检测到已有的环境变量配置")
                return True
            
            # 3. 提示创建配置
            print("⚠️ 未找到配置文件，建议运行交互式配置")
            return False
            
        except Exception as e:
            print(f"❌ 自动加载配置失败: {e}")
            return False


# =============================================================================
# 全局配置管理器实例和便捷函数
# =============================================================================

# 创建全局配置管理器实例
config_manager = ConfigManager()

# 便捷函数，保持向后兼容
def create_env_template(file_path: str = ".env") -> None:
    """创建环境变量模板文件 (向后兼容)"""
    config_manager.create_env_template(file_path)

def load_env_file(file_path: str = ".env") -> Dict[str, str]:
    """从文件加载环境变量 (向后兼容)"""
    return config_manager.load_env_file(file_path)

def set_env_vars(env_vars: Dict[str, str]) -> None:
    """设置环境变量到当前进程 (向后兼容)"""
    config_manager.set_env_vars(env_vars)

def check_env_config() -> Dict[str, Any]:
    """检查当前环境变量配置状态 (向后兼容)"""
    return config_manager.check_env_config()

def print_config_status() -> None:
    """打印配置状态 (向后兼容)"""
    config_manager.print_config_status()

def quick_setup_deepseek(api_key: str) -> None:
    """快速设置DeepSeek配置 (向后兼容)"""
    config_manager.quick_setup_deepseek(api_key)

def quick_setup_openai(api_key: str) -> None:
    """快速设置OpenAI配置 (向后兼容)"""
    config_manager.quick_setup_openai(api_key)

def quick_setup_anthropic(api_key: str) -> None:
    """快速设置Anthropic配置 (向后兼容)"""
    config_manager.quick_setup_anthropic(api_key)

def interactive_setup() -> None:
    """交互式环境变量设置 (向后兼容)"""
    config_manager.interactive_setup()


# =============================================================================
# 命令行工具支持
# =============================================================================

def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="DeepAgent Code 配置管理工具")
    parser.add_argument("--create-template", action="store_true", help="创建环境变量模板")
    parser.add_argument("--interactive", action="store_true", help="交互式配置")
    parser.add_argument("--status", action="store_true", help="显示配置状态")
    parser.add_argument("--auto-load", action="store_true", help="自动加载配置")
    
    args = parser.parse_args()
    
    if args.create_template:
        config_manager.create_env_template()
    elif args.interactive:
        config_manager.interactive_setup()
    elif args.status:
        config_manager.print_config_status()
    elif args.auto_load:
        success = config_manager.auto_load_config()
        if success:
            print("✅ 配置加载成功")
        else:
            print("❌ 配置加载失败")
    else:
        # 默认显示帮助和状态
        print("🚀 DeepAgent Code 配置管理工具")
        print("\n📖 使用方法:")
        print("1. python config.py --create-template  # 创建配置模板")
        print("2. python config.py --interactive      # 交互式配置")
        print("3. python config.py --status           # 查看当前状态")
        print("4. python config.py --auto-load        # 自动加载配置")
        
        print("\n🔍 当前配置状态:")
        config_manager.print_config_status()


if __name__ == "__main__":
    main()

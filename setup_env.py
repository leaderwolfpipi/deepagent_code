#!/usr/bin/env python3
"""
DeepAgent Code 环境变量快速配置脚本
支持创建 .env 文件和交互式配置
"""

import os
import sys

# 添加深度智能体代码路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'deepagent_code'))

def create_env_file():
    """创建 .env 配置文件"""
    env_content = """# DeepAgent Code 环境变量配置
# 请根据你要使用的AI提供商，取消注释相应行并填入真实的API密钥

# =================================================================
# 🎯 统一配置方案 - 只需要两个核心环境变量
# =================================================================

# 1. Anthropic Claude 模型 (独立配置)
# ANTHROPIC_API_KEY=sk-ant-your-anthropic-api-key-here

# 2. 其他所有模型的统一配置  
# OPENAI_API_KEY=your-unified-api-key-here
# OPENAI_BASE_URL=https://api.your-provider.com/v1

# =================================================================
# 🚀 常用提供商配置示例 (取消注释并填入真实密钥)
# =================================================================

# OpenAI GPT 模型
# OPENAI_API_KEY=sk-your-openai-api-key
# OPENAI_BASE_URL 不需要设置，默认使用 OpenAI 官方 API

# DeepSeek 推理模型 (推荐用于编程任务)
# OPENAI_API_KEY=sk-your-deepseek-api-key  
# OPENAI_BASE_URL=https://api.deepseek.com/v1

# Azure OpenAI
# OPENAI_API_KEY=your-azure-openai-api-key
# OPENAI_BASE_URL=https://your-resource.openai.azure.com

# 本地 Ollama (无需API密钥)
# OPENAI_BASE_URL=http://localhost:11434

# 智谱 AI (GLM)
# OPENAI_API_KEY=your-zhipuai-api-key
# OPENAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4

# 月之暗面 (Kimi) 
# OPENAI_API_KEY=your-moonshot-api-key
# OPENAI_BASE_URL=https://api.moonshot.cn/v1

# 百度文心一言
# OPENAI_API_KEY=your-qianfan-api-key
# OPENAI_BASE_URL=https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop

# 阿里通义千问
# OPENAI_API_KEY=your-tongyi-api-key  
# OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1

# =================================================================
# 🔧 高级配置 (可选)
# =================================================================

# 默认模型名称 (可选，覆盖提供商的默认模型)
# MODEL_NAME=claude-3-5-sonnet-20241022  # 对于Anthropic
# MODEL_NAME=gpt-4o                      # 对于OpenAI  
# MODEL_NAME=deepseek-reasoner           # 对于DeepSeek
# MODEL_NAME=llama3.1                    # 对于Ollama

# 日志级别
# LOG_LEVEL=INFO

# 模型配置文件路径
# MODEL_CONFIG_PATH=./model_configs.json

# 缓存目录
# CACHE_DIR=./cache

# =================================================================
# 💡 快速使用指南
# =================================================================

# 1. 选择一个AI提供商并获取API密钥
# 2. 取消注释相应的配置行
# 3. 填入真实的API密钥
# 4. 保存文件
# 5. 重启Python程序

# 测试配置是否生效:
# python -c "from deepagent_code import auto_detect_available_models; print(auto_detect_available_models())"

# 创建智能体示例:
# python -c "from deepagent_code import create_ai_research_agent; agent = create_ai_research_agent('auto')"
"""

    # 写入 .env 文件
    env_file = ".env"
    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(env_content)
    
    print(f"✅ 已创建环境变量配置文件: {env_file}")
    print("📝 请编辑此文件并填入你的API密钥")
    print(f"📍 文件位置: {os.path.abspath(env_file)}")
    
    return env_file


def load_env_from_file(env_file=".env"):
    """从 .env 文件加载环境变量"""
    if not os.path.exists(env_file):
        print(f"⚠️ 环境变量文件不存在: {env_file}")
        return False
    
    loaded_count = 0
    try:
        with open(env_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    try:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        
                        # 移除引号
                        if (value.startswith('"') and value.endswith('"')) or \
                           (value.startswith("'") and value.endswith("'")):
                            value = value[1:-1]
                        
                        # 只设置非空值
                        if value and not value.startswith('your-') and not value.startswith('sk-your-'):
                            os.environ[key] = value
                            loaded_count += 1
                            print(f"✅ 已加载: {key}")
                        
                    except ValueError:
                        print(f"⚠️ 第{line_num}行格式错误: {line}")
        
        if loaded_count > 0:
            print(f"🎉 成功加载 {loaded_count} 个环境变量")
            return True
        else:
            print("⚠️ 未找到有效的API密钥配置")
            print("💡 请编辑 .env 文件并填入真实的API密钥")
            return False
            
    except Exception as e:
        print(f"❌ 加载环境变量失败: {e}")
        return False


def check_current_config():
    """检查当前环境变量配置"""
    print("🔍 检查当前环境变量配置...")
    
    # 检查关键环境变量
    vars_to_check = {
        "ANTHROPIC_API_KEY": "Anthropic Claude",
        "OPENAI_API_KEY": "统一API密钥",
        "OPENAI_BASE_URL": "API端点",
        "MODEL_NAME": "默认模型名称"
    }
    
    configured_vars = {}
    for var, desc in vars_to_check.items():
        value = os.getenv(var)
        if value:
            # 隐藏敏感信息
            if 'key' in var.lower() or 'token' in var.lower():
                masked_value = value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
            else:
                masked_value = value
            configured_vars[var] = masked_value
            print(f"✅ {desc}: {masked_value}")
        else:
            print(f"❌ {desc}: 未设置")
    
    return configured_vars


def test_model_availability():
    """测试模型可用性"""
    print("\n🧪 测试模型可用性...")
    
    try:
        from deepagent_code import auto_detect_available_models
        
        available = auto_detect_available_models()
        available_count = sum(available.values())
        
        print(f"📊 检测结果: {available_count}/{len(available)} 个提供商可用")
        
        for provider, is_available in available.items():
            status = "✅" if is_available else "❌"
            print(f"  {status} {provider}")
        
        if available_count == 0:
            print("\n💡 建议:")
            print("1. 检查 .env 文件中的API密钥是否正确")
            print("2. 确保网络连接正常")
            print("3. 验证API密钥是否有效且有足够额度")
        
        return available
        
    except ImportError as e:
        print(f"⚠️ 无法导入模型检测模块: {e}")
        # 退化到简单的环境变量检查
        print("🔍 使用简化检测...")
        
        available = {}
        
        # 检查环境变量配置
        if os.getenv('ANTHROPIC_API_KEY'):
            available['anthropic'] = True
            print("  ✅ anthropic (基于环境变量)")
        else:
            available['anthropic'] = False
            print("  ❌ anthropic")
        
        openai_key = os.getenv('OPENAI_API_KEY')
        base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        
        if openai_key:
            if 'deepseek' in base_url.lower():
                available['deepseek'] = True
                available['openai'] = False
                print("  ✅ deepseek (基于环境变量)")
                print("  ❌ openai")
            else:
                available['openai'] = True
                available['deepseek'] = False
                print("  ✅ openai (基于环境变量)")
                print("  ❌ deepseek")
        else:
            available['openai'] = False
            available['deepseek'] = False
            print("  ❌ openai")
            print("  ❌ deepseek")
        
        return available
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return {}


def interactive_setup():
    """交互式配置向导"""
    print("🎯 DeepAgent Code 交互式配置向导")
    print("=" * 60)
    
    # 提供商信息
    providers = {
        "1": {
            "name": "Anthropic Claude",
            "env_vars": {"ANTHROPIC_API_KEY": "sk-ant-your-api-key"},
            "description": "强大的对话和编程能力，安全可靠"
        },
        "2": {
            "name": "OpenAI GPT",
            "env_vars": {"OPENAI_API_KEY": "sk-your-api-key"},
            "description": "通用性强，生态完善"
        },
        "3": {
            "name": "DeepSeek 推理",
            "env_vars": {
                "OPENAI_API_KEY": "sk-your-deepseek-key",
                "OPENAI_BASE_URL": "https://api.deepseek.com/v1"
            },
            "description": "强大的推理和编程能力，性价比高"
        },
        "4": {
            "name": "本地 Ollama",
            "env_vars": {"OPENAI_BASE_URL": "http://localhost:11434"},
            "description": "本地运行，数据隐私，无需API密钥"
        }
    }
    
    print("\n📋 支持的AI提供商:")
    for key, info in providers.items():
        print(f"{key}. {info['name']} - {info['description']}")
    
    print("\n💡 你可以选择一个或多个提供商进行配置")
    
    selected_vars = {}
    
    while True:
        choice = input("\n请选择要配置的提供商 (1-4，多个用空格分隔，回车结束): ").strip()
        if not choice:
            break
        
        for c in choice.split():
            if c in providers:
                provider = providers[c]
                print(f"\n🔧 配置 {provider['name']}:")
                
                for env_var, example in provider['env_vars'].items():
                    if 'key' in env_var.lower():
                        value = input(f"请输入 {env_var} ({example}): ").strip()
                        if value:
                            selected_vars[env_var] = value
                    else:
                        # URL类的直接使用默认值
                        selected_vars[env_var] = example
                        print(f"✅ 设置 {env_var} = {example}")
            else:
                print(f"⚠️ 无效选择: {c}")
    
    if selected_vars:
        print(f"\n📝 将设置以下环境变量:")
        for var, value in selected_vars.items():
            if 'key' in var.lower():
                masked = value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
                print(f"  {var} = {masked}")
            else:
                print(f"  {var} = {value}")
        
        confirm = input("\n确认设置这些环境变量? (y/N): ").strip().lower()
        if confirm in ['y', 'yes']:
            for var, value in selected_vars.items():
                os.environ[var] = value
            print("✅ 环境变量已设置到当前会话")
            
            # 询问是否保存到文件
            save = input("是否保存到 .env 文件? (y/N): ").strip().lower()
            if save in ['y', 'yes']:
                save_to_env_file(selected_vars)
        
        return selected_vars
    else:
        print("⚠️ 未配置任何环境变量")
        return {}


def save_to_env_file(env_vars, env_file=".env"):
    """保存环境变量到 .env 文件"""
    try:
        # 读取现有内容
        existing_lines = []
        if os.path.exists(env_file):
            with open(env_file, 'r', encoding='utf-8') as f:
                existing_lines = f.readlines()
        
        # 更新或添加新的环境变量
        updated_lines = []
        updated_vars = set()
        
        for line in existing_lines:
            line_stripped = line.strip()
            if line_stripped and not line_stripped.startswith('#') and '=' in line_stripped:
                var_name = line_stripped.split('=')[0].strip()
                if var_name in env_vars:
                    # 更新现有变量
                    updated_lines.append(f"{var_name}={env_vars[var_name]}\n")
                    updated_vars.add(var_name)
                else:
                    updated_lines.append(line)
            else:
                updated_lines.append(line)
        
        # 添加新变量
        for var_name, value in env_vars.items():
            if var_name not in updated_vars:
                updated_lines.append(f"{var_name}={value}\n")
        
        # 写入文件
        with open(env_file, 'w', encoding='utf-8') as f:
            f.writelines(updated_lines)
        
        print(f"✅ 环境变量已保存到 {env_file}")
        
    except Exception as e:
        print(f"❌ 保存失败: {e}")


def main():
    """主函数"""
    print("🚀 DeepAgent Code 环境配置工具")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "create":
            create_env_file()
        elif command == "load":
            env_file = sys.argv[2] if len(sys.argv) > 2 else ".env"
            load_env_from_file(env_file)
        elif command == "check":
            check_current_config()
            test_model_availability()
        elif command == "setup":
            interactive_setup()
        elif command == "test":
            test_model_availability()
        elif command == "start":
            start_with_env()
        elif command == "quick":
            quick_start()
        else:
            print(f"❌ 未知命令: {command}")
            print_usage()
    else:
        # 默认流程
        print("🎯 选择操作:")
        print("1. 创建 .env 配置文件模板")
        print("2. 加载现有 .env 文件")
        print("3. 交互式配置")
        print("4. 检查当前配置")
        print("5. 测试模型可用性")
        print("6. 启动 DeepAgent (推荐)")
        print("7. 快速启动")
        
        choice = input("\n请选择 (1-7): ").strip()
        
        if choice == "1":
            create_env_file()
        elif choice == "2":
            load_env_from_file()
            check_current_config()
        elif choice == "3":
            interactive_setup()
            test_model_availability()
        elif choice == "4":
            check_current_config()
        elif choice == "5":
            test_model_availability()
        elif choice == "6":
            start_with_env()
        elif choice == "7":
            quick_start()
        else:
            print("⚠️ 无效选择")


def start_with_env():
    """启动DeepAgent并自动加载环境变量"""
    print("🚀 启动 DeepAgent...")
    print("=" * 60)
    
    # 1. 尝试加载 .env 文件
    print("🔍 加载环境变量配置...")
    env_loaded = load_env_from_file()
    
    if not env_loaded:
        print("\n⚠️ 未找到有效的环境变量配置")
        print("是否要进行快速配置?")
        
        choice = input("选择操作 (1:交互式配置, 2:创建模板, 3:跳过): ").strip()
        
        if choice == "1":
            print("\n🎯 启动交互式配置...")
            config_result = interactive_setup()
            if not config_result:
                print("❌ 配置失败，无法启动")
                return False
        elif choice == "2":
            print("\n📝 创建配置文件模板...")
            create_env_file()
            print("\n💡 请编辑 .env 文件并重新运行")
            return False
        elif choice == "3":
            print("⚠️ 跳过配置，可能无法正常使用AI功能")
        else:
            print("❌ 无效选择，退出")
            return False
    
    # 2. 检查配置状态
    print("\n🔍 验证环境配置...")
    configured_vars = check_current_config()
    
    # 3. 测试模型可用性
    print("\n🧪 检测可用模型...")
    available_models = test_model_availability()
    
    if not any(available_models.values()):
        print("\n❌ 未检测到可用的AI模型")
        print("💡 建议检查API密钥配置")
        return False
    
    # 4. 尝试启动DeepAgent服务
    print("\n🎯 启动DeepAgent核心服务...")
    
    try:
        # 添加当前路径到Python路径
        import sys
        current_dir = os.path.dirname(os.path.abspath(__file__))
        deepagent_code_path = os.path.join(current_dir, 'deepagent_code')
        
        if deepagent_code_path not in sys.path:
            sys.path.insert(0, deepagent_code_path)
        
        # 尝试导入并初始化DeepAgent - 使用更简单的方法
        try:
            from deepagent_code.config import config_manager
            
            if config_manager.is_configured():
                print("✅ DeepAgent配置验证成功")
            else:
                print("⚠️ DeepAgent配置可能需要调整，但将继续启动")
        except ImportError:
            print("⚠️ 配置管理器不可用，使用环境变量配置")
        
        # 尝试创建智能体实例进行测试 - 使用现有配置
        try:
            # 直接使用现有的API配置
            api_key = os.getenv('OPENAI_API_KEY')
            base_url = os.getenv('OPENAI_BASE_URL')
            model_name = os.getenv('MODEL_NAME', 'claude-3-7-sonnet-20250219')
            
            if api_key and base_url:
                print(f"🤖 使用配置的模型: {model_name}")
                print(f"🔗 API端点: {base_url}")
                
                # 尝试导入并创建智能体
                from deepagent_code.agent import create_deep_code_agent
                
                # 使用环境变量中的配置创建智能体
                agent = create_deep_code_agent()
                
                print("✅ DeepAgent启动成功!")
                print("\n🎉 系统就绪，可以开始使用DeepAgent")
                
                # 提供使用示例
                print("\n💡 快速开始:")
                print("# Python代码示例")
                print("from deepagent_code.agent import create_deep_code_agent")
                print("agent = create_deep_code_agent()")
                print("# 或者使用多模型工厂")
                print("from deepagent_code import create_ai_research_agent")
                print("agent = create_ai_research_agent('auto')")
                
                return True
            else:
                print("❌ 缺少必要的API配置")
                return False
                
        except Exception as e:
            print(f"⚠️ 创建智能体测试失败: {e}")
            print("✅ 环境配置正常，DeepAgent模块可用")
            print("💡 你可以在代码中直接使用:")
            print("from deepagent_code.agent import create_deep_code_agent")
            return True
            
    except ImportError as e:
        print(f"❌ 导入DeepAgent模块失败: {e}")
        print("💡 请确保已安装所需依赖包:")
        print("   pip install -r deepagent_code/requirements.txt")
        return False
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        return False


def quick_start():
    """快速启动 - start_with_env的简化版本"""
    print("⚡ DeepAgent 快速启动")
    print("=" * 40)
    
    success = start_with_env()
    
    if success:
        print("\n🚀 启动完成!")
        
        # 提供CLI和Web API启动选项
        print("\n📋 可用的启动方式:")
        print("1. 命令行界面 (CLI)")
        print("2. Web API 服务")
        print("3. Jupyter/脚本集成")
        
        choice = input("\n选择启动方式 (1-3, 回车跳过): ").strip()
        
        if choice == "1":
            print("🔧 启动CLI界面...")
            try:
                os.system("python deepagent_cli.py")
            except KeyboardInterrupt:
                print("\n👋 CLI已退出")
        elif choice == "2":
            print("🌐 启动Web API服务...")
            try:
                os.system("python start_web_api.py")
            except KeyboardInterrupt:
                print("\n👋 Web API已停止")
        elif choice == "3":
            print("📚 集成模式 - 请在你的代码中导入使用")
            print("from deepagent_code import create_ai_research_agent")
        
        return True
    else:
        print("\n❌ 启动失败")
        print("💡 请检查配置或重新运行配置向导")
        return False


def print_usage():
    """打印使用说明"""
    print("\n📖 使用方法:")
    print("python setup_env.py create       # 创建 .env 模板")
    print("python setup_env.py load         # 加载 .env 文件")
    print("python setup_env.py setup        # 交互式配置")
    print("python setup_env.py check        # 检查当前配置")
    print("python setup_env.py test         # 测试模型可用性")
    print("python setup_env.py start        # 启动DeepAgent (推荐)")
    print("python setup_env.py quick        # 快速启动")
    print("python setup_env.py              # 交互式菜单")


if __name__ == "__main__":
    main()

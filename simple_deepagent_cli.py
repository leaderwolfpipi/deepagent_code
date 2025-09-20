#!/usr/bin/env python3
"""
简化版DeepAgent CLI - 专门为当前环境优化
直接使用可用的模块，避免复杂的导入问题
"""

import os
import sys
import json
import argparse
import readline
import atexit
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

# 添加deepagent_code到路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# 直接导入需要的模块，绕过有问题的__init__.py
try:
    # 直接从agent.py导入
    from deepagent_code.agent import DeepCodeAgent, create_deep_code_agent
    AGENT_AVAILABLE = True
    print("✅ 成功导入 DeepCodeAgent")
except ImportError as e:
    print(f"⚠️ DeepCodeAgent导入失败: {e}")
    AGENT_AVAILABLE = False

# 颜色定义
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

class SimpleDeepAgentCLI:
    """简化版DeepAgent命令行界面"""
    
    def __init__(self):
        self.agent = None
        self.session_state = {}
        self.history_file = Path.home() / ".deepagent_history"
        self.current_project = None
        
        # 设置命令历史
        self.setup_history()
        
        # 初始化智能体
        self.initialize_agent()
    
    def setup_history(self):
        """设置命令历史"""
        try:
            if self.history_file.exists():
                readline.read_history_file(str(self.history_file))
            readline.set_history_length(1000)
            atexit.register(self.save_history)
        except ImportError:
            pass
    
    def save_history(self):
        """保存命令历史"""
        try:
            readline.write_history_file(str(self.history_file))
        except (ImportError, OSError):
            pass
    
    def initialize_agent(self):
        """初始化DeepAgent智能体"""
        if not AGENT_AVAILABLE:
            self.print_error("DeepAgent模块不可用")
            return False
        
        try:
            # 检查环境变量
            anthropic_key = os.getenv('ANTHROPIC_API_KEY')
            openai_key = os.getenv('OPENAI_API_KEY')
            openai_base = os.getenv('OPENAI_BASE_URL')
            model_name = os.getenv('MODEL_NAME')
            
            if not (anthropic_key or (openai_key and openai_base)):
                self.print_warning("API密钥未配置，请先配置环境变量")
                self.print_info("运行: python setup_env.py load")
                return False
            
            # 显示配置信息
            if anthropic_key:
                self.print_info(f"使用 Anthropic API")
            elif openai_key and openai_base:
                self.print_info(f"使用 OpenAI兼容API: {openai_base}")
                if model_name:
                    self.print_info(f"模型: {model_name}")
            
            # 创建智能体
            self.agent = create_deep_code_agent(
                custom_instructions="""
你是一个专业的AI编程助手。你具备以下能力：
1. 代码编写、调试和优化
2. 项目架构设计  
3. 技术问题解答
4. 文件操作和管理
5. 任务规划和执行

请用中文回复，保持专业和友好的语调。
""",
                enable_subagents=True
            )
            
            # 初始化会话状态
            self.session_state = {
                'messages': [],
                'todos': [],
                'files': {},
                'conversation_id': f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            }
            
            self.print_success("智能体初始化成功")
            return True
            
        except Exception as e:
            self.print_error(f"初始化智能体失败: {e}")
            self.print_info("请检查:")
            self.print_info("1. 运行 'python setup_env.py load' 加载环境变量")
            self.print_info("2. 检查API密钥是否有效")
            self.print_info("3. 确认网络连接正常")
            return False
    
    def print_banner(self):
        """打印欢迎横幅"""
        banner = f"""
{Colors.OKBLUE}{Colors.BOLD}
╔══════════════════════════════════════════════════════════════╗
║                   Simple DeepAgent CLI                      ║
║                  AI编程助手命令行工具                         ║
║                                                              ║
║  🤖 智能编程助手  📝 代码生成  🔧 项目管理  📊 数据分析        ║
╚══════════════════════════════════════════════════════════════╝
{Colors.ENDC}

{Colors.OKCYAN}使用方法:{Colors.ENDC}
  • 直接输入问题或指令与AI对话
  • 使用 /help 查看所有命令
  • 使用 /quit 或 Ctrl+C 退出
  • 使用 /clear 清屏

{Colors.OKGREEN}开始对话吧！{Colors.ENDC}
"""
        print(banner)
    
    def print_error(self, message: str):
        """打印错误信息"""
        print(f"{Colors.FAIL}❌ 错误: {message}{Colors.ENDC}")
    
    def print_warning(self, message: str):
        """打印警告信息"""
        print(f"{Colors.WARNING}⚠️  警告: {message}{Colors.ENDC}")
    
    def print_success(self, message: str):
        """打印成功信息"""
        print(f"{Colors.OKGREEN}✅ {message}{Colors.ENDC}")
    
    def print_info(self, message: str):
        """打印信息"""
        print(f"{Colors.OKCYAN}ℹ️  {message}{Colors.ENDC}")
    
    def execute_command(self, command: str) -> bool:
        """执行内置命令"""
        command = command.strip()
        
        if command in ['/quit', '/exit', '/q']:
            return False
        
        elif command == '/help':
            self.show_help()
        
        elif command == '/clear':
            os.system('clear' if os.name == 'posix' else 'cls')
        
        elif command == '/status':
            self.show_status()
        
        elif command == '/reset':
            self.reset_session()
        
        elif command == '/config':
            self.show_config()
        
        elif command == '/reload':
            self.reload_env()
        
        else:
            self.print_error(f"未知命令: {command}")
            self.print_info("使用 /help 查看可用命令")
        
        return True
    
    def show_help(self):
        """显示帮助信息"""
        help_text = f"""
{Colors.BOLD}Simple DeepAgent CLI 命令帮助{Colors.ENDC}

{Colors.OKBLUE}基础命令:{Colors.ENDC}
  /help                显示此帮助信息
  /quit, /exit, /q     退出程序
  /clear               清屏
  /status              显示当前状态
  /reset               重置会话
  /config              显示当前配置
  /reload              重新加载环境变量

{Colors.OKGREEN}使用技巧:{Colors.ENDC}
  • 直接输入问题开始对话
  • 支持多行输入，空行结束
  • 使用Ctrl+C快速退出
  • 如果API配置有问题，运行 'python setup_env.py load'
"""
        print(help_text)
    
    def show_status(self):
        """显示当前状态"""
        status = f"""
{Colors.BOLD}当前状态{Colors.ENDC}

{Colors.OKBLUE}智能体状态:{Colors.ENDC} {'✅ 已连接' if self.agent else '❌ 未连接'}
{Colors.OKBLUE}当前项目:{Colors.ENDC} {self.current_project or '无'}
{Colors.OKBLUE}会话ID:{Colors.ENDC} {self.session_state.get('conversation_id', '未知')}
"""
        
        # 显示API配置状态
        anthropic_key = os.getenv('ANTHROPIC_API_KEY')
        openai_key = os.getenv('OPENAI_API_KEY')
        openai_base = os.getenv('OPENAI_BASE_URL')
        model_name = os.getenv('MODEL_NAME')
        
        if anthropic_key:
            status += f"{Colors.OKBLUE}API类型:{Colors.ENDC} Anthropic Claude\n"
        elif openai_key and openai_base:
            status += f"{Colors.OKBLUE}API类型:{Colors.ENDC} OpenAI兼容\n"
            status += f"{Colors.OKBLUE}API端点:{Colors.ENDC} {openai_base}\n"
            if model_name:
                status += f"{Colors.OKBLUE}模型名称:{Colors.ENDC} {model_name}\n"
        else:
            status += f"{Colors.OKBLUE}API配置:{Colors.ENDC} ❌ 未配置\n"
        
        print(status)
    
    def show_config(self):
        """显示配置信息"""
        print(f"\n{Colors.BOLD}环境变量配置:{Colors.ENDC}")
        
        env_vars = [
            'ANTHROPIC_API_KEY',
            'OPENAI_API_KEY', 
            'OPENAI_BASE_URL',
            'MODEL_NAME'
        ]
        
        for var in env_vars:
            value = os.getenv(var)
            if value:
                if 'key' in var.lower():
                    masked = value[:10] + "..." + value[-4:] if len(value) > 14 else "***"
                    print(f"  {Colors.OKBLUE}{var}:{Colors.ENDC} {masked}")
                else:
                    print(f"  {Colors.OKBLUE}{var}:{Colors.ENDC} {value}")
            else:
                print(f"  {Colors.OKBLUE}{var}:{Colors.ENDC} 未设置")
    
    def reload_env(self):
        """重新加载环境变量"""
        try:
            result = subprocess.run([
                sys.executable, "setup_env.py", "load"
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                self.print_success("环境变量重新加载成功")
                # 重新初始化智能体
                if self.initialize_agent():
                    self.print_success("智能体重新初始化成功")
                else:
                    self.print_warning("智能体重新初始化失败")
            else:
                self.print_error("环境变量加载失败")
                print(result.stderr)
        except Exception as e:
            self.print_error(f"重新加载失败: {e}")
    
    def reset_session(self):
        """重置会话"""
        if self.agent:
            self.session_state = {
                'messages': [],
                'todos': [],
                'files': {},
                'conversation_id': f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            }
            self.current_project = None
            self.print_success("会话已重置")
        else:
            self.print_error("智能体未初始化")
    
    def chat_with_agent(self, user_input: str):
        """与智能体对话"""
        if not self.agent:
            self.print_error("智能体未初始化")
            self.print_info("运行 /reload 重新加载配置")
            return
        
        try:
            print(f"\n{Colors.OKCYAN}🤖 正在思考...{Colors.ENDC}")
            
            # 调用智能体
            result = self.agent.invoke({
                'input': user_input,
                'chat_history': self.session_state.get('messages', [])
            })
            
            # 处理响应
            if hasattr(result, 'get'):
                # 如果result是字典类型
                response = result.get('output', str(result))
            elif hasattr(result, 'content'):
                # 如果result是消息对象
                response = result.content
            else:
                # 其他情况直接转字符串
                response = str(result)
            
            print(f"\n{Colors.BOLD}🤖 DeepAgent:{Colors.ENDC}")
            print(response)
            
            # 更新会话历史
            self.session_state['messages'].append({
                'role': 'user',
                'content': user_input,
                'timestamp': datetime.now().isoformat()
            })
            self.session_state['messages'].append({
                'role': 'assistant', 
                'content': response,
                'timestamp': datetime.now().isoformat()
            })
            
        except KeyboardInterrupt:
            print(f"\n{Colors.WARNING}操作被中断{Colors.ENDC}")
        except Exception as e:
            self.print_error(f"处理请求时出错: {e}")
            self.print_info("如果持续出现问题，请运行 /reload 重新加载配置")
    
    def run(self):
        """运行CLI主循环"""
        self.print_banner()
        
        if not self.agent:
            self.print_error("智能体未初始化，功能受限")
            self.print_info("运行 /reload 尝试重新初始化")
        
        try:
            while True:
                try:
                    # 显示提示符
                    project_indicator = f"({self.current_project})" if self.current_project else ""
                    agent_status = "✅" if self.agent else "❌"
                    prompt = f"{Colors.BOLD}DeepAgent{agent_status}{project_indicator}>{Colors.ENDC} "
                    
                    user_input = input(prompt).strip()
                    
                    if not user_input:
                        continue
                    
                    # 处理命令
                    if user_input.startswith('/'):
                        if not self.execute_command(user_input):
                            break
                    else:
                        self.chat_with_agent(user_input)
                
                except KeyboardInterrupt:
                    print(f"\n{Colors.WARNING}使用 /quit 退出或 /help 查看帮助{Colors.ENDC}")
                except EOFError:
                    break
        
        except Exception as e:
            self.print_error(f"运行时错误: {e}")
        
        finally:
            print(f"\n{Colors.OKGREEN}感谢使用 Simple DeepAgent CLI！{Colors.ENDC}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Simple DeepAgent CLI - 简化版AI编程助手",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('--version', action='version', version='Simple DeepAgent CLI 1.0.0')
    parser.add_argument('--load-env', action='store_true', help='启动前重新加载环境变量')
    
    args = parser.parse_args()
    
    if args.load_env:
        print("🔄 重新加载环境变量...")
        os.system("python setup_env.py load")
    
    # 启动CLI
    cli = SimpleDeepAgentCLI()
    cli.run()

if __name__ == "__main__":
    main()

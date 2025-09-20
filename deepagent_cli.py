#!/usr/bin/env python3
"""
DeepAgent CLI - 类似Claude Code的命令行交互工具
提供强大的AI编程助手命令行界面
"""

import os
import sys
import json
import argparse
import readline
import atexit
import tempfile
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import textwrap

# 添加deepagent_code到路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

try:
    from deepagent_code.agent import create_deep_code_agent
    try:
        from deepagent_code.config import config_manager
        CONFIG_MANAGER_AVAILABLE = True
    except ImportError:
        CONFIG_MANAGER_AVAILABLE = False
    DEEPAGENT_AVAILABLE = True
except ImportError as e:
    print(f"导入错误: {e}")
    DEEPAGENT_AVAILABLE = False
    CONFIG_MANAGER_AVAILABLE = False

# 颜色和样式定义
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

class DeepAgentCLI:
    """DeepAgent命令行界面"""
    
    def __init__(self):
        self.agent = None
        self.session_state = None
        self.history_file = Path.home() / ".deepagent_history"
        self.config_file = Path.home() / ".deepagent_config.json"
        self.current_project = None
        self.workspace_files = {}
        
        # 设置命令历史
        self.setup_history()
        
        # 加载配置
        self.load_config()
        
        # 初始化智能体
        self.initialize_agent()
    
    def setup_history(self):
        """设置命令历史"""
        try:
            if self.history_file.exists():
                readline.read_history_file(str(self.history_file))
            
            # 设置历史文件大小限制
            readline.set_history_length(1000)
            
            # 注册退出时保存历史
            atexit.register(self.save_history)
            
        except ImportError:
            # Windows上可能没有readline
            pass
    
    def save_history(self):
        """保存命令历史"""
        try:
            readline.write_history_file(str(self.history_file))
        except (ImportError, OSError):
            pass
    
    def load_config(self):
        """加载配置文件"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            except Exception:
                self.config = {}
        else:
            self.config = {}
    
    def save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.print_error(f"保存配置失败: {e}")
    
    def initialize_agent(self):
        """初始化DeepAgent智能体"""
        if not DEEPAGENT_AVAILABLE:
            self.print_error("DeepAgent Code未正确安装")
            return False
        
        try:
            # 检查API配置 - 使用更宽松的检查
            api_configured = False
            
            if CONFIG_MANAGER_AVAILABLE:
                try:
                    api_configured = config_manager.is_configured()
                except Exception:
                    # 如果config_manager有问题，回退到环境变量检查
                    pass
            
            # 如果配置管理器不可用，直接检查环境变量
            if not api_configured:
                anthropic_key = os.getenv('ANTHROPIC_API_KEY')
                openai_key = os.getenv('OPENAI_API_KEY')
                openai_base = os.getenv('OPENAI_BASE_URL')
                
                api_configured = bool(anthropic_key or (openai_key and openai_base))
            
            if not api_configured:
                self.print_warning("API密钥未配置，将使用模拟模式")
                self.print_info("如需使用真实AI，请运行 'python setup_env.py setup' 配置API密钥")
                # 继续使用模拟模式，不返回False
            
            # 创建智能体
            self.agent = create_deep_code_agent(
                custom_instructions="""
你是一个专业的AI编程助手，类似于Claude Code。你具备以下能力：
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
            if hasattr(self.agent, 'initial_state'):
                self.session_state = self.agent.initial_state.copy()
            else:
                # 如果没有initial_state，创建一个基础状态
                self.session_state = {
                    'messages': [],
                    'todos': [],
                    'files': {},
                    'conversation_id': f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                }
            
            return True
            
        except Exception as e:
            self.print_error(f"初始化智能体失败: {e}")
            self.print_info("请检查:")
            self.print_info("1. 环境变量是否正确设置")
            self.print_info("2. API密钥是否有效")
            self.print_info("3. 网络连接是否正常")
            return False
    
    def print_banner(self):
        """打印欢迎横幅"""
        banner = f"""
{Colors.OKBLUE}{Colors.BOLD}
╔══════════════════════════════════════════════════════════════╗
║                      DeepAgent CLI                           ║
║                  AI编程助手命令行工具00                         ║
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
    
    def format_response(self, response: str) -> str:
        """格式化AI响应"""
        # 简单的Markdown风格格式化
        lines = response.split('\n')
        formatted_lines = []
        
        for line in lines:
            if line.startswith('# '):
                formatted_lines.append(f"{Colors.BOLD}{Colors.HEADER}{line}{Colors.ENDC}")
            elif line.startswith('## '):
                formatted_lines.append(f"{Colors.BOLD}{Colors.OKBLUE}{line}{Colors.ENDC}")
            elif line.startswith('### '):
                formatted_lines.append(f"{Colors.BOLD}{line}{Colors.ENDC}")
            elif line.startswith('```'):
                if line == '```':
                    formatted_lines.append(f"{Colors.OKCYAN}{line}{Colors.ENDC}")
                else:
                    formatted_lines.append(f"{Colors.OKCYAN}{line}{Colors.ENDC}")
            elif line.strip().startswith('- ') or line.strip().startswith('* '):
                formatted_lines.append(f"{Colors.OKGREEN}{line}{Colors.ENDC}")
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines)
    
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
        
        elif command == '/history':
            self.show_history()
        
        elif command.startswith('/project'):
            self.handle_project_command(command)
        
        elif command.startswith('/files'):
            self.handle_files_command(command)
        
        elif command.startswith('/config'):
            self.handle_config_command(command)
        
        elif command == '/reset':
            self.reset_session()
        
        elif command.startswith('/save'):
            self.handle_save_command(command)
        
        elif command.startswith('/load'):
            self.handle_load_command(command)
        
        else:
            self.print_error(f"未知命令: {command}")
            self.print_info("使用 /help 查看可用命令")
        
        return True
    
    def show_help(self):
        """显示帮助信息"""
        help_text = f"""
{Colors.BOLD}DeepAgent CLI 命令帮助{Colors.ENDC}

{Colors.OKBLUE}基础命令:{Colors.ENDC}
  /help                显示此帮助信息
  /quit, /exit, /q     退出程序
  /clear               清屏
  /status              显示当前状态
  /reset               重置会话

{Colors.OKBLUE}项目管理:{Colors.ENDC}
  /project init <name> 初始化新项目
  /project info        显示项目信息
  /project list        列出工作区文件

{Colors.OKBLUE}文件操作:{Colors.ENDC}
  /files list          列出工作区文件
  /files show <path>   显示文件内容
  /files edit <path>   编辑文件

{Colors.OKBLUE}配置管理:{Colors.ENDC}
  /config show         显示当前配置
  /config set <key> <value>  设置配置项

{Colors.OKBLUE}会话管理:{Colors.ENDC}
  /save <name>         保存当前会话
  /load <name>         加载保存的会话
  /history             显示对话历史

{Colors.OKGREEN}使用技巧:{Colors.ENDC}
  • 直接输入问题开始对话
  • 支持多行输入，空行结束
  • 使用Ctrl+C快速退出
  • 会话状态会自动保存
"""
        print(help_text)
    
    def show_status(self):
        """显示当前状态"""
        status = f"""
{Colors.BOLD}当前状态{Colors.ENDC}

{Colors.OKBLUE}智能体状态:{Colors.ENDC} {'✅ 已连接' if self.agent else '❌ 未连接'}
{Colors.OKBLUE}当前项目:{Colors.ENDC} {self.current_project or '无'}
{Colors.OKBLUE}工作区文件:{Colors.ENDC} {len(self.workspace_files)} 个
{Colors.OKBLUE}配置文件:{Colors.ENDC} {self.config_file}
"""
        
        if self.session_state:
            todos = self.session_state.get('todos', [])
            completed_todos = len([t for t in todos if t.get('status') == 'completed'])
            status += f"{Colors.OKBLUE}任务状态:{Colors.ENDC} {completed_todos}/{len(todos)} 完成\n"
        
        print(status)
    
    def show_history(self):
        """显示对话历史"""
        if not self.session_state or 'messages' not in self.session_state:
            self.print_info("暂无对话历史")
            return
        
        messages = self.session_state['messages']
        print(f"\n{Colors.BOLD}对话历史 (最近10条):{Colors.ENDC}")
        
        for i, msg in enumerate(messages[-10:], 1):
            role = msg.get('role', 'unknown')
            content = msg.get('content', '')
            timestamp = msg.get('timestamp', '')
            
            role_color = Colors.OKGREEN if role == 'user' else Colors.OKCYAN
            print(f"{i}. {role_color}[{role}]{Colors.ENDC} {content[:100]}...")
    
    def handle_project_command(self, command: str):
        """处理项目相关命令"""
        parts = command.split()
        
        if len(parts) < 2:
            self.print_error("项目命令格式: /project <action> [args]")
            return
        
        action = parts[1]
        
        if action == 'init' and len(parts) >= 3:
            project_name = parts[2]
            self.init_project(project_name)
        
        elif action == 'info':
            self.show_project_info()
        
        elif action == 'list':
            self.list_workspace_files()
        
        else:
            self.print_error(f"未知项目操作: {action}")
    
    def init_project(self, name: str):
        """初始化项目"""
        self.current_project = name
        self.print_success(f"项目 '{name}' 已初始化")
        
        if self.agent and self.session_state:
            try:
                result = self.agent.invoke(
                    f"初始化一个名为 '{name}' 的项目，请设置项目上下文并创建基础项目结构。",
                    state=self.session_state
                )
                self.session_state = result
                self.workspace_files = result.get('files', {})
                self.print_success(f"项目结构已创建，包含 {len(self.workspace_files)} 个文件")
            except Exception as e:
                self.print_error(f"项目初始化失败: {e}")
    
    def show_project_info(self):
        """显示项目信息"""
        if not self.current_project:
            self.print_info("当前无活动项目")
            return
        
        info = f"""
{Colors.BOLD}项目信息{Colors.ENDC}

{Colors.OKBLUE}项目名称:{Colors.ENDC} {self.current_project}
{Colors.OKBLUE}文件数量:{Colors.ENDC} {len(self.workspace_files)}
{Colors.OKBLUE}创建时间:{Colors.ENDC} {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        print(info)
    
    def list_workspace_files(self):
        """列出工作区文件"""
        if not self.workspace_files:
            self.print_info("工作区暂无文件")
            return
        
        print(f"\n{Colors.BOLD}工作区文件:{Colors.ENDC}")
        for i, (path, content) in enumerate(self.workspace_files.items(), 1):
            size = len(content.encode('utf-8'))
            print(f"  {i}. {Colors.OKCYAN}{path}{Colors.ENDC} ({size:,} bytes)")
    
    def handle_files_command(self, command: str):
        """处理文件相关命令"""
        parts = command.split()
        
        if len(parts) < 2:
            self.print_error("文件命令格式: /files <action> [path]")
            return
        
        action = parts[1]
        
        if action == 'list':
            self.list_workspace_files()
        
        elif action == 'show' and len(parts) >= 3:
            file_path = ' '.join(parts[2:])
            self.show_file_content(file_path)
        
        elif action == 'edit' and len(parts) >= 3:
            file_path = ' '.join(parts[2:])
            self.edit_file(file_path)
        
        else:
            self.print_error(f"未知文件操作: {action}")
    
    def show_file_content(self, file_path: str):
        """显示文件内容"""
        if file_path not in self.workspace_files:
            self.print_error(f"文件不存在: {file_path}")
            return
        
        content = self.workspace_files[file_path]
        print(f"\n{Colors.BOLD}文件: {file_path}{Colors.ENDC}")
        print(f"{Colors.OKCYAN}{'='*60}{Colors.ENDC}")
        
        # 语法高亮（简单实现）
        if file_path.endswith('.py'):
            print(f"{Colors.OKGREEN}{content}{Colors.ENDC}")
        else:
            print(content)
        
        print(f"{Colors.OKCYAN}{'='*60}{Colors.ENDC}")
    
    def edit_file(self, file_path: str):
        """编辑文件"""
        if file_path not in self.workspace_files:
            self.print_error(f"文件不存在: {file_path}")
            return
        
        # 使用系统编辑器
        with tempfile.NamedTemporaryFile(mode='w', suffix=Path(file_path).suffix, delete=False) as f:
            f.write(self.workspace_files[file_path])
            temp_path = f.name
        
        try:
            editor = os.environ.get('EDITOR', 'nano')
            subprocess.run([editor, temp_path])
            
            # 读取修改后的内容
            with open(temp_path, 'r', encoding='utf-8') as f:
                new_content = f.read()
            
            self.workspace_files[file_path] = new_content
            self.print_success(f"文件 {file_path} 已更新")
            
        except Exception as e:
            self.print_error(f"编辑文件失败: {e}")
        finally:
            os.unlink(temp_path)
    
    def handle_config_command(self, command: str):
        """处理配置命令"""
        parts = command.split()
        
        if len(parts) < 2:
            self.print_error("配置命令格式: /config <action> [args]")
            return
        
        action = parts[1]
        
        if action == 'show':
            self.show_config()
        
        elif action == 'set' and len(parts) >= 4:
            key = parts[2]
            value = ' '.join(parts[3:])
            self.set_config(key, value)
        
        else:
            self.print_error(f"未知配置操作: {action}")
    
    def show_config(self):
        """显示配置"""
        print(f"\n{Colors.BOLD}当前配置:{Colors.ENDC}")
        for key, value in self.config.items():
            print(f"  {Colors.OKBLUE}{key}:{Colors.ENDC} {value}")
    
    def set_config(self, key: str, value: str):
        """设置配置"""
        self.config[key] = value
        self.save_config()
        self.print_success(f"配置 {key} 已设置为 {value}")
    
    def reset_session(self):
        """重置会话"""
        if self.agent:
            self.session_state = self.agent.initial_state.copy()
            self.workspace_files = {}
            self.current_project = None
            self.print_success("会话已重置")
        else:
            self.print_error("智能体未初始化")
    
    def handle_save_command(self, command: str):
        """处理保存命令"""
        parts = command.split()
        if len(parts) < 2:
            self.print_error("保存命令格式: /save <name>")
            return
        
        name = parts[1]
        self.save_session(name)
    
    def handle_load_command(self, command: str):
        """处理加载命令"""
        parts = command.split()
        if len(parts) < 2:
            self.print_error("加载命令格式: /load <name>")
            return
        
        name = parts[1]
        self.load_session(name)
    
    def save_session(self, name: str):
        """保存会话"""
        session_data = {
            'state': self.session_state,
            'workspace_files': self.workspace_files,
            'current_project': self.current_project,
            'timestamp': datetime.now().isoformat()
        }
        
        sessions_dir = Path.home() / ".deepagent_sessions"
        sessions_dir.mkdir(exist_ok=True)
        
        session_file = sessions_dir / f"{name}.json"
        
        try:
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)
            self.print_success(f"会话已保存为 {name}")
        except Exception as e:
            self.print_error(f"保存会话失败: {e}")
    
    def load_session(self, name: str):
        """加载会话"""
        sessions_dir = Path.home() / ".deepagent_sessions"
        session_file = sessions_dir / f"{name}.json"
        
        if not session_file.exists():
            self.print_error(f"会话文件不存在: {name}")
            return
        
        try:
            with open(session_file, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            
            self.session_state = session_data.get('state', {})
            self.workspace_files = session_data.get('workspace_files', {})
            self.current_project = session_data.get('current_project')
            
            self.print_success(f"会话 {name} 已加载")
        except Exception as e:
            self.print_error(f"加载会话失败: {e}")
    
    def get_multi_line_input(self, prompt: str) -> str:
        """获取多行输入"""
        lines = []
        print(f"{Colors.OKGREEN}{prompt}{Colors.ENDC}")
        print(f"{Colors.OKCYAN}(输入空行结束，Ctrl+C取消){Colors.ENDC}")
        
        try:
            while True:
                line = input("  ")
                if line.strip() == "":
                    break
                lines.append(line)
        except KeyboardInterrupt:
            print(f"\n{Colors.WARNING}输入取消{Colors.ENDC}")
            return ""
        
        return '\n'.join(lines)
    
    def chat_with_agent(self, user_input: str):
        """与智能体对话"""
        if not self.agent:
            self.print_error("智能体未初始化")
            return
        
        try:
            print(f"\n{Colors.OKCYAN}🤖 正在思考...{Colors.ENDC}")
            
            # 优先使用流式事件接口（持续推进，直到最终结果）
            if hasattr(self.agent, "stream_invoke") and callable(getattr(self.agent, "stream_invoke")):
                final_state = None
                for event in self.agent.stream_invoke(user_input, state=self.session_state):
                    et = event.get("type")
                    if et == "status":
                        print(f"{Colors.OKBLUE}• {event.get('content','')}{Colors.ENDC}")
                    elif et == "plan":
                        steps = event.get("steps", [])
                        if steps:
                            print(f"{Colors.BOLD}📝 计划步骤（共 {len(steps)} 步）：{Colors.ENDC}")
                            for idx, s in enumerate(steps, 1):
                                print(f"  {idx}. {s}")
                    elif et == "step_start":
                        idx = event.get("index", 0) + 1
                        title = event.get("title", "")
                        print(f"{Colors.OKCYAN}▶ 开始步骤 {idx}: {title}{Colors.ENDC}")
                    elif et == "step_complete":
                        idx = event.get("index", 0) + 1
                        title = event.get("title", "")
                        print(f"{Colors.OKGREEN}✓ 完成步骤 {idx}: {title}{Colors.ENDC}")
                    elif et == "final_result":
                        # 打印最终AI输出
                        content = event.get("content", "")
                        if content:
                            print(f"\n{Colors.BOLD}🤖 DeepAgent:{Colors.ENDC}")
                            print(self.format_response(content))
                        final_state = event.get("final_state")
                    else:
                        # 未知事件类型，直接打印
                        print(event)

                # 更新本地状态与工作区
                if final_state is not None:
                    self.session_state = final_state
                    if 'files' in final_state:
                        self.workspace_files.update(final_state['files'])
                    
                    # 显示任务进度
                    todos = final_state.get('todos', [])
                    if todos:
                        completed = len([t for t in todos if t.get('status') == 'completed'])
                        total = len(todos)
                        if total > 0:
                            print(f"\n{Colors.OKGREEN}📋 任务进度: {completed}/{total} 完成{Colors.ENDC}")
            else:
                # 回退到原有的同步调用
                result = self.agent.invoke(user_input, state=self.session_state)
                self.session_state = result
                
                # 更新工作区文件
                if 'files' in result:
                    self.workspace_files.update(result['files'])
                
                # 获取最新的AI响应
                messages = result.get('messages', [])
                if messages:
                    last_message = messages[-1]
                    if hasattr(last_message, 'content'):
                        response = last_message.content
                    elif isinstance(last_message, dict):
                        response = last_message.get('content', str(last_message))
                    else:
                        response = str(last_message)
                    
                    print(f"\n{Colors.BOLD}🤖 DeepAgent:{Colors.ENDC}")
                    print(self.format_response(response))
                
                # 显示任务更新
                todos = result.get('todos', [])
                if todos:
                    completed = len([t for t in todos if t.get('status') == 'completed'])
                    total = len(todos)
                    if total > 0:
                        print(f"\n{Colors.OKGREEN}📋 任务进度: {completed}/{total} 完成{Colors.ENDC}")
                
                # 显示文件更新
                new_files = len(result.get('files', {})) - len(self.workspace_files) + len(result.get('files', {}))
                if result.get('files') and len(result['files']) != len(self.workspace_files):
                    print(f"{Colors.OKGREEN}📁 工作区已更新: {len(result.get('files', {}))} 个文件{Colors.ENDC}")
            
        except KeyboardInterrupt:
            print(f"\n{Colors.WARNING}操作被中断{Colors.ENDC}")
        except Exception as e:
            self.print_error(f"处理请求时出错: {e}")
    
    def run(self):
        """运行CLI主循环"""
        self.print_banner()
        
        if not self.agent:
            self.print_error("无法初始化智能体，请检查配置")
            return
        
        try:
            while True:
                try:
                    # 显示提示符
                    project_indicator = f"({self.current_project})" if self.current_project else ""
                    prompt = f"{Colors.BOLD}DeepAgent{project_indicator}>{Colors.ENDC} "
                    
                    user_input = input(prompt).strip()
                    
                    if not user_input:
                        continue
                    
                    # 处理命令
                    if user_input.startswith('/'):
                        if not self.execute_command(user_input):
                            break
                    else:
                        # 检查是否需要多行输入
                        if user_input.endswith('\\'):
                            user_input = user_input[:-1] + '\n' + self.get_multi_line_input("继续输入:")
                        
                        if user_input:
                            self.chat_with_agent(user_input)
                
                except KeyboardInterrupt:
                    print(f"\n{Colors.WARNING}使用 /quit 退出或 /help 查看帮助{Colors.ENDC}")
                except EOFError:
                    break
        
        except Exception as e:
            self.print_error(f"运行时错误: {e}")
        
        finally:
            print(f"\n{Colors.OKGREEN}感谢使用 DeepAgent CLI！{Colors.ENDC}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="DeepAgent CLI - AI编程助手命令行工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  deepagent                    # 启动交互模式
  deepagent --version          # 显示版本信息
  deepagent --configure        # 配置API密钥
        """
    )
    
    parser.add_argument('--version', action='version', version='DeepAgent CLI 1.0.0')
    parser.add_argument('--configure', action='store_true', help='配置API密钥')
    parser.add_argument('--no-banner', action='store_true', help='不显示启动横幅')
    
    args = parser.parse_args()
    
    if args.configure:
        # 配置模式
        print("🔧 DeepAgent CLI 配置")
        if DEEPAGENT_AVAILABLE and CONFIG_MANAGER_AVAILABLE:
            try:
                config_manager.interactive_setup()
                print("✅ 配置完成")
            except Exception as e:
                print(f"❌ 配置失败: {e}")
                print("💡 建议使用: python setup_env.py setup")
        else:
            print("❌ 配置管理器不可用")
            print("💡 请使用: python setup_env.py setup")
        return
    
    # 启动CLI
    cli = DeepAgentCLI()
    cli.run()

if __name__ == "__main__":
    main()

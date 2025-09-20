#!/usr/bin/env python3
"""
修复版增强DeepAgent CLI - 解决invoke问题并添加记忆功能
支持自动任务执行能力和类似claude.md的记忆系统
"""

import os
import sys
import json
import argparse
import readline
import atexit
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

# 添加deepagent_code到路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# 直接导入需要的模块，绕过有问题的__init__.py
try:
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

class TaskStatus:
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    WAITING_CONFIRMATION = "waiting_confirmation"
    CANCELLED = "cancelled"

class MemorySystem:
    """类似Claude.md的记忆系统"""
    
    def __init__(self, memory_dir: Path = None):
        self.memory_dir = memory_dir or Path.home() / ".deepagent_memory"
        self.memory_dir.mkdir(exist_ok=True)
        
        # 记忆文件
        self.session_memory_file = self.memory_dir / "session_memory.md"
        self.global_memory_file = self.memory_dir / "global_memory.md"
        self.project_memories_dir = self.memory_dir / "projects"
        self.project_memories_dir.mkdir(exist_ok=True)
        
        # 加载现有记忆
        self.session_memory = self._load_memory(self.session_memory_file)
        self.global_memory = self._load_memory(self.global_memory_file)
        
    def _load_memory(self, file_path: Path) -> str:
        """加载记忆文件"""
        try:
            if file_path.exists():
                return file_path.read_text(encoding='utf-8')
            return ""
        except Exception as e:
            print(f"⚠️ 加载记忆文件失败: {e}")
            return ""
    
    def _save_memory(self, file_path: Path, content: str):
        """保存记忆文件"""
        try:
            file_path.write_text(content, encoding='utf-8')
        except Exception as e:
            print(f"⚠️ 保存记忆文件失败: {e}")
    
    def add_session_memory(self, title: str, content: str, category: str = "general"):
        """添加会话记忆"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        memory_entry = f"""
## {title} ({category})
*时间: {timestamp}*

{content}

---
"""
        self.session_memory += memory_entry
        self._save_memory(self.session_memory_file, self.session_memory)
    
    def add_global_memory(self, title: str, content: str, category: str = "knowledge"):
        """添加全局记忆"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        memory_entry = f"""
## {title} ({category})
*时间: {timestamp}*

{content}

---
"""
        self.global_memory += memory_entry
        self._save_memory(self.global_memory_file, self.global_memory)
    
    def add_project_memory(self, project_name: str, title: str, content: str, category: str = "development"):
        """添加项目特定记忆"""
        project_file = self.project_memories_dir / f"{project_name}.md"
        
        # 加载项目记忆
        project_memory = self._load_memory(project_file)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        memory_entry = f"""
## {title} ({category})
*时间: {timestamp}*

{content}

---
"""
        project_memory += memory_entry
        self._save_memory(project_file, project_memory)
    
    def search_memory(self, query: str, include_session: bool = True, include_global: bool = True, project_name: str = None) -> List[Dict[str, str]]:
        """搜索记忆"""
        results = []
        query_lower = query.lower()
        
        # 搜索会话记忆
        if include_session and query_lower in self.session_memory.lower():
            results.append({
                "type": "session",
                "content": self._extract_relevant_sections(self.session_memory, query_lower),
                "source": "当前会话"
            })
        
        # 搜索全局记忆
        if include_global and query_lower in self.global_memory.lower():
            results.append({
                "type": "global", 
                "content": self._extract_relevant_sections(self.global_memory, query_lower),
                "source": "全局知识库"
            })
        
        # 搜索项目记忆
        if project_name:
            project_file = self.project_memories_dir / f"{project_name}.md"
            project_memory = self._load_memory(project_file)
            if query_lower in project_memory.lower():
                results.append({
                    "type": "project",
                    "content": self._extract_relevant_sections(project_memory, query_lower),
                    "source": f"项目: {project_name}"
                })
        
        return results
    
    def _extract_relevant_sections(self, content: str, query: str) -> str:
        """提取相关的记忆片段"""
        lines = content.split('\n')
        relevant_lines = []
        context_size = 5
        
        for i, line in enumerate(lines):
            if query in line.lower():
                # 添加上下文
                start = max(0, i - context_size)
                end = min(len(lines), i + context_size + 1)
                relevant_lines.extend(lines[start:end])
                relevant_lines.append("...")
        
        return '\n'.join(relevant_lines)
    
    def get_memory_summary(self) -> Dict[str, Any]:
        """获取记忆系统摘要"""
        session_lines = len(self.session_memory.split('\n'))
        global_lines = len(self.global_memory.split('\n'))
        
        project_files = list(self.project_memories_dir.glob("*.md"))
        
        return {
            "session_memory_lines": session_lines,
            "global_memory_lines": global_lines,
            "project_memories": len(project_files),
            "total_memory_files": 2 + len(project_files),
            "memory_directory": str(self.memory_dir)
        }
    
    def clear_session_memory(self):
        """清空会话记忆"""
        self.session_memory = ""
        self._save_memory(self.session_memory_file, self.session_memory)
    
    def export_all_memory(self) -> str:
        """导出所有记忆为单个文件"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        export_content = f"""# DeepAgent 记忆导出
导出时间: {timestamp}

## 会话记忆
{self.session_memory}

## 全局记忆  
{self.global_memory}

## 项目记忆
"""
        
        # 添加所有项目记忆
        for project_file in self.project_memories_dir.glob("*.md"):
            project_name = project_file.stem
            project_content = self._load_memory(project_file)
            export_content += f"""
### 项目: {project_name}
{project_content}
"""
        
        return export_content

class EnhancedDeepAgentCLI:
    """修复版增强DeepAgent命令行界面 - 支持自动任务执行和记忆功能"""
    
    def __init__(self):
        self.agent = None
        self.session_state = {}
        self.history_file = Path.home() / ".deepagent_history"
        self.current_project = None
        self.auto_mode = True  # 自动执行模式
        self.task_execution_delay = 2  # 任务间延迟秒数
        self.pending_confirmation = None  # 等待确认的任务
        
        # 初始化记忆系统
        self.memory = MemorySystem()
        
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
            
            # 检查API配置
            has_anthropic = anthropic_key and anthropic_key.strip()
            has_openai = openai_key and openai_key.strip() and openai_base and openai_base.strip()
            
            if not (has_anthropic or has_openai):
                self.print_warning("API密钥未配置，将使用模拟模式")
                self.print_info("如需使用真实AI，请运行 'python setup_env.py setup' 配置API密钥")
                # 继续使用模拟模式，不返回False
            
            # 显示配置信息
            if anthropic_key:
                self.print_info(f"使用 Anthropic API")
            elif openai_key and openai_base:
                self.print_info(f"使用 OpenAI兼容API: {openai_base}")
                if model_name:
                    self.print_info(f"模型: {model_name}")
            
            # 加载记忆到自定义指令中
            memory_context = self._build_memory_context()
            
            # 创建智能体
            self.agent = create_deep_code_agent(
                custom_instructions=f"""
你是一个专业的AI编程助手，具有自动任务执行能力和记忆功能。你需要：

## 核心能力
1. **任务规划**: 接收用户需求后，自动分解为具体的可执行任务
2. **任务执行**: 自动逐步执行任务，无需用户干预
3. **进度报告**: 清楚地报告每个任务的执行状态和结果
4. **记忆管理**: 自动保存重要信息到记忆系统，并在需要时检索相关记忆

## 记忆系统使用
- **会话记忆**: 保存当前会话中的重要发现和决策
- **全局记忆**: 保存可重用的知识和最佳实践  
- **项目记忆**: 保存特定项目的上下文和进展
- **记忆检索**: 在回答问题前先检索相关记忆

## 当前记忆上下文
{memory_context}

## 用户确认原则
仅在以下情况下要求用户确认：
- 重要的架构决策（如选择技术栈）
- 可能影响数据的操作（如删除文件）
- 需要外部资源的操作（如部署到服务器）
- 有多个可选方案时

**重要：每次回复都必须包含当前的任务进度**
格式：📋 任务进度: X/Y 完成

**任务执行格式**:
当你完成一个任务时，请按以下格式输出：
```
[TASK_COMPLETED] 任务名称
状态: completed
结果: 具体的执行结果描述
📋 任务进度: X/Y 完成
下一步: 下个任务的简要说明
```

当需要用户确认时，请使用：
```
[TASK_WAITING] 任务名称
状态: waiting_confirmation
原因: 需要确认的具体原因
选项: A) 选项1 B) 选项2 C) 选项3
📋 任务进度: X/Y 完成
```

**规划任务时的格式**:
当你规划任务时，请明确列出所有任务：
```
我为您规划了以下任务：
1. 任务1描述
2. 任务2描述
3. 任务3描述
...
📋 任务进度: 0/N 完成
```

**记忆操作格式**:
当你想要保存重要信息到记忆时：
```
[MEMORY_SAVE] 记忆类型
标题: 记忆标题
内容: 要保存的内容
分类: knowledge/solution/decision/pattern
```

当你需要检索记忆时：
```
[MEMORY_SEARCH] 检索关键词
```

请用中文回复，保持专业和高效。自动推进任务执行，减少不必要的等待。
**始终在回复末尾显示当前任务进度**。
""",
                enable_subagents=True
            )
            
            # 初始化会话状态 
            self.session_state = {
                'messages': [],
                'todos': [],
                'files': {},
                'conversation_id': f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'auto_execution': True,
                'current_task_index': 0,
                'execution_metrics': {}  # 确保这个键存在
            }
            
            self.print_success("智能体初始化成功")
            self.print_info("🤖 自动任务执行模式已启用")
            self.print_info("🧠 记忆系统已激活")
            return True
            
        except Exception as e:
            self.print_error(f"初始化智能体失败: {e}")
            self.print_info("请检查:")
            self.print_info("1. 运行 'python setup_env.py load' 加载环境变量")
            self.print_info("2. 检查API密钥是否有效")
            self.print_info("3. 确认网络连接正常")
            return False
    
    def _build_memory_context(self) -> str:
        """构建记忆上下文"""
        memory_summary = self.memory.get_memory_summary()
        
        context = f"""
### 记忆系统状态
- 会话记忆: {memory_summary['session_memory_lines']} 行
- 全局记忆: {memory_summary['global_memory_lines']} 行  
- 项目记忆: {memory_summary['project_memories']} 个项目

### 最近的重要记忆
"""
        
        # 添加最近的会话记忆（最后500字符）
        if self.memory.session_memory:
            recent_session = self.memory.session_memory[-500:]
            context += f"\n**会话记忆片段:**\n{recent_session}\n"
        
        # 添加相关的全局记忆片段
        if self.memory.global_memory:
            recent_global = self.memory.global_memory[-300:]
            context += f"\n**全局记忆片段:**\n{recent_global}\n"
        
        return context
    
    def print_banner(self):
        """打印欢迎横幅"""
        banner = f"""
{Colors.OKBLUE}{Colors.BOLD}
╔══════════════════════════════════════════════════════════════╗
║               Enhanced DeepAgent CLI v2.0                   ║
║         AI编程助手 - 自动执行 + 记忆系统版本                    ║
║                                                              ║
║  🤖 智能规划  ⚡ 自动执行  🔄 进度跟踪  ✋ 智能确认  🧠 记忆系统    ║
╚══════════════════════════════════════════════════════════════╝
{Colors.ENDC}

{Colors.OKCYAN}特色功能:{Colors.ENDC}
  • 🎯 自动任务分解和执行
  • 📊 实时进度跟踪
  • ⏸️  智能暂停等待确认
  • 🔄 连续任务推进
  • 🧠 Claude.md式记忆系统
  • 💾 会话/全局/项目记忆管理

{Colors.OKCYAN}记忆系统:{Colors.ENDC}
  • 自动保存重要信息和决策
  • 智能检索相关历史知识
  • 项目特定的上下文管理
  • 跨会话的知识积累

{Colors.OKCYAN}使用方法:{Colors.ENDC}
  • 直接描述您的需求，AI将自动规划和执行
  • 使用 /help 查看所有命令
  • 使用 /memory 查看记忆系统状态
  • 使用 /auto toggle 切换自动执行模式
  • 使用 /quit 或 Ctrl+C 退出

{Colors.OKGREEN}开始描述您的项目需求吧！{Colors.ENDC}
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
    
    def print_task_status(self, task_name: str, status: str, details: str = ""):
        """打印任务状态"""
        status_icons = {
            TaskStatus.PENDING: "⏳",
            TaskStatus.IN_PROGRESS: "🔄", 
            TaskStatus.COMPLETED: "✅",
            TaskStatus.WAITING_CONFIRMATION: "⏸️",
            TaskStatus.CANCELLED: "❌"
        }
        
        icon = status_icons.get(status, "❓")
        print(f"{Colors.BOLD}{icon} {task_name}{Colors.ENDC} - {status}")
        if details:
            print(f"   {details}")
    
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
        
        elif command.startswith('/auto'):
            self.handle_auto_command(command)
        
        elif command == '/tasks':
            self.show_tasks()
        
        elif command.startswith('/confirm'):
            self.handle_confirmation(command)
        
        elif command == '/next':
            self.execute_next_task()
        
        elif command.startswith('/memory'):
            self.handle_memory_command(command)
        
        elif command.startswith('/project'):
            self.handle_project_command(command)
        
        else:
            self.print_error(f"未知命令: {command}")
            self.print_info("使用 /help 查看可用命令")
        
        return True
    
    def handle_memory_command(self, command: str):
        """处理记忆相关命令"""
        parts = command.split()
        
        if len(parts) == 1 or parts[1] == 'status':
            self.show_memory_status()
        elif parts[1] == 'search' and len(parts) > 2:
            query = ' '.join(parts[2:])
            self.search_memory(query)
        elif parts[1] == 'clear' and len(parts) > 2:
            if parts[2] == 'session':
                self.memory.clear_session_memory()
                self.print_success("会话记忆已清空")
        elif parts[1] == 'export':
            self.export_memory()
        else:
            self.print_error("记忆命令格式: /memory [status|search <query>|clear session|export]")
    
    def handle_project_command(self, command: str):
        """处理项目相关命令"""
        parts = command.split()
        
        if len(parts) >= 3 and parts[1] == 'set':
            project_name = parts[2]
            self.current_project = project_name
            self.print_success(f"当前项目设置为: {project_name}")
            
            # 保存项目设置到记忆
            self.memory.add_session_memory(
                "项目设置",
                f"当前工作项目设置为: {project_name}",
                "project"
            )
        elif len(parts) == 1 or parts[1] == 'current':
            if self.current_project:
                self.print_info(f"当前项目: {self.current_project}")
            else:
                self.print_info("未设置当前项目")
        else:
            self.print_error("项目命令格式: /project [set <name>|current]")
    
    def show_memory_status(self):
        """显示记忆系统状态"""
        summary = self.memory.get_memory_summary()
        
        status = f"""
{Colors.BOLD}🧠 记忆系统状态{Colors.ENDC}

{Colors.OKBLUE}会话记忆:{Colors.ENDC} {summary['session_memory_lines']} 行
{Colors.OKBLUE}全局记忆:{Colors.ENDC} {summary['global_memory_lines']} 行
{Colors.OKBLUE}项目记忆:{Colors.ENDC} {summary['project_memories']} 个项目
{Colors.OKBLUE}记忆目录:{Colors.ENDC} {summary['memory_directory']}
{Colors.OKBLUE}总记忆文件:{Colors.ENDC} {summary['total_memory_files']} 个
"""
        print(status)
    
    def search_memory(self, query: str):
        """搜索记忆"""
        results = self.memory.search_memory(
            query, 
            include_session=True, 
            include_global=True,
            project_name=self.current_project
        )
        
        if results:
            print(f"\n{Colors.BOLD}🔍 记忆搜索结果 (关键词: {query}){Colors.ENDC}")
            for i, result in enumerate(results, 1):
                print(f"\n{Colors.OKCYAN}结果 {i} - {result['source']}:{Colors.ENDC}")
                print(result['content'][:300] + "..." if len(result['content']) > 300 else result['content'])
        else:
            self.print_info(f"未找到与 '{query}' 相关的记忆")
    
    def export_memory(self):
        """导出所有记忆"""
        export_content = self.memory.export_all_memory()
        export_file = Path.home() / f"deepagent_memory_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        try:
            export_file.write_text(export_content, encoding='utf-8')
            self.print_success(f"记忆已导出到: {export_file}")
        except Exception as e:
            self.print_error(f"导出失败: {e}")
    
    def show_help(self):
        """显示帮助信息"""
        help_text = f"""
{Colors.BOLD}Enhanced DeepAgent CLI v2.0 命令帮助{Colors.ENDC}

{Colors.OKBLUE}基础命令:{Colors.ENDC}
  /help                显示此帮助信息
  /quit, /exit, /q     退出程序
  /clear               清屏
  /status              显示当前状态
  /reset               重置会话
  /config              显示当前配置
  /reload              重新加载环境变量

{Colors.OKBLUE}任务管理:{Colors.ENDC}
  /tasks               显示任务列表和进度
  /next                手动执行下一个任务
  /auto toggle         切换自动执行模式
  /auto on             启用自动执行
  /auto off            禁用自动执行

{Colors.OKBLUE}确认管理:{Colors.ENDC}
  /confirm A           选择确认选项 A
  /confirm B           选择确认选项 B  
  /confirm C           选择确认选项 C
  /confirm yes         确认继续
  /confirm no          取消操作

{Colors.OKBLUE}记忆系统:{Colors.ENDC}
  /memory              显示记忆系统状态
  /memory search <关键词>  搜索记忆内容
  /memory clear session   清空会话记忆
  /memory export          导出所有记忆

{Colors.OKBLUE}项目管理:{Colors.ENDC}
  /project set <名称>     设置当前项目
  /project current        显示当前项目

{Colors.OKGREEN}使用技巧:{Colors.ENDC}
  • 直接描述需求，AI将自动规划任务
  • 自动模式下任务会连续执行
  • 重要决策时会自动暂停等待确认
  • 可随时切换手动/自动模式
  • AI会自动保存重要信息到记忆系统
  • 跨会话的知识会被保留和重用
"""
        print(help_text)
    
    def show_status(self):
        """显示当前状态"""
        auto_status = "🟢 开启" if self.auto_mode else "🔴 关闭"
        memory_summary = self.memory.get_memory_summary()
        
        status = f"""
{Colors.BOLD}当前状态{Colors.ENDC}

{Colors.OKBLUE}智能体状态:{Colors.ENDC} {'✅ 已连接' if self.agent else '❌ 未连接'}
{Colors.OKBLUE}当前项目:{Colors.ENDC} {self.current_project or '无'}
{Colors.OKBLUE}会话ID:{Colors.ENDC} {self.session_state.get('conversation_id', '未知')}
{Colors.OKBLUE}自动执行:{Colors.ENDC} {auto_status}
{Colors.OKBLUE}执行延迟:{Colors.ENDC} {self.task_execution_delay}秒

{Colors.OKBLUE}记忆系统:{Colors.ENDC}
  会话记忆: {memory_summary['session_memory_lines']} 行
  全局记忆: {memory_summary['global_memory_lines']} 行
  项目记忆: {memory_summary['project_memories']} 个
"""
        
        # 显示任务进度
        todos = self.session_state.get('todos', [])
        if todos:
            completed = len([t for t in todos if t.get('status') == TaskStatus.COMPLETED])
            total = len(todos)
            current_index = self.session_state.get('current_task_index', 0)
            
            status += f"{Colors.OKBLUE}任务进度:{Colors.ENDC} {completed}/{total} 完成\n"
            status += f"{Colors.OKBLUE}当前任务:{Colors.ENDC} {current_index + 1}/{total}\n"
            
            if self.pending_confirmation:
                status += f"{Colors.WARNING}等待确认:{Colors.ENDC} {self.pending_confirmation.get('task_name', '未知')}\n"
        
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
    
    def show_tasks(self):
        """显示任务列表"""
        todos = self.session_state.get('todos', [])
        
        if not todos:
            self.print_info("当前没有任务")
            return
        
        print(f"\n{Colors.BOLD}📋 任务列表:{Colors.ENDC}")
        
        current_index = self.session_state.get('current_task_index', 0)
        
        for i, task in enumerate(todos):
            task_name = task.get('content', f'任务 {i+1}')
            status = task.get('status', TaskStatus.PENDING)
            
            # 标记当前任务
            prefix = "👉 " if i == current_index else "   "
            
            # 状态图标
            status_icons = {
                TaskStatus.PENDING: "⏳",
                TaskStatus.IN_PROGRESS: "🔄",
                TaskStatus.COMPLETED: "✅",
                TaskStatus.WAITING_CONFIRMATION: "⏸️",
                TaskStatus.CANCELLED: "❌"
            }
            
            icon = status_icons.get(status, "❓")
            print(f"{prefix}{i+1}. {icon} {task_name}")
            
            # 显示额外信息
            if task.get('result'):
                print(f"      结果: {task['result']}")
    
    def handle_auto_command(self, command: str):
        """处理自动执行命令"""
        parts = command.split()
        
        if len(parts) < 2:
            print(f"自动执行模式: {'🟢 开启' if self.auto_mode else '🔴 关闭'}")
            return
        
        action = parts[1].lower()
        
        if action == 'toggle':
            self.auto_mode = not self.auto_mode
            status = "开启" if self.auto_mode else "关闭"
            self.print_success(f"自动执行模式已{status}")
            
            if self.auto_mode:
                self.execute_next_task()
                
        elif action == 'on':
            self.auto_mode = True
            self.print_success("自动执行模式已开启")
            self.execute_next_task()
            
        elif action == 'off':
            self.auto_mode = False
            self.print_success("自动执行模式已关闭")
            
        else:
            self.print_error(f"未知的自动执行操作: {action}")
    
    def handle_confirmation(self, command: str):
        """处理用户确认"""
        if not self.pending_confirmation:
            self.print_warning("当前没有等待确认的任务")
            return
        
        parts = command.split()
        if len(parts) < 2:
            self.print_error("请提供确认选项，如: /confirm A")
            return
        
        choice = parts[1].upper()
        
        # 处理确认
        task_name = self.pending_confirmation.get('task_name', '未知任务')
        
        self.print_success(f"已确认选择: {choice}")
        
        # 保存确认决策到记忆
        self.memory.add_session_memory(
            f"用户确认 - {task_name}",
            f"任务: {task_name}\n用户选择: {choice}",
            "decision"
        )
        
        # 继续执行任务
        confirmation_result = f"用户选择: {choice}"
        self.continue_task_with_confirmation(confirmation_result)
        
        self.pending_confirmation = None
        
        # 如果是自动模式，继续执行下一个任务
        if self.auto_mode:
            time.sleep(1)  # 短暂延迟
            self.execute_next_task()
    
    def extract_task_progress_from_response(self, response: str):
        """从AI响应中提取任务进度信息"""
        import re
        
        # 查找任务进度模式 "X/Y 完成" 或 "任务进度: X/Y"
        progress_patterns = [
            r'任务进度[：:]\s*(\d+)/(\d+)\s*完成',
            r'(\d+)/(\d+)\s*完成',
            r'进度[：:]\s*(\d+)/(\d+)',
            r'已完成\s*(\d+)\s*个任务[，,]\s*共\s*(\d+)\s*个',
            r'完成了\s*(\d+)\s*个[，,]\s*还有\s*(\d+)\s*个'
        ]
        
        for pattern in progress_patterns:
            matches = re.findall(pattern, response)
            if matches:
                try:
                    if 'still' in pattern or '还有' in pattern:
                        # "完成了X个，还有Y个" 格式
                        completed, remaining = map(int, matches[0])
                        total = completed + remaining
                    else:
                        # "X/Y" 格式
                        completed, total = map(int, matches[0])
                    
                    # 更新任务列表和进度
                    self.sync_task_progress(completed, total)
                    return True
                except (ValueError, IndexError):
                    continue
        
        # 查找任务列表
        self.extract_task_list_from_response(response)
        return False
    
    def extract_task_list_from_response(self, response: str):
        """从AI响应中提取任务列表"""
        import re
        
        # 查找编号任务列表
        task_patterns = [
            r'(\d+)\.\s*([^\n]+)',  # "1. 任务描述"
            r'第(\d+)步[：:]\s*([^\n]+)',  # "第1步：任务描述"
            r'步骤(\d+)[：:]\s*([^\n]+)',  # "步骤1：任务描述"
        ]
        
        for pattern in task_patterns:
            matches = re.findall(pattern, response)
            if len(matches) >= 3:  # 至少3个任务才认为是任务列表
                new_todos = []
                for i, (num, desc) in enumerate(matches):
                    task = {
                        'id': f'task_{i+1}',
                        'content': desc.strip(),
                        'status': TaskStatus.PENDING,
                        'created_at': datetime.now().isoformat()
                    }
                    new_todos.append(task)
                
                # 如果新任务列表比现有的更完整，则更新
                current_todos = self.session_state.get('todos', [])
                if len(new_todos) > len(current_todos):
                    self.session_state['todos'] = new_todos
                    print(f"\n{Colors.OKGREEN}📋 更新任务列表: 共 {len(new_todos)} 个任务{Colors.ENDC}")
                    
                    # 保存任务规划到记忆
                    task_summary = "\n".join([f"{i+1}. {task['content']}" for i, task in enumerate(new_todos)])
                    self.memory.add_session_memory(
                        "任务规划",
                        f"AI规划的任务列表:\n{task_summary}",
                        "planning"
                    )
                    return True
        return False
    
    def sync_task_progress(self, completed: int, total: int):
        """同步任务进度"""
        todos = self.session_state.get('todos', [])
        
        # 确保有足够的任务
        while len(todos) < total:
            task_num = len(todos) + 1
            todos.append({
                'id': f'task_{task_num}',
                'content': f'任务 {task_num}',
                'status': TaskStatus.PENDING,
                'created_at': datetime.now().isoformat()
            })
        
        # 更新任务状态
        for i in range(min(completed, len(todos))):
            if todos[i]['status'] != TaskStatus.COMPLETED:
                todos[i]['status'] = TaskStatus.COMPLETED
                todos[i]['completed_at'] = datetime.now().isoformat()
        
        # 更新当前任务索引
        self.session_state['current_task_index'] = completed
        self.session_state['todos'] = todos
        
        # 显示更新的进度
        print(f"\n{Colors.OKGREEN}📊 任务进度已更新: {completed}/{total} 完成{Colors.ENDC}")
    
    def detect_task_completion_from_response(self, response: str):
        """智能检测任务是否完成"""
        # 任务完成的关键词
        completion_keywords = [
            '已完成', '完成了', '完成', '已创建', '已实现', '已开发',
            '已添加', '已配置', '成功', '已生成', '已设置', '完毕'
        ]
        
        # 继续执行的关键词  
        continuation_keywords = [
            '下一步', '接下来', '现在', '继续', '开始', '进行'
        ]
        
        # 检查是否包含完成关键词
        has_completion = any(keyword in response for keyword in completion_keywords)
        has_continuation = any(keyword in response for keyword in continuation_keywords)
        
        # 如果有完成词汇且有继续词汇，认为当前任务完成
        if has_completion and has_continuation:
            current_index = self.session_state.get('current_task_index', 0)
            todos = self.session_state.get('todos', [])
            
            if current_index < len(todos):
                todos[current_index]['status'] = TaskStatus.COMPLETED
                todos[current_index]['completed_at'] = datetime.now().isoformat()
                self.session_state['current_task_index'] = current_index + 1
                
                completed = len([t for t in todos if t.get('status') == TaskStatus.COMPLETED])
                total = len(todos)
                print(f"\n{Colors.OKGREEN}✅ 任务完成检测: {completed}/{total} 完成{Colors.ENDC}")
                return True
        
        return False
    
    def show_current_progress(self):
        """显示当前任务进度"""
        todos = self.session_state.get('todos', [])
        if not todos:
            return
        
        completed = len([t for t in todos if t.get('status') == TaskStatus.COMPLETED])
        total = len(todos)
        current_index = self.session_state.get('current_task_index', 0)
        
        # 使用彩色进度条
        if total > 0:
            percentage = (completed / total) * 100
            progress_bar = self.create_progress_bar(completed, total)
            print(f"\n{Colors.BOLD}📋 任务进度: {completed}/{total} 完成 ({percentage:.1f}%){Colors.ENDC}")
            print(f"   {progress_bar}")
            
            # 显示当前任务
            if current_index < len(todos):
                current_task = todos[current_index]
                task_name = current_task.get('content', f'任务 {current_index + 1}')
                status = current_task.get('status', TaskStatus.PENDING)
                
                status_icon = {
                    TaskStatus.PENDING: "⏳",
                    TaskStatus.IN_PROGRESS: "🔄",
                    TaskStatus.COMPLETED: "✅",
                    TaskStatus.WAITING_CONFIRMATION: "⏸️"
                }.get(status, "❓")
                
                print(f"   👉 当前: {status_icon} {task_name}")
    
    def create_progress_bar(self, completed: int, total: int, width: int = 30):
        """创建进度条"""
        if total == 0:
            return ""
        
        filled = int(width * completed / total)
        bar = "█" * filled + "░" * (width - filled)
        return f"{Colors.OKGREEN}{bar}{Colors.ENDC}"
    
    def continue_task_with_confirmation(self, confirmation_result: str):
        """根据用户确认继续执行任务"""
        if not self.agent:
            return
        
        try:
            # 发送确认结果给智能体
            follow_up = f"用户确认结果：{confirmation_result}。请继续执行当前任务。"
            
            result = self.agent.invoke(follow_up)
            
            # 处理响应
            response = self.extract_response(result)
            print(f"\n{Colors.BOLD}🤖 继续执行:{Colors.ENDC}")
            print(response)
            
            # 更新会话历史
            self.update_session_history("system_confirmation", confirmation_result)
            self.update_session_history("assistant", response)
            
            # 解析任务状态
            self.parse_task_status(response)
            
            # 处理记忆操作
            self.process_memory_operations(response)
            
        except Exception as e:
            self.print_error(f"继续任务执行失败: {e}")
    
    def reload_env(self):
        """重新加载环境变量"""
        try:
            result = subprocess.run([
                sys.executable, "setup_env.py", "load"
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                self.print_success("环境变量重新加载成功")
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
                'conversation_id': f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'auto_execution': True,
                'current_task_index': 0,
                'execution_metrics': {}
            }
            self.current_project = None
            self.pending_confirmation = None
            
            # 保存会话重置到记忆
            self.memory.add_session_memory(
                "会话重置",
                f"用户重置了会话，新会话ID: {self.session_state['conversation_id']}",
                "system"
            )
            
            self.print_success("会话已重置")
        else:
            self.print_error("智能体未初始化")
    
    def extract_response(self, result):
        """从智能体结果中提取响应"""
        try:
            # DeepCodeState 应该包含 messages 字段
            if isinstance(result, dict) and 'messages' in result:
                messages = result['messages']
                if messages:
                    last_message = messages[-1]
                    if hasattr(last_message, 'content'):
                        return last_message.content
                    elif isinstance(last_message, dict) and 'content' in last_message:
                        return last_message['content']
            
            # 备用方法
            if hasattr(result, 'get'):
                return result.get('output', str(result))
            elif hasattr(result, 'content'):
                return result.content
            else:
                return str(result)
        except Exception as e:
            self.print_error(f"提取响应失败: {e}")
            return f"响应处理错误: {str(result)[:200]}..."
    
    def update_session_history(self, role: str, content: str):
        """更新会话历史"""
        self.session_state['messages'].append({
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        })
    
    def process_memory_operations(self, response: str):
        """处理AI响应中的记忆操作"""
        import re
        
        # 检查记忆保存操作
        memory_save_pattern = r'\[MEMORY_SAVE\]\s*([^\n]*)\n标题[：:]\s*([^\n]*)\n内容[：:]\s*([^\n]*)\n分类[：:]\s*([^\n]*)'
        save_matches = re.findall(memory_save_pattern, response, re.MULTILINE)
        
        for match in save_matches:
            memory_type, title, content, category = match
            
            if memory_type.strip() == "全局":
                self.memory.add_global_memory(title.strip(), content.strip(), category.strip())
                self.print_info(f"💾 已保存到全局记忆: {title.strip()}")
            elif memory_type.strip() == "项目" and self.current_project:
                self.memory.add_project_memory(self.current_project, title.strip(), content.strip(), category.strip())
                self.print_info(f"💾 已保存到项目记忆: {title.strip()}")
            else:
                self.memory.add_session_memory(title.strip(), content.strip(), category.strip())
                self.print_info(f"💾 已保存到会话记忆: {title.strip()}")
        
        # 检查记忆搜索操作
        memory_search_pattern = r'\[MEMORY_SEARCH\]\s*([^\n]*)'
        search_matches = re.findall(memory_search_pattern, response)
        
        for query in search_matches:
            if query.strip():
                self.print_info(f"🔍 AI正在搜索记忆: {query.strip()}")
                results = self.memory.search_memory(
                    query.strip(),
                    include_session=True,
                    include_global=True,
                    project_name=self.current_project
                )
                if results:
                    # 可以将搜索结果反馈给AI（在更复杂的实现中）
                    pass
    
    def parse_task_status(self, response: str):
        """解析响应中的任务状态"""
        lines = response.split('\n')
        
        # 先尝试提取任务进度信息
        self.extract_task_progress_from_response(response)
        
        for line in lines:
            line = line.strip()
            
            # 检查任务完成标记
            if '[TASK_COMPLETED]' in line:
                task_name = line.replace('[TASK_COMPLETED]', '').strip()
                self.mark_current_task_completed(task_name)
                
                # 保存任务完成到记忆
                self.memory.add_session_memory(
                    f"任务完成 - {task_name}",
                    f"已完成任务: {task_name}",
                    "progress"
                )
                
                # 如果是自动模式，延迟后执行下一个任务
                if self.auto_mode:
                    print(f"\n{Colors.OKCYAN}⏰ {self.task_execution_delay}秒后自动执行下一个任务...{Colors.ENDC}")
                    time.sleep(self.task_execution_delay)
                    self.execute_next_task()
                return
            
            # 检查等待确认标记
            elif '[TASK_WAITING]' in line:
                task_name = line.replace('[TASK_WAITING]', '').strip()
                self.mark_task_waiting_confirmation(task_name, response)
                return
        
        # 如果没有找到特定标记，尝试智能检测任务完成
        if self.detect_task_completion_from_response(response):
            if self.auto_mode:
                print(f"\n{Colors.OKCYAN}⏰ 检测到任务完成，{self.task_execution_delay}秒后执行下一个任务...{Colors.ENDC}")
                time.sleep(self.task_execution_delay)
                self.execute_next_task()
    
    def mark_current_task_completed(self, task_name: str):
        """标记当前任务为完成"""
        current_index = self.session_state.get('current_task_index', 0)
        todos = self.session_state.get('todos', [])
        
        if current_index < len(todos):
            todos[current_index]['status'] = TaskStatus.COMPLETED
            todos[current_index]['completed_at'] = datetime.now().isoformat()
            
            self.print_task_status(task_name, TaskStatus.COMPLETED)
            
            # 移动到下一个任务
            self.session_state['current_task_index'] = current_index + 1
            
            # 显示进度
            completed = len([t for t in todos if t.get('status') == TaskStatus.COMPLETED])
            total = len(todos)
            print(f"{Colors.OKGREEN}📋 任务进度: {completed}/{total} 完成{Colors.ENDC}")
    
    def mark_task_waiting_confirmation(self, task_name: str, response: str):
        """标记任务等待确认"""
        current_index = self.session_state.get('current_task_index', 0)
        todos = self.session_state.get('todos', [])
        
        if current_index < len(todos):
            todos[current_index]['status'] = TaskStatus.WAITING_CONFIRMATION
        
        self.pending_confirmation = {
            'task_name': task_name,
            'task_index': current_index,
            'response': response
        }
        
        self.print_task_status(task_name, TaskStatus.WAITING_CONFIRMATION)
        print(f"{Colors.WARNING}⏸️  任务暂停，等待用户确认{Colors.ENDC}")
        print(f"{Colors.OKCYAN}💡 使用 /confirm A/B/C 或 /confirm yes/no 进行确认{Colors.ENDC}")
    
    def execute_next_task(self):
        """执行下一个任务"""
        if not self.agent:
            self.print_error("智能体未初始化")
            return
        
        current_index = self.session_state.get('current_task_index', 0)
        todos = self.session_state.get('todos', [])
        
        if current_index >= len(todos):
            self.print_success("🎉 所有任务已完成！")
            
            # 保存完成状态到记忆
            self.memory.add_session_memory(
                "所有任务完成",
                f"成功完成了 {len(todos)} 个任务",
                "completion"
            )
            return
        
        current_task = todos[current_index]
        task_name = current_task.get('content', f'任务 {current_index + 1}')
        
        # 标记任务为进行中
        current_task['status'] = TaskStatus.IN_PROGRESS
        current_task['started_at'] = datetime.now().isoformat()
        
        self.print_task_status(task_name, TaskStatus.IN_PROGRESS)
        
        try:
            # 发送任务执行请求 - 修复后的调用方式
            task_prompt = f"现在执行任务: {task_name}。请自动完成这个任务，并在完成后使用 [TASK_COMPLETED] 标记。如果需要用户确认，使用 [TASK_WAITING] 标记。"
            
            # 重要修复：确保传递正确的状态格式
            execution_state = self.session_state.copy()
            if 'execution_metrics' not in execution_state:
                execution_state['execution_metrics'] = {}
            
            # 使用 invoke 方法时传递字符串请求
            result = self.agent.invoke(task_prompt, execution_state)
            
            # 处理响应
            response = self.extract_response(result)
            print(f"\n{Colors.BOLD}🤖 执行任务:{Colors.ENDC}")
            print(response)
            
            # 更新会话历史
            self.update_session_history("user", task_prompt)
            self.update_session_history("assistant", response)
            
            # 解析任务状态
            self.parse_task_status(response)
            
            # 处理记忆操作
            self.process_memory_operations(response)
            
            # 显示更新后的进度
            self.show_current_progress()
            
        except Exception as e:
            self.print_error(f"任务执行失败: {e}")
            current_task['status'] = TaskStatus.PENDING  # 重置状态
            
            # 保存错误到记忆
            self.memory.add_session_memory(
                f"任务执行失败 - {task_name}",
                f"任务: {task_name}\n错误: {str(e)}",
                "error"
            )
    
    def chat_with_agent(self, user_input: str):
        """与智能体对话"""
        if not self.agent:
            self.print_error("智能体未初始化")
            self.print_info("运行 /reload 重新加载配置")
            return
        
        try:
            print(f"\n{Colors.OKCYAN}🤖 正在分析需求和规划任务...{Colors.ENDC}")
            
            # 保存用户输入到记忆
            self.memory.add_session_memory(
                "用户需求",
                user_input,
                "request"
            )
            
            # 重要修复：确保状态包含必要的键
            execution_state = self.session_state.copy()
            if 'execution_metrics' not in execution_state:
                execution_state['execution_metrics'] = {}
            
            # 调用智能体 - 修复后的调用方式
            result = self.agent.invoke(user_input, execution_state)
            
            # 处理响应
            response = self.extract_response(result)
            
            print(f"\n{Colors.BOLD}🤖 DeepAgent:{Colors.ENDC}")
            print(response)
            
            # 更新会话历史
            self.update_session_history("user", user_input)
            self.update_session_history("assistant", response)
            
            # 保存AI响应的重要部分到记忆
            if len(response) > 100:  # 只保存较长的响应
                self.memory.add_session_memory(
                    "AI响应摘要",
                    response[:500] + "..." if len(response) > 500 else response,
                    "ai_response"
                )
            
            # 解析任务状态或开始自动执行
            self.parse_task_status(response)
            
            # 处理记忆操作
            self.process_memory_operations(response)
            
            # 显示更新后的进度
            self.show_current_progress()
            
            # 如果是自动模式且有任务，开始执行
            if self.auto_mode and self.session_state.get('todos'):
                print(f"\n{Colors.OKCYAN}⚡ 自动执行模式已启用，开始执行任务...{Colors.ENDC}")
                time.sleep(2)
                self.execute_next_task()
            
        except KeyboardInterrupt:
            print(f"\n{Colors.WARNING}操作被中断{Colors.ENDC}")
        except Exception as e:
            self.print_error(f"处理请求时出错: {e}")
            self.print_info("如果持续出现问题，请运行 /reload 重新加载配置")
            
            # 保存错误到记忆
            self.memory.add_session_memory(
                "系统错误",
                f"用户输入: {user_input}\n错误: {str(e)}",
                "error"
            )
    
    def run(self):
        """运行CLI主循环"""
        self.print_banner()
        
        if not self.agent:
            self.print_error("智能体未初始化，功能受限")
            self.print_info("运行 /reload 尝试重新初始化")
        
        # 保存会话开始到记忆
        self.memory.add_session_memory(
            "会话开始",
            f"用户启动了新的DeepAgent会话，ID: {self.session_state.get('conversation_id')}",
            "system"
        )
        
        try:
            while True:
                try:
                    # 显示提示符
                    project_indicator = f"({self.current_project})" if self.current_project else ""
                    agent_status = "✅" if self.agent else "❌"
                    auto_indicator = "⚡" if self.auto_mode else "⏸️"
                    memory_indicator = "🧠"
                    
                    # 如果有等待确认的任务，显示特殊提示符
                    if self.pending_confirmation:
                        prompt = f"{Colors.BOLD}{Colors.WARNING}DeepAgent{agent_status}[等待确认]>{Colors.ENDC} "
                    else:
                        prompt = f"{Colors.BOLD}DeepAgent{agent_status}{auto_indicator}{memory_indicator}{project_indicator}>{Colors.ENDC} "
                    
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
            # 保存会话结束到记忆
            self.memory.add_session_memory(
                "会话结束",
                f"用户结束了会话，ID: {self.session_state.get('conversation_id')}",
                "system"
            )
            print(f"\n{Colors.OKGREEN}感谢使用 Enhanced DeepAgent CLI v2.0！{Colors.ENDC}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Enhanced DeepAgent CLI v2.0 - 自动任务执行版AI编程助手 + 记忆系统",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('--version', action='version', version='Enhanced DeepAgent CLI v2.0.0')
    parser.add_argument('--load-env', action='store_true', help='启动前重新加载环境变量')
    parser.add_argument('--no-auto', action='store_true', help='启动时禁用自动执行模式')
    parser.add_argument('--no-memory', action='store_true', help='禁用记忆系统')
    
    args = parser.parse_args()
    
    if args.load_env:
        print("🔄 重新加载环境变量...")
        os.system("python setup_env.py load")
    
    # 启动CLI
    cli = EnhancedDeepAgentCLI()
    
    if args.no_auto:
        cli.auto_mode = False
        print("⏸️  自动执行模式已禁用")
    
    if args.no_memory:
        cli.memory = None
        print("🧠 记忆系统已禁用")
    
    cli.run()

if __name__ == "__main__":
    main()

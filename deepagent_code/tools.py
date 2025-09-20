"""
工具模块
基于deepagents的工具设计，扩展编程助手特有的工具功能
"""

from langchain_core.tools import tool, InjectedToolCallId
from langgraph.types import Command
from langchain_core.messages import ToolMessage
from typing import Annotated, List, Optional, Dict, Any, Literal
from langgraph.prebuilt import InjectedState
import json
import os
import uuid
from datetime import datetime

from .prompts import TODO_TOOL_DESCRIPTION, FILE_SYSTEM_DESCRIPTION
from .state import DeepCodeState, CodeTodo, StateManager, SubAgentInfo, KnowledgeBase
from .advanced_tools import create_advanced_coding_tools


# =============================================================================
# 任务管理工具 (基于deepagents的write_todos)
# =============================================================================

@tool(description=TODO_TOOL_DESCRIPTION)
def write_todos(
    todos: List[CodeTodo],
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> Command:
    """创建和管理编程任务待办列表"""
    # 确保todos有正确的时间戳
    updated_todos = []
    for todo in todos:
        if "created_at" not in todo:
            todo["created_at"] = datetime.now().isoformat()
        if "updated_at" not in todo:
            todo["updated_at"] = datetime.now().isoformat()
        updated_todos.append(todo)
    
    return Command(
        update={
            "todos": updated_todos,
            "messages": [
                ToolMessage(
                    f"Updated todo list with {len(updated_todos)} tasks",
                    tool_call_id=tool_call_id
                )
            ],
        }
    )


@tool
def update_todo_status(
    todo_id: str,
    status: Literal["pending", "in_progress", "completed", "blocked"],
    notes: Optional[str] = None,
    state: Annotated[DeepCodeState, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None
) -> Command:
    """更新特定待办事项的状态"""
    current_todos = state.get("todos", [])
    updated_todos = StateManager.update_todo_status(current_todos, todo_id, status, notes)
    
    return Command(
        update={
            "todos": updated_todos,
            "messages": [
                ToolMessage(
                    f"Updated task {todo_id} status to {status}",
                    tool_call_id=tool_call_id
                )
            ],
        }
    )


@tool
def get_next_task(
    state: Annotated[DeepCodeState, InjectedState] = None
) -> str:
    """获取下一个应该处理的任务"""
    todos = state.get("todos", [])
    next_todo = StateManager.get_next_todo(todos)
    
    if next_todo:
        return f"Next task: {next_todo['id']} - {next_todo['content']} (Priority: {next_todo.get('priority', 'medium')})"
    else:
        return "No pending tasks found"


# =============================================================================
# 文件系统工具 (扩展deepagents的文件工具)
# =============================================================================

@tool(description=FILE_SYSTEM_DESCRIPTION)
def ls(
    path: str = "/",
    state: Annotated[DeepCodeState, InjectedState] = None
) -> List[str]:
    """列出指定路径下的文件和目录"""
    files = state.get("files", {})
    
    if path == "/" or path == "":
        # 返回根目录下的所有文件
        return list(files.keys())
    else:
        # 返回指定路径下的文件
        matching_files = [f for f in files.keys() if f.startswith(path.rstrip("/") + "/")]
        return matching_files


@tool(description=FILE_SYSTEM_DESCRIPTION)
def read_file(
    file_path: str,
    state: Annotated[DeepCodeState, InjectedState] = None,
    offset: int = 0,
    limit: int = 2000,
) -> str:
    """读取文件内容（带行号显示）"""
    files = state.get("files", {})
    
    if file_path not in files:
        return f"Error: File '{file_path}' not found"

    content = files[file_path]
    
    if not content or content.strip() == "":
        return "File exists but has empty contents"

    lines = content.splitlines()
    
    start_idx = offset
    end_idx = min(start_idx + limit, len(lines))
    
    if start_idx >= len(lines):
        return f"Error: Line offset {offset} exceeds file length ({len(lines)} lines)"

    result_lines = []
    for i in range(start_idx, end_idx):
        line_content = lines[i]
        if len(line_content) > 2000:
            line_content = line_content[:2000] + "..."
        
        line_number = i + 1
        result_lines.append(f"{line_number:6d}\t{line_content}")

    return "\n".join(result_lines)


@tool
def write_file(
    file_path: str,
    content: str,
    state: Annotated[DeepCodeState, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None,
) -> Command:
    """写入或创建文件"""
    files = state.get("files", {})
    files[file_path] = content
    
    return Command(
        update={
            "files": files,
            "messages": [
                ToolMessage(f"Created/updated file {file_path}", tool_call_id=tool_call_id)
            ],
        }
    )


@tool
def edit_file(
    file_path: str,
    old_string: str,
    new_string: str,
    state: Annotated[DeepCodeState, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None,
    replace_all: bool = False,
) -> Command:
    """编辑文件中的特定内容"""
    files = state.get("files", {})
    
    if file_path not in files:
        return Command(
            update={
                "messages": [
                    ToolMessage(f"Error: File '{file_path}' not found", tool_call_id=tool_call_id)
                ]
            }
        )

    content = files[file_path]
    
    if old_string not in content:
        return Command(
            update={
                "messages": [
                    ToolMessage(f"Error: String not found in file: '{old_string}'", tool_call_id=tool_call_id)
                ]
            }
        )

    if not replace_all:
        occurrences = content.count(old_string)
        if occurrences > 1:
            return Command(
                update={
                    "messages": [
                        ToolMessage(
                            f"Error: String '{old_string}' appears {occurrences} times. Use replace_all=True or provide more context.",
                            tool_call_id=tool_call_id
                        )
                    ]
                }
            )

    if replace_all:
        new_content = content.replace(old_string, new_string)
        replacement_count = content.count(old_string)
        message = f"Replaced {replacement_count} occurrence(s) in '{file_path}'"
    else:
        new_content = content.replace(old_string, new_string, 1)
        message = f"Replaced string in '{file_path}'"

    files[file_path] = new_content
    
    return Command(
        update={
            "files": files,
            "messages": [
                ToolMessage(message, tool_call_id=tool_call_id)
            ],
        }
    )


# =============================================================================
# 知识库管理工具
# =============================================================================

@tool
def add_knowledge(
    title: str,
    content: str,
    category: Literal["research", "solution", "pattern", "bug_fix", "best_practice"],
    tags: Optional[List[str]] = None,
    state: Annotated[DeepCodeState, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None
) -> Command:
    """添加知识库条目"""
    entry = StateManager.add_knowledge_entry(title, content, category, tags)
    current_kb = state.get("knowledge_base", [])
    updated_kb = current_kb + [entry]
    
    return Command(
        update={
            "knowledge_base": updated_kb,
            "messages": [
                ToolMessage(f"Added knowledge entry: {title}", tool_call_id=tool_call_id)
            ],
        }
    )


@tool
def search_knowledge(
    query: str,
    category: Optional[Literal["research", "solution", "pattern", "bug_fix", "best_practice"]] = None,
    state: Annotated[DeepCodeState, InjectedState] = None
) -> str:
    """搜索知识库"""
    knowledge_base = state.get("knowledge_base", [])
    
    if not knowledge_base:
        return "Knowledge base is empty"
    
    # 简单的关键词搜索
    query_lower = query.lower()
    matches = []
    
    for entry in knowledge_base:
        # 搜索标题和内容
        if (query_lower in entry["title"].lower() or 
            query_lower in entry["content"].lower()):
            
            # 如果指定了分类，进行过滤
            if category is None or entry["category"] == category:
                matches.append(entry)
    
    if not matches:
        return f"No knowledge entries found for query: {query}"
    
    # 格式化返回结果
    result = f"Found {len(matches)} knowledge entries:\n\n"
    for i, entry in enumerate(matches, 1):
        result += f"{i}. {entry['title']} ({entry['category']})\n"
        result += f"   {entry['content'][:200]}...\n"
        if entry.get("tags"):
            result += f"   Tags: {', '.join(entry['tags'])}\n"
        result += "\n"
    
    return result


# =============================================================================
# 子智能体管理工具
# =============================================================================

@tool
def create_subagent(
    agent_type: Literal["research", "coding", "review", "testing", "documentation", "architecture"],
    task_description: str,
    task_id: Optional[str] = None,
    state: Annotated[DeepCodeState, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None
) -> Command:
    """创建子智能体来处理特定任务"""
    workspace_path = f"/workspace/{agent_type}_agents"
    agent_info = StateManager.create_subagent_info(agent_type, task_id, workspace_path)
    
    current_subagents = state.get("subagents", [])
    updated_subagents = current_subagents + [agent_info]
    
    # 创建工作空间目录
    files = state.get("files", {})
    files[f"{workspace_path}/task_description.md"] = f"# Task Description\n\n{task_description}"
    files[f"{workspace_path}/output.md"] = "# Agent Output\n\n(To be updated by the agent)"
    
    return Command(
        update={
            "subagents": updated_subagents,
            "files": files,
            "messages": [
                ToolMessage(
                    f"Created {agent_type} agent {agent_info['id']} with workspace {workspace_path}",
                    tool_call_id=tool_call_id
                )
            ],
        }
    )


@tool
def list_subagents(
    state: Annotated[DeepCodeState, InjectedState] = None
) -> str:
    """列出所有子智能体及其状态"""
    subagents = state.get("subagents", [])
    
    if not subagents:
        return "No sub-agents currently active"
    
    result = f"Active sub-agents ({len(subagents)}):\n\n"
    for agent in subagents:
        result += f"• {agent['id']} ({agent['type']}) - Status: {agent['status']}\n"
        if agent.get("task_id"):
            result += f"  Task: {agent['task_id']}\n"
        if agent.get("workspace_path"):
            result += f"  Workspace: {agent['workspace_path']}\n"
        result += "\n"
    
    return result


# =============================================================================
# 项目管理工具
# =============================================================================

@tool
def set_project_context(
    name: str,
    description: str = "",
    language: str = "",
    framework: str = "",
    requirements: Optional[List[str]] = None,
    state: Annotated[DeepCodeState, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None
) -> Command:
    """设置项目上下文信息"""
    project_context = {
        "name": name,
        "description": description,
        "language": language,
        "framework": framework,
        "requirements": requirements or [],
        "current_phase": "planning"
    }
    
    return Command(
        update={
            "project_context": project_context,
            "session_start_time": datetime.now().isoformat(),
            "messages": [
                ToolMessage(f"Set project context for '{name}'", tool_call_id=tool_call_id)
            ],
        }
    )


@tool
def get_project_status(
    state: Annotated[DeepCodeState, InjectedState] = None
) -> str:
    """获取项目状态摘要"""
    from .state import StateManager
    return StateManager.export_state_summary(state)


@tool
def create_project_structure(
    project_type: Literal["python", "javascript", "typescript", "react", "fastapi", "django", "flask"],
    project_name: str,
    state: Annotated[DeepCodeState, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None
) -> Command:
    """创建标准项目结构"""
    files = state.get("files", {})
    
    # 根据项目类型创建不同的文件结构
    if project_type == "python":
        structure = {
            f"{project_name}/__init__.py": "# Main package",
            f"{project_name}/main.py": "# Main application entry point",
            f"tests/__init__.py": "",
            f"tests/test_{project_name}.py": "# Unit tests",
            "requirements.txt": "# Project dependencies",
            "README.md": f"# {project_name}\n\nProject description",
            ".gitignore": "__pycache__/\n*.pyc\n.env\n",
            "setup.py": f"from setuptools import setup, find_packages\n\nsetup(\n    name='{project_name}',\n    version='0.1.0',\n    packages=find_packages()\n)"
        }
    
    elif project_type == "fastapi":
        structure = {
            f"{project_name}/__init__.py": "",
            f"{project_name}/main.py": "from fastapi import FastAPI\n\napp = FastAPI()\n\n@app.get('/')\ndef root():\n    return {'message': 'Hello World'}",
            f"{project_name}/models.py": "# Database models",
            f"{project_name}/schemas.py": "# Pydantic schemas",
            f"{project_name}/database.py": "# Database configuration",
            f"tests/__init__.py": "",
            f"tests/test_main.py": "from fastapi.testclient import TestClient\nfrom ..main import app\n\nclient = TestClient(app)",
            "requirements.txt": "fastapi\nuvicorn[standard]\nsqlalchemy\npydantic",
            "README.md": f"# {project_name} API\n\nFastAPI application",
            ".gitignore": "__pycache__/\n*.pyc\n.env\n"
        }
    
    elif project_type == "react":
        structure = {
            "package.json": json.dumps({
                "name": project_name,
                "version": "0.1.0",
                "dependencies": {
                    "react": "^18.0.0",
                    "react-dom": "^18.0.0"
                },
                "scripts": {
                    "start": "react-scripts start",
                    "build": "react-scripts build",
                    "test": "react-scripts test"
                }
            }, indent=2),
            "src/App.js": "import React from 'react';\n\nfunction App() {\n  return (\n    <div>\n      <h1>Hello World</h1>\n    </div>\n  );\n}\n\nexport default App;",
            "src/index.js": "import React from 'react';\nimport ReactDOM from 'react-dom';\nimport App from './App';\n\nReactDOM.render(<App />, document.getElementById('root'));",
            "public/index.html": "<!DOCTYPE html>\n<html>\n<head>\n    <title>React App</title>\n</head>\n<body>\n    <div id='root'></div>\n</body>\n</html>",
            "README.md": f"# {project_name}\n\nReact application",
            ".gitignore": "node_modules/\nbuild/\n.env\n"
        }
    
    else:
        # 通用结构
        structure = {
            "README.md": f"# {project_name}\n\nProject description",
            "src/main.py": "# Main application",
            "tests/test_main.py": "# Tests",
            ".gitignore": "__pycache__/\n*.pyc\n.env\n"
        }
    
    # 更新文件系统
    files.update(structure)
    
    return Command(
        update={
            "files": files,
            "messages": [
                ToolMessage(
                    f"Created {project_type} project structure for '{project_name}' with {len(structure)} files",
                    tool_call_id=tool_call_id
                )
            ],
        }
    )


# =============================================================================
# 代码分析工具
# =============================================================================

@tool
def analyze_code_quality(
    file_path: str,
    state: Annotated[DeepCodeState, InjectedState] = None
) -> str:
    """分析代码质量"""
    files = state.get("files", {})
    
    if file_path not in files:
        return f"Error: File '{file_path}' not found"
    
    content = files[file_path]
    lines = content.splitlines()
    
    # 简单的代码质量分析
    analysis = {
        "total_lines": len(lines),
        "non_empty_lines": len([line for line in lines if line.strip()]),
        "comment_lines": len([line for line in lines if line.strip().startswith("#")]),
        "function_count": len([line for line in lines if line.strip().startswith("def ")]),
        "class_count": len([line for line in lines if line.strip().startswith("class ")]),
        "import_count": len([line for line in lines if line.strip().startswith(("import ", "from "))]),
    }
    
    # 计算指标
    if analysis["non_empty_lines"] > 0:
        comment_ratio = analysis["comment_lines"] / analysis["non_empty_lines"]
    else:
        comment_ratio = 0
    
    result = f"Code Quality Analysis for {file_path}:\n\n"
    result += f"• Total lines: {analysis['total_lines']}\n"
    result += f"• Non-empty lines: {analysis['non_empty_lines']}\n"
    result += f"• Comment lines: {analysis['comment_lines']} ({comment_ratio:.1%})\n"
    result += f"• Functions: {analysis['function_count']}\n"
    result += f"• Classes: {analysis['class_count']}\n"
    result += f"• Imports: {analysis['import_count']}\n\n"
    
    # 提供建议
    suggestions = []
    if comment_ratio < 0.1:
        suggestions.append("Consider adding more comments to improve code documentation")
    if analysis["function_count"] == 0 and analysis["class_count"] == 0:
        suggestions.append("Consider organizing code into functions or classes")
    if analysis["total_lines"] > 500:
        suggestions.append("File is quite large, consider splitting into smaller modules")
    
    if suggestions:
        result += "Suggestions:\n"
        for suggestion in suggestions:
            result += f"• {suggestion}\n"
    else:
        result += "Code structure looks good!"
    
    return result


def create_coding_tools() -> List:
    """创建编程助手工具集合"""
    basic_tools = [
        # 任务管理
        write_todos,
        update_todo_status,
        get_next_task,
        
        # 文件系统
        ls,
        read_file,
        write_file,
        edit_file,
        
        # 知识库管理
        add_knowledge,
        search_knowledge,
        
        # 子智能体管理
        create_subagent,
        list_subagents,
        
        # 项目管理
        set_project_context,
        get_project_status,
        create_project_structure,
        
        # 代码分析
        analyze_code_quality,
    ]
    
    # 添加高级架构和代码生成工具
    try:
        advanced_tools = create_advanced_coding_tools()
        return basic_tools + advanced_tools
    except ImportError:
        # 如果高级工具加载失败，返回基础工具
        return basic_tools

"""
状态管理模块
扩展deepagents的状态管理，专门为编程助手场景设计
"""

# 顶部导入部分
# 在文件顶部导入处，补充 Callable
from langgraph.prebuilt.chat_agent_executor import AgentState
from typing import NotRequired, Annotated, List, Dict, Any, Optional, Literal
from typing_extensions import TypedDict
import json
from datetime import datetime


class CodeTodo(TypedDict):
    """编程任务待办事项"""
    id: str
    content: str
    status: Literal["pending", "in_progress", "completed", "blocked"]
    priority: NotRequired[Literal["low", "medium", "high", "critical"]]
    category: NotRequired[Literal["research", "coding", "testing", "review", "documentation"]]
    created_at: NotRequired[str]
    updated_at: NotRequired[str]
    estimated_time: NotRequired[str]  # 预计耗时
    dependencies: NotRequired[List[str]]  # 依赖的其他任务ID
    assignee: NotRequired[str]  # 分配给哪个子智能体
    notes: NotRequired[str]  # 额外备注


class SubAgentInfo(TypedDict):
    """子智能体信息"""
    id: str
    type: Literal["research", "coding", "review", "testing", "documentation", "architecture"]
    status: Literal["idle", "running", "completed", "failed"]
    task_id: NotRequired[str]  # 当前处理的任务ID
    workspace_path: NotRequired[str]  # 工作空间路径
    created_at: NotRequired[str]
    completed_at: NotRequired[str]
    output_summary: NotRequired[str]  # 输出摘要


class ProjectContext(TypedDict):
    """项目上下文信息"""
    name: str
    description: NotRequired[str]
    language: NotRequired[str]  # 主要编程语言
    framework: NotRequired[str]  # 使用的框架
    requirements: NotRequired[List[str]]  # 需求列表
    architecture_notes: NotRequired[str]  # 架构说明
    current_phase: NotRequired[Literal["planning", "development", "testing", "review", "deployment"]]


class KnowledgeBase(TypedDict):
    """知识库条目"""
    id: str
    title: str
    content: str
    category: Literal["research", "solution", "pattern", "bug_fix", "best_practice"]
    tags: NotRequired[List[str]]
    created_at: NotRequired[str]
    last_accessed: NotRequired[str]
    relevance_score: NotRequired[float]  # 相关性评分


# 函数：file_reducer
def file_reducer(left: Optional[Dict[str, str]], right: Optional[Dict[str, str]]) -> Optional[Dict[str, str]]:
    """文件状态合并函数"""
    # 兼容函数式更新：如果 right 是 callable，先计算出真正的更新值
    if callable(right):
        try:
            base = left or {}
            right = right(base)
        except Exception:
            # 兜底：若调用失败，保持原值
            return left

    if left is None:
        return right
    elif right is None:
        return left
    else:
        # 如果 right 不是 dict（例如工具误返回了其他类型），安全兜底
        if not isinstance(right, dict):
            return left
        return {**left, **right}


# 函数：todo_reducer
def todo_reducer(left: Optional[List[CodeTodo]], right: Optional[List[CodeTodo]]) -> Optional[List[CodeTodo]]:
    """Todo列表合并函数"""
    # 兼容函数式更新
    if callable(right):
        try:
            base = left or []
            right = right(base)
        except Exception:
            return left

    if left is None:
        return right
    elif right is None:
        return left
    else:
        # 合并todo列表，以ID为键去重，right优先
        todo_dict = {todo["id"]: todo for todo in left}
        for todo in right:
            todo_dict[todo["id"]] = todo
        return list(todo_dict.values())


# 函数：subagent_reducer
def subagent_reducer(left: Optional[List[SubAgentInfo]], right: Optional[List[SubAgentInfo]]) -> Optional[List[SubAgentInfo]]:
    """子智能体信息合并函数"""
    # 兼容函数式更新
    if callable(right):
        try:
            base = left or []
            right = right(base)
        except Exception:
            return left

    if left is None:
        return right
    elif right is None:
        return left
    else:
        # 合并子智能体列表，以ID为键去重
        agent_dict = {agent["id"]: agent for agent in left}
        for agent in right:
            agent_dict[agent["id"]] = agent
        return list(agent_dict.values())


# 函数：knowledge_reducer
def knowledge_reducer(left: Optional[List[KnowledgeBase]], right: Optional[List[KnowledgeBase]]) -> Optional[List[KnowledgeBase]]:
    """知识库合并函数"""
    # 兼容函数式更新
    if callable(right):
        try:
            base = left or []
            right = right(base)
        except Exception:
            return left

    if left is None:
        return right
    elif right is None:
        return left
    else:
        # 合并知识库，以ID为键去重
        kb_dict = {kb["id"]: kb for kb in left}
        for kb in right:
            kb_dict[kb["id"]] = kb
        return list(kb_dict.values())


class DeepCodeState(AgentState):
    """
    深度编程助手状态管理
    
    继承自deepagents的AgentState，扩展编程助手特有的状态信息
    """
    
    # 基础状态（继承自deepagents）
    todos: Annotated[NotRequired[List[CodeTodo]], todo_reducer]
    files: Annotated[NotRequired[Dict[str, str]], file_reducer]
    
    # 编程助手扩展状态
    subagents: Annotated[NotRequired[List[SubAgentInfo]], subagent_reducer]
    project_context: NotRequired[ProjectContext]
    knowledge_base: Annotated[NotRequired[List[KnowledgeBase]], knowledge_reducer]
    
    # 会话状态
    current_task_id: NotRequired[str]  # 当前处理的任务ID
    session_start_time: NotRequired[str]
    total_tasks_completed: NotRequired[int]
    
    # 性能指标
    execution_metrics: NotRequired[Dict[str, Any]]  # 执行指标


class StateManager:
    """状态管理器 - 提供状态操作的便捷方法"""
    
    @staticmethod
    def create_todo(
        content: str,
        priority: Literal["low", "medium", "high", "critical"] = "medium",
        category: Literal["research", "coding", "testing", "review", "documentation"] = "coding",
        estimated_time: Optional[str] = None,
        dependencies: Optional[List[str]] = None
    ) -> CodeTodo:
        """创建新的待办事项"""
        todo_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(content) % 10000:04d}"
        
        todo: CodeTodo = {
            "id": todo_id,
            "content": content,
            "status": "pending",
            "priority": priority,
            "category": category,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        if estimated_time:
            todo["estimated_time"] = estimated_time
        if dependencies:
            todo["dependencies"] = dependencies
            
        return todo
    
    @staticmethod
    def update_todo_status(
        todos: List[CodeTodo],
        todo_id: str,
        status: Literal["pending", "in_progress", "completed", "blocked"],
        notes: Optional[str] = None
    ) -> List[CodeTodo]:
        """更新待办事项状态"""
        updated_todos = []
        for todo in todos:
            if todo["id"] == todo_id:
                updated_todo = todo.copy()
                updated_todo["status"] = status
                updated_todo["updated_at"] = datetime.now().isoformat()
                if notes:
                    updated_todo["notes"] = notes
                updated_todos.append(updated_todo)
            else:
                updated_todos.append(todo)
        return updated_todos
    
    @staticmethod
    def create_subagent_info(
        agent_type: Literal["research", "coding", "review", "testing", "documentation", "architecture"],
        task_id: Optional[str] = None,
        workspace_path: Optional[str] = None
    ) -> SubAgentInfo:
        """创建子智能体信息"""
        agent_id = f"{agent_type}_agent_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        agent_info: SubAgentInfo = {
            "id": agent_id,
            "type": agent_type,
            "status": "idle",
            "created_at": datetime.now().isoformat()
        }
        
        if task_id:
            agent_info["task_id"] = task_id
        if workspace_path:
            agent_info["workspace_path"] = workspace_path
            
        return agent_info
    
    @staticmethod
    def add_knowledge_entry(
        title: str,
        content: str,
        category: Literal["research", "solution", "pattern", "bug_fix", "best_practice"],
        tags: Optional[List[str]] = None
    ) -> KnowledgeBase:
        """添加知识库条目"""
        kb_id = f"kb_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(title) % 10000:04d}"
        
        entry: KnowledgeBase = {
            "id": kb_id,
            "title": title,
            "content": content,
            "category": category,
            "created_at": datetime.now().isoformat(),
            "last_accessed": datetime.now().isoformat()
        }
        
        if tags:
            entry["tags"] = tags
            
        return entry
    
    @staticmethod
    def get_active_todos(todos: List[CodeTodo]) -> List[CodeTodo]:
        """获取活跃的待办事项（未完成的）"""
        return [todo for todo in todos if todo["status"] in ["pending", "in_progress", "blocked"]]
    
    @staticmethod
    def get_next_todo(todos: List[CodeTodo]) -> Optional[CodeTodo]:
        """获取下一个应该处理的待办事项"""
        # 优先级排序：critical > high > medium > low
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        
        pending_todos = [todo for todo in todos if todo["status"] == "pending"]
        if not pending_todos:
            return None
        
        # 按优先级排序
        pending_todos.sort(key=lambda x: priority_order.get(x.get("priority", "medium"), 2))
        return pending_todos[0]
    
    @staticmethod
    def get_running_subagents(subagents: List[SubAgentInfo]) -> List[SubAgentInfo]:
        """获取正在运行的子智能体"""
        return [agent for agent in subagents if agent["status"] == "running"]
    
    @staticmethod
    def export_state_summary(state: DeepCodeState) -> str:
        """导出状态摘要"""
        summary = {
            "session_info": {
                "start_time": state.get("session_start_time"),
                "current_task": state.get("current_task_id"),
                "total_completed": state.get("total_tasks_completed", 0)
            },
            "todos_summary": {
                "total": len(state.get("todos", [])),
                "pending": len([t for t in state.get("todos", []) if t["status"] == "pending"]),
                "in_progress": len([t for t in state.get("todos", []) if t["status"] == "in_progress"]),
                "completed": len([t for t in state.get("todos", []) if t["status"] == "completed"])
            },
            "subagents_summary": {
                "total": len(state.get("subagents", [])),
                "running": len([a for a in state.get("subagents", []) if a["status"] == "running"]),
                "completed": len([a for a in state.get("subagents", []) if a["status"] == "completed"])
            },
            "files_summary": {
                "total_files": len(state.get("files", {}))
            },
            "knowledge_base_summary": {
                "total_entries": len(state.get("knowledge_base", []))
            }
        }
        
        return json.dumps(summary, indent=2, ensure_ascii=False)

"""
主DeepAgent控制器
整合所有组件，实现深度编程助手的核心逻辑
"""

from typing import List, Dict, Any, Optional, Sequence, Union, Callable
from langchain_core.tools import BaseTool
from langchain_core.language_models import LanguageModelLike
from langgraph.prebuilt import create_react_agent
from datetime import datetime
import json

from .state import DeepCodeState, StateManager
from .tools import create_coding_tools
from .subagents import create_task_tool, create_specialized_agents_list
from .prompts import CODING_SYSTEM_PROMPT


class DeepCodeAgent:
    """
    深度编程助手主控制器
    
    整合四大支柱：
    1. 详细的系统提示词
    2. 任务规划工具 (Todo List)
    3. 子智能体协调
    4. 虚拟文件系统
    """
    
    def __init__(
        self,
        model: Optional[LanguageModelLike] = None,
        additional_tools: Optional[List[BaseTool]] = None,
        custom_instructions: str = "",
        enable_subagents: bool = True,
        max_iterations: int = 50
    ):
        """
        初始化深度编程助手
        
        Args:
            model: 语言模型实例
            additional_tools: 额外的工具
            custom_instructions: 自定义指令
            enable_subagents: 是否启用子智能体
            max_iterations: 最大迭代次数
        """
        # 设置模型
        if model is None:
            try:
                from .model_adapters import get_default_model
                self.model = get_default_model()
            except ImportError:
                # 降级到原来的默认模型
                from langchain_anthropic import ChatAnthropic
                self.model = ChatAnthropic(model_name="claude-3-5-sonnet-20241022", max_tokens=64000)
        else:
            self.model = model
        
        # 配置选项
        self.enable_subagents = enable_subagents
        self.max_iterations = max_iterations
        
        # 构建系统提示
        self.system_prompt = self._build_system_prompt(custom_instructions)
        
        # 创建工具集
        self.tools = self._create_tools(additional_tools)
        
        # 创建主智能体
        self.agent = self._create_main_agent()
        
        # 初始化状态
        self.initial_state = self._create_initial_state()
    
    def _build_system_prompt(self, custom_instructions: str) -> str:
        """构建完整的系统提示词"""
        base_prompt = CODING_SYSTEM_PROMPT
        
        if custom_instructions:
            base_prompt += f"\n\n## Additional Instructions\n\n{custom_instructions}"
        
        # 添加工具使用指导
        tool_guidance = """

## Tool Usage Guidelines

You have access to powerful tools for managing complex coding projects:

### Task Management
- Use `write_todos` to create and track complex development tasks
- Use `update_todo_status` to mark progress on individual tasks
- Use `get_next_task` to identify what to work on next

### File System Operations
- Use `read_file` to examine existing code before making changes
- Use `write_file` to create new files or completely rewrite existing ones
- Use `edit_file` for precise modifications to existing code
- Use `ls` to explore project structure

### Project Management
- Use `set_project_context` to establish project parameters
- Use `create_project_structure` to scaffold new projects
- Use `analyze_code_quality` to review code quality

### Knowledge Management
- Use `add_knowledge` to save important findings and solutions
- Use `search_knowledge` to retrieve relevant past knowledge

### Sub-Agent Coordination (when enabled)
- Use `task` to delegate specialized work to expert sub-agents
- Available agent types: research-agent, coding-agent, review-agent, testing-agent, documentation-agent, architecture-agent
- Each agent has specialized knowledge and focuses on their domain

Remember: Always plan complex tasks using todos, coordinate with sub-agents for specialized work, and maintain all progress in the shared file system."""
        
        return base_prompt + tool_guidance
    
    def _create_tools(self, additional_tools: Optional[List[BaseTool]]) -> List[BaseTool]:
        """创建工具集合"""
        # 基础编程工具
        tools = create_coding_tools()
        
        # 添加额外工具
        if additional_tools:
            tools.extend(additional_tools)
        
        # 如果启用子智能体，添加任务分派工具
        if self.enable_subagents:
            task_tool = create_task_tool(
                tools=tools,
                instructions=self.system_prompt,
                model=self.model,
                state_schema=DeepCodeState
            )
            tools.append(task_tool)
        
        return tools
    
    def _create_main_agent(self):
        """创建主智能体实例"""
        return create_react_agent(
            model=self.model,
            tools=self.tools,
            state_schema=DeepCodeState
        )
    
    def _create_initial_state(self) -> DeepCodeState:
        """创建初始状态"""
        return {
            "messages": [],
            "todos": [],
            "files": {},
            "subagents": [],
            "knowledge_base": [],
            "session_start_time": datetime.now().isoformat(),
            "total_tasks_completed": 0,
            "execution_metrics": {}
        }
    
    def invoke(
        self,
        request: str,
        state: Optional[DeepCodeState] = None,
        stream: bool = False
    ) -> Union[DeepCodeState, Any]:
        """
        执行用户请求
        
        Args:
            request: 用户请求
            state: 可选的初始状态
            stream: 是否流式返回结果
            
        Returns:
            执行结果状态或流
        """
        # 准备执行状态
        if state is None:
            execution_state = self.initial_state.copy()
        else:
            execution_state = state.copy()
        
        # 添加用户消息 (使用正确的LangChain消息格式)
        from langchain_core.messages import HumanMessage
        execution_state["messages"] = [HumanMessage(content=request)]
        
        # 记录执行开始时间
        start_time = datetime.now()
        execution_state["execution_metrics"]["start_time"] = start_time.isoformat()
        
        try:
            if stream:
                # 流式执行
                return self._stream_execution(execution_state)
            else:
                # 常规执行 - 使用正确的LangGraph调用方式
                result = self.agent.invoke(execution_state)
                
                # 更新执行指标
                end_time = datetime.now()
                if "execution_metrics" not in result:
                    result["execution_metrics"] = {}
                result["execution_metrics"]["end_time"] = end_time.isoformat()
                result["execution_metrics"]["duration_seconds"] = (end_time - start_time).total_seconds()
                
                return result
                
        except Exception as e:
            # 错误处理
            error_state = execution_state.copy()
            error_state["execution_metrics"]["error"] = str(e)
            error_state["execution_metrics"]["end_time"] = datetime.now().isoformat()
            
            # 记录错误到文件系统
            error_log = f"# Execution Error\n\nRequest: {request}\nError: {str(e)}\nTime: {datetime.now().isoformat()}"
            files = error_state.get("files", {})
            files["error.log"] = error_log
            error_state["files"] = files
            
            raise e
    
    def _stream_execution(self, state: DeepCodeState):
        """流式执行（需要langraph支持）"""
        # 这里可以实现流式执行逻辑
        # 目前先返回常规执行结果
        try:
            return self.agent.invoke(state)
        except Exception as e:
            print(f"Stream invoke error: {e}")
            # 保持完整状态结构
            result = self.agent.invoke(state.copy())
            if "execution_metrics" not in result:
                result["execution_metrics"] = {}
            return result
    
    def create_project(
        self,
        project_name: str,
        project_type: str = "python",
        description: str = "",
        requirements: Optional[List[str]] = None
    ) -> DeepCodeState:
        """
        创建新项目的便捷方法
        
        Args:
            project_name: 项目名称
            project_type: 项目类型 (python, fastapi, react, etc.)
            description: 项目描述
            requirements: 项目需求列表
            
        Returns:
            初始化后的项目状态
        """
        # 创建项目初始化请求
        request = f"""Create a new {project_type} project named '{project_name}'.

Project Description: {description}

Requirements:
{chr(10).join(f"- {req}" for req in (requirements or []))}

Please:
1. Set up the project context
2. Create the appropriate project structure
3. Add initial documentation
4. Create a development plan with todos"""
        
        return self.invoke(request)
    
    def analyze_codebase(
        self,
        files: Dict[str, str],
        analysis_scope: str = "full"
    ) -> DeepCodeState:
        """
        分析现有代码库的便捷方法
        
        Args:
            files: 文件内容字典 {path: content}
            analysis_scope: 分析范围 (full, structure, quality, security)
            
        Returns:
            分析结果状态
        """
        # 准备包含文件的状态
        state = self.initial_state.copy()
        state["files"] = files
        
        # 创建分析请求
        request = f"""Analyze the provided codebase with {analysis_scope} scope.

The codebase contains {len(files)} files:
{chr(10).join(f"- {path}" for path in files.keys())}

Please:
1. Examine the code structure and architecture
2. Identify the main technologies and frameworks used
3. Analyze code quality and potential improvements
4. Create a comprehensive analysis report
5. Suggest next steps for development or improvement"""
        
        return self.invoke(request, state)
    
    def get_agent_status(self, state: DeepCodeState) -> Dict[str, Any]:
        """获取智能体状态摘要"""
        return {
            "session_info": {
                "start_time": state.get("session_start_time"),
                "total_completed_tasks": state.get("total_tasks_completed", 0),
                "execution_metrics": state.get("execution_metrics", {})
            },
            "task_summary": {
                "total_todos": len(state.get("todos", [])),
                "pending_todos": len([t for t in state.get("todos", []) if t["status"] == "pending"]),
                "in_progress_todos": len([t for t in state.get("todos", []) if t["status"] == "in_progress"]),
                "completed_todos": len([t for t in state.get("todos", []) if t["status"] == "completed"])
            },
            "subagent_summary": {
                "total_subagents": len(state.get("subagents", [])),
                "running_subagents": len([a for a in state.get("subagents", []) if a["status"] == "running"]),
                "completed_subagents": len([a for a in state.get("subagents", []) if a["status"] == "completed"])
            },
            "file_summary": {
                "total_files": len(state.get("files", {})),
                "file_types": self._analyze_file_types(state.get("files", {}))
            },
            "knowledge_summary": {
                "total_entries": len(state.get("knowledge_base", [])),
                "categories": self._analyze_knowledge_categories(state.get("knowledge_base", []))
            }
        }
    
    def _analyze_file_types(self, files: Dict[str, str]) -> Dict[str, int]:
        """分析文件类型分布"""
        type_counts = {}
        for file_path in files.keys():
            if "." in file_path:
                ext = file_path.split(".")[-1].lower()
                type_counts[ext] = type_counts.get(ext, 0) + 1
            else:
                type_counts["no_extension"] = type_counts.get("no_extension", 0) + 1
        return type_counts
    
    def _analyze_knowledge_categories(self, knowledge_base: List[Dict]) -> Dict[str, int]:
        """分析知识库分类分布"""
        category_counts = {}
        for entry in knowledge_base:
            category = entry.get("category", "unknown")
            category_counts[category] = category_counts.get(category, 0) + 1
        return category_counts
    
    def export_session_data(self, state: DeepCodeState, format: str = "json") -> str:
        """导出会话数据"""
        export_data = {
            "session_info": {
                "start_time": state.get("session_start_time"),
                "export_time": datetime.now().isoformat(),
                "total_tasks": len(state.get("todos", [])),
                "total_files": len(state.get("files", {})),
                "total_subagents": len(state.get("subagents", []))
            },
            "todos": state.get("todos", []),
            "subagents": state.get("subagents", []),
            "knowledge_base": state.get("knowledge_base", []),
            "file_list": list(state.get("files", {}).keys()),
            "project_context": state.get("project_context"),
            "execution_metrics": state.get("execution_metrics", {})
        }
        
        if format.lower() == "json":
            return json.dumps(export_data, indent=2, ensure_ascii=False)
        else:
            # 可以添加其他格式支持
            return str(export_data)


def create_deep_code_agent(
    model: Optional[LanguageModelLike] = None,
    additional_tools: Optional[List[BaseTool]] = None,
    custom_instructions: str = "",
    enable_subagents: bool = True
) -> DeepCodeAgent:
    """
    创建深度编程助手的工厂函数
    
    Args:
        model: 语言模型实例
        additional_tools: 额外工具
        custom_instructions: 自定义指令
        enable_subagents: 是否启用子智能体
        
    Returns:
        配置好的DeepCodeAgent实例
    """
    return DeepCodeAgent(
        model=model,
        additional_tools=additional_tools,
        custom_instructions=custom_instructions,
        enable_subagents=enable_subagents
    )


# 便捷配置函数

def create_web_development_agent(model: Optional[LanguageModelLike] = None) -> DeepCodeAgent:
    """创建专门用于Web开发的智能体"""
    custom_instructions = """
You are specialized in web development with expertise in:
- Frontend: React, Vue.js, Angular, HTML5, CSS3, JavaScript/TypeScript
- Backend: Node.js, Python (FastAPI, Django, Flask), REST APIs
- Databases: PostgreSQL, MongoDB, Redis
- DevOps: Docker, CI/CD, AWS, Vercel

Focus on modern web development best practices, responsive design, and scalable architecture.
"""
    
    return DeepCodeAgent(
        model=model,
        custom_instructions=custom_instructions,
        enable_subagents=True
    )


def create_data_science_agent(model: Optional[LanguageModelLike] = None) -> DeepCodeAgent:
    """创建专门用于数据科学的智能体"""
    custom_instructions = """
You are specialized in data science and machine learning with expertise in:
- Python: pandas, numpy, scikit-learn, tensorflow, pytorch
- Data Analysis: statistical analysis, data visualization, exploratory data analysis
- Machine Learning: supervised/unsupervised learning, deep learning, model evaluation
- Tools: Jupyter notebooks, MLflow, Apache Airflow
- Databases: SQL, NoSQL, data warehousing

Focus on reproducible research, clean code, and robust data pipelines.
"""
    
    return DeepCodeAgent(
        model=model,
        custom_instructions=custom_instructions,
        enable_subagents=True
    )


def create_mobile_development_agent(model: Optional[LanguageModelLike] = None) -> DeepCodeAgent:
    """创建专门用于移动开发的智能体"""
    custom_instructions = """
You are specialized in mobile development with expertise in:
- Cross-platform: React Native, Flutter, Xamarin
- Native iOS: Swift, SwiftUI, UIKit
- Native Android: Kotlin, Java, Jetpack Compose
- Backend: Firebase, REST APIs, GraphQL
- Tools: Xcode, Android Studio, debugging and testing tools

Focus on user experience, performance optimization, and platform-specific best practices.
"""
    
    return DeepCodeAgent(
        model=model,
        custom_instructions=custom_instructions,
        enable_subagents=True
    )

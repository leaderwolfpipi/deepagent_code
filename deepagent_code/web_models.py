"""
Web API数据模型定义
定义FastAPI接口的请求和响应模型
"""

from pydantic import BaseModel, Field, validator
from typing import Dict, List, Optional, Any, Union, Literal
from datetime import datetime
from enum import Enum

# 枚举类型定义

class ProjectType(str, Enum):
    """项目类型枚举"""
    PYTHON = "python"
    JAVASCRIPT = "javascript" 
    TYPESCRIPT = "typescript"
    REACT = "react"
    FASTAPI = "fastapi"
    DJANGO = "django"
    FLASK = "flask"
    NODEJS = "nodejs"
    VUE = "vue"

class ModelProvider(str, Enum):
    """AI模型提供商枚举"""
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    DEEPSEEK = "deepseek"
    AZURE = "azure"
    OLLAMA = "ollama"
    AUTO = "auto"

class TaskPriority(str, Enum):
    """任务优先级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"

class AgentType(str, Enum):
    """智能体类型枚举"""
    RESEARCH = "research"
    CODING = "coding"
    REVIEW = "review"
    TESTING = "testing"
    DOCUMENTATION = "documentation"
    ARCHITECTURE = "architecture"

class FileOperation(str, Enum):
    """文件操作类型枚举"""
    READ = "read"
    WRITE = "write"
    EDIT = "edit"
    DELETE = "delete"
    LIST = "list"

# 基础数据模型

class TaskModel(BaseModel):
    """任务模型"""
    id: str = Field(..., description="任务ID")
    content: str = Field(..., description="任务内容")
    status: TaskStatus = Field(TaskStatus.PENDING, description="任务状态")
    priority: TaskPriority = Field(TaskPriority.MEDIUM, description="任务优先级")
    category: Optional[str] = Field(None, description="任务分类")
    created_at: Optional[datetime] = Field(None, description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")
    estimated_time: Optional[str] = Field(None, description="预计耗时")
    dependencies: Optional[List[str]] = Field([], description="依赖的任务ID列表")
    assignee: Optional[str] = Field(None, description="负责人/智能体")
    notes: Optional[str] = Field(None, description="备注")

class SubAgentModel(BaseModel):
    """子智能体模型"""
    id: str = Field(..., description="智能体ID")
    type: AgentType = Field(..., description="智能体类型")
    status: Literal["idle", "running", "completed", "failed"] = Field("idle", description="运行状态")
    task_id: Optional[str] = Field(None, description="当前处理的任务ID")
    workspace_path: Optional[str] = Field(None, description="工作空间路径")
    created_at: Optional[datetime] = Field(None, description="创建时间")
    completed_at: Optional[datetime] = Field(None, description="完成时间")
    output_summary: Optional[str] = Field(None, description="输出摘要")

class FileModel(BaseModel):
    """文件模型"""
    path: str = Field(..., description="文件路径")
    content: Optional[str] = Field(None, description="文件内容")
    size: Optional[int] = Field(None, description="文件大小（字符数）")
    lines: Optional[int] = Field(None, description="行数")
    language: Optional[str] = Field(None, description="编程语言")
    created_at: Optional[datetime] = Field(None, description="创建时间")
    modified_at: Optional[datetime] = Field(None, description="修改时间")

class ProjectModel(BaseModel):
    """项目模型"""
    name: str = Field(..., description="项目名称")
    description: Optional[str] = Field("", description="项目描述")
    type: ProjectType = Field(ProjectType.PYTHON, description="项目类型")
    language: Optional[str] = Field(None, description="主要编程语言")
    framework: Optional[str] = Field(None, description="使用的框架")
    requirements: List[str] = Field([], description="项目需求列表")
    current_phase: Optional[str] = Field("planning", description="当前阶段")

# 请求模型

class SessionConfigRequest(BaseModel):
    """会话配置请求"""
    custom_instructions: Optional[str] = Field(None, description="自定义指令")
    enable_subagents: bool = Field(True, description="是否启用子智能体")
    model_provider: ModelProvider = Field(ModelProvider.AUTO, description="模型提供商偏好")
    model_name: Optional[str] = Field(None, description="具体模型名称")
    max_iterations: int = Field(50, description="最大迭代次数", gt=0, le=100)
    temperature: float = Field(0.1, description="模型温度参数", ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, description="最大令牌数", gt=0)

class AgentMessageRequest(BaseModel):
    """智能体消息请求"""
    message: str = Field(..., description="用户消息", min_length=1)
    session_id: str = Field(..., description="会话ID")
    stream: bool = Field(False, description="是否流式返回")
    context: Optional[Dict[str, Any]] = Field(None, description="额外上下文信息")

class ProjectCreateRequest(BaseModel):
    """项目创建请求"""
    session_id: str = Field(..., description="会话ID")
    project: ProjectModel = Field(..., description="项目信息")
    
    @validator('project')
    def validate_project_name(cls, v):
        if not v.name.replace('_', '').replace('-', '').isalnum():
            raise ValueError('项目名称只能包含字母、数字、下划线和连字符')
        return v

class FileOperationRequest(BaseModel):
    """文件操作请求"""
    session_id: str = Field(..., description="会话ID")
    operation: FileOperation = Field(..., description="操作类型")
    file_path: str = Field(..., description="文件路径")
    content: Optional[str] = Field(None, description="文件内容（写入操作时需要）")
    encoding: str = Field("utf-8", description="文件编码")
    
    @validator('content')
    def validate_content_for_write(cls, v, values):
        if values.get('operation') == FileOperation.WRITE and v is None:
            raise ValueError('写入操作必须提供文件内容')
        return v

class CodeAnalysisRequest(BaseModel):
    """代码分析请求"""
    session_id: str = Field(..., description="会话ID")
    files: Optional[Dict[str, str]] = Field(None, description="要分析的文件字典")
    file_paths: Optional[List[str]] = Field(None, description="要分析的文件路径列表")
    analysis_scope: Literal["structure", "quality", "security", "performance", "full"] = Field(
        "full", description="分析范围"
    )
    include_suggestions: bool = Field(True, description="是否包含改进建议")

class TaskCreateRequest(BaseModel):
    """任务创建请求"""
    session_id: str = Field(..., description="会话ID")
    tasks: List[TaskModel] = Field(..., description="任务列表", min_items=1)

class TaskUpdateRequest(BaseModel):
    """任务更新请求"""
    session_id: str = Field(..., description="会话ID")
    task_id: str = Field(..., description="任务ID")
    status: Optional[TaskStatus] = Field(None, description="新状态")
    priority: Optional[TaskPriority] = Field(None, description="新优先级")
    notes: Optional[str] = Field(None, description="更新备注")

class SubAgentCreateRequest(BaseModel):
    """子智能体创建请求"""
    session_id: str = Field(..., description="会话ID")
    agent_type: AgentType = Field(..., description="智能体类型")
    task_description: str = Field(..., description="任务描述", min_length=1)
    task_id: Optional[str] = Field(None, description="关联的任务ID")

# 响应模型

class BaseResponse(BaseModel):
    """基础响应模型"""
    success: bool = Field(True, description="操作是否成功")
    message: Optional[str] = Field(None, description="响应消息")
    timestamp: datetime = Field(default_factory=datetime.now, description="响应时间戳")

class SessionResponse(BaseResponse):
    """会话响应"""
    session_id: str = Field(..., description="会话ID")
    config: Optional[Dict[str, Any]] = Field(None, description="会话配置")
    created_at: Optional[datetime] = Field(None, description="创建时间")

class SessionListResponse(BaseResponse):
    """会话列表响应"""
    sessions: List[Dict[str, Any]] = Field([], description="会话列表")
    total_count: int = Field(0, description="总数量")
    active_count: int = Field(0, description="活跃会话数量")

class AgentResponse(BaseResponse):
    """智能体响应"""
    response: str = Field(..., description="智能体回复内容")
    session_id: str = Field(..., description="会话ID")
    execution_metrics: Optional[Dict[str, Any]] = Field(None, description="执行指标")
    files_modified: Optional[List[str]] = Field(None, description="修改的文件列表")
    tasks_created: Optional[List[str]] = Field(None, description="创建的任务ID列表")

class ProjectResponse(BaseResponse):
    """项目响应"""
    project_name: str = Field(..., description="项目名称")
    session_id: str = Field(..., description="会话ID")
    files_created: int = Field(0, description="创建的文件数量")
    structure_summary: Optional[Dict[str, Any]] = Field(None, description="项目结构摘要")

class FileListResponse(BaseResponse):
    """文件列表响应"""
    session_id: str = Field(..., description="会话ID")
    files: List[FileModel] = Field([], description="文件列表")
    total_files: int = Field(0, description="文件总数")
    total_size: int = Field(0, description="总大小（字符数）")

class FileOperationResponse(BaseResponse):
    """文件操作响应"""
    operation: FileOperation = Field(..., description="执行的操作")
    file_path: str = Field(..., description="文件路径")
    content: Optional[str] = Field(None, description="文件内容（读取操作时返回）")

class CodeAnalysisResponse(BaseResponse):
    """代码分析响应"""
    session_id: str = Field(..., description="会话ID")
    analysis_result: str = Field(..., description="分析结果")
    files_analyzed: int = Field(0, description="分析的文件数量")
    issues_found: Optional[int] = Field(None, description="发现的问题数量")
    suggestions: Optional[List[str]] = Field(None, description="改进建议列表")

class TaskResponse(BaseResponse):
    """任务响应"""
    session_id: str = Field(..., description="会话ID")
    tasks: List[TaskModel] = Field([], description="任务列表")
    total_tasks: int = Field(0, description="任务总数")
    pending_tasks: int = Field(0, description="待处理任务数")
    completed_tasks: int = Field(0, description="已完成任务数")

class SubAgentResponse(BaseResponse):
    """子智能体响应"""
    session_id: str = Field(..., description="会话ID")
    agents: List[SubAgentModel] = Field([], description="子智能体列表")
    total_agents: int = Field(0, description="智能体总数")
    running_agents: int = Field(0, description="运行中的智能体数")

class SessionStatusResponse(BaseResponse):
    """会话状态响应"""
    session_id: str = Field(..., description="会话ID")
    session_info: Dict[str, Any] = Field(..., description="会话信息")
    agent_status: Dict[str, Any] = Field(..., description="智能体状态")
    statistics: Dict[str, Any] = Field(..., description="统计信息")

class HealthResponse(BaseResponse):
    """健康检查响应"""
    status: str = Field(..., description="服务状态")
    active_sessions: int = Field(0, description="活跃会话数")
    active_connections: int = Field(0, description="活跃连接数")
    system_info: Optional[Dict[str, Any]] = Field(None, description="系统信息")

class ConfigStatusResponse(BaseResponse):
    """配置状态响应"""
    config_status: Dict[str, Any] = Field(..., description="配置状态")
    available_models: List[str] = Field([], description="可用模型列表")
    missing_configs: List[str] = Field([], description="缺失的配置项")

# WebSocket消息模型

class WebSocketMessage(BaseModel):
    """WebSocket消息基类"""
    type: str = Field(..., description="消息类型")
    session_id: str = Field(..., description="会话ID")
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")

class WebSocketAgentMessage(WebSocketMessage):
    """WebSocket智能体消息"""
    type: Literal["agent_message"] = "agent_message"
    content: str = Field(..., description="消息内容")

class WebSocketAgentResponse(WebSocketMessage):
    """WebSocket智能体响应"""
    type: Literal["agent_response"] = "agent_response"
    content: str = Field(..., description="响应内容")
    execution_metrics: Optional[Dict[str, Any]] = Field(None, description="执行指标")

class WebSocketPing(WebSocketMessage):
    """WebSocket心跳消息"""
    type: Literal["ping"] = "ping"

class WebSocketPong(WebSocketMessage):
    """WebSocket心跳响应"""
    type: Literal["pong"] = "pong"

class WebSocketError(WebSocketMessage):
    """WebSocket错误消息"""
    type: Literal["error"] = "error"
    error: str = Field(..., description="错误信息")
    error_code: Optional[str] = Field(None, description="错误码")

class WebSocketStatus(WebSocketMessage):
    """WebSocket状态更新"""
    type: Literal["status"] = "status"
    status: str = Field(..., description="状态信息")
    data: Optional[Dict[str, Any]] = Field(None, description="附加数据")

# 导出数据模型

class ExportFormat(str, Enum):
    """导出格式枚举"""
    JSON = "json"
    YAML = "yaml"
    MARKDOWN = "markdown"
    ZIP = "zip"

class ExportRequest(BaseModel):
    """导出请求"""
    session_id: str = Field(..., description="会话ID")
    format: ExportFormat = Field(ExportFormat.JSON, description="导出格式")
    include_files: bool = Field(True, description="是否包含文件内容")
    include_history: bool = Field(True, description="是否包含历史记录")
    include_metrics: bool = Field(False, description="是否包含执行指标")

class ExportResponse(BaseResponse):
    """导出响应"""
    session_id: str = Field(..., description="会话ID")
    format: ExportFormat = Field(..., description="导出格式")
    download_url: Optional[str] = Field(None, description="下载链接")
    data: Optional[Dict[str, Any]] = Field(None, description="导出数据（小文件时直接返回）")

# 错误模型

class ErrorDetail(BaseModel):
    """错误详情"""
    type: str = Field(..., description="错误类型")
    message: str = Field(..., description="错误消息")
    field: Optional[str] = Field(None, description="相关字段")
    code: Optional[str] = Field(None, description="错误代码")

class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = Field(False, description="操作失败")
    error: str = Field(..., description="错误消息")
    details: Optional[List[ErrorDetail]] = Field(None, description="错误详情列表")
    timestamp: datetime = Field(default_factory=datetime.now, description="错误时间")
    request_id: Optional[str] = Field(None, description="请求ID（用于追踪）")

# 配置模型类的JSON序列化
class Config:
    """Pydantic配置"""
    json_encoders = {
        datetime: lambda dt: dt.isoformat()
    }
    use_enum_values = True  # 枚举值序列化为字符串
    allow_population_by_field_name = True  # 允许使用字段名填充

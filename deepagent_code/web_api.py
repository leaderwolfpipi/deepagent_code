"""
DeepAgent Code Web API
基于FastAPI的Web服务，提供与DeepAgents交互的RESTful API和WebSocket接口
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Depends, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, List, Optional, Any, Union, AsyncGenerator
import asyncio
import json
import uuid
from datetime import datetime
import logging
from pathlib import Path
from enum import Enum
from dataclasses import dataclass, asdict

# 动态导入处理，支持直接运行和模块导入
try:
    # 尝试相对导入（作为模块使用时）
    from .agent import DeepCodeAgent, create_deep_code_agent
    from .state import DeepCodeState, StateManager
    from .config import config_manager
    from .web_models import (
        SessionConfigRequest, AgentMessageRequest, ProjectCreateRequest,
        FileOperationRequest, CodeAnalysisRequest, SessionResponse,
        AgentResponse, ProjectResponse, FileListResponse, FileOperationResponse,
        CodeAnalysisResponse, HealthResponse, ConfigStatusResponse,
        WebSocketMessage, WebSocketAgentMessage, WebSocketAgentResponse,
        WebSocketPing, WebSocketPong, WebSocketError, WebSocketStatus
    )
except ImportError:
    # 回退到绝对导入（直接运行时）
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).parent))
    
    from agent import DeepCodeAgent, create_deep_code_agent
    from state import DeepCodeState, StateManager
    from config import config_manager
    from web_models import (
        SessionConfigRequest, AgentMessageRequest, ProjectCreateRequest,
        FileOperationRequest, CodeAnalysisRequest, SessionResponse,
        AgentResponse, ProjectResponse, FileListResponse, FileOperationResponse,
        CodeAnalysisResponse, HealthResponse, ConfigStatusResponse,
        WebSocketMessage, WebSocketAgentMessage, WebSocketAgentResponse,
        WebSocketPing, WebSocketPong, WebSocketError, WebSocketStatus
    )

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="DeepAgent Code API",
    description="智能编程助手Web服务API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境中应该限制特定域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加静态文件服务
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
else:
    # 如果static目录不存在，创建它
    static_dir.mkdir(exist_ok=True)

# 全局会话管理
class SessionManager:
    """会话管理器"""
    
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.agents: Dict[str, DeepCodeAgent] = {}
    
    def create_session(self, session_config: Optional[Dict] = None) -> str:
        """创建新会话"""
        session_id = str(uuid.uuid4())
        
        try:
            # 创建智能体实例
            agent = create_deep_code_agent(
                custom_instructions=session_config.get("custom_instructions", "") if session_config else "",
                enable_subagents=session_config.get("enable_subagents", True) if session_config else True
            )
            
            self.agents[session_id] = agent
            self.sessions[session_id] = {
                "created_at": datetime.now().isoformat(),
                "config": session_config or {},
                "state": agent.initial_state.copy(),
                "active": True
            }
            
            logger.info(f"Created session {session_id}")
            return session_id
            
        except Exception as e:
            logger.error(f"Failed to create session: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to create session: {str(e)}")
    
    def get_session(self, session_id: str) -> Dict[str, Any]:
        """获取会话信息"""
        if session_id not in self.sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        return self.sessions[session_id]
    
    def get_agent(self, session_id: str) -> DeepCodeAgent:
        """获取会话对应的智能体"""
        if session_id not in self.agents:
            raise HTTPException(status_code=404, detail="Session not found")
        return self.agents[session_id]
    
    def update_session_state(self, session_id: str, state: DeepCodeState):
        """更新会话状态"""
        if session_id in self.sessions:
            self.sessions[session_id]["state"] = state
            self.sessions[session_id]["last_updated"] = datetime.now().isoformat()
    
    def close_session(self, session_id: str):
        """关闭会话"""
        if session_id in self.sessions:
            self.sessions[session_id]["active"] = False
            self.sessions[session_id]["closed_at"] = datetime.now().isoformat()
        if session_id in self.agents:
            del self.agents[session_id]

# 全局会话管理器实例
session_manager = SessionManager()

# WebSocket连接管理
class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, session_id: str):
        """接受WebSocket连接"""
        await websocket.accept()
        self.active_connections[session_id] = websocket
        logger.info(f"WebSocket connected for session {session_id}")
    
    def disconnect(self, session_id: str):
        """断开WebSocket连接"""
        if session_id in self.active_connections:
            del self.active_connections[session_id]
            logger.info(f"WebSocket disconnected for session {session_id}")
    
    async def send_message(self, session_id: str, message: dict):
        """发送消息到特定会话"""
        if session_id in self.active_connections:
            try:
                await self.active_connections[session_id].send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Failed to send message to {session_id}: {e}")
                self.disconnect(session_id)
    
    async def broadcast(self, message: dict):
        """广播消息到所有连接"""
        for session_id in list(self.active_connections.keys()):
            await self.send_message(session_id, message)

# 全局连接管理器实例
connection_manager = ConnectionManager()

# 增强功能的数据结构
class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"  
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TaskPriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"

@dataclass
class Task:
    """任务数据结构"""
    id: str
    session_id: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    progress: float = 0.0
    current_step: str = ""
    steps: List[str] = None
    error_message: Optional[str] = None
    can_interrupt: bool = True
    context: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.steps is None:
            self.steps = []
        if self.context is None:
            self.context = {}

@dataclass 
class StreamMessage:
    """流式消息数据结构"""
    type: str
    content: str
    timestamp: datetime
    task_id: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class TaskManager:
    """任务管理器 - 支持中断、恢复、错误处理"""
    
    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.task_streams: Dict[str, List[StreamMessage]] = {}
        
    def create_task(self, session_id: str, description: str, 
                   priority: TaskPriority = TaskPriority.NORMAL) -> str:
        """创建新任务"""
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        
        task = Task(
            id=task_id,
            session_id=session_id,
            description=description,
            status=TaskStatus.PENDING,
            priority=priority,
            created_at=datetime.now()
        )
        
        self.tasks[task_id] = task
        self.task_streams[task_id] = []
        
        logger.info(f"Created task {task_id}: {description}")
        return task_id
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """获取任务"""
        return self.tasks.get(task_id)
    
    def update_task_status(self, task_id: str, status: TaskStatus, 
                          error_message: Optional[str] = None):
        """更新任务状态"""
        if task_id in self.tasks:
            task = self.tasks[task_id]
            task.status = status
            
            if status == TaskStatus.RUNNING and not task.started_at:
                task.started_at = datetime.now()
            elif status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
                task.completed_at = datetime.now()
                
            if error_message:
                task.error_message = error_message
                
            logger.info(f"Task {task_id} status updated to {status}")
    
    def update_task_progress(self, task_id: str, progress: float, current_step: str = ""):
        """更新任务进度"""
        if task_id in self.tasks:
            task = self.tasks[task_id]
            task.progress = max(0, min(100, progress))
            if current_step:
                task.current_step = current_step
    
    async def interrupt_task(self, task_id: str, reason: str = "User interrupt") -> bool:
        """中断任务"""
        if task_id not in self.tasks:
            return False
            
        task = self.tasks[task_id]
        if not task.can_interrupt:
            return False
            
        # 取消异步任务
        if task_id in self.running_tasks:
            running_task = self.running_tasks[task_id]
            running_task.cancel()
            del self.running_tasks[task_id]
        
        # 更新状态
        self.update_task_status(task_id, TaskStatus.CANCELLED, reason)
        
        # 通知客户端
        await self.broadcast_task_update(task_id)
        
        logger.info(f"Task {task_id} interrupted: {reason}")
        return True
    
    async def resume_task(self, task_id: str) -> bool:
        """恢复任务"""
        if task_id not in self.tasks:
            return False
            
        task = self.tasks[task_id]
        if task.status != TaskStatus.PAUSED:
            return False
            
        # 重新启动任务
        self.update_task_status(task_id, TaskStatus.PENDING)
        await self.broadcast_task_update(task_id)
        
        logger.info(f"Task {task_id} resumed")
        return True
    
    async def add_stream_message(self, task_id: str, message: StreamMessage):
        """添加流式消息"""
        if task_id in self.task_streams:
            self.task_streams[task_id].append(message)
            
            # 广播消息到客户端
            await self.broadcast_stream_message(task_id, message)
    
    async def broadcast_task_update(self, task_id: str):
        """广播任务更新"""
        task = self.get_task(task_id)
        if task:
            message = {
                "type": "task_update",
                "task": asdict(task),
                "timestamp": datetime.now().isoformat()
            }
            await connection_manager.send_message(task.session_id, message)
    
    async def broadcast_stream_message(self, task_id: str, stream_message: StreamMessage):
        """广播流式消息"""
        task = self.get_task(task_id)
        if task:
            message = {
                "type": "stream_message",
                "task_id": task_id,
                "stream_data": asdict(stream_message),
                "timestamp": datetime.now().isoformat()
            }
            await connection_manager.send_message(task.session_id, message)
    
    def get_session_tasks(self, session_id: str) -> List[Task]:
        """获取会话的所有任务"""
        return [task for task in self.tasks.values() if task.session_id == session_id]

# 全局任务管理器
task_manager = TaskManager()

class EnhancedAgent:
    """增强的智能体 - 支持流式处理和中断"""
    
    def __init__(self, base_agent: DeepCodeAgent):
        self.base_agent = base_agent
        
    async def execute_with_streaming(self, task_id: str, message: str, 
                                   state: DeepCodeState) -> AsyncGenerator[StreamMessage, None]:
        """执行任务并返回流式响应"""
        try:
            # 更新任务状态
            task_manager.update_task_status(task_id, TaskStatus.RUNNING)
            task_manager.update_task_progress(task_id, 10, "开始分析任务...")
            
            yield StreamMessage(
                type="status",
                content="开始分析您的请求...",
                timestamp=datetime.now(),
                task_id=task_id
            )
            
            # 分析任务复杂度
            task_manager.update_task_progress(task_id, 20, "分析任务复杂度...")
            
            # 模拟任务分解
            steps = self._analyze_task_steps(message)
            task = task_manager.get_task(task_id)
            if task:
                task.steps = steps
            
            yield StreamMessage(
                type="plan",
                content=f"任务分解完成，共{len(steps)}个步骤:\n" + "\n".join(f"{i+1}. {step}" for i, step in enumerate(steps)),
                timestamp=datetime.now(),
                task_id=task_id
            )
            
            # 逐步执行
            for i, step in enumerate(steps):
                # 检查任务是否被中断
                task = task_manager.get_task(task_id)
                if not task or task.status == TaskStatus.CANCELLED:
                    yield StreamMessage(
                        type="interrupted",
                        content="任务已被中断",
                        timestamp=datetime.now(),
                        task_id=task_id
                    )
                    return
                
                progress = 30 + (i / len(steps)) * 60
                task_manager.update_task_progress(task_id, progress, f"执行步骤 {i+1}: {step}")
                
                yield StreamMessage(
                    type="step_start",
                    content=f"开始执行步骤 {i+1}: {step}",
                    timestamp=datetime.now(),
                    task_id=task_id
                )
                
                # 模拟步骤执行
                await asyncio.sleep(1)  # 模拟处理时间
                
                # 执行具体步骤
                step_result = await self._execute_step(step, message, state)
                
                yield StreamMessage(
                    type="step_result",
                    content=step_result,
                    timestamp=datetime.now(),
                    task_id=task_id,
                    metadata={"step_index": i, "step_name": step}
                )
            
            # 最终结果
            task_manager.update_task_progress(task_id, 95, "生成最终结果...")
            
            # 调用原始智能体获取最终结果
            final_result = self.base_agent.invoke(message, state)
            
            task_manager.update_task_progress(task_id, 100, "任务完成")
            task_manager.update_task_status(task_id, TaskStatus.COMPLETED)
            
            yield StreamMessage(
                type="final_result",
                content=self._extract_agent_response(final_result),
                timestamp=datetime.now(),
                task_id=task_id,
                metadata={"execution_metrics": final_result.get("execution_metrics", {})}
            )
            
        except Exception as e:
            error_msg = f"任务执行失败: {str(e)}"
            task_manager.update_task_status(task_id, TaskStatus.FAILED, error_msg)
            
            yield StreamMessage(
                type="error",
                content=error_msg,
                timestamp=datetime.now(),
                task_id=task_id
            )
    
    def _analyze_task_steps(self, message: str) -> List[str]:
        """分析任务步骤"""
        # 简单的启发式分析
        if "项目" in message or "创建" in message:
            return [
                "分析项目需求",
                "设计项目结构", 
                "生成核心文件",
                "添加配置文件",
                "生成文档"
            ]
        elif "分析" in message or "检查" in message:
            return [
                "读取代码文件",
                "语法分析",
                "质量评估", 
                "生成报告"
            ]
        elif "修改" in message or "优化" in message:
            return [
                "理解修改需求",
                "定位相关代码",
                "生成修改方案",
                "应用修改",
                "验证结果"
            ]
        else:
            return [
                "理解用户需求",
                "制定解决方案",
                "实施方案",
                "验证结果"
            ]
    
    async def _execute_step(self, step: str, message: str, state: DeepCodeState) -> str:
        """执行单个步骤"""
        # 这里可以根据步骤类型调用不同的处理逻辑
        await asyncio.sleep(0.5)  # 模拟处理时间
        return f"步骤 '{step}' 执行完成"
    
    def _extract_agent_response(self, result_state: DeepCodeState) -> str:
        """提取智能体响应"""
        messages = result_state.get("messages", [])
        if messages:
            last_message = messages[-1]
            if hasattr(last_message, 'content'):
                return last_message.content
            elif isinstance(last_message, dict):
                return last_message.get("content", "")
        return "任务完成，但没有返回具体内容"

# 使用导入的模型，这些定义已经在web_models.py中了

# API端点实现

@app.get("/", response_class=HTMLResponse)
async def root():
    """根路径 - 返回简单的欢迎页面"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>DeepAgent Code API</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .header { color: #2c3e50; }
            .section { margin: 20px 0; }
            .link { color: #3498db; text-decoration: none; }
            .link:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <h1 class="header">🤖 DeepAgent Code API</h1>
        <div class="section">
            <h2>智能编程助手Web服务</h2>
            <p>这是一个基于FastAPI的DeepAgent Code Web服务接口</p>
        </div>
        
        <div class="section">
            <h3>📚 API文档</h3>
            <ul>
                <li><a href="/docs" class="link">Swagger UI 文档</a></li>
                <li><a href="/redoc" class="link">ReDoc 文档</a></li>
            </ul>
        </div>
        
        <div class="section">
            <h3>🚀 快速开始</h3>
            <ol>
                <li>创建会话: <code>POST /sessions</code></li>
                <li>发送消息: <code>POST /agent/invoke</code></li>
                <li>查看状态: <code>GET /sessions/{session_id}</code></li>
            </ol>
        </div>
        
        <div class="section">
            <h3>💡 功能特性</h3>
            <ul>
                <li>智能编程助手对话</li>
                <li>项目代码生成和管理</li>
                <li>实时WebSocket通信</li>
                <li>多会话管理</li>
                <li>文件系统操作</li>
                <li>代码质量分析</li>
            </ul>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_sessions": len(session_manager.sessions),
        "active_connections": len(connection_manager.active_connections)
    }

@app.get("/config/status")
async def config_status():
    """获取配置状态"""
    status = config_manager.check_env_config()
    return {
        "config_status": status,
        "available_models": status.get("unified_providers", []) + (["anthropic"] if status["anthropic"] else [])
    }

# 会话管理端点

@app.post("/sessions", response_model=SessionResponse)
async def create_session(config: Optional[SessionConfigRequest] = None):
    """创建新会话"""
    try:
        session_config = config.dict() if config else None
        session_id = session_manager.create_session(session_config)
        
        return {
            "session_id": session_id,
            "status": "created",
            "config": session_config,
            "created_at": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Failed to create session: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sessions")
async def list_sessions():
    """列出所有会话"""
    sessions = []
    for session_id, session_data in session_manager.sessions.items():
        sessions.append({
            "session_id": session_id,
            "created_at": session_data["created_at"],
            "active": session_data["active"],
            "last_updated": session_data.get("last_updated"),
            "config": session_data["config"]
        })
    
    return {
        "sessions": sessions,
        "total_count": len(sessions),
        "active_count": len([s for s in sessions if s["active"]])
    }

@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """获取会话详情"""
    session_data = session_manager.get_session(session_id)
    agent = session_manager.get_agent(session_id)
    
    # 获取状态摘要
    state = session_data["state"]
    status_summary = agent.get_agent_status(state)
    
    return {
        "session_id": session_id,
        "session_info": session_data,
        "agent_status": status_summary
    }

@app.delete("/sessions/{session_id}")
async def close_session(session_id: str):
    """关闭会话"""
    session_manager.close_session(session_id)
    connection_manager.disconnect(session_id)
    
    return {
        "session_id": session_id,
        "status": "closed",
        "closed_at": datetime.now().isoformat()
    }

# 智能体交互端点

@app.post("/agent/invoke", response_model=AgentResponse)
async def invoke_agent(request: AgentMessageRequest, background_tasks: BackgroundTasks):
    """调用智能体处理请求"""
    session_data = session_manager.get_session(request.session_id)
    agent = session_manager.get_agent(request.session_id)
    
    try:
        if request.stream:
            # 流式处理 - 通过WebSocket返回
            background_tasks.add_task(
                _stream_agent_response,
                agent, request.message, session_data["state"], request.session_id
            )
            
            return {
                "status": "processing",
                "message": "Response will be streamed via WebSocket",
                "session_id": request.session_id
            }
        else:
            # 同步处理
            result_state = agent.invoke(request.message, session_data["state"])
            
            # 更新会话状态
            session_manager.update_session_state(request.session_id, result_state)
            
            # 提取响应消息
            messages = result_state.get("messages", [])
            last_message = messages[-1] if messages else {"content": "No response"}
            
            return {
                "response": last_message.get("content", ""),
                "session_id": request.session_id,
                "status": "completed",
                "execution_metrics": result_state.get("execution_metrics", {})
            }
            
    except Exception as e:
        logger.error(f"Agent invoke failed for session {request.session_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def _stream_agent_response(agent: DeepCodeAgent, message: str, state: DeepCodeState, session_id: str):
    """后台流式处理智能体响应"""
    try:
        # 发送开始消息
        await connection_manager.send_message(session_id, {
            "type": "agent_start",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat()
        })
        
        # 调用智能体（这里简化处理，实际应该实现真正的流式处理）
        result_state = agent.invoke(message, state, stream=True)
        
        # 更新会话状态
        session_manager.update_session_state(session_id, result_state)
        
        # 发送结果
        messages = result_state.get("messages", [])
        last_message = messages[-1] if messages else {"content": "No response"}
        
        await connection_manager.send_message(session_id, {
            "type": "agent_response",
            "content": last_message.get("content", ""),
            "session_id": session_id,
            "execution_metrics": result_state.get("execution_metrics", {}),
            "timestamp": datetime.now().isoformat()
        })
        
        # 发送完成消息
        await connection_manager.send_message(session_id, {
            "type": "agent_complete",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Stream processing failed: {e}")
        await connection_manager.send_message(session_id, {
            "type": "agent_error",
            "error": str(e),
            "session_id": session_id,
            "timestamp": datetime.now().isoformat()
        })

# 增强的API端点

@app.post("/enhanced/agent/invoke")
async def enhanced_agent_invoke(request: dict):
    """增强的智能体调用 - 支持实时流式响应和中断"""
    session_id = request.get("session_id")
    message = request.get("message", "")
    priority = TaskPriority(request.get("priority", "normal"))
    
    session_data = session_manager.get_session(session_id)
    agent = session_manager.get_agent(session_id)
    
    # 创建任务
    task_id = task_manager.create_task(
        session_id=session_id,
        description=message,
        priority=priority
    )
    
    # 创建增强智能体
    enhanced_agent = EnhancedAgent(agent)
    
    # 异步执行任务
    async def execute_task():
        try:
            async for stream_message in enhanced_agent.execute_with_streaming(
                task_id, message, session_data["state"]
            ):
                await task_manager.add_stream_message(task_id, stream_message)
        except Exception as e:
            logger.error(f"Task execution failed: {e}")
            task_manager.update_task_status(task_id, TaskStatus.FAILED, str(e))
    
    # 启动异步任务
    asyncio_task = asyncio.create_task(execute_task())
    task_manager.running_tasks[task_id] = asyncio_task
    
    return {
        "success": True,
        "task_id": task_id,
        "message": "任务已启动，请通过WebSocket接收实时更新",
        "status": "running"
    }

@app.post("/enhanced/task/control")
async def control_task(request: dict):
    """任务控制 - 中断、恢复、取消"""
    task_id = request.get("task_id")
    action = request.get("action")
    reason = request.get("reason")
    
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if action == "interrupt":
        success = await task_manager.interrupt_task(task_id, reason or "User request")
        return {"success": success, "action": "interrupt", "task_id": task_id}
    
    elif action == "resume":
        success = await task_manager.resume_task(task_id)
        return {"success": success, "action": "resume", "task_id": task_id}
    
    elif action == "cancel":
        success = await task_manager.interrupt_task(task_id, "Cancelled by user")
        return {"success": success, "action": "cancel", "task_id": task_id}
    
    else:
        raise HTTPException(status_code=400, detail="Invalid action")

@app.get("/enhanced/tasks/{session_id}")
async def get_session_tasks_enhanced(session_id: str):
    """获取会话的所有任务"""
    tasks = task_manager.get_session_tasks(session_id)
    return {
        "session_id": session_id,
        "tasks": [asdict(task) for task in tasks],
        "total_tasks": len(tasks),
        "running_tasks": len([t for t in tasks if t.status == TaskStatus.RUNNING])
    }

@app.get("/enhanced/task/{task_id}/stream")
async def get_task_stream(task_id: str):
    """获取任务的流式消息历史"""
    if task_id not in task_manager.task_streams:
        raise HTTPException(status_code=404, detail="Task not found")
    
    messages = task_manager.task_streams[task_id]
    return {
        "task_id": task_id,
        "messages": [asdict(msg) for msg in messages],
        "total_messages": len(messages)
    }

@app.post("/enhanced/agent/fix-and-continue")
async def fix_and_continue(request: dict):
    """错误修复并继续 - 类似Cursor的错误处理"""
    task_id = request.get("task_id")
    error_description = request.get("error_description")
    fix_instruction = request.get("fix_instruction")
    
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # 记录错误和修复指令
    task.context.update({
        "last_error": error_description,
        "fix_instruction": fix_instruction,
        "retry_count": task.context.get("retry_count", 0) + 1
    })
    
    # 构建修复消息
    fix_message = f"""
    之前的任务遇到了问题: {error_description}
    
    请根据以下指导修复问题: {fix_instruction}
    
    原始任务: {task.description}
    
    请修复问题并继续完成任务。
    """
    
    # 重新启动任务
    session_data = session_manager.get_session(task.session_id)
    agent = session_manager.get_agent(task.session_id)
    enhanced_agent = EnhancedAgent(agent)
    
    # 更新任务状态
    task_manager.update_task_status(task_id, TaskStatus.RUNNING)
    
    # 异步执行修复
    async def execute_fix():
        try:
            async for stream_message in enhanced_agent.execute_with_streaming(
                task_id, fix_message, session_data["state"]
            ):
                await task_manager.add_stream_message(task_id, stream_message)
        except Exception as e:
            logger.error(f"Fix and continue failed: {e}")
            task_manager.update_task_status(task_id, TaskStatus.FAILED, str(e))
    
    asyncio_task = asyncio.create_task(execute_fix())
    task_manager.running_tasks[task_id] = asyncio_task
    
    return {
        "success": True,
        "task_id": task_id,
        "message": "错误修复任务已启动",
        "retry_count": task.context.get("retry_count", 1)
    }

@app.post("/agent/create_project", response_model=ProjectResponse)
async def create_project(request: ProjectCreateRequest):
    """创建新项目"""
    session_data = session_manager.get_session(request.session_id)
    agent = session_manager.get_agent(request.session_id)
    
    try:
        result_state = agent.create_project(
            project_name=request.project.name,
            project_type=request.project.type.value,
            description=request.project.description,
            requirements=request.project.requirements
        )
        
        # 更新会话状态
        session_manager.update_session_state(request.session_id, result_state)
        
        return {
            "success": True,
            "project_name": request.project.name,
            "session_id": request.session_id,
            "files_created": len(result_state.get("files", {}))
        }
        
    except Exception as e:
        logger.error(f"Project creation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agent/analyze_code")
async def analyze_code(request: CodeAnalysisRequest):
    """分析代码"""
    session_data = session_manager.get_session(request.session_id)
    agent = session_manager.get_agent(request.session_id)
    
    try:
        if request.files:
            # 分析提供的文件
            result_state = agent.analyze_codebase(
                files=request.files,
                analysis_scope=request.analysis_scope
            )
        else:
            # 分析会话中的文件
            current_files = session_data["state"].get("files", {})
            if not current_files:
                raise HTTPException(status_code=400, detail="No files to analyze")
            
            result_state = agent.analyze_codebase(
                files=current_files,
                analysis_scope=request.analysis_scope
            )
        
        # 更新会话状态
        session_manager.update_session_state(request.session_id, result_state)
        
        # 提取分析结果
        messages = result_state.get("messages", [])
        analysis_message = messages[-1] if messages else {"content": "Analysis completed"}
        
        return {
            "analysis_result": analysis_message.get("content", ""),
            "session_id": request.session_id,
            "files_analyzed": len(request.files) if request.files else len(session_data["state"].get("files", {}))
        }
        
    except Exception as e:
        logger.error(f"Code analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 文件操作端点

@app.post("/files/operation", response_model=FileOperationResponse)
async def file_operation(request: FileOperationRequest):
    """文件操作"""
    session_data = session_manager.get_session(request.session_id)
    current_files = session_data["state"].get("files", {})
    
    try:
        if request.operation.value == "read":
            if request.file_path not in current_files:
                raise HTTPException(status_code=404, detail="File not found")
            
            return {
                "success": True,
                "operation": request.operation,
                "file_path": request.file_path,
                "content": current_files[request.file_path]
            }
            
        elif request.operation.value == "write":
            if not request.content:
                raise HTTPException(status_code=400, detail="Content required for write operation")
            
            current_files[request.file_path] = request.content
            
            # 更新状态
            new_state = session_data["state"].copy()
            new_state["files"] = current_files
            session_manager.update_session_state(request.session_id, new_state)
            
            return {
                "success": True,
                "operation": request.operation,
                "file_path": request.file_path
            }
            
        elif request.operation.value == "delete":
            if request.file_path not in current_files:
                raise HTTPException(status_code=404, detail="File not found")
            
            del current_files[request.file_path]
            
            # 更新状态
            new_state = session_data["state"].copy()
            new_state["files"] = current_files
            session_manager.update_session_state(request.session_id, new_state)
            
            return {
                "success": True,
                "operation": request.operation,
                "file_path": request.file_path
            }
            
        else:
            raise HTTPException(status_code=400, detail="Invalid operation")
            
    except Exception as e:
        logger.error(f"File operation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/files/{session_id}", response_model=FileListResponse)
async def list_files(session_id: str):
    """列出会话中的所有文件"""
    session_data = session_manager.get_session(session_id)
    files = session_data["state"].get("files", {})
    
    file_list = []
    for file_path, content in files.items():
        file_list.append({
            "path": file_path,
            "size": len(content),
            "lines": len(content.splitlines()) if content else 0
        })
    
    return {
        "success": True,
        "session_id": session_id,
        "files": file_list,
        "total_files": len(file_list),
        "total_size": sum(len(content) for content in files.values())
    }

# WebSocket端点

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """WebSocket连接端点"""
    # 验证会话存在
    try:
        session_manager.get_session(session_id)
    except HTTPException:
        await websocket.close(code=1008, reason="Session not found")
        return
    
    await connection_manager.connect(websocket, session_id)
    
    try:
        while True:
            # 接收消息
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # 处理不同类型的消息
            if message_data.get("type") == "ping":
                await connection_manager.send_message(session_id, {
                    "type": "pong",
                    "timestamp": datetime.now().isoformat()
                })
            elif message_data.get("type") == "agent_message":
                # 处理普通智能体消息
                agent = session_manager.get_agent(session_id)
                session_data = session_manager.get_session(session_id)
                
                # 异步处理
                asyncio.create_task(_stream_agent_response(
                    agent, 
                    message_data.get("content", ""), 
                    session_data["state"], 
                    session_id
                ))
            
            elif message_data.get("type") == "enhanced_agent_message":
                # 处理增强智能体消息
                request_data = {
                    "session_id": session_id,
                    "message": message_data.get("content", ""),
                    "priority": message_data.get("priority", "normal")
                }
                
                # 调用增强的智能体
                result = await enhanced_agent_invoke(request_data)
                await connection_manager.send_message(session_id, {
                    "type": "task_created",
                    "task_id": result["task_id"],
                    "timestamp": datetime.now().isoformat()
                })
            
            elif message_data.get("type") == "task_control":
                # 任务控制
                control_request = {
                    "task_id": message_data.get("task_id"),
                    "action": message_data.get("action"),
                    "reason": message_data.get("reason")
                }
                
                result = await control_task(control_request)
                await connection_manager.send_message(session_id, {
                    "type": "task_control_result",
                    "result": result,
                    "timestamp": datetime.now().isoformat()
                })
            
            elif message_data.get("type") == "get_tasks":
                # 获取任务列表
                tasks = task_manager.get_session_tasks(session_id)
                await connection_manager.send_message(session_id, {
                    "type": "tasks_list",
                    "tasks": [asdict(task) for task in tasks],
                    "timestamp": datetime.now().isoformat()
                })
            
    except WebSocketDisconnect:
        connection_manager.disconnect(session_id)
    except Exception as e:
        logger.error(f"WebSocket error for session {session_id}: {e}")
        connection_manager.disconnect(session_id)

# 导出数据端点

@app.get("/sessions/{session_id}/export")
async def export_session(session_id: str, format: str = "json"):
    """导出会话数据"""
    session_data = session_manager.get_session(session_id)
    agent = session_manager.get_agent(session_id)
    
    export_data = agent.export_session_data(session_data["state"], format)
    
    return JSONResponse(
        content=json.loads(export_data),
        headers={"Content-Disposition": f"attachment; filename=session_{session_id}.json"}
    )

# 启动时的初始化
@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    logger.info("🚀 DeepAgent Code Web API Starting...")
    
    # 自动加载配置
    config_loaded = config_manager.auto_load_config()
    if config_loaded:
        logger.info("✅ Configuration loaded successfully")
    else:
        logger.warning("⚠️ No configuration found - some features may be limited")
    
    # 打印配置状态
    config_manager.print_config_status()
    
    logger.info("🎉 DeepAgent Code Web API Started!")

@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时的清理"""
    logger.info("🛑 DeepAgent Code Web API Shutting down...")
    
    # 关闭所有会话
    for session_id in list(session_manager.sessions.keys()):
        session_manager.close_session(session_id)
    
    logger.info("👋 DeepAgent Code Web API Shutdown complete")

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 启动 DeepAgent Code Web API 服务器...")
    print("📖 访问 http://localhost:8000 查看欢迎页面")
    print("📚 访问 http://localhost:8000/docs 查看API文档")
    
    uvicorn.run(
        "web_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

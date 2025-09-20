#!/usr/bin/env python3
"""
增强版 DeepAgent Code Web API
支持实时交互、任务中断、错误恢复等高级功能
类似Cursor的编程助手体验
"""

import asyncio
import json
import uuid
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, AsyncGenerator
from dataclasses import dataclass, asdict
import logging

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# 导入原有组件
from web_api import app, session_manager, connection_manager
from agent import DeepCodeAgent
from state import DeepCodeState

logger = logging.getLogger(__name__)

# 任务状态枚举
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

# 数据模型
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

# API模型
class EnhancedAgentRequest(BaseModel):
    message: str
    session_id: str
    priority: TaskPriority = TaskPriority.NORMAL
    allow_interrupt: bool = True

class TaskControlRequest(BaseModel):
    task_id: str
    action: str  # interrupt, resume, cancel
    reason: Optional[str] = None

# 增强的API端点
@app.post("/enhanced/agent/invoke")
async def enhanced_agent_invoke(request: EnhancedAgentRequest):
    """增强的智能体调用 - 支持实时流式响应和中断"""
    session_data = session_manager.get_session(request.session_id)
    agent = session_manager.get_agent(request.session_id)
    
    # 创建任务
    task_id = task_manager.create_task(
        session_id=request.session_id,
        description=request.message,
        priority=request.priority
    )
    
    # 创建增强智能体
    enhanced_agent = EnhancedAgent(agent)
    
    # 异步执行任务
    async def execute_task():
        try:
            async for stream_message in enhanced_agent.execute_with_streaming(
                task_id, request.message, session_data["state"]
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
async def control_task(request: TaskControlRequest):
    """任务控制 - 中断、恢复、取消"""
    task = task_manager.get_task(request.task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if request.action == "interrupt":
        success = await task_manager.interrupt_task(request.task_id, request.reason or "User request")
        return {"success": success, "action": "interrupt", "task_id": request.task_id}
    
    elif request.action == "resume":
        success = await task_manager.resume_task(request.task_id)
        return {"success": success, "action": "resume", "task_id": request.task_id}
    
    elif request.action == "cancel":
        success = await task_manager.interrupt_task(request.task_id, "Cancelled by user")
        return {"success": success, "action": "cancel", "task_id": request.task_id}
    
    else:
        raise HTTPException(status_code=400, detail="Invalid action")

@app.get("/enhanced/tasks/{session_id}")
async def get_session_tasks(session_id: str):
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

# 增强的WebSocket处理
@app.websocket("/enhanced/ws/{session_id}")
async def enhanced_websocket_endpoint(websocket: WebSocket, session_id: str):
    """增强的WebSocket端点 - 支持任务控制"""
    # 验证会话
    try:
        session_manager.get_session(session_id)
    except HTTPException:
        await websocket.close(code=1008, reason="Session not found")
        return
    
    await connection_manager.connect(websocket, session_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            message_type = message_data.get("type")
            
            if message_type == "ping":
                await connection_manager.send_message(session_id, {
                    "type": "pong",
                    "timestamp": datetime.now().isoformat()
                })
            
            elif message_type == "enhanced_agent_message":
                # 创建增强任务
                request = EnhancedAgentRequest(
                    message=message_data.get("content", ""),
                    session_id=session_id,
                    priority=TaskPriority(message_data.get("priority", "normal")),
                    allow_interrupt=message_data.get("allow_interrupt", True)
                )
                
                # 调用增强的智能体
                result = await enhanced_agent_invoke(request)
                await connection_manager.send_message(session_id, {
                    "type": "task_created",
                    "task_id": result["task_id"],
                    "timestamp": datetime.now().isoformat()
                })
            
            elif message_type == "task_control":
                # 任务控制
                control_request = TaskControlRequest(
                    task_id=message_data.get("task_id"),
                    action=message_data.get("action"),
                    reason=message_data.get("reason")
                )
                
                result = await control_task(control_request)
                await connection_manager.send_message(session_id, {
                    "type": "task_control_result",
                    "result": result,
                    "timestamp": datetime.now().isoformat()
                })
            
            elif message_type == "get_tasks":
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
        logger.error(f"Enhanced WebSocket error for session {session_id}: {e}")
        connection_manager.disconnect(session_id)

# 错误恢复机制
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

if __name__ == "__main__":
    print("🚀 Enhanced DeepAgent Code Web API")
    print("支持实时交互、任务中断、错误恢复等高级功能")
    print("类似Cursor的编程助手体验")

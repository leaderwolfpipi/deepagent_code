#!/usr/bin/env python3
"""
使用DeepAgent Code高级交互功能实现复杂编码任务演示
项目：表格数据分析和索引MCP工具

这个演示将展示：
1. 实时流式响应
2. 任务中断和恢复
3. 错误检测和修复
4. 多步骤任务分解
5. 智能代码生成

项目目标：创建一个可以处理复杂表格数据并完成分析和索引，最终包装成MCP工具的完整项目
"""

import asyncio
import websockets
import json
import requests
import time
from typing import Dict, Any
import sys
from pathlib import Path

class MCPTableAnalyzerDemo:
    """MCP表格分析器项目演示 - 使用DeepAgent Code高级功能"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session_id: str = None
        self.websocket = None
        self.current_task_id: str = None
        self.project_tasks = []
        
    def create_session(self) -> str:
        """创建增强会话"""
        print("🔄 创建DeepAgent Code增强会话...")
        
        response = requests.post(f"{self.base_url}/sessions", json={
            "custom_instructions": """你是一个高级软件架构师和全栈开发专家。
            你需要帮助创建一个完整的MCP (Model Context Protocol) 工具项目。
            这个项目需要：
            1. 处理复杂的表格数据（CSV, Excel, JSON等）
            2. 进行数据分析、清洗和转换
            3. 建立智能索引系统
            4. 提供丰富的查询和分析API
            5. 包装成标准的MCP工具格式
            
            请分步骤实现，确保代码质量高、架构清晰、功能完整。
            """,
            "enable_subagents": True,
            "model_provider": "auto"
        })
        
        if response.status_code == 200:
            self.session_id = response.json()["session_id"]
            print(f"✅ 会话创建成功: {self.session_id}")
            return self.session_id
        else:
            raise Exception(f"创建会话失败: {response.status_code}")
    
    async def connect_websocket(self):
        """连接增强WebSocket"""
        if not self.session_id:
            raise Exception("请先创建会话")
        
        ws_url = f"ws://localhost:8000/ws/{self.session_id}"
        print(f"🔌 连接增强WebSocket: {ws_url}")
        
        self.websocket = await websockets.connect(ws_url)
        print("✅ WebSocket连接成功")
    
    async def send_enhanced_message(self, message: str, priority: str = "normal") -> str:
        """发送增强消息并创建任务"""
        if not self.websocket:
            raise Exception("WebSocket未连接")
        
        print(f"\n💬 发送任务: {message}")
        print(f"   优先级: {priority}")
        
        await self.websocket.send(json.dumps({
            "type": "enhanced_agent_message",
            "content": message,
            "priority": priority,
            "allow_interrupt": True
        }))
        
        # 等待任务创建响应
        while True:
            response = await self.websocket.recv()
            data = json.loads(response)
            
            if data["type"] == "task_created":
                task_id = data["task_id"]
                print(f"🎯 任务已创建: {task_id}")
                self.current_task_id = task_id
                self.project_tasks.append(task_id)
                return task_id
            elif data["type"] == "pong":
                continue  # 忽略心跳
    
    async def monitor_task_with_interaction(self, task_id: str, demo_interrupt: bool = False):
        """监控任务执行并演示交互功能"""
        print(f"👀 开始监控任务: {task_id}")
        
        step_count = 0
        start_time = time.time()
        
        while True:
            try:
                response = await asyncio.wait_for(self.websocket.recv(), timeout=2.0)
                data = json.loads(response)
                
                if data["type"] == "stream_message" and data["task_id"] == task_id:
                    stream_data = data["stream_data"]
                    timestamp = time.time() - start_time
                    
                    print(f"📺 [{timestamp:.1f}s] {stream_data['type']}: {stream_data['content'][:150]}...")
                    
                    if stream_data["type"] == "step_start":
                        step_count += 1
                        
                        # 演示中断功能（在第3个步骤时）
                        if demo_interrupt and step_count == 3:
                            print(f"\n⚠️ 演示中断功能: 已执行{step_count}个步骤，现在中断任务...")
                            await self.interrupt_task(task_id, "演示任务中断和修正功能")
                            
                            # 等待2秒后演示错误修复
                            await asyncio.sleep(2)
                            
                            print("🔧 演示错误修复功能...")
                            await self.fix_and_continue_task(
                                task_id,
                                "需要调整项目架构设计",
                                "请采用更模块化的设计，将数据处理、分析和MCP包装分成独立的模块"
                            )
                            return "fixed_and_continued"
                    
                    elif stream_data["type"] == "final_result":
                        print("✅ 任务执行完成")
                        return "completed"
                    
                    elif stream_data["type"] == "error":
                        print(f"❌ 任务执行出错: {stream_data['content']}")
                        return "error"
                    
                    elif stream_data["type"] == "interrupted":
                        print("⚠️ 任务已被中断")
                        return "interrupted"
                
                elif data["type"] == "task_update":
                    task = data["task"]
                    print(f"📊 任务状态更新: {task['status']} ({task['progress']:.1f}%)")
                    
                    if task["status"] in ["completed", "failed", "cancelled"]:
                        return task["status"]
            
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                print(f"监控出错: {e}")
                break
        
        return "unknown"
    
    async def interrupt_task(self, task_id: str, reason: str = "用户中断"):
        """中断任务"""
        print(f"🚫 中断任务: {task_id}, 原因: {reason}")
        
        await self.websocket.send(json.dumps({
            "type": "task_control",
            "task_id": task_id,
            "action": "interrupt",
            "reason": reason
        }))
        
        # 等待中断确认
        while True:
            response = await self.websocket.recv()
            data = json.loads(response)
            
            if data["type"] == "task_control_result":
                result = data["result"]
                if result["success"]:
                    print("✅ 任务中断成功")
                else:
                    print("❌ 任务中断失败")
                break
    
    async def fix_and_continue_task(self, task_id: str, error_description: str, fix_instruction: str):
        """错误修复并继续"""
        print(f"🔧 修复并继续任务: {task_id}")
        print(f"   错误描述: {error_description}")
        print(f"   修复指令: {fix_instruction}")
        
        response = requests.post(f"{self.base_url}/enhanced/agent/fix-and-continue", json={
            "task_id": task_id,
            "error_description": error_description,
            "fix_instruction": fix_instruction
        })
        
        if response.status_code == 200:
            print("✅ 修复任务已提交，继续监控...")
            return response.json()
        else:
            print(f"❌ 修复任务提交失败: {response.status_code}")
            return None
    
    def get_session_files(self) -> list:
        """获取会话文件列表"""
        response = requests.get(f"{self.base_url}/files/{self.session_id}")
        if response.status_code == 200:
            return response.json()["files"]
        return []
    
    def get_task_list(self) -> list:
        """获取任务列表"""
        response = requests.get(f"{self.base_url}/enhanced/tasks/{self.session_id}")
        if response.status_code == 200:
            return response.json()["tasks"]
        return []

async def demo_complete_mcp_project():
    """演示完整的MCP表格分析器项目开发"""
    print("🚀 DeepAgent Code 高级功能演示")
    print("=" * 70)
    print("项目目标：创建表格数据分析和索引MCP工具")
    print("演示功能：实时交互、任务中断、错误恢复、智能代码生成")
    print("=" * 70)
    
    # 检查服务可用性
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code != 200:
            print("❌ Web API服务不可用，请先启动服务:")
            print("   python start_web_api.py")
            return
    except:
        print("❌ 无法连接到Web API服务，请先启动服务:")
        print("   python start_web_api.py")
        return
    
    print("✅ Web API服务运行正常\n")
    
    demo = MCPTableAnalyzerDemo()
    
    try:
        # 1. 创建会话
        print("🎯 第1阶段：项目初始化")
        print("-" * 50)
        demo.create_session()
        await demo.connect_websocket()
        
        # 2. 项目架构设计（会被中断和修正）
        print("\n🎯 第2阶段：项目架构设计")
        print("-" * 50)
        task_id_1 = await demo.send_enhanced_message(
            """请设计一个完整的MCP表格数据分析工具项目。项目要求：

1. **核心功能**：
   - 支持多种表格格式（CSV, Excel, JSON, Parquet）
   - 数据清洗和预处理
   - 智能数据分析（统计分析、趋势分析、异常检测）
   - 高效索引系统（支持多维度查询）
   - 数据可视化接口

2. **技术架构**：
   - 使用Python实现
   - 采用现代化的架构模式
   - 包装成标准MCP工具格式
   - 提供完整的API接口

3. **项目结构**：
   - 清晰的模块划分
   - 完善的测试覆盖
   - 详细的文档说明
   - 易于扩展和维护

请从项目架构开始，逐步实现所有功能。""",
            priority="high"
        )
        
        # 监控并演示中断功能
        result_1 = await demo.monitor_task_with_interaction(task_id_1, demo_interrupt=True)
        
        # 3. 继续项目开发
        print("\n🎯 第3阶段：核心模块实现")
        print("-" * 50)
        task_id_2 = await demo.send_enhanced_message(
            """基于修正后的架构，请实现项目的核心模块：

1. **数据处理模块** (data_processor.py)：
   - TableReader类：统一的表格数据读取接口
   - DataCleaner类：数据清洗和预处理
   - DataValidator类：数据质量检查

2. **分析引擎模块** (analysis_engine.py)：
   - StatisticsAnalyzer：基础统计分析
   - TrendAnalyzer：趋势分析
   - AnomalyDetector：异常检测

3. **索引系统模块** (indexing_system.py)：
   - MultiDimensionalIndex：多维度索引
   - QueryEngine：高效查询引擎
   - CacheManager：缓存管理

请实现完整的代码，包含详细的文档字符串和类型提示。""",
            priority="high"
        )
        
        result_2 = await demo.monitor_task_with_interaction(task_id_2)
        
        # 4. MCP包装和API接口
        print("\n🎯 第4阶段：MCP包装和API接口")
        print("-" * 50)
        task_id_3 = await demo.send_enhanced_message(
            """现在请实现MCP包装和API接口：

1. **MCP工具包装** (mcp_wrapper.py)：
   - 符合MCP标准的工具定义
   - 工具功能描述和参数定义
   - 标准化的输入输出格式

2. **API接口** (api_server.py)：
   - FastAPI实现的RESTful API
   - 文件上传和处理端点
   - 查询和分析端点
   - 结果导出端点

3. **配置和部署** (config.py, requirements.txt, README.md)：
   - 项目配置管理
   - 依赖包列表
   - 完整的安装和使用说明

4. **测试套件** (tests/)：
   - 单元测试
   - 集成测试
   - 性能测试

请确保所有代码质量高、文档完整、易于使用。""",
            priority="urgent"
        )
        
        result_3 = await demo.monitor_task_with_interaction(task_id_3)
        
        # 5. 项目完善和演示
        print("\n🎯 第5阶段：项目完善和演示")
        print("-" * 50)
        task_id_4 = await demo.send_enhanced_message(
            """最后，请完善项目并创建演示：

1. **示例数据和演示**：
   - 创建示例CSV/Excel文件
   - 演示脚本展示所有功能
   - 性能基准测试

2. **文档完善**：
   - API文档
   - 用户指南
   - 开发者文档

3. **项目打包**：
   - setup.py配置
   - Docker支持
   - CI/CD配置

请确保项目可以立即使用，并提供完整的使用示例。""",
            priority="normal"
        )
        
        result_4 = await demo.monitor_task_with_interaction(task_id_4)
        
        # 6. 展示项目成果
        print("\n🎉 项目开发完成！")
        print("=" * 70)
        
        # 获取生成的文件
        files = demo.get_session_files()
        print(f"📁 生成的项目文件 ({len(files)} 个):")
        for file in files:
            print(f"   - {file['path']} ({file['lines']} 行)")
        
        # 获取任务历史
        tasks = demo.get_task_list()
        print(f"\n📋 完成的任务 ({len(tasks)} 个):")
        for task in tasks:
            status_icon = "✅" if task['status'] == 'completed' else "❌" if task['status'] == 'failed' else "⚠️"
            print(f"   {status_icon} {task['description'][:60]}... ({task['status']})")
        
        # 展示一个示例文件的内容
        print("\n📄 示例文件内容预览:")
        if files:
            sample_file = files[0]
            try:
                response = requests.post(f"http://localhost:8000/files/operation", json={
                    "session_id": demo.session_id,
                    "operation": "read",
                    "file_path": sample_file["path"]
                })
                if response.status_code == 200:
                    content = response.json()["content"]
                    print(f"文件: {sample_file['path']}")
                    print("-" * 40)
                    print(content[:800] + "..." if len(content) > 800 else content)
            except Exception as e:
                print(f"读取文件失败: {e}")
        
        await demo.websocket.close()
        
        print("\n🎯 演示总结:")
        print("✅ 成功展示了DeepAgent Code的高级功能:")
        print("   - 🚫 任务中断和恢复")
        print("   - 🔧 智能错误修复")
        print("   - 📺 实时流式响应")
        print("   - 🎯 复杂任务分解")
        print("   - 💼 完整项目生成")
        
        print("\n💡 生成的MCP表格分析工具包含:")
        print("   - 📊 多格式表格数据处理")
        print("   - 🔍 智能数据分析和索引")
        print("   - 🔌 标准MCP工具包装")
        print("   - 🌐 完整的API接口")
        print("   - 📚 详细文档和测试")
        
    except KeyboardInterrupt:
        print("\n👋 演示已停止")
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {e}")

if __name__ == "__main__":
    print("🎬 启动MCP表格分析器项目演示...")
    print("⏳ 请确保Web API服务正在运行...")
    
    # 等待几秒确保服务启动
    time.sleep(3)
    
    asyncio.run(demo_complete_mcp_project())

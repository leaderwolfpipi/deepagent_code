#!/usr/bin/env python3
"""
DeepAgent Enhanced 交互演示
展示类似Cursor的实时交互、任务中断、错误恢复功能
"""

import asyncio
import websockets
import json
import requests
import time
from typing import Dict, Any
import sys
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

class EnhancedDeepAgentDemo:
    """增强版DeepAgent交互演示"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session_id: str = None
        self.websocket = None
        self.current_task_id: str = None
        
    def create_session(self) -> str:
        """创建会话"""
        print("🔄 创建增强会话...")
        
        response = requests.post(f"{self.base_url}/sessions", json={
            "custom_instructions": "你是一个高级编程助手，支持复杂任务的分步执行和实时交互。",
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
        """连接WebSocket"""
        if not self.session_id:
            raise Exception("请先创建会话")
        
        ws_url = f"ws://localhost:8000/enhanced/ws/{self.session_id}"
        print(f"🔌 连接增强WebSocket: {ws_url}")
        
        self.websocket = await websockets.connect(ws_url)
        print("✅ WebSocket连接成功")
    
    async def send_enhanced_message(self, message: str, priority: str = "normal") -> str:
        """发送增强消息"""
        if not self.websocket:
            raise Exception("WebSocket未连接")
        
        print(f"💬 发送消息: {message}")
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
                return task_id
            elif data["type"] == "pong":
                continue  # 忽略心跳
    
    async def monitor_task_execution(self, task_id: str, interrupt_after: int = None):
        """监控任务执行"""
        print(f"👀 开始监控任务: {task_id}")
        
        step_count = 0
        start_time = time.time()
        
        while True:
            try:
                response = await asyncio.wait_for(self.websocket.recv(), timeout=1.0)
                data = json.loads(response)
                
                if data["type"] == "stream_message" and data["task_id"] == task_id:
                    stream_data = data["stream_data"]
                    timestamp = time.time() - start_time
                    
                    print(f"📺 [{timestamp:.1f}s] {stream_data['type']}: {stream_data['content'][:100]}...")
                    
                    if stream_data["type"] == "step_start":
                        step_count += 1
                        
                        # 演示中断功能
                        if interrupt_after and step_count >= interrupt_after:
                            print(f"⚠️ 演示中断: 已执行{step_count}个步骤")
                            await self.interrupt_task(task_id, "演示中断功能")
                            return "interrupted"
                    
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
    
    async def resume_task(self, task_id: str):
        """恢复任务"""
        print(f"▶️ 恢复任务: {task_id}")
        
        await self.websocket.send(json.dumps({
            "type": "task_control", 
            "task_id": task_id,
            "action": "resume"
        }))
    
    async def fix_and_continue(self, task_id: str, error_description: str, fix_instruction: str):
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
            print("✅ 修复任务已提交")
            return response.json()
        else:
            print(f"❌ 修复任务提交失败: {response.status_code}")
            return None
    
    def get_tasks(self) -> list:
        """获取会话任务列表"""
        response = requests.get(f"{self.base_url}/enhanced/tasks/{self.session_id}")
        if response.status_code == 200:
            return response.json()["tasks"]
        return []

async def demo_basic_enhanced_interaction():
    """演示1: 基础增强交互"""
    print("🎯 演示1: 基础增强交互")
    print("=" * 50)
    
    demo = EnhancedDeepAgentDemo()
    
    try:
        # 创建会话
        demo.create_session()
        
        # 连接WebSocket
        await demo.connect_websocket()
        
        # 发送复杂任务
        task_id = await demo.send_enhanced_message(
            "请帮我创建一个包含用户认证、数据库集成和API文档的完整FastAPI项目",
            priority="high"
        )
        
        # 监控执行
        result = await demo.monitor_task_execution(task_id)
        print(f"📋 任务执行结果: {result}")
        
        await demo.websocket.close()
        
    except Exception as e:
        print(f"❌ 演示失败: {e}")

async def demo_interrupt_and_resume():
    """演示2: 任务中断和恢复"""
    print("\n🎯 演示2: 任务中断和恢复")
    print("=" * 50)
    
    demo = EnhancedDeepAgentDemo()
    
    try:
        # 创建会话
        demo.create_session()
        await demo.connect_websocket()
        
        # 发送长时间任务
        task_id = await demo.send_enhanced_message(
            "请分析一个大型Python项目的代码质量，包括所有模块、函数和类的详细分析",
            priority="normal"
        )
        
        # 监控并在第2个步骤后中断
        print("⏳ 将在执行2个步骤后演示中断...")
        result = await demo.monitor_task_execution(task_id, interrupt_after=2)
        
        if result == "interrupted":
            print("⏸️ 任务已中断，等待3秒后恢复...")
            await asyncio.sleep(3)
            
            # 恢复任务
            await demo.resume_task(task_id)
            print("▶️ 任务已恢复，继续监控...")
            
            # 继续监控
            final_result = await demo.monitor_task_execution(task_id)
            print(f"📋 最终结果: {final_result}")
        
        await demo.websocket.close()
        
    except Exception as e:
        print(f"❌ 演示失败: {e}")

async def demo_error_recovery():
    """演示3: 错误恢复机制"""
    print("\n🎯 演示3: 错误恢复机制")
    print("=" * 50)
    
    demo = EnhancedDeepAgentDemo()
    
    try:
        # 创建会话
        demo.create_session()
        await demo.connect_websocket()
        
        # 发送一个可能出错的任务
        task_id = await demo.send_enhanced_message(
            "请使用一个不存在的Python库创建项目（故意制造错误）",
            priority="urgent"
        )
        
        # 监控执行
        result = await demo.monitor_task_execution(task_id)
        
        if result == "error":
            print("🔧 检测到错误，演示修复功能...")
            
            # 模拟修复
            await demo.fix_and_continue(
                task_id,
                "使用了不存在的Python库",
                "请使用标准库或常见的第三方库替代，如requests、flask等"
            )
            
            # 继续监控修复过程
            print("🔄 监控修复过程...")
            fixed_result = await demo.monitor_task_execution(task_id)
            print(f"📋 修复结果: {fixed_result}")
        
        await demo.websocket.close()
        
    except Exception as e:
        print(f"❌ 演示失败: {e}")

async def demo_multi_task_management():
    """演示4: 多任务管理"""
    print("\n🎯 演示4: 多任务管理")
    print("=" * 50)
    
    demo = EnhancedDeepAgentDemo()
    
    try:
        # 创建会话
        demo.create_session()
        await demo.connect_websocket()
        
        # 创建多个不同优先级的任务
        tasks = []
        
        task_messages = [
            ("创建一个简单的计算器应用", "low"),
            ("设计一个用户管理系统的数据库", "normal"),
            ("分析当前项目的安全性问题", "high"),
            ("生成API文档", "urgent")
        ]
        
        # 并发创建任务
        for message, priority in task_messages:
            task_id = await demo.send_enhanced_message(message, priority)
            tasks.append((task_id, message, priority))
            print(f"📝 任务创建: {task_id} (优先级: {priority})")
            await asyncio.sleep(1)  # 避免创建过快
        
        print(f"\n📊 已创建 {len(tasks)} 个任务")
        
        # 监控所有任务的初始状态
        await asyncio.sleep(5)  # 让任务开始执行
        
        # 获取任务状态
        all_tasks = demo.get_tasks()
        print(f"📋 当前任务状态:")
        for task in all_tasks:
            print(f"  - {task['id']}: {task['status']} ({task['progress']:.1f}%)")
        
        # 中断所有运行中的任务（演示批量控制）
        print("\n🚫 演示批量中断所有任务...")
        for task_id, _, _ in tasks:
            await demo.interrupt_task(task_id, "演示批量控制")
            await asyncio.sleep(0.5)
        
        await demo.websocket.close()
        
    except Exception as e:
        print(f"❌ 演示失败: {e}")

async def demo_real_time_collaboration():
    """演示5: 实时协作开发"""
    print("\n🎯 演示5: 实时协作开发 (类似Cursor)")
    print("=" * 50)
    
    demo = EnhancedDeepAgentDemo()
    
    try:
        # 创建会话
        demo.create_session()
        await demo.connect_websocket()
        
        print("👨‍💻 模拟真实的协作开发场景...")
        
        # 第1步: 开始一个复杂项目
        print("\n1️⃣ 开始创建电商项目...")
        task_id = await demo.send_enhanced_message(
            "请创建一个完整的电商系统，包含用户管理、商品管理、订单管理和支付集成",
            priority="high"
        )
        
        # 监控一段时间后"发现问题"
        print("⏳ 让任务运行一段时间...")
        monitor_task = asyncio.create_task(demo.monitor_task_execution(task_id))
        
        # 模拟用户在执行过程中发现需求变更
        await asyncio.sleep(8)
        
        print("\n2️⃣ 模拟需求变更 - 中断当前任务...")
        await demo.interrupt_task(task_id, "需求变更：需要添加多语言支持")
        
        # 等待中断完成
        await asyncio.sleep(2)
        
        # 第3步: 发起新的任务
        print("\n3️⃣ 重新开始，包含新需求...")
        new_task_id = await demo.send_enhanced_message(
            "请创建一个支持多语言的电商系统，包含用户管理、商品管理、订单管理、支付集成和国际化功能",
            priority="urgent"
        )
        
        # 监控新任务执行几个步骤
        print("⏳ 监控新任务执行...")
        result = await demo.monitor_task_execution(new_task_id, interrupt_after=3)
        
        if result == "interrupted":
            print("\n4️⃣ 模拟发现设计问题，需要修正...")
            
            await demo.fix_and_continue(
                new_task_id,
                "设计过于复杂，需要简化",
                "请简化设计，采用微服务架构，先实现核心功能，国际化功能作为独立服务"
            )
            
            print("🔄 继续监控修复后的执行...")
            final_result = await demo.monitor_task_execution(new_task_id)
            print(f"📋 最终结果: {final_result}")
        
        await demo.websocket.close()
        
    except Exception as e:
        print(f"❌ 演示失败: {e}")

async def main():
    """主演示函数"""
    print("🚀 DeepAgent Enhanced 交互演示")
    print("=" * 70)
    print("本演示展示类似Cursor的高级交互功能:")
    print("1. 实时流式任务执行")
    print("2. 任务中断和恢复")
    print("3. 错误检测和自动修复")
    print("4. 多任务并发管理")
    print("5. 实时协作开发")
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
    
    print("✅ Web API服务运行正常")
    
    try:
        # 依次运行所有演示
        await demo_basic_enhanced_interaction()
        await asyncio.sleep(2)
        
        await demo_interrupt_and_resume()
        await asyncio.sleep(2)
        
        await demo_error_recovery()
        await asyncio.sleep(2)
        
        await demo_multi_task_management()
        await asyncio.sleep(2)
        
        await demo_real_time_collaboration()
        
        print("\n🎉 所有演示完成！")
        print("\n💡 您现在可以:")
        print("   - 访问增强UI: http://localhost:8000/static/enhanced_ui.html")
        print("   - 使用API进行实时交互")
        print("   - 体验任务中断和恢复功能")
        print("   - 测试错误自动修复")
        
    except KeyboardInterrupt:
        print("\n👋 演示已停止")
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {e}")

if __name__ == "__main__":
    asyncio.run(main())

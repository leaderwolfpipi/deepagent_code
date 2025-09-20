#!/usr/bin/env python3
"""
DeepAgent Code Web API 演示脚本
展示如何使用Web API进行智能编程
"""

import requests
import json
import time
import asyncio
import websockets
from typing import Optional
import sys
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

class DeepAgentWebClient:
    """DeepAgent Web API客户端"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session_id: Optional[str] = None
        
    def create_session(self, custom_instructions: str = "") -> str:
        """创建新会话"""
        print("🔄 正在创建会话...")
        
        response = requests.post(f"{self.base_url}/sessions", json={
            "custom_instructions": custom_instructions or "你是一个专业的编程助手，请用中文回答。",
            "enable_subagents": True,
            "model_provider": "auto"
        })
        
        if response.status_code == 200:
            self.session_id = response.json()["session_id"]
            print(f"✅ 会话创建成功: {self.session_id}")
            return self.session_id
        else:
            raise Exception(f"创建会话失败: {response.status_code}")
    
    def send_message(self, message: str) -> str:
        """发送消息给智能体"""
        if not self.session_id:
            raise Exception("请先创建会话")
        
        print(f"💬 发送消息: {message}")
        
        response = requests.post(f"{self.base_url}/agent/invoke", json={
            "message": message,
            "session_id": self.session_id,
            "stream": False
        })
        
        if response.status_code == 200:
            reply = response.json()["response"]
            print(f"🤖 AI回复: {reply[:200]}{'...' if len(reply) > 200 else ''}")
            return reply
        else:
            raise Exception(f"发送消息失败: {response.status_code}")
    
    def create_project(self, project_name: str, project_type: str = "python", 
                      description: str = "", requirements: list = None) -> dict:
        """创建项目"""
        if not self.session_id:
            raise Exception("请先创建会话")
        
        print(f"🏗️ 正在创建项目: {project_name}")
        
        response = requests.post(f"{self.base_url}/agent/create_project", json={
            "session_id": self.session_id,
            "project": {
                "name": project_name,
                "type": project_type,
                "description": description,
                "requirements": requirements or []
            }
        })
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 项目创建成功，生成了 {result['files_created']} 个文件")
            return result
        else:
            raise Exception(f"创建项目失败: {response.status_code}")
    
    def list_files(self) -> list:
        """列出项目文件"""
        if not self.session_id:
            raise Exception("请先创建会话")
        
        response = requests.get(f"{self.base_url}/files/{self.session_id}")
        
        if response.status_code == 200:
            files = response.json()["files"]
            print(f"📁 项目文件 ({len(files)} 个):")
            for file in files:
                print(f"  - {file['path']} ({file['lines']} 行)")
            return files
        else:
            raise Exception(f"获取文件列表失败: {response.status_code}")
    
    def read_file(self, file_path: str) -> str:
        """读取文件内容"""
        if not self.session_id:
            raise Exception("请先创建会话")
        
        response = requests.post(f"{self.base_url}/files/operation", json={
            "session_id": self.session_id,
            "operation": "read",
            "file_path": file_path
        })
        
        if response.status_code == 200:
            content = response.json()["content"]
            print(f"📖 文件内容 ({file_path}):")
            print(content[:500] + "..." if len(content) > 500 else content)
            return content
        else:
            raise Exception(f"读取文件失败: {response.status_code}")
    
    def analyze_code(self) -> str:
        """分析项目代码"""
        if not self.session_id:
            raise Exception("请先创建会话")
        
        print("🔍 正在分析代码...")
        
        response = requests.post(f"{self.base_url}/agent/analyze_code", json={
            "session_id": self.session_id,
            "analysis_scope": "full"
        })
        
        if response.status_code == 200:
            result = response.json()["analysis_result"]
            print(f"📊 代码分析结果:")
            print(result[:300] + "..." if len(result) > 300 else result)
            return result
        else:
            raise Exception(f"代码分析失败: {response.status_code}")

def demo_basic_usage():
    """演示基础使用"""
    print("🎯 演示1: 基础使用")
    print("=" * 50)
    
    client = DeepAgentWebClient()
    
    # 创建会话
    client.create_session("你是一个Python专家，帮助我创建高质量的代码。")
    
    # 简单对话
    client.send_message("你好，请介绍一下你的功能")
    
    # 询问编程问题
    client.send_message("如何在Python中实现单例模式？")
    
    print("\n✅ 基础使用演示完成\n")

def demo_project_creation():
    """演示项目创建"""
    print("🎯 演示2: 项目创建")
    print("=" * 50)
    
    client = DeepAgentWebClient()
    
    # 创建会话
    client.create_session("你是一个全栈开发专家，专门创建高质量的Web应用。")
    
    # 创建Flask项目
    client.create_project(
        project_name="todo-app",
        project_type="flask",
        description="一个简单的待办事项管理应用",
        requirements=["用户认证", "任务CRUD", "数据库集成", "REST API"]
    )
    
    # 查看生成的文件
    files = client.list_files()
    
    # 读取主要文件
    if files:
        main_file = files[0]["path"]
        client.read_file(main_file)
    
    print("\n✅ 项目创建演示完成\n")

def demo_code_analysis():
    """演示代码分析"""
    print("🎯 演示3: 代码分析")
    print("=" * 50)
    
    client = DeepAgentWebClient()
    
    # 创建会话
    client.create_session("你是一个代码审查专家，专门分析代码质量和提供改进建议。")
    
    # 先创建一些代码
    client.send_message("""
    请创建一个简单的Python类来管理学生信息，包含以下功能：
    1. 添加学生
    2. 删除学生  
    3. 查找学生
    4. 显示所有学生
    """)
    
    # 分析代码
    client.analyze_code()
    
    print("\n✅ 代码分析演示完成\n")

def demo_interactive_development():
    """演示交互式开发"""
    print("🎯 演示4: 交互式开发")
    print("=" * 50)
    
    client = DeepAgentWebClient()
    
    # 创建会话
    client.create_session("你是一个经验丰富的软件架构师，帮助我设计和实现复杂的系统。")
    
    # 需求讨论
    client.send_message("我想创建一个电商系统，包含用户管理、商品管理和订单管理。请帮我设计架构。")
    
    # 具体实现
    client.send_message("请实现用户管理模块，包含注册、登录、个人信息管理功能。")
    
    # 代码优化
    client.send_message("请检查刚才生成的代码，有什么可以优化的地方？")
    
    # 添加功能
    client.send_message("请添加用户权限管理功能，支持普通用户和管理员角色。")
    
    print("\n✅ 交互式开发演示完成\n")

async def demo_websocket():
    """演示WebSocket实时通信"""
    print("🎯 演示5: WebSocket实时通信")
    print("=" * 50)
    
    client = DeepAgentWebClient()
    
    # 创建会话
    session_id = client.create_session("你是一个实时编程助手。")
    
    # 连接WebSocket
    ws_url = f"ws://localhost:8000/ws/{session_id}"
    print(f"🔌 连接WebSocket: {ws_url}")
    
    try:
        async with websockets.connect(ws_url) as websocket:
            # 发送心跳
            await websocket.send(json.dumps({
                "type": "ping",
                "session_id": session_id
            }))
            
            # 接收响应
            response = await websocket.recv()
            data = json.loads(response)
            print(f"💓 心跳响应: {data['type']}")
            
            # 发送编程请求
            await websocket.send(json.dumps({
                "type": "agent_message",
                "content": "请实时创建一个简单的计算器类",
                "session_id": session_id
            }))
            
            print("⏳ 等待实时响应...")
            
            # 接收实时响应
            while True:
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=10.0)
                    data = json.loads(response)
                    
                    if data["type"] == "agent_response":
                        print(f"🔄 实时响应: {data['content'][:100]}...")
                    elif data["type"] == "agent_complete":
                        print("✅ 响应完成")
                        break
                    elif data["type"] == "agent_error":
                        print(f"❌ 错误: {data['error']}")
                        break
                        
                except asyncio.TimeoutError:
                    print("⏰ 响应超时")
                    break
                    
    except Exception as e:
        print(f"❌ WebSocket连接失败: {e}")
    
    print("\n✅ WebSocket演示完成\n")

def main():
    """主演示函数"""
    print("🚀 DeepAgent Code Web API 演示")
    print("=" * 70)
    print("本演示将展示Web API的各种功能，包括:")
    print("1. 基础对话交互")
    print("2. 项目创建和管理") 
    print("3. 代码分析")
    print("4. 交互式开发")
    print("5. WebSocket实时通信")
    print("=" * 70)
    
    # 检查服务是否可用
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
    
    try:
        # 运行演示
        demo_basic_usage()
        time.sleep(2)
        
        demo_project_creation()
        time.sleep(2)
        
        demo_code_analysis()
        time.sleep(2)
        
        demo_interactive_development()
        time.sleep(2)
        
        # WebSocket演示
        print("🔌 开始WebSocket演示...")
        asyncio.run(demo_websocket())
        
        print("🎉 所有演示完成！")
        print("\n💡 更多功能请访问:")
        print("   - Web界面: http://localhost:8000/")
        print("   - API文档: http://localhost:8000/docs")
        print("   - 详细指南: WEB_API_GUIDE.md")
        
    except KeyboardInterrupt:
        print("\n👋 演示已停止")
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {e}")
        print("请检查服务状态和配置")

if __name__ == "__main__":
    main()

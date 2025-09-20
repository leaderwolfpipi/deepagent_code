#!/usr/bin/env python3
"""
DeepAgent Code Web API 测试脚本
用于验证Web API的各种功能
"""

import requests
import json
import time
import asyncio
import websockets
from typing import Dict, Any
import sys
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

class WebAPITester:
    """Web API测试器"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session_id = None
        
    def test_health_check(self) -> bool:
        """测试健康检查"""
        print("🔍 测试健康检查...")
        try:
            response = requests.get(f"{self.base_url}/health")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 健康检查通过: {data}")
                return True
            else:
                print(f"❌ 健康检查失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 健康检查异常: {e}")
            return False
    
    def test_config_status(self) -> bool:
        """测试配置状态"""
        print("🔍 测试配置状态...")
        try:
            response = requests.get(f"{self.base_url}/config/status")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 配置状态: {data}")
                return True
            else:
                print(f"❌ 配置状态检查失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 配置状态检查异常: {e}")
            return False
    
    def test_create_session(self) -> bool:
        """测试创建会话"""
        print("🔍 测试创建会话...")
        try:
            response = requests.post(f"{self.base_url}/sessions", json={
                "custom_instructions": "你是一个专业的编程助手，请用中文回答。",
                "enable_subagents": True,
                "model_provider": "auto"
            })
            
            if response.status_code == 200:
                data = response.json()
                self.session_id = data.get("session_id")
                print(f"✅ 会话创建成功: {self.session_id}")
                return True
            else:
                print(f"❌ 会话创建失败: {response.status_code}, {response.text}")
                return False
        except Exception as e:
            print(f"❌ 会话创建异常: {e}")
            return False
    
    def test_list_sessions(self) -> bool:
        """测试列出会话"""
        print("🔍 测试列出会话...")
        try:
            response = requests.get(f"{self.base_url}/sessions")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 会话列表: {len(data.get('sessions', []))} 个会话")
                return True
            else:
                print(f"❌ 获取会话列表失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 获取会话列表异常: {e}")
            return False
    
    def test_get_session_details(self) -> bool:
        """测试获取会话详情"""
        if not self.session_id:
            print("❌ 没有可用的会话ID")
            return False
            
        print("🔍 测试获取会话详情...")
        try:
            response = requests.get(f"{self.base_url}/sessions/{self.session_id}")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 会话详情获取成功")
                return True
            else:
                print(f"❌ 获取会话详情失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 获取会话详情异常: {e}")
            return False
    
    def test_agent_invoke(self) -> bool:
        """测试智能体调用"""
        if not self.session_id:
            print("❌ 没有可用的会话ID")
            return False
            
        print("🔍 测试智能体调用...")
        try:
            response = requests.post(f"{self.base_url}/agent/invoke", json={
                "message": "你好，请简单介绍一下你的功能",
                "session_id": self.session_id,
                "stream": False
            })
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 智能体响应: {data.get('response', '')[:100]}...")
                return True
            else:
                print(f"❌ 智能体调用失败: {response.status_code}, {response.text}")
                return False
        except Exception as e:
            print(f"❌ 智能体调用异常: {e}")
            return False
    
    def test_create_project(self) -> bool:
        """测试项目创建"""
        if not self.session_id:
            print("❌ 没有可用的会话ID")
            return False
            
        print("🔍 测试项目创建...")
        try:
            response = requests.post(f"{self.base_url}/agent/create_project", json={
                "session_id": self.session_id,
                "project": {
                    "name": "test-project",
                    "type": "python",
                    "description": "一个测试项目",
                    "requirements": ["基本结构", "测试文件"]
                }
            })
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 项目创建成功: {data.get('files_created', 0)} 个文件")
                return True
            else:
                print(f"❌ 项目创建失败: {response.status_code}, {response.text}")
                return False
        except Exception as e:
            print(f"❌ 项目创建异常: {e}")
            return False
    
    def test_file_operations(self) -> bool:
        """测试文件操作"""
        if not self.session_id:
            print("❌ 没有可用的会话ID")
            return False
            
        print("🔍 测试文件操作...")
        
        # 先列出文件
        try:
            response = requests.get(f"{self.base_url}/files/{self.session_id}")
            if response.status_code == 200:
                data = response.json()
                files = data.get("files", [])
                print(f"✅ 文件列表: {len(files)} 个文件")
                
                # 如果有文件，测试读取
                if files:
                    file_path = files[0]["path"]
                    read_response = requests.post(f"{self.base_url}/files/operation", json={
                        "session_id": self.session_id,
                        "operation": "read",
                        "file_path": file_path
                    })
                    
                    if read_response.status_code == 200:
                        content = read_response.json().get("content", "")
                        print(f"✅ 文件读取成功: {len(content)} 字符")
                        return True
                    else:
                        print(f"❌ 文件读取失败: {read_response.status_code}")
                        return False
                else:
                    print("✅ 文件操作测试完成（无文件可读取）")
                    return True
            else:
                print(f"❌ 获取文件列表失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 文件操作异常: {e}")
            return False
    
    def test_code_analysis(self) -> bool:
        """测试代码分析"""
        if not self.session_id:
            print("❌ 没有可用的会话ID")
            return False
            
        print("🔍 测试代码分析...")
        try:
            # 提供一些示例代码进行分析
            sample_code = {
                "main.py": """
def hello_world():
    print("Hello, World!")

if __name__ == "__main__":
    hello_world()
""",
                "utils.py": """
import os
import sys

def get_file_size(filepath):
    return os.path.getsize(filepath)
"""
            }
            
            response = requests.post(f"{self.base_url}/agent/analyze_code", json={
                "session_id": self.session_id,
                "files": sample_code,
                "analysis_scope": "full"
            })
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 代码分析成功: 分析了 {data.get('files_analyzed', 0)} 个文件")
                return True
            else:
                print(f"❌ 代码分析失败: {response.status_code}, {response.text}")
                return False
        except Exception as e:
            print(f"❌ 代码分析异常: {e}")
            return False
    
    async def test_websocket(self) -> bool:
        """测试WebSocket连接"""
        if not self.session_id:
            print("❌ 没有可用的会话ID")
            return False
            
        print("🔍 测试WebSocket连接...")
        try:
            ws_url = f"ws://localhost:8000/ws/{self.session_id}"
            
            async with websockets.connect(ws_url) as websocket:
                # 发送ping消息
                ping_message = {
                    "type": "ping",
                    "session_id": self.session_id
                }
                await websocket.send(json.dumps(ping_message))
                
                # 等待pong响应
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                data = json.loads(response)
                
                if data.get("type") == "pong":
                    print("✅ WebSocket连接正常")
                    
                    # 测试发送智能体消息
                    agent_message = {
                        "type": "agent_message",
                        "content": "请说一句hello",
                        "session_id": self.session_id
                    }
                    await websocket.send(json.dumps(agent_message))
                    print("✅ WebSocket消息发送成功")
                    
                    return True
                else:
                    print(f"❌ WebSocket响应异常: {data}")
                    return False
                    
        except Exception as e:
            print(f"❌ WebSocket测试异常: {e}")
            return False
    
    def test_export_session(self) -> bool:
        """测试导出会话"""
        if not self.session_id:
            print("❌ 没有可用的会话ID")
            return False
            
        print("🔍 测试导出会话...")
        try:
            response = requests.get(f"{self.base_url}/sessions/{self.session_id}/export?format=json")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 会话导出成功: {len(str(data))} 字符")
                return True
            else:
                print(f"❌ 会话导出失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 会话导出异常: {e}")
            return False
    
    def cleanup(self) -> bool:
        """清理测试资源"""
        if not self.session_id:
            return True
            
        print("🧹 清理测试资源...")
        try:
            response = requests.delete(f"{self.base_url}/sessions/{self.session_id}")
            if response.status_code == 200:
                print("✅ 会话清理成功")
                return True
            else:
                print(f"❌ 会话清理失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 会话清理异常: {e}")
            return False
    
    def run_all_tests(self) -> Dict[str, bool]:
        """运行所有测试"""
        tests = [
            ("健康检查", self.test_health_check),
            ("配置状态", self.test_config_status),
            ("创建会话", self.test_create_session),
            ("列出会话", self.test_list_sessions),
            ("会话详情", self.test_get_session_details),
            ("智能体调用", self.test_agent_invoke),
            ("项目创建", self.test_create_project),
            ("文件操作", self.test_file_operations),
            ("代码分析", self.test_code_analysis),
            ("导出会话", self.test_export_session),
        ]
        
        results = {}
        
        print("🚀 开始Web API功能测试")
        print("=" * 50)
        
        for test_name, test_func in tests:
            print(f"\n📋 测试: {test_name}")
            try:
                result = test_func()
                results[test_name] = result
                if result:
                    print(f"✅ {test_name} - 通过")
                else:
                    print(f"❌ {test_name} - 失败")
            except Exception as e:
                print(f"💥 {test_name} - 异常: {e}")
                results[test_name] = False
            
            time.sleep(1)  # 避免请求过快
        
        # WebSocket测试需要单独运行
        print(f"\n📋 测试: WebSocket连接")
        try:
            ws_result = asyncio.run(self.test_websocket())
            results["WebSocket连接"] = ws_result
            if ws_result:
                print("✅ WebSocket连接 - 通过")
            else:
                print("❌ WebSocket连接 - 失败")
        except Exception as e:
            print(f"💥 WebSocket连接 - 异常: {e}")
            results["WebSocket连接"] = False
        
        # 清理
        print(f"\n📋 清理测试资源")
        self.cleanup()
        
        return results
    
    def print_summary(self, results: Dict[str, bool]):
        """打印测试摘要"""
        print("\n" + "=" * 50)
        print("📊 测试结果摘要")
        print("=" * 50)
        
        passed = sum(1 for r in results.values() if r)
        total = len(results)
        
        for test_name, result in results.items():
            status = "✅ 通过" if result else "❌ 失败"
            print(f"{test_name:20} : {status}")
        
        print("-" * 50)
        print(f"总计: {passed}/{total} 通过")
        print(f"成功率: {passed/total*100:.1f}%")
        
        if passed == total:
            print("🎉 所有测试通过！Web API运行正常。")
        else:
            print(f"⚠️ {total-passed} 个测试失败，请检查相关功能。")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="DeepAgent Code Web API 测试工具")
    parser.add_argument("--url", default="http://localhost:8000", help="API服务地址")
    parser.add_argument("--test", choices=[
        "health", "config", "session", "agent", "project", 
        "files", "analysis", "websocket", "export", "all"
    ], default="all", help="指定要运行的测试")
    
    args = parser.parse_args()
    
    tester = WebAPITester(args.url)
    
    if args.test == "all":
        results = tester.run_all_tests()
        tester.print_summary(results)
    else:
        # 运行特定测试
        test_map = {
            "health": tester.test_health_check,
            "config": tester.test_config_status,
            "session": tester.test_create_session,
            "agent": tester.test_agent_invoke,
            "project": tester.test_create_project,
            "files": tester.test_file_operations,
            "analysis": tester.test_code_analysis,
            "export": tester.test_export_session,
            "websocket": lambda: asyncio.run(tester.test_websocket())
        }
        
        test_func = test_map.get(args.test)
        if test_func:
            # 某些测试需要先创建会话
            if args.test in ["agent", "project", "files", "analysis", "export", "websocket"]:
                tester.test_create_session()
            
            result = test_func()
            print(f"\n测试结果: {'✅ 通过' if result else '❌ 失败'}")
            
            # 清理
            tester.cleanup()
        else:
            print(f"❌ 未知的测试类型: {args.test}")

if __name__ == "__main__":
    main()

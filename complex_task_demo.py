#!/usr/bin/env python3
"""
复杂任务测试案例 - 智能代码审查系统开发
展示多模型智能体和专业化子智能体的协作能力

测试场景：开发一个Web应用的智能代码审查系统
涉及技术：FastAPI + React + AI代码分析
"""

import os
import sys
import time
import json
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime

# 添加deepagent_code路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'deepagent_code'))

from deepagent_code.multi_model_agents import (
    MultiModelAgentFactory, 
    create_web_agent,
    create_ai_research_agent,
    list_available_models
)
from deepagent_code.subagents import (
    create_specialized_agents_list,
    get_agent_by_capability,
    RESEARCH_AGENT,
    CODING_AGENT,
    REVIEW_AGENT,
    TESTING_AGENT,
    DOCUMENTATION_AGENT,
    ARCHITECTURE_AGENT
)
from deepagent_code.model_config import get_config_manager, setup_model_config
from deepagent_code.env_config import print_config_status


class ComplexTaskOrchestrator:
    """复杂任务协调器 - 模拟真实的多智能体协作开发流程"""
    
    def __init__(self):
        self.project_name = "智能代码审查系统"
        self.tasks = []
        self.results = {}
        self.start_time = None
        self.agents_used = []
        self.models_tested = []
        
    def log_task(self, task_name: str, agent_type: str, model_used: str, status: str, duration: float, details: str = ""):
        """记录任务执行信息"""
        task_info = {
            "task_name": task_name,
            "agent_type": agent_type,
            "model_used": model_used,
            "status": status,
            "duration": duration,
            "timestamp": datetime.now().isoformat(),
            "details": details
        }
        self.tasks.append(task_info)
        if agent_type not in self.agents_used:
            self.agents_used.append(agent_type)
        if model_used not in self.models_tested:
            self.models_tested.append(model_used)
        
    def simulate_agent_task(self, agent_spec, task_description: str, model_provider: str = "auto") -> Dict[str, Any]:
        """模拟智能体执行任务（实际项目中会调用真实的AI模型）"""
        print(f"\n🔄 执行任务: {task_description}")
        print(f"   智能体: {agent_spec.agent_type}")
        print(f"   模型: {model_provider}")
        
        start_time = time.time()
        
        # 模拟不同任务的执行时间和复杂度
        if agent_spec == RESEARCH_AGENT:
            time.sleep(1)  # 研究任务相对较快
            result = {
                "status": "completed",
                "findings": [
                    "FastAPI是最适合的后端框架，性能优秀且文档完整",
                    "React + TypeScript组合最适合前端开发",
                    "使用AST解析进行代码分析，结合规则引擎",
                    "建议使用Redis做缓存，PostgreSQL存储数据"
                ],
                "recommendations": [
                    "采用微服务架构，便于扩展",
                    "使用Docker容器化部署",
                    "集成CI/CD自动化流水线"
                ],
                "tech_stack": {
                    "backend": "FastAPI + SQLAlchemy + Redis",
                    "frontend": "React + TypeScript + Antd",
                    "database": "PostgreSQL",
                    "deployment": "Docker + Kubernetes"
                }
            }
        elif agent_spec == ARCHITECTURE_AGENT:
            time.sleep(1.5)  # 架构设计需要更多思考
            result = {
                "status": "completed",
                "architecture": {
                    "pattern": "微服务架构",
                    "components": [
                        "API网关 (Nginx)",
                        "用户服务 (FastAPI)",
                        "代码分析服务 (FastAPI + AST)",
                        "审查报告服务 (FastAPI)",
                        "前端应用 (React SPA)"
                    ],
                    "data_flow": "客户端 -> API网关 -> 微服务 -> 数据库",
                    "security": "JWT认证 + RBAC权限控制"
                },
                "database_design": {
                    "tables": ["users", "projects", "code_reviews", "review_rules", "reports"],
                    "relationships": "用户-项目(1:N), 项目-审查(1:N), 审查-报告(1:1)"
                }
            }
        elif agent_spec == CODING_AGENT:
            time.sleep(2)  # 编码任务耗时较长
            result = {
                "status": "completed",
                "files_created": [
                    "backend/main.py - FastAPI应用入口",
                    "backend/models.py - 数据模型定义", 
                    "backend/api/auth.py - 认证API",
                    "backend/api/reviews.py - 代码审查API",
                    "backend/core/analyzer.py - 代码分析核心",
                    "frontend/src/App.tsx - React主应用",
                    "frontend/src/components/CodeEditor.tsx - 代码编辑器",
                    "frontend/src/pages/ReviewDashboard.tsx - 审查仪表板"
                ],
                "features_implemented": [
                    "用户认证和授权",
                    "项目管理功能", 
                    "代码上传和解析",
                    "自动化审查规则",
                    "审查报告生成",
                    "实时预览界面"
                ],
                "code_quality": {
                    "coverage": "85%",
                    "complexity": "适中",
                    "maintainability": "高"
                }
            }
        elif agent_spec == REVIEW_AGENT:
            time.sleep(1)  # 代码审查相对较快
            result = {
                "status": "completed",
                "review_summary": {
                    "total_files": 15,
                    "issues_found": 3,
                    "severity": "低",
                    "overall_quality": "优秀"
                },
                "issues": [
                    {
                        "file": "backend/core/analyzer.py",
                        "line": 45,
                        "type": "性能",
                        "description": "建议使用缓存优化AST解析性能",
                        "severity": "中"
                    },
                    {
                        "file": "frontend/src/components/CodeEditor.tsx", 
                        "line": 23,
                        "type": "类型安全",
                        "description": "添加更严格的TypeScript类型定义",
                        "severity": "低"
                    }
                ],
                "improvements": [
                    "添加输入验证中间件",
                    "优化数据库查询性能",
                    "增强错误处理机制"
                ]
            }
        elif agent_spec == TESTING_AGENT:
            time.sleep(1.5)  # 测试编写需要一定时间
            result = {
                "status": "completed",
                "test_suite": {
                    "unit_tests": 45,
                    "integration_tests": 12,
                    "e2e_tests": 8,
                    "coverage": "92%"
                },
                "test_files": [
                    "tests/test_auth.py - 认证功能测试",
                    "tests/test_analyzer.py - 代码分析测试",
                    "tests/test_api.py - API接口测试",
                    "tests/integration/test_workflow.py - 工作流测试",
                    "tests/e2e/test_user_journey.py - 用户旅程测试"
                ],
                "automation": {
                    "ci_setup": "GitHub Actions配置完成",
                    "test_pipeline": "自动化测试流水线已建立",
                    "quality_gates": "代码质量门禁已设置"
                }
            }
        elif agent_spec == DOCUMENTATION_AGENT:
            time.sleep(1)  # 文档编写相对较快
            result = {
                "status": "completed",
                "documentation": [
                    "README.md - 项目概述和快速开始",
                    "docs/API.md - API接口文档", 
                    "docs/ARCHITECTURE.md - 系统架构文档",
                    "docs/DEPLOYMENT.md - 部署指南",
                    "docs/USER_GUIDE.md - 用户使用手册",
                    "docs/DEVELOPER.md - 开发者指南"
                ],
                "features": [
                    "交互式API文档 (Swagger UI)",
                    "代码示例和最佳实践",
                    "故障排除指南",
                    "性能优化建议"
                ],
                "quality": {
                    "completeness": "95%",
                    "clarity": "高",
                    "examples": "丰富"
                }
            }
        else:
            time.sleep(0.5)
            result = {"status": "completed", "message": "任务已完成"}
        
        duration = time.time() - start_time
        self.log_task(task_description, agent_spec.agent_type, model_provider, result["status"], duration, str(result))
        
        return result

    async def execute_complex_project(self, target_models: List[str] = None):
        """执行复杂项目开发流程"""
        if target_models is None:
            target_models = ["anthropic", "deepseek", "openai"]
        
        print(f"🚀 开始复杂任务测试: {self.project_name}")
        print("=" * 80)
        self.start_time = time.time()
        
        # 阶段1: 需求分析和技术调研
        print(f"\n📋 阶段1: 需求分析和技术调研")
        print("-" * 40)
        
        research_tasks = [
            "分析智能代码审查系统的核心需求和技术选型",
            "调研现有代码审查工具的优缺点", 
            "确定最适合的技术栈和架构模式"
        ]
        
        for task in research_tasks:
            for model in target_models[:1]:  # 研究阶段使用一个模型即可
                try:
                    result = self.simulate_agent_task(RESEARCH_AGENT, task, model)
                    self.results[f"research_{len(self.results)}"] = result
                    print(f"   ✅ 完成: {task}")
                except Exception as e:
                    print(f"   ❌ 失败: {task} - {e}")
        
        # 阶段2: 系统架构设计
        print(f"\n🏗️  阶段2: 系统架构设计")
        print("-" * 40)
        
        arch_task = "设计智能代码审查系统的整体架构和数据库模型"
        for model in target_models[:1]:
            try:
                result = self.simulate_agent_task(ARCHITECTURE_AGENT, arch_task, model)
                self.results["architecture"] = result
                print(f"   ✅ 完成架构设计")
            except Exception as e:
                print(f"   ❌ 架构设计失败: {e}")
        
        # 阶段3: 代码实现 (测试不同模型的编程能力)
        print(f"\n💻 阶段3: 代码实现")
        print("-" * 40)
        
        coding_tasks = [
            "实现后端API服务和代码分析引擎",
            "开发前端用户界面和交互功能"
        ]
        
        for i, task in enumerate(coding_tasks):
            model = target_models[i % len(target_models)]  # 轮流使用不同模型
            try:
                result = self.simulate_agent_task(CODING_AGENT, task, model)
                self.results[f"coding_{i}"] = result
                print(f"   ✅ 完成: {task} (使用 {model})")
            except Exception as e:
                print(f"   ❌ 失败: {task} - {e}")
        
        # 阶段4: 代码审查和质量保证
        print(f"\n🔍 阶段4: 代码审查和质量保证")
        print("-" * 40)
        
        review_task = "对实现的代码进行全面审查，识别潜在问题和改进点"
        for model in target_models:  # 使用所有模型进行审查对比
            try:
                result = self.simulate_agent_task(REVIEW_AGENT, f"{review_task} (模型: {model})", model)
                self.results[f"review_{model}"] = result
                print(f"   ✅ 完成审查 (使用 {model})")
            except Exception as e:
                print(f"   ❌ 审查失败 ({model}): {e}")
        
        # 阶段5: 测试开发
        print(f"\n🧪 阶段5: 测试开发")
        print("-" * 40)
        
        test_task = "为整个系统编写comprehensive测试套件"
        model = target_models[1] if len(target_models) > 1 else target_models[0]
        try:
            result = self.simulate_agent_task(TESTING_AGENT, test_task, model)
            self.results["testing"] = result
            print(f"   ✅ 完成测试开发")
        except Exception as e:
            print(f"   ❌ 测试开发失败: {e}")
        
        # 阶段6: 文档编写
        print(f"\n📚 阶段6: 文档编写")
        print("-" * 40)
        
        doc_task = "编写完整的项目文档，包括用户手册和开发指南"
        model = target_models[-1]  # 使用最后一个模型
        try:
            result = self.simulate_agent_task(DOCUMENTATION_AGENT, doc_task, model)
            self.results["documentation"] = result
            print(f"   ✅ 完成文档编写")
        except Exception as e:
            print(f"   ❌ 文档编写失败: {e}")
        
        # 生成最终报告
        await self.generate_final_report()

    async def generate_final_report(self):
        """生成最终的项目报告和模型性能对比"""
        total_duration = time.time() - self.start_time
        
        print(f"\n📊 项目完成报告")
        print("=" * 80)
        print(f"项目名称: {self.project_name}")
        print(f"总耗时: {total_duration:.2f}秒")
        print(f"任务总数: {len(self.tasks)}")
        print(f"智能体类型: {len(self.agents_used)}")
        print(f"测试模型: {len(self.models_tested)}")
        
        print(f"\n🤖 智能体使用统计:")
        agent_stats = {}
        for task in self.tasks:
            agent_type = task["agent_type"]
            if agent_type not in agent_stats:
                agent_stats[agent_type] = {"count": 0, "total_time": 0}
            agent_stats[agent_type]["count"] += 1
            agent_stats[agent_type]["total_time"] += task["duration"]
        
        for agent_type, stats in agent_stats.items():
            avg_time = stats["total_time"] / stats["count"]
            print(f"  {agent_type}: {stats['count']}个任务, 平均耗时: {avg_time:.2f}秒")
        
        print(f"\n🎯 模型性能对比:")
        model_stats = {}
        for task in self.tasks:
            model = task["model_used"]
            if model not in model_stats:
                model_stats[model] = {"count": 0, "total_time": 0, "success_rate": 0}
            model_stats[model]["count"] += 1
            model_stats[model]["total_time"] += task["duration"]
            if task["status"] == "completed":
                model_stats[model]["success_rate"] += 1
        
        for model, stats in model_stats.items():
            avg_time = stats["total_time"] / stats["count"]
            success_rate = (stats["success_rate"] / stats["count"]) * 100
            print(f"  {model}: {stats['count']}个任务, 平均耗时: {avg_time:.2f}秒, 成功率: {success_rate:.1f}%")
        
        print(f"\n📋 详细任务列表:")
        for i, task in enumerate(self.tasks, 1):
            status_icon = "✅" if task["status"] == "completed" else "❌"
            print(f"  {i:2d}. {status_icon} {task['task_name']}")
            print(f"      智能体: {task['agent_type']:<20} | 模型: {task['model_used']:<12} | 耗时: {task['duration']:.2f}s")
        
        # 保存详细报告到文件
        report_data = {
            "project_name": self.project_name,
            "total_duration": total_duration,
            "task_count": len(self.tasks),
            "agents_used": self.agents_used,
            "models_tested": self.models_tested,
            "agent_statistics": agent_stats,
            "model_statistics": model_stats,
            "detailed_tasks": self.tasks,
            "results": self.results
        }
        
        with open("complex_task_report.json", "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 详细报告已保存到: complex_task_report.json")

    def compare_model_performance(self):
        """对比不同模型在相同任务上的表现"""
        print(f"\n📈 模型性能深度分析")
        print("=" * 80)
        
        # 按任务类型分组分析
        task_groups = {}
        for task in self.tasks:
            agent_type = task["agent_type"]
            if agent_type not in task_groups:
                task_groups[agent_type] = []
            task_groups[agent_type].append(task)
        
        for agent_type, tasks in task_groups.items():
            print(f"\n🔍 {agent_type} 任务分析:")
            models_in_group = {}
            for task in tasks:
                model = task["model_used"]
                if model not in models_in_group:
                    models_in_group[model] = []
                models_in_group[model].append(task)
            
            for model, model_tasks in models_in_group.items():
                avg_duration = sum(t["duration"] for t in model_tasks) / len(model_tasks)
                success_count = sum(1 for t in model_tasks if t["status"] == "completed")
                success_rate = (success_count / len(model_tasks)) * 100
                print(f"  {model:<15}: {len(model_tasks)}个任务, 平均{avg_duration:.2f}s, 成功率{success_rate:.1f}%")


async def main():
    """主函数 - 运行复杂任务测试"""
    print("🎯 DeepAgent Code 复杂任务测试系统")
    print("=" * 80)
    
    # 1. 检查环境配置
    print("\n📋 步骤1: 检查环境配置")
    print("-" * 40)
    print_config_status()
    
    # 2. 检查可用模型
    print("\n📋 步骤2: 检查可用模型")
    print("-" * 40)
    try:
        available_models = list_available_models()
        print("可用的AI提供商:")
        for provider, available in available_models["available_providers"].items():
            status = "✅" if available else "❌"
            print(f"  {status} {provider}")
    except Exception as e:
        print(f"⚠️ 模型检查失败: {e}")
    
    # 3. 检查专业化智能体
    print("\n📋 步骤3: 检查专业化智能体")
    print("-" * 40)
    specialized_agents = create_specialized_agents_list()
    print("可用的专业化智能体:")
    for agent in specialized_agents:
        print(f"  ✅ {agent['name']}: {agent['description'][:60]}...")
    
    # 4. 运行复杂任务测试
    print("\n📋 步骤4: 运行复杂任务测试")
    print("-" * 40)
    
    orchestrator = ComplexTaskOrchestrator()
    
    # 可以指定要测试的模型，如果环境变量中设置了MODEL_NAME，会优先使用
    test_models = ["auto"]  # 使用自动选择，会根据环境配置和MODEL_NAME选择
    
    model_name_env = os.getenv("MODEL_NAME")
    if model_name_env:
        print(f"🎯 检测到环境变量MODEL_NAME: {model_name_env}")
        print("   将在任务执行中优先使用此模型")
    
    await orchestrator.execute_complex_project(test_models)
    
    # 5. 性能分析
    orchestrator.compare_model_performance()
    
    print("\n🎉 复杂任务测试完成!")
    print("   查看 complex_task_report.json 获取详细报告")


if __name__ == "__main__":
    # 设置一些测试用的环境变量（可选）
    if not os.getenv("MODEL_NAME"):
        # 如果没有设置MODEL_NAME，可以在这里设置一个用于测试
        print("💡 提示: 可以设置 MODEL_NAME 环境变量来测试特定模型")
        print("   例如: export MODEL_NAME=claude-3-5-sonnet-20241022")
        print("   或者: export MODEL_NAME=gpt-4o")
        print("   或者: export MODEL_NAME=deepseek-reasoner")
    
    # 运行异步主函数
    asyncio.run(main())

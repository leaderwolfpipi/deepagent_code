"""
高级代码生成和架构规划工具
实现类似 Claude Code 的深度架构和代码生成功能
"""

from langchain_core.tools import tool, InjectedToolCallId
from langgraph.types import Command
from langchain_core.messages import ToolMessage
from typing import Annotated, List, Optional, Dict, Any, Literal
from langgraph.prebuilt import InjectedState
from datetime import datetime
import json

from .state import DeepCodeState, StateManager
from .architecture_engine import ArchitectureEngine, CodeGenerator, ProjectBlueprint


# 创建全局实例
_architecture_engine = ArchitectureEngine()
_code_generator = CodeGenerator(_architecture_engine)


@tool
def analyze_project_requirements(
    requirements: str,
    tech_preferences: Optional[List[str]] = None,
    complexity_hint: Optional[str] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None
) -> Command:
    """
    深度分析项目需求并提供架构建议
    
    Args:
        requirements: 项目需求描述
        tech_preferences: 技术栈偏好
        complexity_hint: 复杂度提示 (low/medium/high)
    """
    
    # 分析需求
    analysis = _architecture_engine.analyze_requirements(requirements)
    
    # 如果有复杂度提示，覆盖估算结果
    if complexity_hint:
        analysis["complexity_estimate"] = complexity_hint
    
    # 生成分析报告
    report = {
        "requirements_analysis": analysis,
        "recommendations": {
            "project_type": analysis["suggested_project_type"].value,
            "tech_stacks": [stack.value for stack in analysis["recommended_tech_stacks"]],
            "architecture_pattern": "microservice" if analysis["complexity_estimate"] == "high" else "monolithic",
            "team_recommendation": analysis["team_size_recommendation"],
            "timeline_estimate": analysis["timeline_estimate"]
        },
        "next_steps": [
            "使用 create_project_blueprint 创建详细的项目蓝图",
            "使用 generate_project_code 生成项目代码框架",
            "使用 create_implementation_plan 获取实施计划"
        ]
    }
    
    # 保存分析结果到知识库
    knowledge_entry = {
        "id": f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "title": f"项目需求分析 - {analysis['suggested_project_type'].value}",
        "content": json.dumps(report, indent=2, ensure_ascii=False),
        "category": "project_analysis",
        "tags": ["analysis", "requirements", analysis["suggested_project_type"].value],
        "created_at": datetime.now().isoformat()
    }
    
    return Command(
        update={
            "knowledge_base": lambda kb: kb + [knowledge_entry],
            "messages": [
                ToolMessage(
                    f"✅ 项目需求分析完成\n\n"
                    f"📊 分析结果:\n"
                    f"- 项目类型: {analysis['suggested_project_type'].value}\n"
                    f"- 复杂度: {analysis['complexity_estimate']}\n"
                    f"- 推荐技术栈: {', '.join([s.value for s in analysis['recommended_tech_stacks']])}\n"
                    f"- 预估时间: {analysis['timeline_estimate']['weeks']} 周\n\n"
                    f"📝 已保存分析结果到知识库: {knowledge_entry['id']}",
                    tool_call_id=tool_call_id
                )
            ]
        }
    )


@tool
def create_project_blueprint(
    project_name: str,
    requirements: str,
    tech_preferences: Optional[List[str]] = None,
    architecture_type: Optional[str] = None,
    state: Annotated[DeepCodeState, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None
) -> Command:
    """
    创建完整的项目蓝图，包括架构设计、技术栈选择、目录结构等
    
    Args:
        project_name: 项目名称
        requirements: 项目需求
        tech_preferences: 技术栈偏好
        architecture_type: 架构类型偏好
    """
    
    # 创建项目蓝图
    blueprint = _architecture_engine.create_project_blueprint(
        project_name=project_name,
        requirements=requirements,
        tech_preferences=tech_preferences
    )
    
    # 生成实施计划
    implementation_plan = _architecture_engine.generate_implementation_plan(blueprint)
    
    # 转换为字典以便存储
    blueprint_dict = {
        "name": blueprint.name,
        "project_type": blueprint.project_type.value,
        "tech_stacks": [stack.value for stack in blueprint.tech_stacks],
        "architecture_pattern": {
            "name": blueprint.architecture_pattern.name,
            "description": blueprint.architecture_pattern.description,
            "components": blueprint.architecture_pattern.components,
            "best_practices": blueprint.architecture_pattern.best_practices,
            "trade_offs": blueprint.architecture_pattern.trade_offs
        },
        "directory_structure": blueprint.directory_structure,
        "dependencies": blueprint.dependencies,
        "deployment_config": blueprint.deployment_config,
        "development_workflow": blueprint.development_workflow,
        "testing_strategy": blueprint.testing_strategy,
        "documentation_plan": blueprint.documentation_plan,
        "implementation_plan": implementation_plan
    }
    
    # 保存蓝图到文件系统
    blueprint_content = json.dumps(blueprint_dict, indent=2, ensure_ascii=False)
    blueprint_filename = f"{project_name}_blueprint.json"
    
    # 生成蓝图摘要文档
    summary = f"""# {project_name} 项目蓝图

## 项目概述
- **类型**: {blueprint.project_type.value}
- **架构**: {blueprint.architecture_pattern.name}
- **技术栈**: {', '.join([stack.value for stack in blueprint.tech_stacks])}

## 架构说明
{blueprint.architecture_pattern.description}

### 核心组件
{chr(10).join(f"- {comp}" for comp in blueprint.architecture_pattern.components)}

### 最佳实践
{chr(10).join(f"- {practice}" for practice in blueprint.architecture_pattern.best_practices)}

## 实施计划
总共 {len(implementation_plan)} 个阶段:

{chr(10).join(f"### {plan['phase']}: {plan['title']}" + chr(10) + chr(10).join(f"- {task['task']} ({task['priority']} 优先级, {task['estimated_hours']}h)" for task in plan['tasks']) for plan in implementation_plan)}

## 开发工作流
{chr(10).join(f"{i+1}. {step}" for i, step in enumerate(blueprint.development_workflow))}

## 文档计划
{chr(10).join(f"- {doc}" for doc in blueprint.documentation_plan)}

---
*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
    
    # 生成任务列表
    todos = []
    task_id = 0
    for phase in implementation_plan:
        for task in phase["tasks"]:
            task_id += 1
            todos.append({
                "id": f"blueprint_task_{task_id}",
                "content": f"[{phase['phase']}] {task['task']}",
                "status": "pending",
                "priority": task["priority"],
                "category": "implementation",
                "estimated_hours": task["estimated_hours"],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "phase": phase["phase"],
                "phase_title": phase["title"]
            })
    
    return Command(
        update={
            "files": lambda files: {
                **files,
                blueprint_filename: blueprint_content,
                f"{project_name}_blueprint_summary.md": summary
            },
            "todos": lambda current_todos: current_todos + todos,
            "project_context": {
                "name": project_name,
                "type": blueprint.project_type.value,
                "tech_stacks": [stack.value for stack in blueprint.tech_stacks],
                "architecture": blueprint.architecture_pattern.name,
                "blueprint_file": blueprint_filename,
                "created_at": datetime.now().isoformat()
            },
            "messages": [
                ToolMessage(
                    f"🏗️ 项目蓝图创建完成!\n\n"
                    f"📋 项目信息:\n"
                    f"- 名称: {project_name}\n"
                    f"- 类型: {blueprint.project_type.value}\n"
                    f"- 架构: {blueprint.architecture_pattern.name}\n"
                    f"- 技术栈: {', '.join([stack.value for stack in blueprint.tech_stacks])}\n\n"
                    f"📁 生成文件:\n"
                    f"- {blueprint_filename} (详细配置)\n"
                    f"- {project_name}_blueprint_summary.md (概览文档)\n\n"
                    f"📝 生成了 {len(todos)} 个实施任务\n\n"
                    f"💡 下一步: 使用 generate_project_code 生成代码框架",
                    tool_call_id=tool_call_id
                )
            ]
        }
    )


@tool  
def generate_project_code(
    project_name: Optional[str] = None,
    blueprint_file: Optional[str] = None,
    include_tests: bool = True,
    include_docs: bool = True,
    state: Annotated[DeepCodeState, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None
) -> Command:
    """
    基于项目蓝图生成完整的项目代码框架
    
    Args:
        project_name: 项目名称（如果未提供，从项目上下文获取）
        blueprint_file: 蓝图文件名（如果未提供，自动查找）
        include_tests: 是否包含测试文件
        include_docs: 是否包含文档
    """
    
    # 获取项目信息
    if not project_name:
        project_context = state.get("project_context")
        if project_context:
            project_name = project_context["name"]
        else:
            return Command(
                update={
                    "messages": [
                        ToolMessage(
                            "❌ 错误: 未找到项目名称。请先使用 create_project_blueprint 创建项目蓝图，或直接提供项目名称。",
                            tool_call_id=tool_call_id
                        )
                    ]
                }
            )
    
    # 查找蓝图文件
    if not blueprint_file:
        blueprint_file = f"{project_name}_blueprint.json"
    
    files = state.get("files", {})
    if blueprint_file not in files:
        return Command(
            update={
                "messages": [
                    ToolMessage(
                        f"❌ 错误: 未找到蓝图文件 {blueprint_file}。请先使用 create_project_blueprint 创建项目蓝图。",
                        tool_call_id=tool_call_id
                    )
                ]
            }
        )
    
    # 解析蓝图
    try:
        blueprint_data = json.loads(files[blueprint_file])
        
        # 重建 ProjectBlueprint 对象（简化版）
        from .architecture_engine import ProjectType, TechStack, ArchitecturePattern
        
        blueprint = type('ProjectBlueprint', (), {
            'name': blueprint_data['name'],
            'project_type': ProjectType(blueprint_data['project_type']),
            'tech_stacks': [TechStack(stack) for stack in blueprint_data['tech_stacks']],
            'architecture_pattern': type('ArchitecturePattern', (), blueprint_data['architecture_pattern'])(),
            'directory_structure': blueprint_data['directory_structure'],
            'dependencies': blueprint_data['dependencies'],
            'deployment_config': blueprint_data['deployment_config'],
            'testing_strategy': blueprint_data['testing_strategy'] if include_tests else {},
            'documentation_plan': blueprint_data['documentation_plan'] if include_docs else []
        })()
        
    except (json.JSONDecodeError, KeyError, ValueError) as e:
        return Command(
            update={
                "messages": [
                    ToolMessage(
                        f"❌ 错误: 无法解析蓝图文件。错误详情: {str(e)}",
                        tool_call_id=tool_call_id
                    )
                ]
            }
        )
    
    # 生成项目代码
    try:
        generated_files = _code_generator.generate_from_blueprint(blueprint)
        
        # 统计生成的文件
        file_count = len(generated_files)
        file_types = {}
        for file_path in generated_files.keys():
            if "." in file_path:
                ext = file_path.split(".")[-1].lower()
                file_types[ext] = file_types.get(ext, 0) + 1
        
        # 生成项目概览
        overview = f"""# {project_name} - 代码生成完成

## 📊 生成统计
- 总文件数: {file_count}
- 文件类型分布: {', '.join(f"{ext}({count})" for ext, count in file_types.items())}

## 📁 项目结构
```
{chr(10).join(sorted(generated_files.keys()))}
```

## 🚀 快速开始

### 1. 安装依赖
{_generate_install_instructions(blueprint)}

### 2. 运行项目
{_generate_run_instructions(blueprint)}

### 3. 运行测试
{_generate_test_instructions(blueprint)}

## 📖 更多信息
查看项目根目录下的 README.md 文件获取详细信息。

---
*代码生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        # 更新完成的任务状态
        current_todos = state.get("todos", [])
        updated_todos = []
        completed_count = 0
        
        for todo in current_todos:
            if (todo.get("category") == "implementation" and 
                todo.get("phase") in ["1_initialization", "2_core_architecture"]):
                updated_todo = todo.copy()
                updated_todo["status"] = "completed"
                updated_todo["completed_at"] = datetime.now().isoformat()
                updated_todos.append(updated_todo)
                completed_count += 1
            else:
                updated_todos.append(todo)
        
        return Command(
            update={
                "files": lambda current_files: {**current_files, **generated_files, f"{project_name}_code_overview.md": overview},
                "todos": updated_todos,
                "total_tasks_completed": lambda count: count + completed_count,
                "messages": [
                    ToolMessage(
                        f"🎉 项目代码生成完成!\n\n"
                        f"📊 生成统计:\n"
                        f"- 总文件数: {file_count}\n"
                        f"- 文件类型: {', '.join(f'{ext}({count})' for ext, count in file_types.items())}\n\n"
                        f"✅ 自动完成了 {completed_count} 个初始化任务\n\n"
                        f"📁 主要文件:\n" +
                        "\n".join(f"- {path}" for path in sorted(generated_files.keys())[:10]) +
                        (f"\n- ... 还有 {file_count - 10} 个文件" if file_count > 10 else "") +
                        f"\n\n📖 查看 {project_name}_code_overview.md 获取详细信息",
                        tool_call_id=tool_call_id
                    )
                ]
            }
        )
        
    except Exception as e:
        return Command(
            update={
                "messages": [
                    ToolMessage(
                        f"❌ 代码生成失败: {str(e)}\n\n请检查蓝图配置或联系支持。",
                        tool_call_id=tool_call_id
                    )
                ]
            }
        )


@tool
def refactor_code_architecture(
    target_files: List[str],
    refactoring_type: Literal["extract_service", "split_module", "add_layer", "optimize_performance"],
    reason: str,
    state: Annotated[DeepCodeState, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None
) -> Command:
    """
    智能代码重构和架构优化
    
    Args:
        target_files: 目标文件列表
        refactoring_type: 重构类型
        reason: 重构原因
    """
    
    files = state.get("files", {})
    
    # 检查目标文件是否存在
    missing_files = [f for f in target_files if f not in files]
    if missing_files:
        return Command(
            update={
                "messages": [
                    ToolMessage(
                        f"❌ 错误: 以下文件不存在: {', '.join(missing_files)}",
                        tool_call_id=tool_call_id
                    )
                ]
            }
        )
    
    # 分析现有代码
    analysis = _analyze_code_for_refactoring(target_files, files, refactoring_type)
    
    # 生成重构计划
    refactoring_plan = _generate_refactoring_plan(analysis, refactoring_type, reason)
    
    # 创建重构任务
    refactoring_todos = []
    for i, step in enumerate(refactoring_plan["steps"]):
        refactoring_todos.append({
            "id": f"refactor_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{i}",
            "content": step["description"],
            "status": "pending",
            "priority": step["priority"],
            "category": "refactoring",
            "estimated_hours": step["estimated_hours"],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "target_files": step.get("target_files", []),
            "refactoring_type": refactoring_type
        })
    
    # 保存重构分析报告
    report_content = f"""# 代码重构分析报告

## 重构概述
- **类型**: {refactoring_type}
- **原因**: {reason}
- **目标文件**: {', '.join(target_files)}

## 当前代码分析
{analysis['summary']}

## 重构计划
{chr(10).join(f"{i+1}. {step['description']} ({step['priority']} 优先级, {step['estimated_hours']}h)" for i, step in enumerate(refactoring_plan['steps']))}

## 预期效果
{chr(10).join(f"- {benefit}" for benefit in refactoring_plan['benefits'])}

## 风险评估
{chr(10).join(f"- {risk}" for risk in refactoring_plan['risks'])}

---
*分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
    
    report_filename = f"refactoring_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    
    return Command(
        update={
            "files": lambda current_files: {**current_files, report_filename: report_content},
            "todos": lambda current_todos: current_todos + refactoring_todos,
            "messages": [
                ToolMessage(
                    f"🔧 代码重构分析完成!\n\n"
                    f"📋 重构信息:\n"
                    f"- 类型: {refactoring_type}\n"
                    f"- 目标文件: {len(target_files)} 个\n"
                    f"- 重构步骤: {len(refactoring_plan['steps'])} 个\n\n"
                    f"📁 生成文件:\n"
                    f"- {report_filename} (详细分析报告)\n\n"
                    f"📝 创建了 {len(refactoring_todos)} 个重构任务\n\n"
                    f"💡 建议: 仔细查看分析报告，按步骤执行重构",
                    tool_call_id=tool_call_id
                )
            ]
        }
    )


@tool
def create_advanced_architecture_diagram(
    project_name: Optional[str] = None,
    diagram_type: Literal["system", "component", "deployment", "data_flow"] = "system",
    state: Annotated[DeepCodeState, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = None
) -> Command:
    """
    创建高级架构图和可视化文档
    
    Args:
        project_name: 项目名称
        diagram_type: 图表类型
    """
    
    # 获取项目上下文
    project_context = state.get("project_context")
    if not project_name and project_context:
        project_name = project_context["name"]
    
    if not project_name:
        return Command(
            update={
                "messages": [
                    ToolMessage(
                        "❌ 错误: 未指定项目名称且未找到项目上下文。",
                        tool_call_id=tool_call_id
                    )
                ]
            }
        )
    
    # 生成架构图
    diagram_content = _generate_architecture_diagram(project_name, diagram_type, project_context)
    
    # 生成Mermaid图表
    mermaid_diagram = _generate_mermaid_diagram(diagram_type, project_context)
    
    diagram_filename = f"{project_name}_{diagram_type}_architecture.md"
    
    return Command(
        update={
            "files": lambda files: {**files, diagram_filename: diagram_content},
            "messages": [
                ToolMessage(
                    f"📊 架构图创建完成!\n\n"
                    f"📁 生成文件: {diagram_filename}\n"
                    f"🎨 图表类型: {diagram_type}\n\n"
                    f"💡 该文件包含了详细的架构说明和Mermaid图表代码",
                    tool_call_id=tool_call_id
                )
            ]
        }
    )


# 辅助函数

def _generate_install_instructions(blueprint) -> str:
    """生成安装指令"""
    if hasattr(blueprint, 'tech_stacks') and blueprint.tech_stacks:
        from .architecture_engine import TechStack
        if TechStack.FASTAPI in blueprint.tech_stacks:
            return "```bash\npip install -r requirements.txt\n```"
        elif TechStack.REACT in blueprint.tech_stacks:
            return "```bash\nnpm install\n```"
    return "请查看项目README文件获取安装指令"


def _generate_run_instructions(blueprint) -> str:
    """生成运行指令"""
    if hasattr(blueprint, 'tech_stacks') and blueprint.tech_stacks:
        from .architecture_engine import TechStack
        if TechStack.FASTAPI in blueprint.tech_stacks:
            return "```bash\npython src/main.py\n```"
        elif TechStack.REACT in blueprint.tech_stacks:
            return "```bash\nnpm start\n```"
    return "请查看项目README文件获取运行指令"


def _generate_test_instructions(blueprint) -> str:
    """生成测试指令"""
    if hasattr(blueprint, 'testing_strategy') and blueprint.testing_strategy:
        framework = blueprint.testing_strategy.get('unit_tests', {}).get('framework', 'pytest')
        if framework == 'pytest':
            return "```bash\npytest tests/\n```"
        elif framework == 'jest':
            return "```bash\nnpm test\n```"
    return "```bash\n# 请根据项目配置运行测试\n```"


def _analyze_code_for_refactoring(target_files: List[str], files: Dict[str, str], refactoring_type: str) -> Dict[str, Any]:
    """分析代码用于重构"""
    analysis = {
        "summary": f"分析了 {len(target_files)} 个文件，准备进行 {refactoring_type} 重构。",
        "issues": [],
        "opportunities": []
    }
    
    # 简化的代码分析
    total_lines = sum(len(files[f].split('\n')) for f in target_files)
    analysis["total_lines"] = total_lines
    
    if total_lines > 500:
        analysis["issues"].append("文件过大，建议拆分")
    
    if refactoring_type == "extract_service":
        analysis["opportunities"].append("可以提取为独立服务")
    elif refactoring_type == "split_module":
        analysis["opportunities"].append("可以拆分为多个模块")
    
    return analysis


def _generate_refactoring_plan(analysis: Dict[str, Any], refactoring_type: str, reason: str) -> Dict[str, Any]:
    """生成重构计划"""
    plan = {
        "steps": [],
        "benefits": [],
        "risks": []
    }
    
    if refactoring_type == "extract_service":
        plan["steps"] = [
            {"description": "识别服务边界", "priority": "high", "estimated_hours": 4},
            {"description": "设计API接口", "priority": "high", "estimated_hours": 6},
            {"description": "实现服务逻辑", "priority": "high", "estimated_hours": 12},
            {"description": "更新调用方", "priority": "high", "estimated_hours": 8},
            {"description": "测试和验证", "priority": "high", "estimated_hours": 6}
        ]
        plan["benefits"] = ["提高可维护性", "增强可扩展性", "更好的职责分离"]
        plan["risks"] = ["增加系统复杂性", "可能的性能影响", "需要额外的错误处理"]
    
    return plan


def _generate_architecture_diagram(project_name: str, diagram_type: str, project_context: Optional[Dict]) -> str:
    """生成架构图文档"""
    return f"""# {project_name} - {diagram_type.title()} 架构图

## 架构概述
{_get_architecture_description(diagram_type, project_context)}

## 核心组件
{_get_component_list(diagram_type, project_context)}

## Mermaid 图表

```mermaid
{_generate_mermaid_diagram(diagram_type, project_context)}
```

## 设计决策
{_get_design_decisions(diagram_type, project_context)}

---
*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""


def _generate_mermaid_diagram(diagram_type: str, project_context: Optional[Dict]) -> str:
    """生成Mermaid图表代码"""
    if diagram_type == "system":
        return """graph TB
    A[用户] --> B[前端应用]
    B --> C[API网关]
    C --> D[业务服务]
    D --> E[数据库]
    C --> F[认证服务]
    D --> G[缓存服务]"""
    elif diagram_type == "component":
        return """graph LR
    A[Controller] --> B[Service]
    B --> C[Repository]
    C --> D[Database]
    B --> E[External API]"""
    elif diagram_type == "deployment":
        return """graph TB
    A[负载均衡器] --> B[Web服务器1]
    A --> C[Web服务器2]
    B --> D[应用服务器]
    C --> D
    D --> E[数据库集群]"""
    else:
        return """graph LR
    A[输入数据] --> B[数据处理]
    B --> C[业务逻辑]
    C --> D[输出结果]"""


def _get_architecture_description(diagram_type: str, project_context: Optional[Dict]) -> str:
    """获取架构描述"""
    descriptions = {
        "system": "系统级架构图，展示主要组件和它们之间的交互关系",
        "component": "组件架构图，详细展示内部模块结构和依赖关系",
        "deployment": "部署架构图，描述系统在生产环境中的部署结构",
        "data_flow": "数据流架构图，展示数据在系统中的流转过程"
    }
    return descriptions.get(diagram_type, "架构图描述")


def _get_component_list(diagram_type: str, project_context: Optional[Dict]) -> str:
    """获取组件列表"""
    if project_context:
        tech_stacks = project_context.get("tech_stacks", [])
        return f"基于 {', '.join(tech_stacks)} 技术栈的组件架构"
    return "- 前端组件\n- 后端服务\n- 数据存储\n- 外部集成"


def _get_design_decisions(diagram_type: str, project_context: Optional[Dict]) -> str:
    """获取设计决策"""
    return f"""
1. **架构模式**: 选择了分层架构模式以提高可维护性
2. **技术选择**: 基于项目需求选择了合适的技术栈
3. **可扩展性**: 设计支持水平扩展
4. **安全性**: 实施了多层安全防护
"""


def create_advanced_coding_tools():
    """创建高级编程工具集合"""
    return [
        analyze_project_requirements,
        create_project_blueprint,
        generate_project_code,
        refactor_code_architecture,
        create_advanced_architecture_diagram
    ]

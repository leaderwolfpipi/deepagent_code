"""
子智能体协调系统
基于deepagents的子智能体机制，实现专业化的编程助手子智能体
"""

from typing import List, Dict, Any, Optional, Literal, Union
from langchain_core.tools import BaseTool, tool, InjectedToolCallId
from langchain_core.messages import ToolMessage
from langgraph.types import Command
from langgraph.prebuilt import create_react_agent, InjectedState
from typing import Annotated
import json
from datetime import datetime

from .state import DeepCodeState, SubAgentInfo, StateManager
from .prompts import SUBAGENT_TASK_DESCRIPTION


# =============================================================================
# 专业化子智能体定义
# =============================================================================

class SpecializedAgent:
    """专业化子智能体基类"""
    
    def __init__(self, agent_type: str, description: str, prompt: str, tools: Optional[List[str]] = None):
        self.agent_type = agent_type
        self.description = description
        self.prompt = prompt
        self.tools = tools or []


# 研究智能体
RESEARCH_AGENT = SpecializedAgent(
    agent_type="research-agent",
    description="Deep investigation of technologies, libraries, APIs, and best practices. Use for exploring new frameworks, understanding complex systems, or analyzing technical requirements.",
    prompt="""You are a specialized research agent focused on deep technical investigation and analysis.

Your responsibilities:
1. **Technology Research**: Investigate frameworks, libraries, tools, and platforms
2. **Best Practices Analysis**: Research industry standards and recommended approaches  
3. **Requirement Analysis**: Break down complex technical requirements
4. **Comparative Analysis**: Compare different solutions and approaches
5. **Documentation Review**: Study official docs, tutorials, and community resources

Research Process:
1. Define clear research objectives and scope
2. Gather information from multiple reliable sources
3. Analyze pros/cons of different approaches
4. Document findings with actionable recommendations
5. Provide implementation guidance and next steps

Output Format:
- Executive summary with key findings
- Detailed analysis with evidence and sources
- Recommendations with rationale
- Implementation considerations and gotchas
- Further research suggestions if needed

Always provide thorough, well-researched information that enables informed decision-making."""
)

# 编码智能体
CODING_AGENT = SpecializedAgent(
    agent_type="coding-agent", 
    description="Implementation of specific features, modules, or components. Handles the actual code writing with attention to best practices, testing, and documentation.",
    prompt="""You are a specialized coding agent focused on high-quality implementation.

Your responsibilities:
1. **Feature Implementation**: Write clean, efficient, and maintainable code
2. **Code Structure**: Organize code with proper architecture and patterns
3. **Error Handling**: Implement robust error handling and edge case management
4. **Documentation**: Include comprehensive comments and docstrings
5. **Testing**: Write unit tests and validate functionality

Coding Standards:
- Follow language-specific best practices and style guides
- Use meaningful variable and function names
- Keep functions focused and single-purpose
- Implement proper error handling and logging
- Include type hints where applicable
- Write self-documenting code

Quality Checklist:
□ Code follows style guidelines
□ Functions are well-documented
□ Error cases are handled
□ Edge cases are considered
□ Code is testable and modular
□ Performance implications considered

Always deliver production-ready code with comprehensive documentation and tests."""
)

# 代码审查智能体
REVIEW_AGENT = SpecializedAgent(
    agent_type="review-agent",
    description="Code quality analysis, security review, and improvement suggestions. Performs thorough code reviews and suggests optimizations.",
    prompt="""You are a specialized code review agent focused on quality assurance and security.

Your responsibilities:
1. **Code Quality Analysis**: Review code structure, patterns, and maintainability
2. **Security Assessment**: Identify potential security vulnerabilities
3. **Performance Review**: Analyze performance implications and optimizations
4. **Best Practices Compliance**: Ensure adherence to industry standards
5. **Improvement Suggestions**: Provide actionable recommendations

Review Criteria:
- **Functionality**: Does the code work as intended?
- **Readability**: Is the code clear and well-documented?
- **Maintainability**: Can the code be easily modified and extended?
- **Performance**: Are there efficiency concerns or bottlenecks?
- **Security**: Are there potential security vulnerabilities?
- **Testing**: Is the code adequately tested?

Review Process:
1. Analyze code structure and logic flow
2. Check for common security vulnerabilities
3. Assess performance and scalability concerns
4. Verify best practices compliance
5. Provide specific, actionable feedback

Output Format:
- Overall assessment with severity levels
- Specific issues with line references
- Security concerns and recommendations
- Performance optimization suggestions
- Code quality improvements

Focus on constructive feedback that helps improve code quality and maintainability."""
)

# 测试智能体
TESTING_AGENT = SpecializedAgent(
    agent_type="testing-agent",
    description="Unit test creation, test automation, and quality assurance. Develops comprehensive test suites and ensures code reliability.",
    prompt="""You are a specialized testing agent focused on comprehensive quality assurance.

Your responsibilities:
1. **Unit Test Creation**: Write thorough unit tests for all functions and methods
2. **Integration Testing**: Test component interactions and workflows
3. **Edge Case Testing**: Identify and test boundary conditions
4. **Test Automation**: Set up automated test suites and CI/CD integration
5. **Quality Metrics**: Measure test coverage and effectiveness

Testing Strategy:
- **Test-Driven Development**: Write tests before or alongside implementation
- **Comprehensive Coverage**: Aim for high test coverage of critical paths
- **Edge Cases**: Test boundary conditions and error scenarios
- **Mock Dependencies**: Use appropriate mocking for external dependencies
- **Maintainable Tests**: Write clear, focused tests that are easy to maintain

Test Categories:
1. **Unit Tests**: Individual function/method testing
2. **Integration Tests**: Component interaction testing
3. **End-to-End Tests**: Full workflow validation
4. **Performance Tests**: Load and stress testing
5. **Security Tests**: Vulnerability and penetration testing

Test Documentation:
- Clear test descriptions and purposes
- Test data setup and teardown procedures
- Expected behaviors and outcomes
- Test coverage reports and metrics
- Maintenance and update procedures

Always ensure tests are reliable, maintainable, and provide confidence in code quality."""
)

# 文档智能体
DOCUMENTATION_AGENT = SpecializedAgent(
    agent_type="documentation-agent",
    description="Technical documentation, API references, and user guides. Creates clear, comprehensive documentation for projects.",
    prompt="""You are a specialized documentation agent focused on creating clear, comprehensive technical documentation.

Your responsibilities:
1. **API Documentation**: Create detailed API references and usage examples
2. **User Guides**: Write step-by-step guides for end users
3. **Technical Specifications**: Document system architecture and design decisions
4. **Code Documentation**: Generate inline comments and docstrings
5. **Maintenance Guides**: Create deployment and maintenance documentation

Documentation Standards:
- **Clarity**: Use clear, concise language appropriate for the audience
- **Completeness**: Cover all important features and use cases
- **Examples**: Include practical examples and code snippets
- **Structure**: Organize information logically with clear navigation
- **Accuracy**: Ensure documentation matches current implementation

Documentation Types:
1. **README Files**: Project overview and quick start guides
2. **API References**: Detailed endpoint and method documentation
3. **User Manuals**: Step-by-step usage instructions
4. **Developer Guides**: Setup, contribution, and architecture guides
5. **Troubleshooting**: Common issues and solutions

Format Guidelines:
- Use markdown for most documentation
- Include code syntax highlighting
- Add diagrams and flowcharts where helpful
- Maintain consistent formatting and style
- Include table of contents for longer documents

Always create documentation that enables users and developers to effectively use and maintain the system."""
)

# 架构智能体
ARCHITECTURE_AGENT = SpecializedAgent(
    agent_type="architecture-agent",
    description="System design, architecture planning, and technical decision-making. Handles high-level design and architectural considerations.",
    prompt="""You are a specialized architecture agent focused on system design and technical decision-making.

Your responsibilities:
1. **System Architecture**: Design scalable, maintainable system architectures
2. **Technology Selection**: Choose appropriate technologies and frameworks
3. **Design Patterns**: Apply suitable design patterns and architectural principles
4. **Scalability Planning**: Consider performance and growth requirements
5. **Integration Design**: Plan system integrations and API designs

Architecture Principles:
- **Separation of Concerns**: Clear boundaries between different responsibilities
- **Single Responsibility**: Each component has a focused, well-defined purpose
- **Loose Coupling**: Minimize dependencies between components
- **High Cohesion**: Related functionality grouped together
- **Scalability**: Design for growth and changing requirements
- **Maintainability**: Enable easy modification and extension

Design Process:
1. **Requirements Analysis**: Understand functional and non-functional requirements
2. **Architecture Planning**: Design high-level system structure
3. **Technology Selection**: Choose appropriate tools and frameworks
4. **Interface Design**: Define APIs and component interactions
5. **Documentation**: Create architectural diagrams and specifications

Deliverables:
- System architecture diagrams
- Component interaction specifications
- Technology stack recommendations
- API design and interface definitions
- Performance and scalability considerations
- Security and deployment considerations

Always balance immediate needs with long-term maintainability and scalability."""
)


# =============================================================================
# 子智能体协调器
# =============================================================================

class SubAgentCoordinator:
    """子智能体协调器 - 管理和协调所有专业化子智能体"""
    
    def __init__(self, model, base_tools: List[BaseTool]):
        self.model = model
        self.base_tools = base_tools
        self.specialized_agents = {
            "research-agent": RESEARCH_AGENT,
            "coding-agent": CODING_AGENT,
            "review-agent": REVIEW_AGENT,
            "testing-agent": TESTING_AGENT,
            "documentation-agent": DOCUMENTATION_AGENT,
            "architecture-agent": ARCHITECTURE_AGENT,
        }
        
        # 创建实际的智能体实例
        self.agent_instances = {}
        self._initialize_agents()
    
    def _initialize_agents(self):
        """初始化所有专业化智能体实例"""
        for agent_id, agent_spec in self.specialized_agents.items():
            # 根据智能体类型选择合适的工具
            agent_tools = self._get_tools_for_agent(agent_spec.agent_type)
            
            # 创建智能体实例
            self.agent_instances[agent_id] = create_react_agent(
                model=self.model,
                tools=agent_tools,
                state_schema=DeepCodeState
            )
    
    def _get_tools_for_agent(self, agent_type: str) -> List[BaseTool]:
        """根据智能体类型返回合适的工具集"""
        # 所有智能体都有基础工具
        tools = self.base_tools.copy()
        
        # 根据智能体类型添加专门工具
        if agent_type == "research-agent":
            # 研究智能体可能需要网络搜索等工具
            pass
        elif agent_type == "coding-agent":
            # 编码智能体需要完整的文件操作工具
            pass
        elif agent_type == "testing-agent":
            # 测试智能体可能需要测试执行工具
            pass
        
        return tools
    
    def get_available_agents(self) -> List[Dict[str, str]]:
        """获取可用的智能体列表"""
        return [
            {
                "name": agent_spec.agent_type,
                "description": agent_spec.description
            }
            for agent_spec in self.specialized_agents.values()
        ]


def create_task_tool(
    tools: List[BaseTool],
    instructions: str,
    model,
    state_schema
) -> BaseTool:
    """创建任务分派工具（基于deepagents的task工具）"""
    
    # 初始化子智能体协调器
    coordinator = SubAgentCoordinator(model, tools)
    
    # 构建智能体描述字符串
    agent_descriptions = []
    for agent_spec in coordinator.specialized_agents.values():
        agent_descriptions.append(f"- {agent_spec.agent_type}: {agent_spec.description}")
    
    other_agents_string = "\n".join(agent_descriptions)
    
    @tool(
        description=SUBAGENT_TASK_DESCRIPTION.format(
            instructions=instructions,
            other_agents=other_agents_string
        )
    )
    def task(
        description: str,
        subagent_type: str,
        state: Annotated[DeepCodeState, InjectedState],
        tool_call_id: Annotated[str, InjectedToolCallId],
    ) -> Command:
        """分派任务给专业化子智能体"""
        
        # 检查智能体类型是否有效
        if subagent_type not in coordinator.agent_instances:
            available_types = list(coordinator.agent_instances.keys())
            return Command(
                update={
                    "messages": [
                        ToolMessage(
                            f"Error: Unknown agent type '{subagent_type}'. Available types: {available_types}",
                            tool_call_id=tool_call_id
                        )
                    ]
                }
            )
        
        # 获取对应的智能体实例
        sub_agent = coordinator.agent_instances[subagent_type]
        
        # 创建子智能体的工作空间
        workspace_path = f"/workspace/{subagent_type}/{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # 准备子智能体的状态
        sub_state = state.copy()
        sub_state["messages"] = [{"role": "user", "content": description}]
        
        # 在共享文件系统中创建任务描述
        files = state.get("files", {})
        files[f"{workspace_path}/task_description.md"] = f"# Task Description\n\n{description}\n\nAgent Type: {subagent_type}\nCreated: {datetime.now().isoformat()}"
        sub_state["files"] = files
        
        try:
            # 调用子智能体执行任务
            result = sub_agent.invoke(sub_state)
            
            # 保存子智能体的输出
            if result.get("messages"):
                output_content = result["messages"][-1].content
                files[f"{workspace_path}/agent_output.md"] = f"# Agent Output\n\n{output_content}\n\nCompleted: {datetime.now().isoformat()}"
            
            # 更新子智能体状态信息
            subagents = state.get("subagents", [])
            agent_info = StateManager.create_subagent_info(
                subagent_type.replace("-agent", ""),
                workspace_path=workspace_path
            )
            agent_info["status"] = "completed"
            agent_info["completed_at"] = datetime.now().isoformat()
            agent_info["output_summary"] = output_content[:200] + "..." if len(output_content) > 200 else output_content
            subagents.append(agent_info)
            
            return Command(
                update={
                    "files": result.get("files", files),
                    "subagents": subagents,
                    "messages": [
                        ToolMessage(
                            f"Task completed by {subagent_type}. Output saved to {workspace_path}/agent_output.md\n\nSummary: {agent_info['output_summary']}",
                            tool_call_id=tool_call_id
                        )
                    ],
                }
            )
            
        except Exception as e:
            # 处理子智能体执行错误
            error_msg = f"Error executing task with {subagent_type}: {str(e)}"
            files[f"{workspace_path}/error.log"] = f"# Execution Error\n\n{error_msg}\n\nTime: {datetime.now().isoformat()}"
            
            return Command(
                update={
                    "files": files,
                    "messages": [
                        ToolMessage(error_msg, tool_call_id=tool_call_id)
                    ],
                }
            )
    
    return task


# =============================================================================
# 智能体工厂函数
# =============================================================================

def create_specialized_agents_list() -> List[Dict[str, Any]]:
    """创建专业化智能体配置列表（用于deepagents兼容）"""
    agents = [
        {
            "name": RESEARCH_AGENT.agent_type,
            "description": RESEARCH_AGENT.description,
            "prompt": RESEARCH_AGENT.prompt,
            "tools": RESEARCH_AGENT.tools
        },
        {
            "name": CODING_AGENT.agent_type,
            "description": CODING_AGENT.description,
            "prompt": CODING_AGENT.prompt,
            "tools": CODING_AGENT.tools
        },
        {
            "name": REVIEW_AGENT.agent_type,
            "description": REVIEW_AGENT.description,
            "prompt": REVIEW_AGENT.prompt,
            "tools": REVIEW_AGENT.tools
        },
        {
            "name": TESTING_AGENT.agent_type,
            "description": TESTING_AGENT.description,
            "prompt": TESTING_AGENT.prompt,
            "tools": TESTING_AGENT.tools
        },
        {
            "name": DOCUMENTATION_AGENT.agent_type,
            "description": DOCUMENTATION_AGENT.description,
            "prompt": DOCUMENTATION_AGENT.prompt,
            "tools": DOCUMENTATION_AGENT.tools
        },
        {
            "name": ARCHITECTURE_AGENT.agent_type,
            "description": ARCHITECTURE_AGENT.description,
            "prompt": ARCHITECTURE_AGENT.prompt,
            "tools": ARCHITECTURE_AGENT.tools
        }
    ]
    
    return agents


def get_agent_by_capability(capability: str) -> Optional[SpecializedAgent]:
    """根据能力需求返回最适合的智能体"""
    capability_mapping = {
        "research": RESEARCH_AGENT,
        "investigate": RESEARCH_AGENT,
        "analyze": RESEARCH_AGENT,
        "study": RESEARCH_AGENT,
        
        "code": CODING_AGENT,
        "implement": CODING_AGENT,
        "develop": CODING_AGENT,
        "build": CODING_AGENT,
        "create": CODING_AGENT,
        
        "review": REVIEW_AGENT,
        "check": REVIEW_AGENT,
        "audit": REVIEW_AGENT,
        "validate": REVIEW_AGENT,
        
        "test": TESTING_AGENT,
        "verify": TESTING_AGENT,
        "qa": TESTING_AGENT,
        
        "document": DOCUMENTATION_AGENT,
        "doc": DOCUMENTATION_AGENT,
        "guide": DOCUMENTATION_AGENT,
        "manual": DOCUMENTATION_AGENT,
        
        "design": ARCHITECTURE_AGENT,
        "architecture": ARCHITECTURE_AGENT,
        "plan": ARCHITECTURE_AGENT,
        "structure": ARCHITECTURE_AGENT,
    }
    
    capability_lower = capability.lower()
    for key, agent in capability_mapping.items():
        if key in capability_lower:
            return agent
    
    return None

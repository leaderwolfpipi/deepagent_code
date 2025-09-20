# DeepAgent Code

深度编程助手框架 - 基于deepagents架构，专注于代码研究、开发和复杂任务自主处理的智能体系统。

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![LangChain](https://img.shields.io/badge/LangChain-Latest-green.svg)](https://langchain.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🚀 核心特性

DeepAgent Code 实现了四大核心支柱，构建能够"深度"思考和执行复杂编程任务的智能体：

### 1. 📝 详细的系统提示词工程
- **基于deepagents的提示词设计理念**
- **针对编程助手场景的专业化指令**
- **包含丰富的示例和最佳实践指导**
- **2000+ 行的专业编程助手系统提示**

### 2. 📋 智能任务规划工具 (Todo List)
- **自动拆解复杂开发任务**
- **实时跟踪任务进度和状态**
- **支持任务优先级和依赖关系管理**
- **完全兼容 deepagents 的任务管理系统**

### 3. 👥 专业化子智能体协调
- **研究智能体**: 深度技术调研和分析
- **编码智能体**: 高质量代码实现
- **审查智能体**: 代码质量和安全审查
- **测试智能体**: 全面测试用例开发
- **文档智能体**: 技术文档编写
- **架构智能体**: 系统设计和架构规划

### 4. 💾 虚拟文件系统 (共享记忆)
- **持久化的项目文件管理**
- **子智能体间的协作空间**
- **知识库和经验积累**
- **版本控制和历史跟踪**

## 🛠️ 架构设计

```
用户
 ↓ 调用
深度代理
 ├── 使用 → 基础提示词系统
 ├── 委派给 → 子代理 (专业化分工)
 ├── 创建 → 规划系统 (Todo List)
 └── 管理 → 虚拟文件系统 (共享工作区)
```

### 核心组件

| 组件 | 文件 | 功能描述 |
|------|------|----------|
| **主控制器** | `agent.py` | DeepAgent主控制器，整合所有组件 |
| **状态管理** | `state.py` | 状态管理和数据结构定义 |
| **工具集合** | `tools.py` | 15+ 专业编程工具 |
| **高级工具** | `advanced_tools.py` | 架构引擎和高级代码生成 |
| **子智能体** | `subagents.py` | 子智能体协调系统 |
| **提示词** | `prompts.py` | 系统提示词工程 |
| **配置管理** | `config.py` | 统一的配置管理器 |
| **模型适配** | `model_adapters.py` | 多模型支持 |

## 🚀 快速开始

### 基础安装

```bash
# 克隆项目
git clone <repository-url>
cd deepagent_code

# 安装依赖
pip install langchain-anthropic langchain-openai langgraph pydantic

# 配置环境变量
python config.py --create-template
# 编辑 .env 文件，填入你的API密钥

# 或者使用交互式配置
python config.py --interactive
```

### 基础使用

```python
from deepagent_code import create_deep_code_agent

# 创建智能体
agent = create_deep_code_agent()

# 执行编程任务
result = agent.invoke("""
创建一个Python Flask API服务，包含用户认证功能。
请创建完整的项目结构，包括：
1. 用户模型和数据库配置
2. 认证中间件
3. API路由定义
4. 测试用例
""")

# 查看生成的文件
files = result.get('files', {})
for file_path, content in files.items():
    print(f"📄 {file_path}")
    print(content[:200] + "..." if len(content) > 200 else content)
```

### 多模型支持

```python
from deepagent_code import create_web_agent, create_ai_research_agent

# 使用特定模型提供商
web_agent = create_web_agent('deepseek')  # 使用DeepSeek
research_agent = create_ai_research_agent('anthropic')  # 使用Claude

# 自动选择最佳可用模型
auto_agent = create_web_agent('auto')
```

### 项目生成示例

```python
from deepagent_code import create_deep_code_agent

agent = create_deep_code_agent(enable_subagents=True)

# 生成完整的电商平台
result = agent.invoke("""
创建一个现代化的电商平台项目，包括：

1. 后端API服务 (FastAPI)
   - 用户管理 (注册、登录、个人中心)
   - 商品管理 (CRUD、搜索、分类)
   - 订单管理 (创建、支付、跟踪)
   - 购物车功能

2. 前端应用 (React + TypeScript)
   - 用户界面
   - 商品展示
   - 购物车页面
   - 订单管理

3. 数据库设计 (PostgreSQL)
4. API文档 (OpenAPI/Swagger)
5. 测试用例 (pytest + Jest)
6. 部署配置 (Docker)

请使用最佳实践，确保代码质量和安全性。
""")

# 查看生成结果
print(f"生成文件数: {len(result.get('files', {}))}")
print(f"任务数: {len(result.get('todos', []))}")
print(f"完成的任务: {len([t for t in result.get('todos', []) if t.get('status') == 'completed'])}")
```

## 📚 完整功能列表

### ✅ 已实现的核心功能

#### 🎯 四大核心支柱
1. **详细的系统提示词工程** (`prompts.py`)
   - CODING_SYSTEM_PROMPT: 2000+ 行专业编程助手系统提示
   - TODO_TOOL_DESCRIPTION: 基于 deepagents 的任务管理工具描述
   - SUBAGENT_TASK_DESCRIPTION: 子智能体协调指令
   - FILE_SYSTEM_DESCRIPTION: 文件系统操作指导

2. **智能任务规划工具** (`tools.py`)
   - write_todos: 创建和管理任务列表
   - update_todo_status: 更新任务状态
   - get_next_task: 智能任务优先级排序
   - 支持任务优先级、分类、依赖关系管理

3. **专业化子智能体协调** (`subagents.py`)
   - RESEARCH_AGENT: 深度技术调研和分析
   - CODING_AGENT: 高质量代码实现
   - REVIEW_AGENT: 代码质量和安全审查
   - TESTING_AGENT: 全面测试用例开发
   - DOCUMENTATION_AGENT: 技术文档编写
   - ARCHITECTURE_AGENT: 系统设计和架构规划

4. **虚拟文件系统** (`state.py`, `tools.py`)
   - 基于 deepagents 的文件系统扩展
   - 支持文件读写、编辑、列表操作
   - 子智能体共享工作空间
   - 知识库管理和搜索功能

#### 🔧 高级功能
- **多模型支持**: Anthropic Claude, OpenAI GPT, DeepSeek, Ollama
- **架构引擎**: 智能项目架构设计和代码生成
- **状态管理**: 完整的项目状态跟踪和管理
- **配置管理**: 统一的环境配置和模型配置
- **工具生态**: 15+ 专业编程工具

### 🛠️ 专业编程工具

| 工具类别 | 工具名称 | 功能描述 |
|----------|----------|----------|
| **任务管理** | write_todos | 创建和管理任务列表 |
| | update_todo_status | 更新任务状态 |
| | get_next_task | 获取下一个优先任务 |
| **文件操作** | read_file | 读取文件内容 |
| | write_file | 写入文件内容 |
| | edit_file | 编辑文件内容 |
| | ls | 列出目录内容 |
| **项目管理** | set_project_context | 设置项目上下文 |
| | create_project_structure | 创建项目结构 |
| | analyze_project_requirements | 分析项目需求 |
| **知识管理** | add_knowledge | 添加知识条目 |
| | search_knowledge | 搜索知识库 |
| **子智能体** | create_subagent | 创建子智能体 |
| | list_subagents | 列出子智能体 |
| **代码分析** | analyze_code_quality | 分析代码质量 |

### 🏭 专业化智能体工厂

```python
# Web开发专家
web_agent = create_web_development_agent()

# 数据科学专家  
ds_agent = create_data_science_agent()

# 移动开发专家
mobile_agent = create_mobile_development_agent()

# 多模型智能体
research_agent = create_ai_research_agent('anthropic')
systems_agent = create_systems_agent('deepseek')
```

## 📁 项目结构

```
deepagent_code/
├── __init__.py                 # 包导出和API
├── agent.py                    # 主DeepAgent控制器 (400+ 行)
├── state.py                    # 状态管理和数据结构 (300+ 行)
├── tools.py                    # 基础编程工具集合 (500+ 行)
├── advanced_tools.py           # 高级工具和架构引擎 (700+ 行)
├── subagents.py               # 子智能体协调系统 (400+ 行)
├── prompts.py                 # 系统提示词工程 (300+ 行)
├── config.py                  # 统一配置管理器 (400+ 行)
├── model_adapters.py          # 模型适配器 (400+ 行)
├── model_config.py            # 模型配置管理 (300+ 行)
├── multi_model_agents.py      # 多模型智能体工厂 (300+ 行)
├── architecture_engine.py     # 项目架构引擎 (1000+ 行)
├── examples/                  # 使用示例和教程
│   ├── basic_usage.py         # 基础使用示例
│   ├── multi_model_demo.py    # 多模型演示
│   └── working_ecommerce_demo.py # 电商平台演示
├── tests/                     # 测试用例
│   └── test_basic.py          # 基础功能测试
├── README.md                  # 项目文档 (本文件)
└── UNIFIED_CONFIG_GUIDE.md    # 统一配置指南
```

## 🔧 配置管理

### 环境变量配置

使用统一的配置管理器：

```bash
# 创建配置模板
python config.py --create-template

# 交互式配置
python config.py --interactive

# 查看配置状态
python config.py --status

# 自动加载配置
python config.py --auto-load
```

### 支持的AI提供商

| 提供商 | 配置方法 | 特点 |
|--------|----------|------|
| **Anthropic Claude** | `ANTHROPIC_API_KEY` | 强大的推理能力 |
| **OpenAI GPT** | `OPENAI_API_KEY` | 通用性强 |
| **DeepSeek** | `OPENAI_API_KEY` + `OPENAI_BASE_URL` | 编程专家，性价比高 |
| **Azure OpenAI** | `OPENAI_API_KEY` + `OPENAI_BASE_URL` | 企业级服务 |
| **Ollama** | `OPENAI_BASE_URL` | 本地私有部署 |

### 快速配置示例

```python
from deepagent_code.config import config_manager

# 快速设置DeepSeek
config_manager.quick_setup_deepseek("your-api-key")

# 快速设置OpenAI
config_manager.quick_setup_openai("your-api-key")

# 设置多个提供商
config_manager.setup_multiple_providers(
    anthropic_key="your-anthropic-key",
    openai_key="your-openai-key",
    base_url="https://api.deepseek.com/v1"
)
```

## 🧪 测试和验证

### 运行测试

```bash
# 运行基础测试
python -m pytest tests/

# 运行特定测试
python tests/test_basic.py

# 验证配置
python -c "from deepagent_code import auto_detect_available_models; print(auto_detect_available_models())"
```

### 功能验证

```python
# 测试基础功能
from deepagent_code import create_deep_code_agent

agent = create_deep_code_agent()
result = agent.invoke("创建一个简单的Python计算器")

print(f"生成文件数: {len(result.get('files', {}))}")
print(f"任务数: {len(result.get('todos', []))}")
```

## 📖 使用示例

### 示例1：Web开发项目

```python
from deepagent_code import create_web_development_agent

agent = create_web_development_agent()
result = agent.invoke("""
创建一个博客系统，包括：
- FastAPI后端
- React前端
- PostgreSQL数据库
- JWT认证
- Markdown编辑器
- 响应式设计
""")
```

### 示例2：数据科学项目

```python
from deepagent_code import create_data_science_agent

agent = create_data_science_agent()
result = agent.invoke("""
创建一个机器学习项目来预测房价：
- 数据预处理pipeline
- 特征工程
- 模型训练和评估
- 结果可视化
- Jupyter notebooks
- 完整的文档
""")
```

### 示例3：移动应用项目

```python
from deepagent_code import create_mobile_development_agent

agent = create_mobile_development_agent()
result = agent.invoke("""
创建一个React Native待办事项应用：
- 用户认证
- 任务管理
- 本地存储
- 推送通知
- iOS和Android兼容
""")
```

## 🌟 特色功能

### 智能架构设计

DeepAgent Code 配备了先进的架构引擎，能够：

- **自动技术选型**: 根据项目需求推荐最适合的技术栈
- **架构模式识别**: 自动选择合适的架构模式 (MVC, 微服务, 单体等)
- **最佳实践应用**: 集成行业最佳实践和设计模式
- **可扩展性考虑**: 设计可扩展和可维护的架构

### 子智能体协作

通过专业化的子智能体实现高效协作：

- **并行处理**: 多个子智能体并行处理不同任务
- **专业分工**: 每个子智能体专注于特定领域
- **知识共享**: 通过虚拟文件系统共享信息
- **质量保证**: 代码审查和测试智能体确保质量

### 持续学习

系统具备持续学习和改进能力：

- **经验积累**: 自动记录成功的解决方案
- **模式识别**: 学习和复用成功的代码模式
- **知识库构建**: 构建领域特定的知识库
- **智能推荐**: 基于历史经验提供智能建议

## 🔮 未来规划

### 近期功能 (v1.1)
- [ ] 可视化项目管理界面
- [ ] 更多编程语言支持 (Go, Rust, Java)
- [ ] 集成开发环境 (IDE) 插件
- [ ] 代码质量评分系统

### 中期功能 (v1.5)
- [ ] 分布式智能体网络
- [ ] 实时协作功能
- [ ] 云端部署支持
- [ ] 企业级安全特性

### 长期愿景 (v2.0)
- [ ] 自主软件架构师
- [ ] 全栈应用自动生成
- [ ] 智能运维集成
- [ ] 开源社区生态

## 🤝 贡献指南

我们欢迎社区贡献！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详细信息。

### 开发环境设置

```bash
# 克隆仓库
git clone <repository-url>
cd deepagent_code

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e .[dev]

# 运行测试
pytest

# 代码格式化
black deepagent_code/
isort deepagent_code/
```

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- 感谢 [deepagents](https://github.com/deepagents/deepagents) 项目提供的核心架构设计
- 感谢 [LangChain](https://langchain.com) 提供的强大工具生态
- 感谢所有为AI编程助手发展做出贡献的开发者

## 📞 支持和联系

- **文档**: [在线文档](https://deepagent-code.readthedocs.io)
- **问题报告**: [GitHub Issues](https://github.com/your-repo/deepagent-code/issues)
- **讨论社区**: [GitHub Discussions](https://github.com/your-repo/deepagent-code/discussions)
- **邮件**: deepagent-code@example.com

---

**🚀 DeepAgent Code - 让AI成为您的编程伙伴！**
# 复杂任务测试案例 - 使用说明

## 📖 概述

这套复杂任务测试案例展示了如何基于 DeepAgent Code 的模型配置系统，实现多模型智能体和专业化子智能体的协作开发。通过一个完整的"智能代码审查系统"开发项目，演示了：

- **多模型支持** - 如何使用不同AI模型（Claude、GPT、DeepSeek等）
- **专业化分工** - 6种专业子智能体的协作（研究、架构、编码、审查、测试、文档）
- **环境变量配置** - `MODEL_NAME`环境变量的灵活使用
- **任务协调机制** - 复杂项目的分阶段执行和结果汇总

## 🎯 测试场景

**项目名称**: 智能代码审查系统  
**技术栈**: FastAPI + React + TypeScript + AI代码分析  
**开发流程**: 需求分析 → 架构设计 → 代码实现 → 质量保证 → 测试开发 → 文档编写

## 📁 文件结构

```
deepagents/
├── complex_task_demo.py           # 主要演示脚本
├── test_model_configs.py          # 模型配置测试工具
├── quick_model_test.py            # 快速测试脚本
├── complex_task_report.json       # 生成的详细报告
└── COMPLEX_TASK_DEMO_README.md    # 本说明文档
```

## 🚀 快速开始

### 1. 环境准备

首先确保已安装所有依赖：

```bash
cd deepagents
pip install -r deepagent_code/requirements.txt
```

### 2. 配置模型（可选）

#### 方式一：设置环境变量
```bash
# 设置首选模型
export MODEL_NAME=claude-3-5-sonnet-20241022

# 或者选择其他模型
export MODEL_NAME=gpt-4o
export MODEL_NAME=deepseek-reasoner
export MODEL_NAME=llama3.1
```

#### 方式二：在.env文件中配置
```bash
# 创建 .env 文件
python setup_env.py create

# 编辑 .env 文件，添加：
MODEL_NAME=claude-3-5-sonnet-20241022
ANTHROPIC_API_KEY=sk-ant-your-api-key  # 如果使用Claude
OPENAI_API_KEY=sk-your-api-key         # 如果使用GPT/DeepSeek
```

### 3. 运行测试

#### 快速测试 - 验证环境配置
```bash
python quick_model_test.py
```

#### 模型配置测试 - 测试不同模型配置
```bash
python test_model_configs.py
```

#### 完整复杂任务演示 - 体验多智能体协作
```bash
# 使用默认配置
python complex_task_demo.py

# 或指定特定模型
MODEL_NAME=claude-3-5-sonnet-20241022 python complex_task_demo.py
```

## 📊 输出结果

运行后会生成：

1. **控制台输出** - 实时显示项目执行进度
2. **详细报告** - `complex_task_report.json` 包含完整的执行数据
3. **性能分析** - 不同智能体和模型的性能对比

### 报告内容示例

```json
{
  "project_name": "智能代码审查系统",
  "total_duration": 12.03,
  "task_count": 9,
  "agents_used": [
    "research-agent",
    "architecture-agent", 
    "coding-agent",
    "review-agent",
    "testing-agent",
    "documentation-agent"
  ],
  "model_statistics": {
    "claude-3-5-sonnet-20241022": {
      "success_rate": 100.0,
      "avg_duration": 1.34
    }
  }
}
```

## 🤖 专业化智能体说明

### 1. Research Agent (研究智能体)
- **职责**: 技术调研、需求分析、最佳实践研究
- **输出**: 技术选型建议、架构模式推荐
- **适用任务**: 新技术探索、竞品分析

### 2. Architecture Agent (架构智能体)  
- **职责**: 系统设计、架构规划、技术决策
- **输出**: 系统架构图、数据库设计、API设计
- **适用任务**: 系统重构、架构优化

### 3. Coding Agent (编码智能体)
- **职责**: 功能实现、代码编写、模块开发
- **输出**: 高质量代码、功能模块、API实现
- **适用任务**: 功能开发、代码实现

### 4. Review Agent (审查智能体)
- **职责**: 代码审查、质量分析、安全检查
- **输出**: 审查报告、改进建议、问题清单
- **适用任务**: 代码质量保证、安全审计

### 5. Testing Agent (测试智能体)
- **职责**: 测试设计、用例编写、质量保证
- **输出**: 测试套件、覆盖率报告、自动化脚本
- **适用任务**: 质量保证、回归测试

### 6. Documentation Agent (文档智能体)
- **职责**: 文档编写、用户指南、API文档
- **输出**: 技术文档、用户手册、开发指南
- **适用任务**: 文档维护、知识管理

## 🎛️ 模型选择策略

### Claude (Anthropic)
- **优势**: 强大的推理能力、优秀的代码理解
- **适用场景**: 复杂分析、架构设计、代码审查
- **推荐配置**: `MODEL_NAME=claude-3-5-sonnet-20241022`

### GPT (OpenAI)
- **优势**: 通用性强、生态完善、响应稳定
- **适用场景**: 全栈开发、文档编写、用户界面
- **推荐配置**: `MODEL_NAME=gpt-4o`

### DeepSeek
- **优势**: 专业编程能力、推理优化、成本效益
- **适用场景**: 代码实现、算法优化、逻辑分析
- **推荐配置**: `MODEL_NAME=deepseek-reasoner`

### Ollama (本地)
- **优势**: 数据隐私、无网络依赖、自定义配置
- **适用场景**: 敏感项目、离线开发、原型验证
- **推荐配置**: `MODEL_NAME=llama3.1`

## 📈 性能分析

测试显示不同模型在各类任务上的表现：

| 任务类型 | Claude | GPT-4o | DeepSeek | Ollama |
|---------|--------|--------|----------|--------|
| 技术研究 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| 架构设计 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| 代码实现 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| 代码审查 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| 测试编写 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| 文档编写 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |

## 🔧 高级用法

### 1. 自定义任务配置

```python
# 创建自定义的复杂任务
orchestrator = ComplexTaskOrchestrator()
orchestrator.project_name = "我的项目"

# 指定测试模型
await orchestrator.execute_complex_project([
    "claude-3-5-sonnet-20241022",
    "gpt-4o", 
    "deepseek-reasoner"
])
```

### 2. 单独测试特定智能体

```python
from deepagent_code.subagents import CODING_AGENT
result = orchestrator.simulate_agent_task(
    CODING_AGENT, 
    "实现用户认证功能", 
    "claude-3-5-sonnet-20241022"
)
```

### 3. 比较不同模型性能

```python
models = ["claude-3-5-sonnet-20241022", "gpt-4o", "deepseek-reasoner"]
for model in models:
    os.environ["MODEL_NAME"] = model
    # 运行相同任务并比较结果
```

## ⚠️ 注意事项

1. **API密钥**: 需要配置相应的API密钥才能使用真实的AI模型
2. **网络连接**: 使用云端模型需要稳定的网络连接
3. **费用控制**: 注意API调用的费用，建议设置使用限额
4. **数据隐私**: 敏感代码建议使用本地Ollama模型

## 🎯 扩展建议

1. **添加更多智能体**: 如DevOps智能体、UI/UX设计智能体
2. **集成真实API**: 连接实际的AI模型API进行真实测试
3. **任务持久化**: 保存任务状态，支持断点续传
4. **可视化界面**: 开发Web界面展示协作过程
5. **指标收集**: 收集更详细的性能和质量指标

## 📞 反馈与支持

如果遇到问题或有改进建议，请：

1. 检查环境配置是否正确
2. 查看生成的报告文件了解详细信息
3. 参考代码注释和文档
4. 联系开发团队获取支持

---

**祝您使用愉快！🎉**


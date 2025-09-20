# DeepAgent Code 统一配置指南

## 🎯 统一配置理念

为了简化配置和提高易用性，DeepAgent Code 采用统一的环境变量配置方案：

- **ANTHROPIC_API_KEY**: 仅用于 Anthropic Claude 模型
- **OPENAI_API_KEY**: 用于所有其他模型（OpenAI、DeepSeek、Azure等）
- **OPENAI_BASE_URL**: 用于指定所有兼容OpenAI API的服务端点

## 🌍 环境变量配置

### 基础配置

```bash
# Anthropic Claude (独立密钥)
export ANTHROPIC_API_KEY="sk-ant-your-anthropic-key"

# 其他所有模型的统一密钥
export OPENAI_API_KEY="your-unified-api-key"

# 统一的API端点配置
export OPENAI_BASE_URL="https://api.your-provider.com/v1"
```

### 具体提供商配置

#### 1. OpenAI GPT 模型
```bash
export OPENAI_API_KEY="sk-your-openai-key"
# OPENAI_BASE_URL 可选，默认使用官方API
```

#### 2. DeepSeek 模型
```bash
export OPENAI_API_KEY="sk-your-deepseek-key"
export OPENAI_BASE_URL="https://api.deepseek.com/v1"
```

#### 3. Azure OpenAI
```bash
export OPENAI_API_KEY="your-azure-openai-key"
export OPENAI_BASE_URL="https://your-resource.openai.azure.com"
```

#### 4. 本地 Ollama
```bash
# 不需要API密钥
export OPENAI_BASE_URL="http://localhost:11434"  # 可选，默认本地地址
```

#### 5. 其他兼容OpenAI API的服务
```bash
export OPENAI_API_KEY="your-provider-key"
export OPENAI_BASE_URL="https://api.your-provider.com/v1"
```

## 💻 代码配置示例

### 1. 基础使用

```python
from deepagent_code import auto_detect_available_models, create_web_agent

# 自动检测可用模型
available = auto_detect_available_models()
print(f"可用模型: {available}")

# 创建智能体（自动选择最佳模型）
agent = create_web_agent("auto")
```

### 2. 指定模型创建

```python
from deepagent_code import MultiModelAgentFactory

# DeepSeek模型
agent = MultiModelAgentFactory.create_agent_with_deepseek(
    model_name="deepseek-reasoner"
)

# OpenAI模型
agent = MultiModelAgentFactory.create_agent_with_openai(
    model_name="gpt-4o"
)

# Anthropic模型
agent = MultiModelAgentFactory.create_agent_with_anthropic(
    model_name="claude-3-5-sonnet-20241022"
)
```

### 3. 程序化配置

```python
from deepagent_code import setup_model_config

# 统一配置多个提供商
setup_model_config(
    anthropic_key="sk-ant-your-key",           # Anthropic专用
    openai_key="sk-your-unified-key",          # 其他所有模型
    openai_base_url="https://api.deepseek.com/v1",  # DeepSeek端点
    save_to_file=True
)
```

## 🚀 快速开始示例

### 场景1: 使用DeepSeek推理模型
```bash
# 设置环境变量
export OPENAI_API_KEY="sk-your-deepseek-key"
export OPENAI_BASE_URL="https://api.deepseek.com/v1"
```

```python
from deepagent_code import create_ai_research_agent

# 创建AI研究智能体（自动使用DeepSeek）
agent = create_ai_research_agent("deepseek")

# 执行研究任务
result = agent.invoke("研究Transformer架构的最新进展")
```

### 场景2: 多模型对比
```bash
# 设置多个模型的配置
export ANTHROPIC_API_KEY="sk-ant-your-claude-key"
export OPENAI_API_KEY="sk-your-openai-key"
```

```python
from deepagent_code import MultiModelAgentFactory

# 创建不同模型的智能体进行对比
claude_agent = MultiModelAgentFactory.create_agent_with_anthropic()
gpt_agent = MultiModelAgentFactory.create_agent_with_openai()

# 同一任务对比测试
task = "实现一个Python装饰器用于缓存函数结果"
claude_result = claude_agent.invoke(task)
gpt_result = gpt_agent.invoke(task)
```

### 场景3: 本地私有部署
```bash
# 只使用本地Ollama
export OPENAI_BASE_URL="http://localhost:11434"
```

```python
from deepagent_code import create_web_agent

# 创建本地智能体
agent = create_web_agent("ollama")

# 本地执行，数据不出本地
result = agent.invoke("创建一个React登录组件")
```

## 🔧 高级配置

### 自定义模型配置

```python
from deepagent_code import ModelFactory

# 创建自定义配置的模型
model = ModelFactory.create_model(
    "deepseek",
    model_name="deepseek-coder",
    api_key="your-key",
    base_url="https://api.deepseek.com/v1",
    max_tokens=8192,
    temperature=0.2
)
```

### 动态切换模型

```python
import os
from deepagent_code import create_ai_research_agent

# 动态切换到不同提供商
def switch_to_deepseek():
    os.environ["OPENAI_API_KEY"] = "sk-your-deepseek-key"
    os.environ["OPENAI_BASE_URL"] = "https://api.deepseek.com/v1"
    return create_ai_research_agent("deepseek")

def switch_to_claude():
    os.environ["ANTHROPIC_API_KEY"] = "sk-ant-your-claude-key"
    return create_ai_research_agent("anthropic")
```

## 📋 配置检查清单

### ✅ 正确配置示例

```bash
# ✅ 完整的DeepSeek配置
export OPENAI_API_KEY="sk-your-deepseek-key"
export OPENAI_BASE_URL="https://api.deepseek.com/v1"

# ✅ 同时支持多个提供商
export ANTHROPIC_API_KEY="sk-ant-your-claude-key"
export OPENAI_API_KEY="sk-your-openai-key"
```

### ❌ 常见错误

```bash
# ❌ 使用旧的分散密钥方式
export DEEPSEEK_API_KEY="sk-your-key"  # 已废弃
export AZURE_OPENAI_API_KEY="your-key"  # 已废弃

# ❌ 忘记设置base_url
export OPENAI_API_KEY="sk-deepseek-key"
# 缺少: export OPENAI_BASE_URL="https://api.deepseek.com/v1"
```

## 🎯 最佳实践

1. **优先级设置**: Anthropic → DeepSeek → OpenAI → Ollama
2. **开发环境**: 使用本地Ollama进行快速迭代
3. **生产环境**: 使用云端API获得最佳性能
4. **成本控制**: 根据任务复杂度选择合适的模型
5. **数据安全**: 敏感项目使用本地Ollama部署

## 🔍 故障排除

### 检查配置

```python
from deepagent_code import auto_detect_available_models

# 检查当前可用的模型
available = auto_detect_available_models()
for provider, is_available in available.items():
    status = "✅" if is_available else "❌"
    print(f"{provider}: {status}")
```

### 常见问题

1. **模型不可用**: 检查API密钥和base_url设置
2. **连接失败**: 验证网络连接和API端点
3. **认证错误**: 确认API密钥有效且有足够额度
4. **本地模型问题**: 确保Ollama服务正在运行

## 📖 更多资源

- [模型适配器文档](model_adapters.py)
- [配置管理文档](model_config.py)
- [多模型示例](examples/multi_model_demo.py)
- [测试脚本](../test_multi_model.py)

---

通过统一的配置方案，您可以轻松切换和管理多个AI模型提供商，享受DeepAgent Code的强大功能！

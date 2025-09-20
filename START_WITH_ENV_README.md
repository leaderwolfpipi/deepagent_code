# start_with_env 功能说明

## 📋 概述

`start_with_env` 是一个新创建的便捷启动函数，用于自动加载环境变量并启动 DeepAgent 系统。这个功能简化了 DeepAgent 的启动流程，提供了一键式的环境配置和服务启动。

## 🚀 主要功能

### start_with_env()
- **自动环境检测**: 自动加载 `.env` 文件中的环境变量
- **智能配置向导**: 如果没有配置，提供交互式配置选项
- **模型可用性测试**: 检测各个 AI 提供商的连接状态
- **最佳模型选择**: 自动选择最优可用的 AI 模型
- **服务验证**: 创建测试智能体实例确保正常工作

### quick_start()
- 包含 `start_with_env()` 的所有功能
- **启动方式选择**: 提供 CLI、Web API、集成模式选择
- **一键启动**: 可直接启动命令行界面或 Web API 服务

## 💡 使用方法

### 命令行使用

```bash
# 直接启动 DeepAgent
python setup_env.py start

# 快速启动（包含启动方式选择）
python setup_env.py quick

# 交互式菜单（选择选项 6 或 7）
python setup_env.py
```

### Python 代码中使用

```python
from setup_env import start_with_env, quick_start

# 启动 DeepAgent
success = start_with_env()
if success:
    print("DeepAgent 启动成功!")

# 或使用快速启动
quick_start()
```

## 🔄 工作流程

1. **环境变量加载**
   - 尝试加载 `.env` 文件
   - 如果不存在，提供配置选项（交互式配置/创建模板/跳过）

2. **配置验证**
   - 检查 `ANTHROPIC_API_KEY`
   - 检查 `OPENAI_API_KEY` 和 `OPENAI_BASE_URL`
   - 显示已配置的 API 密钥状态

3. **模型可用性测试**
   - 测试 Anthropic、OpenAI、DeepSeek 等提供商
   - 显示每个提供商的连接状态

4. **DeepAgent 启动**
   - 导入 deepagent_code 模块
   - 验证配置管理器
   - 自动选择最佳可用模型
   - 创建测试智能体实例

5. **启动完成**
   - 提供使用示例代码
   - 返回启动状态（成功/失败）

## 🎯 启动方式选择 (quick_start)

### 1. 命令行界面 (CLI)
```bash
python deepagent_cli.py
```

### 2. Web API 服务
```bash
python start_web_api.py
```

### 3. 集成模式
```python
from deepagent_code import create_ai_research_agent
agent = create_ai_research_agent('auto')
response = agent.invoke({'question': '你好，请介绍一下你的功能'})
print(response)
```

## ⚡ 错误处理

- **无环境变量**: 自动提供配置向导
- **API 密钥无效**: 显示具体错误信息和建议
- **模块导入失败**: 提示安装依赖包
- **配置验证失败**: 提供详细的错误诊断

## 📊 支持的 AI 提供商

- **Anthropic Claude**: 独立配置 (`ANTHROPIC_API_KEY`)
- **OpenAI GPT**: 标准 OpenAI API
- **DeepSeek**: 高性价比推理模型
- **本地 Ollama**: 无需 API 密钥
- **其他提供商**: 通过 `OPENAI_BASE_URL` 配置

## 🔧 环境变量配置

```env
# Anthropic Claude
ANTHROPIC_API_KEY=sk-ant-your-api-key

# OpenAI 或兼容提供商
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://api.your-provider.com/v1

# 可选配置
MODEL_NAME=claude-3-5-sonnet-20241022
LOG_LEVEL=INFO
```

## 📝 示例输出

```
🚀 启动 DeepAgent...
============================================================

🔍 加载环境变量配置...
✅ 已加载: ANTHROPIC_API_KEY

🔍 验证环境配置...
✅ Anthropic Claude: sk-ant-1234...abcd

🧪 检测可用模型...
📊 检测结果: 1/4 个提供商可用
  ✅ anthropic
  ❌ openai
  ❌ deepseek
  ❌ ollama

🎯 启动DeepAgent核心服务...
✅ DeepAgent配置验证成功
🤖 使用模型: anthropic
✅ DeepAgent启动成功!

🎉 系统就绪，可以开始使用DeepAgent

💡 快速开始:
# Python代码示例
from deepagent_code import create_ai_research_agent
agent = create_ai_research_agent('anthropic')
response = agent.invoke({'question': '你好，请介绍一下你的功能'})
print(response)
```

## 🛠️ 故障排除

### 常见问题

1. **"未找到有效的环境变量配置"**
   - 运行 `python setup_env.py setup` 进行配置
   - 或手动创建 `.env` 文件

2. **"未检测到可用的AI模型"**
   - 检查 API 密钥是否正确
   - 验证网络连接
   - 确认 API 密钥有足够额度

3. **"导入DeepAgent模块失败"**
   - 安装依赖: `pip install -r deepagent_code/requirements.txt`
   - 检查 Python 路径配置

### 调试命令

```bash
# 检查当前配置
python setup_env.py check

# 测试模型可用性
python setup_env.py test

# 重新配置
python setup_env.py setup
```

## 🎉 总结

`start_with_env` 功能提供了一个统一、智能的 DeepAgent 启动解决方案，大大简化了用户的使用体验。无论是初次使用还是日常启动，都能提供流畅的操作流程。


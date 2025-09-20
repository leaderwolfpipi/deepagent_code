# DeepAgent CLI - 类似Claude Code的命令行交互工具

🚀 **DeepAgent CLI** 是一个基于deepagent_code框架实现的强大AI编程助手命令行工具，提供类似Claude Code的交互体验。

## ✨ 核心特性

### 🎯 Claude Code风格的交互体验
- **智能对话**: 自然语言与AI助手对话
- **多行输入**: 支持复杂代码和长文本输入
- **语法高亮**: 代码显示和文件查看支持语法高亮
- **命令历史**: 自动保存和加载命令历史
- **会话管理**: 保存和恢复对话会话

### 🛠️ 强大的编程功能
- **项目管理**: 初始化项目、管理项目结构
- **文件操作**: 读取、编辑、创建文件
- **代码生成**: AI驱动的代码自动生成
- **任务规划**: 智能任务分解和管理
- **知识积累**: 自动学习和知识库管理

### 🔧 专业工具集成
- **多模型支持**: Anthropic Claude、OpenAI GPT、DeepSeek等
- **子智能体**: 专业化AI助手协作
- **配置管理**: 简单的环境和API配置
- **错误处理**: 完善的错误处理和用户提示

## 🚀 快速开始

### 1. 安装和配置

```bash
# 运行安装脚本
python3 install_deepagent_cli.py

# 配置API密钥
./deepagent configure

# 测试配置
./deepagent test
```

### 2. 启动CLI

```bash
# 启动交互模式
./deepagent

# 或者查看帮助
./deepagent help
```

### 3. 基本使用

```
DeepAgent> 你好，请帮我创建一个Python Web项目

DeepAgent> /project init my_web_app

DeepAgent> /files list

DeepAgent> /help
```

## 📋 命令参考

### 基础命令
| 命令 | 描述 |
|------|------|
| `/help` | 显示帮助信息 |
| `/quit`, `/exit`, `/q` | 退出程序 |
| `/clear` | 清屏 |
| `/status` | 显示当前状态 |
| `/reset` | 重置会话 |

### 项目管理
| 命令 | 描述 |
|------|------|
| `/project init <name>` | 初始化新项目 |
| `/project info` | 显示项目信息 |
| `/project list` | 列出工作区文件 |

### 文件操作
| 命令 | 描述 |
|------|------|
| `/files list` | 列出工作区文件 |
| `/files show <path>` | 显示文件内容 |
| `/files edit <path>` | 编辑文件 |

### 配置管理
| 命令 | 描述 |
|------|------|
| `/config show` | 显示当前配置 |
| `/config set <key> <value>` | 设置配置项 |

### 会话管理
| 命令 | 描述 |
|------|------|
| `/save <name>` | 保存当前会话 |
| `/load <name>` | 加载保存的会话 |
| `/history` | 显示对话历史 |

## 🎨 使用示例

### 示例1：创建Web项目

```
DeepAgent> /project init blog_system

DeepAgent> 请帮我创建一个博客系统，包含用户认证、文章管理和评论功能

🤖 正在思考...

🤖 DeepAgent:
我来帮您创建一个完整的博客系统！让我为您规划和实现：

## 项目结构设计
...

📋 任务进度: 5/15 完成
📁 工作区已更新: 23 个文件
```

### 示例2：代码分析和优化

```
DeepAgent> /files show app.py

DeepAgent> 请分析这段代码的性能问题并提供优化建议

🤖 DeepAgent:
我分析了您的代码，发现以下性能问题：

1. **数据库查询优化**
   - 当前使用了N+1查询
   - 建议使用join或预加载

2. **缓存机制**
   - 可以添加Redis缓存
   - 减少重复计算
...
```

### 示例3：多行输入

```
DeepAgent> 请帮我实现一个函数：\
  继续输入:  def calculate_fibonacci(n):
  继续输入:      """计算斐波那契数列的第n项"""
  继续输入:      # 请使用动态规划实现
  继续输入:  

🤖 DeepAgent:
我来为您实现一个高效的斐波那契函数：

```python
def calculate_fibonacci(n):
    """
    计算斐波那契数列的第n项
    使用动态规划实现，时间复杂度O(n)，空间复杂度O(1)
    """
...
```

## 🔧 高级功能

### 智能项目生成

DeepAgent CLI 集成了deepagent_code的强大项目生成能力：

- **架构设计**: 自动选择合适的技术栈和架构模式
- **代码生成**: 生成高质量、可运行的代码
- **最佳实践**: 遵循行业标准和最佳实践
- **文档生成**: 自动生成项目文档和API文档

### 子智能体协作

支持专业化子智能体协作：

- **研究智能体**: 技术调研和分析
- **编码智能体**: 代码实现
- **审查智能体**: 代码质量检查
- **测试智能体**: 测试用例生成
- **文档智能体**: 文档编写

### 会话持久化

- **自动保存**: 对话状态自动保存
- **多会话管理**: 支持多个项目会话
- **状态恢复**: 完整恢复工作环境
- **知识积累**: 学习记录和经验积累

## 🎯 配置选项

### API配置

支持多种AI服务提供商：

```bash
# Anthropic Claude (推荐)
./deepagent configure
# 选择 1

# OpenAI GPT
./deepagent configure  
# 选择 2

# DeepSeek (高性价比)
./deepagent configure
# 选择 3
```

### 环境变量

也可以手动设置环境变量：

```bash
# Anthropic
export ANTHROPIC_API_KEY="your-api-key"

# OpenAI
export OPENAI_API_KEY="your-api-key"

# DeepSeek
export OPENAI_API_KEY="your-deepseek-key"
export OPENAI_BASE_URL="https://api.deepseek.com/v1"
```

## 📁 文件结构

```
deepagent_cli/
├── deepagent                    # 主入口脚本
├── deepagent_cli.py            # CLI核心实现
├── deepagent_configure.py      # 配置工具
├── install_deepagent_cli.py    # 安装脚本
└── deepagent_code/             # DeepAgent Code框架
    ├── agent.py                # 智能体核心
    ├── tools.py                # 工具集合
    ├── state.py                # 状态管理
    └── ...
```

## 🔍 故障排除

### 常见问题

**Q: 启动时显示"DeepAgent Code未正确安装"**
```bash
# 检查依赖
pip install langchain-anthropic langchain-openai langgraph pydantic

# 重新安装
python3 install_deepagent_cli.py
```

**Q: API调用失败**
```bash
# 检查配置
./deepagent test

# 重新配置
./deepagent configure
```

**Q: 导入错误**
```bash
# 检查Python版本 (需要3.8+)
python3 --version

# 检查PATH设置
export PATH="$HOME/.local/bin:$PATH"
```

### 调试模式

如果遇到问题，可以查看详细错误信息：

```bash
# 直接运行Python脚本查看详细错误
python3 deepagent_cli.py
```

## 🚀 性能特性

- **快速响应**: 优化的API调用和缓存机制
- **内存高效**: 智能状态管理，避免内存泄漏
- **并发处理**: 支持子智能体并行工作
- **流式输出**: 支持实时响应显示

## 🎯 使用技巧

1. **多行输入**: 在行末添加 `\` 可以继续输入
2. **命令补全**: 使用Tab键补全命令
3. **历史查看**: 使用上下箭头浏览历史命令
4. **快速退出**: Ctrl+C 快速中断，`/quit` 优雅退出
5. **会话保存**: 重要项目记得使用 `/save` 保存
6. **配置管理**: 使用 `/config` 管理个人偏好

## 📚 扩展阅读

- [DeepAgent Code框架文档](deepagent_code/README.md)
- [工具开发指南](deepagent_code/tools.py)
- [子智能体系统](deepagent_code/subagents.py)
- [Web API接口](deepagent_code/web_api.py)

---

**DeepAgent CLI** - 让AI成为您的编程伙伴！🤖✨


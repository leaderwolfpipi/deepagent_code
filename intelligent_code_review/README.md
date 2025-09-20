# 智能代码审查系统

基于DeepAgent Code框架开发的智能代码质量分析平台，支持多种AI模型。

## 🎯 项目特性

- **多模型支持**: 支持Claude、GPT、DeepSeek等多种AI模型
- **智能分析**: 基于AST解析和AI模型的深度代码分析  
- **实时审查**: 即时代码质量评估和改进建议
- **Web界面**: 现代化的React前端界面
- **API服务**: RESTful API支持多种编程语言

## 🏗️ 技术栈

### 后端 (FastAPI)
- Python 3.8+
- FastAPI 框架
- SQLAlchemy ORM
- JWT 认证
- AST 代码解析

### 前端 (React)
- React 18
- TypeScript
- Ant Design
- Axios

## 🚀 快速开始

### 1. 环境配置

```bash
# 设置AI模型 (必需)
export MODEL_NAME=claude-3-5-sonnet-20241022

# 设置API密钥
export ANTHROPIC_API_KEY=your-api-key  # 如果使用Claude
export OPENAI_API_KEY=your-api-key     # 如果使用GPT/DeepSeek
```

### 2. 启动后端服务

```bash
cd backend
pip install -r requirements.txt
python main.py
```

服务将在 http://localhost:8000 启动

### 3. 启动前端服务

```bash
cd frontend
npm install
npm start
```

前端将在 http://localhost:3000 启动

## 🤖 支持的AI模型

| 模型 | 特长 | 推荐场景 |
|------|------|----------|
| Claude Sonnet | 深度分析、架构设计 | 代码审查、重构建议 |
| GPT-4o | 通用性强、文档完善 | 全栈开发、用户界面 |
| DeepSeek Reasoner | 逻辑推理、算法优化 | 性能分析、算法实现 |
| DeepSeek Coder | 代码生成、bug修复 | 代码实现、问题修复 |

## 📡 API 接口

### 认证
- `POST /api/auth/login` - 用户登录
- `POST /api/auth/register` - 用户注册  
- `GET /api/auth/me` - 获取用户信息

### 代码审查
- `POST /api/reviews/analyze` - 分析代码
- `POST /api/reviews/upload` - 上传文件分析
- `GET /api/reviews/history` - 获取审查历史

## 🔧 配置说明

### MODEL_NAME 环境变量

设置此变量来指定使用的AI模型：

```bash
# Anthropic Claude
export MODEL_NAME=claude-3-5-sonnet-20241022

# OpenAI GPT  
export MODEL_NAME=gpt-4o

# DeepSeek
export MODEL_NAME=deepseek-reasoner

# 本地 Ollama
export MODEL_NAME=llama3.1
```

### 分析器配置

不同模型会应用不同的分析策略：

- **Claude**: 关注架构复杂度和可维护性
- **DeepSeek**: 专注性能优化和算法分析  
- **GPT**: 平衡实用性和最佳实践
- **默认**: 基础语法和结构检查

## 📊 使用示例

### 命令行启动
```bash
# 使用Claude模型启动
MODEL_NAME=claude-3-5-sonnet-20241022 python backend/main.py

# 使用DeepSeek模型启动  
MODEL_NAME=deepseek-coder python backend/main.py
```

### API调用示例
```python
import requests

# 分析代码
response = requests.post('http://localhost:8000/api/reviews/analyze', 
    headers={'Authorization': 'Bearer your-token'},
    json={
        'code': 'def hello(): print("Hello World")',
        'language': 'python'
    }
)

result = response.json()
print(f"质量评分: {result['score']}/100")
```

## 🛠️ 开发指南

### 添加新的分析规则

在 `backend/core/analyzer.py` 中扩展分析方法：

```python
def _custom_analysis(self, tree) -> List[Dict[str, Any]]:
    # 添加自定义分析逻辑
    pass
```

### 自定义前端组件

在 `frontend/src/components/` 目录下添加新组件。

## 📈 性能优化

- 使用Redis缓存分析结果
- 异步处理大文件分析
- 前端代码懒加载
- API请求去重和节流

## 🔐 安全考虑

- JWT令牌认证
- 代码内容不持久化存储
- 敏感信息环境变量配置
- CORS跨域请求控制

## 📝 更新日志

### v1.0.0 (2024-08-18)
- 初始版本发布
- 支持Python代码分析
- 多AI模型集成
- Web界面实现

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [DeepAgent Code](https://github.com/deepagents/deepagents) - 多智能体框架
- [FastAPI](https://fastapi.tiangolo.com/) - 现代Python Web框架
- [React](https://reactjs.org/) - 用户界面库
- [Ant Design](https://ant.design/) - React UI组件库

---

**开发团队**: DeepAgent Code Contributors  
**联系方式**: support@deepagent.dev  
**项目主页**: https://github.com/deepagents/intelligent-code-review

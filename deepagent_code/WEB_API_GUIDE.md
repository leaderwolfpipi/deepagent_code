# DeepAgent Code Web API 使用指南

## 🎯 概述

DeepAgent Code Web API 是一个基于 FastAPI 的 Web 服务，提供了与 DeepAgent 智能编程助手交互的完整 Web 接口。通过这个服务，您可以：

- 🤖 与智能编程助手进行对话
- 📁 管理项目文件和代码
- 🏗️ 创建和分析项目架构  
- 💬 实时 WebSocket 通信
- 📊 监控任务执行状态
- 🔧 配置和管理多个 AI 模型

## 🚀 快速开始

### 1. 安装依赖

确保您已经安装了必要的依赖包：

```bash
# 安装 FastAPI 相关依赖
pip install fastapi uvicorn websockets pydantic

# 如果还没有安装 deepagent_code 的依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件或设置环境变量：

```bash
# Anthropic Claude 模型
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key

# 其他模型的统一配置
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://api.your-provider.com/v1

# 例如使用 DeepSeek
# OPENAI_API_KEY=sk-your-deepseek-key  
# OPENAI_BASE_URL=https://api.deepseek.com/v1
```

### 3. 启动服务

```bash
# 使用启动脚本
python start_web_api.py

# 或者直接启动
python -m uvicorn web_api:app --host 0.0.0.0 --port 8000 --reload
```

### 4. 访问服务

- **Web界面**: http://localhost:8000/
- **API文档**: http://localhost:8000/docs  
- **ReDoc文档**: http://localhost:8000/redoc

## 📖 API 文档

### 核心端点

#### 1. 会话管理

```bash
# 创建会话
POST /sessions
{
  "custom_instructions": "你是一个专业的编程助手",
  "enable_subagents": true,
  "model_provider": "auto"
}

# 列出所有会话
GET /sessions

# 获取会话详情
GET /sessions/{session_id}

# 关闭会话
DELETE /sessions/{session_id}
```

#### 2. 智能体交互

```bash
# 发送消息给智能体
POST /agent/invoke
{
  "message": "请帮我创建一个Python Flask项目",
  "session_id": "your-session-id",
  "stream": false
}

# 创建项目
POST /agent/create_project  
{
  "session_id": "your-session-id",
  "project": {
    "name": "my-flask-app",
    "type": "flask",
    "description": "一个简单的Flask应用",
    "requirements": ["用户认证", "数据库集成"]
  }
}

# 代码分析
POST /agent/analyze_code
{
  "session_id": "your-session-id", 
  "analysis_scope": "full",
  "include_suggestions": true
}
```

#### 3. 文件操作

```bash
# 列出文件
GET /files/{session_id}

# 文件操作
POST /files/operation
{
  "session_id": "your-session-id",
  "operation": "read",  // read, write, delete
  "file_path": "src/app.py",
  "content": "文件内容"  // 写入时需要
}
```

#### 4. 系统状态

```bash
# 健康检查
GET /health

# 配置状态
GET /config/status

# 导出会话数据
GET /sessions/{session_id}/export?format=json
```

### WebSocket 实时通信

连接到 WebSocket 端点进行实时交互：

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/your-session-id');

// 发送消息
ws.send(JSON.stringify({
  type: 'agent_message',
  content: '请帮我分析这段代码',
  session_id: 'your-session-id'
}));

// 接收响应
ws.onmessage = function(event) {
  const data = JSON.parse(event.data);
  console.log('收到响应:', data);
};
```

## 🖥️ Web 界面使用

### 主界面功能

1. **连接状态**: 显示当前会话连接状态
2. **聊天区域**: 与 DeepAgent 进行对话
3. **快速操作**: 预设的常用命令按钮
4. **项目文件**: 查看和管理项目文件
5. **任务状态**: 监控当前任务执行情况
6. **API测试**: 测试各种API端点

### 操作流程

1. **创建会话**: 点击"创建会话"按钮
2. **发送消息**: 在输入框中输入需求，点击发送
3. **查看文件**: 在文件列表中点击文件名查看内容
4. **监控任务**: 在任务状态面板查看进度

## 🔧 配置选项

### 会话配置

```python
{
  "custom_instructions": "自定义指令",
  "enable_subagents": true,          # 是否启用子智能体
  "model_provider": "auto",          # 模型提供商: auto, anthropic, openai, deepseek
  "model_name": "claude-3-5-sonnet", # 具体模型名称
  "max_iterations": 50,              # 最大迭代次数
  "temperature": 0.1,                # 模型温度参数
  "max_tokens": 4096                 # 最大令牌数
}
```

### 启动参数

```bash
python start_web_api.py \
  --host 0.0.0.0 \          # 服务器地址
  --port 8000 \             # 端口号
  --reload \                # 开发模式自动重载
  --log-level info \        # 日志级别
  --no-config-check         # 跳过配置检查
```

## 📝 使用示例

### 1. Python 客户端示例

```python
import requests
import json

# API基础URL
BASE_URL = "http://localhost:8000"

# 创建会话
response = requests.post(f"{BASE_URL}/sessions", json={
    "custom_instructions": "你是一个Python专家",
    "enable_subagents": True
})
session_id = response.json()["session_id"]

# 发送消息
response = requests.post(f"{BASE_URL}/agent/invoke", json={
    "message": "请帮我创建一个FastAPI项目",
    "session_id": session_id
})

print("AI回复:", response.json()["response"])

# 查看文件
files_response = requests.get(f"{BASE_URL}/files/{session_id}")
print("项目文件:", files_response.json()["files"])
```

### 2. 前端 JavaScript 示例

```javascript
// 创建会话
async function createSession() {
  const response = await fetch('/sessions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      custom_instructions: "你是一个Web开发专家",
      enable_subagents: true
    })
  });
  
  const data = await response.json();
  return data.session_id;
}

// 发送消息
async function sendMessage(sessionId, message) {
  const response = await fetch('/agent/invoke', {
    method: 'POST', 
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message: message,
      session_id: sessionId,
      stream: false
    })
  });
  
  const data = await response.json();
  return data.response;
}

// 使用示例
(async () => {
  const sessionId = await createSession();
  const response = await sendMessage(sessionId, "请创建一个React项目");
  console.log("AI回复:", response);
})();
```

## 🛠️ 高级功能

### 1. 流式响应

启用流式响应可以实时获取AI的思考过程：

```python
# 启用流式响应
response = requests.post(f"{BASE_URL}/agent/invoke", json={
    "message": "请分析这个复杂的算法",
    "session_id": session_id,
    "stream": True  # 启用流式响应
})

# 结果将通过WebSocket实时推送
```

### 2. 子智能体协作

DeepAgent支持多个专业子智能体协作：

```python
# 创建专门的架构设计智能体
requests.post(f"{BASE_URL}/agent/invoke", json={
    "message": "请创建一个architecture-agent来设计微服务架构",
    "session_id": session_id
})
```

### 3. 项目模板

支持多种项目类型的快速创建：

```python
# 支持的项目类型
project_types = [
    "python", "javascript", "typescript", 
    "react", "vue", "fastapi", "django", 
    "flask", "nodejs"
]

# 创建特定类型的项目
requests.post(f"{BASE_URL}/agent/create_project", json={
    "session_id": session_id,
    "project": {
        "name": "my-microservice",
        "type": "fastapi", 
        "description": "微服务API",
        "requirements": ["数据库集成", "用户认证", "API文档"]
    }
})
```

## 🐛 故障排除

### 常见问题

1. **配置错误**
   ```bash
   # 检查配置状态
   python config.py --status
   
   # 交互式配置
   python config.py --interactive
   ```

2. **依赖缺失**
   ```bash
   # 检查并安装依赖
   python start_web_api.py --help
   ```

3. **端口占用**
   ```bash
   # 使用不同端口
   python start_web_api.py --port 8001
   ```

4. **模型连接失败**
   ```bash
   # 检查API密钥和网络连接
   curl -X GET "http://localhost:8000/config/status"
   ```

### 日志调试

```bash
# 启用详细日志
python start_web_api.py --log-level debug

# 查看实时日志
tail -f logs/deepagent_web_api.log
```

## 📚 扩展开发

### 添加自定义端点

```python
# 在 web_api.py 中添加
@app.post("/custom/my-endpoint")
async def my_custom_endpoint(request: MyCustomRequest):
    # 自定义逻辑
    return {"result": "success"}
```

### 集成第三方服务

```python
# 添加外部API集成
@app.post("/integrations/github")
async def github_integration(session_id: str, repo_url: str):
    # 集成GitHub API
    pass
```

## 🔒 安全考虑

1. **API密钥管理**: 使用环境变量存储敏感信息
2. **CORS配置**: 生产环境中限制允许的域名
3. **速率限制**: 实现API调用频率限制
4. **身份认证**: 添加JWT或API密钥认证

## 📈 性能优化

1. **并发处理**: 使用异步处理提高并发性能
2. **缓存策略**: 实现响应缓存减少重复计算  
3. **连接池**: 优化数据库和外部API连接
4. **负载均衡**: 多实例部署处理高负载

## 🤝 贡献指南

欢迎贡献代码和建议！请遵循以下步骤：

1. Fork 项目仓库
2. 创建功能分支
3. 提交变更
4. 发起 Pull Request

## 📞 支持与反馈

如果您遇到问题或有建议，请：

1. 查看本文档的故障排除部分
2. 在项目仓库中创建 Issue
3. 参与社区讨论

---

通过这个Web API服务，您可以轻松地将DeepAgent的强大编程能力集成到您的工作流程中，享受智能化的编程体验！

# DeepAgent Code Web API

## 🎯 概述

DeepAgent Code Web API 是一个完整的Web服务系统，提供了与DeepAgent智能编程助手交互的RESTful API和WebSocket接口。该系统基于FastAPI构建，具有以下特点：

- 🚀 **高性能**: 基于FastAPI的异步架构
- 🤖 **智能交互**: 完整的DeepAgent功能集成  
- 💬 **实时通信**: WebSocket支持流式响应
- 📁 **文件管理**: 完整的虚拟文件系统
- 🔧 **多模型支持**: 兼容多种AI模型提供商
- 🖥️ **可视化界面**: 内置Web UI用于交互和测试

## 📦 项目结构

```
deepagent_code/
├── web_api.py              # 主Web API服务
├── web_models.py           # API数据模型定义
├── start_web_api.py        # 启动脚本
├── test_web_api.py         # 完整测试套件
├── WEB_API_GUIDE.md        # 详细使用指南
├── static/
│   └── index.html          # Web界面
└── README_WEB_API.md       # 本文件
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+
- 已安装DeepAgent Code依赖

### 2. 安装Web API依赖

```bash
pip install fastapi uvicorn websockets
```

### 3. 配置环境变量

```bash
# 方式1: 使用配置脚本
python config.py --interactive

# 方式2: 手动设置环境变量
export ANTHROPIC_API_KEY="sk-ant-your-key"
export OPENAI_API_KEY="your-unified-key" 
export OPENAI_BASE_URL="https://api.deepseek.com/v1"
```

### 4. 启动服务

```bash
# 使用启动脚本（推荐）
python start_web_api.py

# 或直接启动
python -m uvicorn web_api:app --host 0.0.0.0 --port 8000 --reload
```

### 5. 访问服务

- **Web界面**: http://localhost:8000/
- **API文档**: http://localhost:8000/docs
- **ReDoc文档**: http://localhost:8000/redoc

## 🔧 核心功能

### 1. 会话管理
- 创建和管理多个独立会话
- 会话状态持久化
- 会话配置定制

### 2. 智能体交互
- 同步和异步消息处理
- 流式响应支持
- 多轮对话上下文维护

### 3. 项目管理
- 多种项目类型模板
- 自动代码生成
- 项目结构创建

### 4. 文件系统
- 虚拟文件系统管理
- 文件读写操作
- 代码编辑和分析

### 5. 实时通信
- WebSocket连接管理
- 实时状态更新
- 流式响应推送

## 📊 API端点概览

### 基础端点
```
GET  /                    # 主页
GET  /health             # 健康检查
GET  /config/status      # 配置状态
```

### 会话管理
```
POST   /sessions                # 创建会话
GET    /sessions                # 列出会话
GET    /sessions/{id}           # 会话详情
DELETE /sessions/{id}           # 关闭会话
GET    /sessions/{id}/export    # 导出会话
```

### 智能体交互
```
POST /agent/invoke           # 发送消息
POST /agent/create_project   # 创建项目
POST /agent/analyze_code     # 代码分析
```

### 文件操作
```
GET  /files/{session_id}     # 列出文件
POST /files/operation        # 文件操作
```

### WebSocket
```
WS /ws/{session_id}          # WebSocket连接
```

## 🖥️ Web界面功能

### 主要区域
1. **连接状态**: 显示当前会话状态
2. **聊天界面**: 与DeepAgent对话
3. **快速操作**: 预设常用命令
4. **文件浏览**: 查看项目文件
5. **任务监控**: 实时任务状态
6. **API测试**: 测试各种端点

### 交互流程
1. 点击"创建会话"建立连接
2. 在聊天框输入需求
3. 查看AI生成的代码和文件
4. 使用快速操作按钮或API测试

## 📝 使用示例

### Python客户端
```python
import requests

# 创建会话
response = requests.post("http://localhost:8000/sessions", json={
    "custom_instructions": "你是Python专家",
    "enable_subagents": True
})
session_id = response.json()["session_id"]

# 发送消息
response = requests.post("http://localhost:8000/agent/invoke", json={
    "message": "创建一个Flask web应用",
    "session_id": session_id
})
print(response.json()["response"])
```

### JavaScript客户端
```javascript
// 创建会话
const sessionResponse = await fetch('/sessions', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        custom_instructions: "你是Web开发专家",
        enable_subagents: true
    })
});
const {session_id} = await sessionResponse.json();

// WebSocket连接
const ws = new WebSocket(`ws://localhost:8000/ws/${session_id}`);
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('AI响应:', data);
};
```

## 🧪 测试和验证

### 运行完整测试套件
```bash
# 测试所有功能
python test_web_api.py

# 测试特定功能
python test_web_api.py --test health
python test_web_api.py --test websocket
```

### 性能测试
```bash
# 并发测试
python test_web_api.py --url http://localhost:8000 --test all
```

## 🔒 安全和配置

### 生产环境配置
```python
# 限制CORS域名
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# 添加API密钥认证
@app.middleware("http")
async def verify_api_key(request: Request, call_next):
    # 实现API密钥验证逻辑
    pass
```

### 环境变量
```bash
# 必需配置
ANTHROPIC_API_KEY=sk-ant-...    # Claude模型
OPENAI_API_KEY=sk-...           # 统一API密钥
OPENAI_BASE_URL=https://...     # API端点

# 可选配置
LOG_LEVEL=INFO                  # 日志级别
MAX_SESSIONS=100               # 最大会话数
SESSION_TIMEOUT=3600           # 会话超时(秒)
```

## 🔧 扩展开发

### 添加自定义端点
```python
from web_api import app
from web_models import BaseResponse

@app.post("/custom/endpoint")
async def custom_endpoint(data: dict) -> BaseResponse:
    # 自定义逻辑
    return BaseResponse(success=True, message="完成")
```

### 集成外部服务
```python
@app.post("/integrations/github")
async def github_integration(repo_url: str, session_id: str):
    # GitHub API集成
    pass
```

## 📈 性能优化

### 建议配置
- **并发数**: 根据硬件调整worker数量
- **内存管理**: 定期清理过期会话
- **缓存策略**: 缓存常用响应
- **负载均衡**: 多实例部署

### 监控指标
- API响应时间
- 并发连接数
- 内存使用率
- 错误率统计

## 🛠️ 故障排除

### 常见问题
1. **端口占用**: 使用`--port`参数更换端口
2. **配置错误**: 运行`python config.py --status`检查
3. **依赖缺失**: 检查requirements.txt中的包
4. **模型连接失败**: 验证API密钥和网络连接

### 调试方法
```bash
# 启用详细日志
python start_web_api.py --log-level debug

# 检查特定功能
python test_web_api.py --test health
```

## 📋 更新日志

### v1.0.0 (当前版本)
- ✅ 完整的FastAPI Web服务
- ✅ 多模型支持和统一配置
- ✅ WebSocket实时通信
- ✅ 完整的Web界面
- ✅ 项目管理和文件操作
- ✅ 代码分析功能
- ✅ 完整的测试套件
- ✅ 详细的文档和示例

### 计划功能
- 🔄 API限流和缓存
- 🔄 用户认证和权限管理
- 🔄 数据库持久化
- 🔄 集群部署支持
- 🔄 插件系统

## 🤝 贡献指南

欢迎贡献代码和建议！

1. Fork项目仓库
2. 创建功能分支 (`git checkout -b feature/new-feature`)
3. 提交变更 (`git commit -am 'Add new feature'`)
4. 推送分支 (`git push origin feature/new-feature`)
5. 创建Pull Request

## 📞 技术支持

- 📖 **文档**: 查看 `WEB_API_GUIDE.md` 获取详细指南
- 🐛 **问题反馈**: 在GitHub仓库创建Issue
- 💬 **讨论**: 参与社区讨论
- 📧 **联系**: 通过项目维护者联系

## 📄 许可证

本项目遵循MIT许可证，详见LICENSE文件。

---

通过DeepAgent Code Web API，您可以轻松地将强大的AI编程能力集成到任何Web应用中，享受智能化的编程体验！🚀

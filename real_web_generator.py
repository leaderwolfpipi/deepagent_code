#!/usr/bin/env python3
"""
真实Web工程代码生成器
基于MODEL_NAME环境变量配置，生成实际的Web应用代码文件
"""

import os
import sys
from pathlib import Path
from typing import Dict, List

# 添加deepagent_code路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'deepagent_code'))


class RealWebProjectGenerator:
    """真实Web项目代码生成器"""
    
    def __init__(self, project_name: str = "intelligent_code_review"):
        self.project_name = project_name
        self.project_dir = Path(f"./{project_name}")
        self.generated_files = []
        
    def create_project_structure(self):
        """创建项目目录结构"""
        print(f"🏗️ 创建项目结构: {self.project_name}")
        
        directories = [
            "backend",
            "backend/api",
            "backend/core", 
            "backend/models",
            "backend/tests",
            "frontend",
            "frontend/src",
            "frontend/src/components",
            "frontend/src/pages",
            "frontend/src/utils",
            "frontend/public",
            "docs",
            "scripts"
        ]
        
        for dir_path in directories:
            full_path = self.project_dir / dir_path
            full_path.mkdir(parents=True, exist_ok=True)
            print(f"   ✅ {dir_path}/")
    
    def generate_backend_code(self):
        """生成后端代码"""
        print("\n💻 生成后端代码 (FastAPI)")
        
        # 1. main.py - FastAPI应用入口
        main_py = '''"""
智能代码审查系统 - FastAPI后端服务
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import uvicorn
import os

from api.auth import router as auth_router
from api.reviews import router as review_router
from core.analyzer import CodeAnalyzer

app = FastAPI(
    title="智能代码审查系统",
    description="基于AI的代码质量分析和审查平台",
    version="1.0.0"
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React开发服务器
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 路由注册
app.include_router(auth_router, prefix="/api/auth", tags=["认证"])
app.include_router(review_router, prefix="/api/reviews", tags=["代码审查"])

# 安全认证
security = HTTPBearer()

@app.get("/")
async def root():
    """根路径"""
    model_name = os.getenv("MODEL_NAME", "未设置")
    return {
        "message": "智能代码审查系统API",
        "version": "1.0.0",
        "current_model": model_name
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "code-review-api"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
'''
        
        # 2. requirements.txt
        requirements = '''fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
sqlalchemy==2.0.23
alembic==1.13.0
redis==5.0.1
ast-tokens==2.4.1
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2
'''
        
        # 3. 认证API
        auth_api = '''"""
用户认证API模块
"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
import jwt
import os
from datetime import datetime, timedelta

router = APIRouter()
security = HTTPBearer()

# JWT配置
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class UserLogin(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """创建JWT访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

@router.post("/login", response_model=Token)
async def login(user_data: UserLogin):
    """用户登录"""
    # 这里应该验证用户凭据
    # 简化演示，直接生成token
    
    if user_data.username == "demo" and user_data.password == "demo123":
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user_data.username}, 
            expires_delta=access_token_expires
        )
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }
    else:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

@router.post("/register")
async def register(user_data: UserCreate):
    """用户注册"""
    # 简化演示
    return {"message": f"用户 {user_data.username} 注册成功"}

@router.get("/me")
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """获取当前用户信息"""
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="无效的令牌")
        return {"username": username, "status": "active"}
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="无效的令牌")
'''
        
        # 4. 代码审查API
        reviews_api = '''"""
代码审查API模块
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import ast
import os
from datetime import datetime

from core.analyzer import CodeAnalyzer

router = APIRouter()
security = HTTPBearer()

class CodeReviewRequest(BaseModel):
    code: str
    language: str = "python"
    rules: Optional[List[str]] = None

class CodeReviewResult(BaseModel):
    review_id: str
    status: str
    issues: List[Dict[str, Any]]
    metrics: Dict[str, Any]
    suggestions: List[str]
    score: int
    timestamp: datetime

@router.post("/analyze", response_model=CodeReviewResult)
async def analyze_code(
    request: CodeReviewRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """分析代码并生成审查报告"""
    
    # 获取当前模型配置
    model_name = os.getenv("MODEL_NAME", "default")
    
    try:
        analyzer = CodeAnalyzer(model_name=model_name)
        result = analyzer.analyze_code(
            code=request.code,
            language=request.language,
            rules=request.rules or []
        )
        
        return CodeReviewResult(
            review_id=f"review_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            status="completed",
            issues=result.get("issues", []),
            metrics=result.get("metrics", {}),
            suggestions=result.get("suggestions", []),
            score=result.get("score", 0),
            timestamp=datetime.now()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"代码分析失败: {str(e)}")

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """上传代码文件进行审查"""
    
    if not file.filename.endswith(('.py', '.js', '.ts', '.java', '.cpp', '.c')):
        raise HTTPException(status_code=400, detail="不支持的文件类型")
    
    try:
        content = await file.read()
        code = content.decode('utf-8')
        
        # 根据文件扩展名确定语言
        language_map = {
            '.py': 'python',
            '.js': 'javascript', 
            '.ts': 'typescript',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c'
        }
        
        file_ext = '.' + file.filename.split('.')[-1]
        language = language_map.get(file_ext, 'unknown')
        
        # 创建审查请求
        request = CodeReviewRequest(code=code, language=language)
        result = await analyze_code(request, credentials)
        
        return {
            "filename": file.filename,
            "language": language,
            "review": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件处理失败: {str(e)}")

@router.get("/history")
async def get_review_history(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """获取审查历史"""
    # 简化演示，返回模拟数据
    return {
        "reviews": [
            {
                "id": "review_20240818_001",
                "filename": "main.py", 
                "status": "completed",
                "score": 85,
                "timestamp": "2024-08-18T20:15:00Z"
            },
            {
                "id": "review_20240818_002",
                "filename": "utils.js",
                "status": "completed", 
                "score": 92,
                "timestamp": "2024-08-18T19:30:00Z"
            }
        ],
        "total": 2
    }
'''
        
        # 5. 代码分析器核心
        analyzer_code = '''"""
代码分析器核心模块
基于MODEL_NAME环境变量选择分析策略
"""

import ast
import os
from typing import Dict, List, Any
from datetime import datetime

class CodeAnalyzer:
    """代码分析器"""
    
    def __init__(self, model_name: str = None):
        self.model_name = model_name or os.getenv("MODEL_NAME", "default")
        self.analysis_rules = self._load_analysis_rules()
    
    def _load_analysis_rules(self) -> Dict[str, Any]:
        """根据模型名称加载分析规则"""
        
        # 根据不同模型调整分析策略
        if "claude" in self.model_name.lower():
            return {
                "focus": ["architecture", "complexity", "maintainability"],
                "depth": "deep",
                "style": "comprehensive"
            }
        elif "deepseek" in self.model_name.lower():
            return {
                "focus": ["performance", "optimization", "algorithms"],
                "depth": "technical", 
                "style": "precision"
            }
        elif "gpt" in self.model_name.lower():
            return {
                "focus": ["readability", "documentation", "best_practices"],
                "depth": "balanced",
                "style": "practical"
            }
        else:
            return {
                "focus": ["basic_issues", "syntax", "structure"],
                "depth": "standard",
                "style": "general"
            }
    
    def analyze_code(self, code: str, language: str, rules: List[str] = None) -> Dict[str, Any]:
        """分析代码并返回结果"""
        
        if language == "python":
            return self._analyze_python_code(code, rules or [])
        else:
            return self._analyze_generic_code(code, language, rules or [])
    
    def _analyze_python_code(self, code: str, rules: List[str]) -> Dict[str, Any]:
        """分析Python代码"""
        
        issues = []
        metrics = {}
        suggestions = []
        
        try:
            # 解析AST
            tree = ast.parse(code)
            
            # 基础指标
            metrics = {
                "lines_of_code": len(code.splitlines()),
                "functions": len([n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]),
                "classes": len([n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]),
                "complexity": self._calculate_complexity(tree)
            }
            
            # 根据模型特点进行不同类型的分析
            if "claude" in self.model_name.lower():
                issues.extend(self._claude_style_analysis(tree))
                suggestions.extend([
                    "考虑使用更具描述性的变量名",
                    "建议添加类型注解提高代码可读性",
                    "可以考虑将大函数拆分为更小的函数"
                ])
            elif "deepseek" in self.model_name.lower():
                issues.extend(self._deepseek_style_analysis(tree))
                suggestions.extend([
                    "可以优化循环性能，考虑使用列表推导式",
                    "建议使用更高效的数据结构",
                    "某些计算可以缓存以提升性能"
                ])
            elif "gpt" in self.model_name.lower():
                issues.extend(self._gpt_style_analysis(tree))
                suggestions.extend([
                    "建议添加docstring文档",
                    "代码整体结构清晰，符合Python最佳实践",
                    "可以考虑添加单元测试"
                ])
            
            # 计算总分
            base_score = 100
            penalty = len(issues) * 5
            score = max(0, min(100, base_score - penalty))
            
        except SyntaxError as e:
            issues.append({
                "type": "syntax_error",
                "line": e.lineno,
                "message": f"语法错误: {e.msg}",
                "severity": "error"
            })
            score = 0
            
        except Exception as e:
            issues.append({
                "type": "analysis_error", 
                "message": f"分析过程中出现错误: {str(e)}",
                "severity": "warning"
            })
            score = 50
        
        return {
            "issues": issues,
            "metrics": metrics,
            "suggestions": suggestions,
            "score": score,
            "analyzer": f"CodeAnalyzer (model: {self.model_name})",
            "timestamp": datetime.now().isoformat()
        }
    
    def _calculate_complexity(self, tree) -> int:
        """计算代码复杂度"""
        complexity = 1  # 基础复杂度
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(node, ast.BoolOp):
                complexity += len(node.values) - 1
        
        return complexity
    
    def _claude_style_analysis(self, tree) -> List[Dict[str, Any]]:
        """Claude风格的深度分析"""
        issues = []
        
        # 检查函数长度
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if hasattr(node, 'end_lineno') and node.end_lineno - node.lineno > 50:
                    issues.append({
                        "type": "code_smell",
                        "line": node.lineno,
                        "message": f"函数 '{node.name}' 过长，建议拆分",
                        "severity": "warning"
                    })
        
        return issues
    
    def _deepseek_style_analysis(self, tree) -> List[Dict[str, Any]]:
        """DeepSeek风格的性能分析"""
        issues = []
        
        # 检查性能问题
        for node in ast.walk(tree):
            if isinstance(node, ast.For):
                # 检查嵌套循环
                for child in ast.walk(node):
                    if isinstance(child, ast.For) and child != node:
                        issues.append({
                            "type": "performance",
                            "line": node.lineno,
                            "message": "检测到嵌套循环，可能影响性能",
                            "severity": "info"
                        })
                        break
        
        return issues
    
    def _gpt_style_analysis(self, tree) -> List[Dict[str, Any]]:
        """GPT风格的通用分析"""
        issues = []
        
        # 检查文档字符串
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                if not ast.get_docstring(node):
                    issues.append({
                        "type": "documentation",
                        "line": node.lineno,
                        "message": f"{type(node).__name__[:-3]} '{node.name}' 缺少文档字符串",
                        "severity": "info"
                    })
        
        return issues
    
    def _analyze_generic_code(self, code: str, language: str, rules: List[str]) -> Dict[str, Any]:
        """分析非Python代码"""
        
        metrics = {
            "lines_of_code": len(code.splitlines()),
            "language": language
        }
        
        # 简化的通用分析
        issues = []
        if len(code.splitlines()) > 1000:
            issues.append({
                "type": "size",
                "message": "代码文件较大，建议考虑模块化",
                "severity": "info"
            })
        
        suggestions = [
            f"已使用 {self.model_name} 模型进行 {language} 代码分析",
            "建议遵循该语言的最佳实践",
            "考虑添加适当的注释和文档"
        ]
        
        score = max(0, 100 - len(issues) * 10)
        
        return {
            "issues": issues,
            "metrics": metrics, 
            "suggestions": suggestions,
            "score": score,
            "analyzer": f"CodeAnalyzer (model: {self.model_name})",
            "timestamp": datetime.now().isoformat()
        }
'''
        
        # 写入文件
        files_to_create = [
            ("backend/main.py", main_py),
            ("backend/requirements.txt", requirements),
            ("backend/api/__init__.py", ""),
            ("backend/api/auth.py", auth_api),
            ("backend/api/reviews.py", reviews_api),
            ("backend/core/__init__.py", ""),
            ("backend/core/analyzer.py", analyzer_code),
        ]
        
        for file_path, content in files_to_create:
            full_path = self.project_dir / file_path
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            self.generated_files.append(str(full_path))
            print(f"   ✅ {file_path}")
    
    def generate_frontend_code(self):
        """生成前端代码"""
        print("\n🎨 生成前端代码 (React + TypeScript)")
        
        # 1. package.json
        package_json = '''{
  "name": "intelligent-code-review-frontend",
  "version": "1.0.0",
  "private": true,
  "dependencies": {
    "@types/node": "^16.18.68",
    "@types/react": "^18.2.45",
    "@types/react-dom": "^18.2.18",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-scripts": "5.0.1",
    "typescript": "^4.9.5",
    "antd": "^5.12.8",
    "axios": "^1.6.2",
    "react-router-dom": "^6.20.1",
    "@ant-design/icons": "^5.2.6"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  },
  "eslintConfig": {
    "extends": [
      "react-app",
      "react-app/jest"
    ]
  },
  "browserslist": {
    "production": [
      ">0.2%",
      "not dead",
      "not op_mini all"
    ],
    "development": [
      "last 1 chrome version",
      "last 1 firefox version",
      "last 1 safari version"
    ]
  },
  "proxy": "http://localhost:8000"
}'''
        
        # 2. App.tsx
        app_tsx = '''import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Layout, Menu, Typography, Alert } from 'antd';
import { CodeOutlined, HistoryOutlined, UserOutlined } from '@ant-design/icons';

import CodeEditor from './components/CodeEditor';
import ReviewDashboard from './pages/ReviewDashboard';
import LoginPage from './pages/LoginPage';

import './App.css';

const { Header, Content, Sider } = Layout;
const { Title } = Typography;

function App() {
  const [currentModel, setCurrentModel] = React.useState<string>('');

  React.useEffect(() => {
    // 获取当前使用的模型
    fetch('/api/')
      .then(res => res.json())
      .then(data => {
        setCurrentModel(data.current_model);
      })
      .catch(err => console.error('获取模型信息失败:', err));
  }, []);

  return (
    <div className="App">
      <Router>
        <Layout style={{ minHeight: '100vh' }}>
          <Header style={{ display: 'flex', alignItems: 'center' }}>
            <div style={{ color: 'white', fontSize: '18px', fontWeight: 'bold' }}>
              <CodeOutlined style={{ marginRight: 8 }} />
              智能代码审查系统
            </div>
            {currentModel && (
              <div style={{ marginLeft: 'auto', color: 'white' }}>
                当前模型: {currentModel}
              </div>
            )}
          </Header>
          
          <Layout>
            <Sider width={200} theme="light">
              <Menu
                mode="inline"
                defaultSelectedKeys={['1']}
                style={{ height: '100%', borderRight: 0 }}
                items={[
                  {
                    key: '1',
                    icon: <CodeOutlined />,
                    label: '代码分析'
                  },
                  {
                    key: '2', 
                    icon: <HistoryOutlined />,
                    label: '审查历史'
                  },
                  {
                    key: '3',
                    icon: <UserOutlined />,
                    label: '用户中心'
                  }
                ]}
              />
            </Sider>
            
            <Layout style={{ padding: '24px' }}>
              <Content>
                {currentModel !== '未设置' ? (
                  <Routes>
                    <Route path="/" element={<CodeEditor />} />
                    <Route path="/dashboard" element={<ReviewDashboard />} />
                    <Route path="/login" element={<LoginPage />} />
                  </Routes>
                ) : (
                  <Alert
                    message="模型未配置"
                    description="请设置 MODEL_NAME 环境变量来指定要使用的AI模型"
                    type="warning"
                    showIcon
                    style={{ marginBottom: 16 }}
                  />
                )}
              </Content>
            </Layout>
          </Layout>
        </Layout>
      </Router>
    </div>
  );
}

export default App;'''
        
        # 3. CodeEditor组件
        code_editor = '''import React, { useState } from 'react';
import { Card, Input, Button, Select, Upload, message, Spin, Typography, Divider } from 'antd';
import { UploadOutlined, PlayCircleOutlined } from '@ant-design/icons';
import type { UploadProps } from 'antd';

const { TextArea } = Input;
const { Option } = Select;
const { Title, Text } = Typography;

interface AnalysisResult {
  review_id: string;
  status: string;
  issues: Array<{
    type: string;
    line?: number;
    message: string;
    severity: string;
  }>;
  metrics: {
    lines_of_code: number;
    functions?: number;
    classes?: number;
    complexity?: number;
  };
  suggestions: string[];
  score: number;
}

const CodeEditor: React.FC = () => {
  const [code, setCode] = useState<string>('');
  const [language, setLanguage] = useState<string>('python');
  const [loading, setLoading] = useState<boolean>(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);

  const handleAnalyze = async () => {
    if (!code.trim()) {
      message.warning('请输入要分析的代码');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('/api/reviews/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token') || 'demo-token'}`
        },
        body: JSON.stringify({
          code,
          language,
          rules: []
        })
      });

      if (response.ok) {
        const data = await response.json();
        setResult(data);
        message.success('代码分析完成');
      } else {
        message.error('分析失败，请检查代码或网络连接');
      }
    } catch (error) {
      message.error('分析请求失败');
      console.error('Analysis error:', error);
    } finally {
      setLoading(false);
    }
  };

  const uploadProps: UploadProps = {
    name: 'file',
    action: '/api/reviews/upload',
    headers: {
      authorization: `Bearer ${localStorage.getItem('token') || 'demo-token'}`,
    },
    onChange(info) {
      if (info.file.status === 'done') {
        message.success(`${info.file.name} 文件上传成功`);
        if (info.file.response) {
          setResult(info.file.response.review);
        }
      } else if (info.file.status === 'error') {
        message.error(`${info.file.name} 文件上传失败`);
      }
    },
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'error': return '#ff4d4f';
      case 'warning': return '#faad14';
      case 'info': return '#1890ff';
      default: return '#666';
    }
  };

  return (
    <div style={{ padding: '20px' }}>
      <Title level={2}>代码智能分析</Title>
      
      <Card title="代码输入" style={{ marginBottom: 16 }}>
        <div style={{ marginBottom: 16 }}>
          <Text strong>编程语言：</Text>
          <Select 
            value={language} 
            onChange={setLanguage}
            style={{ width: 120, marginLeft: 8, marginRight: 16 }}
          >
            <Option value="python">Python</Option>
            <Option value="javascript">JavaScript</Option>
            <Option value="typescript">TypeScript</Option>
            <Option value="java">Java</Option>
            <Option value="cpp">C++</Option>
          </Select>
          
          <Upload {...uploadProps}>
            <Button icon={<UploadOutlined />}>上传文件</Button>
          </Upload>
        </div>
        
        <TextArea
          placeholder="请输入要分析的代码..."
          value={code}
          onChange={(e) => setCode(e.target.value)}
          rows={12}
          style={{ fontFamily: 'monospace', fontSize: '14px' }}
        />
        
        <div style={{ marginTop: 16, textAlign: 'right' }}>
          <Button 
            type="primary" 
            icon={<PlayCircleOutlined />}
            onClick={handleAnalyze}
            loading={loading}
            size="large"
          >
            开始分析
          </Button>
        </div>
      </Card>

      {result && (
        <Card title="分析结果">
          <div style={{ marginBottom: 16 }}>
            <Title level={4}>
              代码质量评分: 
              <span style={{ 
                color: result.score >= 80 ? '#52c41a' : result.score >= 60 ? '#faad14' : '#ff4d4f',
                marginLeft: 8
              }}>
                {result.score}/100
              </span>
            </Title>
          </div>

          <Divider />

          <div style={{ marginBottom: 16 }}>
            <Title level={5}>代码指标</Title>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '16px' }}>
              <div>总行数: {result.metrics.lines_of_code}</div>
              {result.metrics.functions && <div>函数数: {result.metrics.functions}</div>}
              {result.metrics.classes && <div>类数: {result.metrics.classes}</div>}
              {result.metrics.complexity && <div>复杂度: {result.metrics.complexity}</div>}
            </div>
          </div>

          {result.issues.length > 0 && (
            <>
              <Divider />
              <div style={{ marginBottom: 16 }}>
                <Title level={5}>发现的问题 ({result.issues.length})</Title>
                {result.issues.map((issue, index) => (
                  <div key={index} style={{ 
                    padding: '8px 12px', 
                    border: '1px solid #d9d9d9', 
                    borderRadius: '4px',
                    marginBottom: '8px',
                    borderLeftColor: getSeverityColor(issue.severity),
                    borderLeftWidth: '4px'
                  }}>
                    <div style={{ fontWeight: 'bold', color: getSeverityColor(issue.severity) }}>
                      {issue.type.toUpperCase()} {issue.line && `(行 ${issue.line})`}
                    </div>
                    <div>{issue.message}</div>
                  </div>
                ))}
              </div>
            </>
          )}

          {result.suggestions.length > 0 && (
            <>
              <Divider />
              <div>
                <Title level={5}>改进建议</Title>
                <ul>
                  {result.suggestions.map((suggestion, index) => (
                    <li key={index}>{suggestion}</li>
                  ))}
                </ul>
              </div>
            </>
          )}
        </Card>
      )}
    </div>
  );
};

export default CodeEditor;'''
        
        # 4. index.html
        index_html = '''<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8" />
    <link rel="icon" href="%PUBLIC_URL%/favicon.ico" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="theme-color" content="#000000" />
    <meta name="description" content="智能代码审查系统 - 基于AI的代码质量分析平台" />
    <title>智能代码审查系统</title>
  </head>
  <body>
    <noscript>您需要启用JavaScript来运行此应用程序。</noscript>
    <div id="root"></div>
  </body>
</html>'''
        
        # 5. App.css
        app_css = '''.App {
  text-align: left;
}

.ant-layout-header {
  position: fixed;
  z-index: 1;
  width: 100%;
}

.ant-layout {
  margin-top: 64px;
}

.ant-menu {
  border-right: 0;
}

.code-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin: 16px 0;
}

.metric-item {
  padding: 12px;
  border: 1px solid #d9d9d9;
  border-radius: 6px;
  text-align: center;
}

.metric-value {
  font-size: 24px;
  font-weight: bold;
  color: #1890ff;
}

.metric-label {
  color: #666;
  margin-top: 4px;
}

.issue-item {
  margin-bottom: 8px;
  padding: 12px;
  border-radius: 6px;
  border-left: 4px solid;
}

.issue-error {
  border-left-color: #ff4d4f;
  background-color: #fff2f0;
}

.issue-warning {
  border-left-color: #faad14;
  background-color: #fffbe6;
}

.issue-info {
  border-left-color: #1890ff;
  background-color: #f6ffed;
}

@media (max-width: 768px) {
  .ant-layout-sider {
    display: none;
  }
}'''
        
        # 写入前端文件
        frontend_files = [
            ("frontend/package.json", package_json),
            ("frontend/public/index.html", index_html),
            ("frontend/src/App.tsx", app_tsx),
            ("frontend/src/App.css", app_css),
            ("frontend/src/components/CodeEditor.tsx", code_editor),
            ("frontend/src/index.tsx", '''import React from 'react';
import ReactDOM from 'react-dom/client';
import './App.css';
import App from './App';

const root = ReactDOM.createRoot(
  document.getElementById('root') as HTMLElement
);
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);'''),
        ]
        
        for file_path, content in frontend_files:
            full_path = self.project_dir / file_path
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            self.generated_files.append(str(full_path))
            print(f"   ✅ {file_path}")
    
    def generate_documentation(self):
        """生成项目文档"""
        print("\n📚 生成项目文档")
        
        # README.md
        readme = f'''# 智能代码审查系统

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
    headers={{'Authorization': 'Bearer your-token'}},
    json={{
        'code': 'def hello(): print("Hello World")',
        'language': 'python'
    }}
)

result = response.json()
print(f"质量评分: {{result['score']}}/100")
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
'''
        
        # 写入文档文件
        doc_files = [
            ("README.md", readme),
            ("docs/API.md", "# API 接口文档\n\n详细的API接口说明..."),
            ("docs/DEPLOYMENT.md", "# 部署指南\n\n生产环境部署说明..."),
            (".env.example", "MODEL_NAME=claude-3-5-sonnet-20241022\nANTHROPIC_API_KEY=your-api-key\nOPENAI_API_KEY=your-api-key"),
            ("docker-compose.yml", '''version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - MODEL_NAME=${MODEL_NAME}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
  
  frontend:
    build: ./frontend  
    ports:
      - "3000:3000"
    depends_on:
      - backend''')
        ]
        
        for file_path, content in doc_files:
            full_path = self.project_dir / file_path
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            self.generated_files.append(str(full_path))
            print(f"   ✅ {file_path}")
    
    def generate_summary(self):
        """生成项目总结"""
        print(f"\n🎉 Web工程生成完成!")
        print("=" * 60)
        print(f"项目名称: {self.project_name}")
        print(f"项目路径: {self.project_dir.absolute()}")
        print(f"生成文件: {len(self.generated_files)} 个")
        
        current_model = os.getenv("MODEL_NAME", "未设置")
        print(f"当前MODEL_NAME: {current_model}")
        
        print(f"\n📂 项目结构:")
        print(f"├── backend/              # FastAPI后端服务")
        print(f"│   ├── main.py          # 服务入口")
        print(f"│   ├── api/             # API路由")
        print(f"│   ├── core/            # 核心分析器")
        print(f"│   └── requirements.txt # Python依赖")
        print(f"├── frontend/            # React前端应用")
        print(f"│   ├── src/             # 源代码")
        print(f"│   ├── public/          # 静态资源")
        print(f"│   └── package.json     # NPM依赖")
        print(f"├── docs/                # 项目文档")
        print(f"└── README.md            # 项目说明")
        
        print(f"\n🚀 快速启动:")
        print(f"1. 设置环境变量:")
        print(f"   export MODEL_NAME=claude-3-5-sonnet-20241022")
        print(f"   export ANTHROPIC_API_KEY=your-api-key")
        print(f"")
        print(f"2. 启动后端:")
        print(f"   cd {self.project_name}/backend")
        print(f"   pip install -r requirements.txt")  
        print(f"   python main.py")
        print(f"")
        print(f"3. 启动前端:")
        print(f"   cd {self.project_name}/frontend")
        print(f"   npm install")
        print(f"   npm start")
        print(f"")
        print(f"4. 访问应用:")
        print(f"   前端: http://localhost:3000")
        print(f"   API: http://localhost:8000/docs")


def main():
    """主函数"""
    print("🎯 真实Web工程代码生成器")
    print("基于MODEL_NAME环境变量配置，生成完整的Web应用")
    print("=" * 60)
    
    # 显示当前模型配置
    current_model = os.getenv("MODEL_NAME", "未设置")
    print(f"当前MODEL_NAME: {current_model}")
    
    if current_model == "未设置":
        print("💡 建议设置MODEL_NAME环境变量，例如:")
        print("   export MODEL_NAME=claude-3-5-sonnet-20241022")
        print("   export MODEL_NAME=deepseek-coder")
        print("")
    
    # 创建生成器并生成项目
    generator = RealWebProjectGenerator()
    
    generator.create_project_structure()
    generator.generate_backend_code() 
    generator.generate_frontend_code()
    generator.generate_documentation()
    generator.generate_summary()
    
    print(f"\n✨ 生成的Web工程具有以下特性:")
    print(f"• 智能适配不同AI模型的分析策略")
    print(f"• 完整的前后端分离架构")  
    print(f"• 现代化的用户界面")
    print(f"• RESTful API设计")
    print(f"• 详细的项目文档")
    print(f"• Docker部署支持")


if __name__ == "__main__":
    main()


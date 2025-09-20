"""
架构规划和代码生成引擎
实现类似 Claude Code 的深度架构规划和智能代码生成功能
"""

from typing import Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import json
import os
from datetime import datetime
from pathlib import Path

from .state import DeepCodeState, StateManager
# 避免循环导入，在需要时导入
# from .tools import write_file, create_project_structure


class ProjectType(Enum):
    """项目类型枚举"""
    WEB_FULLSTACK = "web_fullstack"
    API_SERVICE = "api_service"
    MICROSERVICE = "microservice"
    MOBILE_APP = "mobile_app"
    DESKTOP_APP = "desktop_app"
    DATA_SCIENCE = "data_science"
    ML_MODEL = "ml_model"
    BLOCKCHAIN = "blockchain"
    GAME = "game"
    LIBRARY = "library"
    CLI_TOOL = "cli_tool"


class TechStack(Enum):
    """技术栈枚举"""
    # Frontend
    REACT = "react"
    VUE = "vue"
    ANGULAR = "angular"
    SVELTE = "svelte"
    NEXTJS = "nextjs"
    
    # Backend
    FASTAPI = "fastapi"
    DJANGO = "django"
    FLASK = "flask"
    EXPRESS = "express"
    SPRING = "spring"
    DOTNET = "dotnet"
    GO_GIN = "go_gin"
    
    # Mobile
    REACT_NATIVE = "react_native"
    FLUTTER = "flutter"
    SWIFT = "swift"
    KOTLIN = "kotlin"
    
    # Data & ML
    PYTORCH = "pytorch"
    TENSORFLOW = "tensorflow"
    PANDAS = "pandas"
    SPARK = "spark"


@dataclass
class ArchitecturePattern:
    """架构模式定义"""
    name: str
    description: str
    components: List[str]
    relationships: Dict[str, List[str]]
    best_practices: List[str]
    trade_offs: Dict[str, str]


@dataclass
class ProjectBlueprint:
    """项目蓝图"""
    name: str
    project_type: ProjectType
    tech_stacks: List[TechStack]
    architecture_pattern: ArchitecturePattern
    directory_structure: Dict[str, Any]
    core_files: Dict[str, str]  # filename -> template_content
    dependencies: Dict[str, List[str]]  # tech_stack -> [dependencies]
    deployment_config: Dict[str, Any]
    development_workflow: List[str]
    testing_strategy: Dict[str, Any]
    documentation_plan: List[str]


class ArchitectureEngine:
    """架构规划引擎"""
    
    def __init__(self):
        self.patterns = self._load_architecture_patterns()
        self.templates = self._load_code_templates()
        self.best_practices = self._load_best_practices()
    
    def analyze_requirements(self, requirements: str) -> Dict[str, Any]:
        """分析需求并提取关键信息"""
        analysis = {
            "functional_requirements": self._extract_functional_requirements(requirements),
            "non_functional_requirements": self._extract_non_functional_requirements(requirements),
            "suggested_project_type": self._suggest_project_type(requirements),
            "recommended_tech_stacks": self._recommend_tech_stacks(requirements),
            "complexity_estimate": self._estimate_complexity(requirements),
            "timeline_estimate": self._estimate_timeline(requirements),
            "team_size_recommendation": self._recommend_team_size(requirements)
        }
        return analysis
    
    def design_architecture(self, requirements_analysis: Dict[str, Any]) -> ArchitecturePattern:
        """基于需求分析设计系统架构"""
        project_type = requirements_analysis["suggested_project_type"]
        complexity = requirements_analysis["complexity_estimate"]
        
        if project_type == ProjectType.WEB_FULLSTACK:
            if complexity == "high":
                return self._design_microservice_architecture(requirements_analysis)
            else:
                return self._design_monolithic_architecture(requirements_analysis)
        elif project_type == ProjectType.API_SERVICE:
            return self._design_api_architecture(requirements_analysis)
        elif project_type == ProjectType.DATA_SCIENCE:
            return self._design_data_pipeline_architecture(requirements_analysis)
        else:
            return self._design_default_architecture(requirements_analysis)
    
    def create_project_blueprint(
        self, 
        project_name: str, 
        requirements: str,
        tech_preferences: Optional[List[str]] = None
    ) -> ProjectBlueprint:
        """创建完整的项目蓝图"""
        
        # 1. 分析需求
        analysis = self.analyze_requirements(requirements)
        
        # 2. 设计架构
        architecture = self.design_architecture(analysis)
        
        # 3. 选择技术栈
        tech_stacks = self._select_tech_stacks(analysis, tech_preferences)
        
        # 4. 创建目录结构
        directory_structure = self._create_directory_structure(
            analysis["suggested_project_type"], 
            tech_stacks
        )
        
        # 5. 生成核心文件模板
        core_files = self._generate_core_files(
            project_name,
            analysis["suggested_project_type"],
            tech_stacks,
            architecture
        )
        
        # 6. 配置依赖
        dependencies = self._configure_dependencies(tech_stacks)
        
        # 7. 部署配置
        deployment_config = self._create_deployment_config(
            analysis["suggested_project_type"],
            tech_stacks
        )
        
        # 8. 开发流程
        development_workflow = self._define_development_workflow(
            analysis["complexity_estimate"]
        )
        
        # 9. 测试策略
        testing_strategy = self._design_testing_strategy(
            analysis["suggested_project_type"],
            tech_stacks
        )
        
        # 10. 文档计划
        documentation_plan = self._create_documentation_plan(architecture)
        
        return ProjectBlueprint(
            name=project_name,
            project_type=analysis["suggested_project_type"],
            tech_stacks=tech_stacks,
            architecture_pattern=architecture,
            directory_structure=directory_structure,
            core_files=core_files,
            dependencies=dependencies,
            deployment_config=deployment_config,
            development_workflow=development_workflow,
            testing_strategy=testing_strategy,
            documentation_plan=documentation_plan
        )
    
    def generate_implementation_plan(self, blueprint: ProjectBlueprint) -> List[Dict[str, Any]]:
        """生成详细的实现计划"""
        plan = []
        
        # Phase 1: 项目初始化
        plan.append({
            "phase": "1_initialization",
            "title": "项目初始化和环境配置",
            "tasks": [
                {"task": "创建项目目录结构", "priority": "high", "estimated_hours": 1},
                {"task": "配置依赖管理文件", "priority": "high", "estimated_hours": 2},
                {"task": "设置开发环境配置", "priority": "high", "estimated_hours": 2},
                {"task": "初始化版本控制", "priority": "medium", "estimated_hours": 0.5},
                {"task": "配置CI/CD基础", "priority": "medium", "estimated_hours": 3}
            ]
        })
        
        # Phase 2: 核心架构
        plan.append({
            "phase": "2_core_architecture",
            "title": "核心架构和基础组件",
            "tasks": [
                {"task": "实现核心数据模型", "priority": "high", "estimated_hours": 8},
                {"task": "设置数据库连接和配置", "priority": "high", "estimated_hours": 4},
                {"task": "实现基础中间件", "priority": "high", "estimated_hours": 6},
                {"task": "配置日志和监控", "priority": "medium", "estimated_hours": 4},
                {"task": "实现错误处理机制", "priority": "high", "estimated_hours": 4}
            ]
        })
        
        # Phase 3: 核心功能
        plan.append({
            "phase": "3_core_features",
            "title": "核心业务功能实现",
            "tasks": self._generate_feature_tasks(blueprint)
        })
        
        # Phase 4: 用户界面（如适用）
        if self._has_frontend(blueprint.tech_stacks):
            plan.append({
                "phase": "4_user_interface",
                "title": "用户界面和交互",
                "tasks": [
                    {"task": "设计UI组件库", "priority": "high", "estimated_hours": 12},
                    {"task": "实现主要页面和路由", "priority": "high", "estimated_hours": 16},
                    {"task": "集成状态管理", "priority": "high", "estimated_hours": 8},
                    {"task": "实现响应式设计", "priority": "medium", "estimated_hours": 8},
                    {"task": "添加交互动画和反馈", "priority": "low", "estimated_hours": 6}
                ]
            })
        
        # Phase 5: 测试和质量保证
        plan.append({
            "phase": "5_testing",
            "title": "测试和质量保证",
            "tasks": [
                {"task": "编写单元测试", "priority": "high", "estimated_hours": 20},
                {"task": "实现集成测试", "priority": "high", "estimated_hours": 16},
                {"task": "设置端到端测试", "priority": "medium", "estimated_hours": 12},
                {"task": "性能测试和优化", "priority": "medium", "estimated_hours": 8},
                {"task": "安全审计和修复", "priority": "high", "estimated_hours": 6}
            ]
        })
        
        # Phase 6: 部署和文档
        plan.append({
            "phase": "6_deployment",
            "title": "部署和文档化",
            "tasks": [
                {"task": "配置生产环境", "priority": "high", "estimated_hours": 8},
                {"task": "设置监控和告警", "priority": "high", "estimated_hours": 6},
                {"task": "编写API文档", "priority": "high", "estimated_hours": 8},
                {"task": "创建用户文档", "priority": "medium", "estimated_hours": 12},
                {"task": "准备维护手册", "priority": "medium", "estimated_hours": 6}
            ]
        })
        
        return plan
    
    def _load_architecture_patterns(self) -> Dict[str, ArchitecturePattern]:
        """加载预定义的架构模式"""
        return {
            "microservice": ArchitecturePattern(
                name="微服务架构",
                description="将应用分解为独立的、松耦合的服务",
                components=["API Gateway", "Service Discovery", "Services", "Database per Service"],
                relationships={
                    "API Gateway": ["Services"],
                    "Services": ["Database per Service", "Message Queue"],
                    "Service Discovery": ["Services"]
                },
                best_practices=[
                    "每个服务单一职责",
                    "数据库独立",
                    "异步通信",
                    "容错设计"
                ],
                trade_offs={
                    "优点": "可扩展性强，技术栈灵活，故障隔离",
                    "缺点": "复杂性增加，网络延迟，数据一致性挑战"
                }
            ),
            "monolithic": ArchitecturePattern(
                name="单体架构",
                description="所有功能在单一部署单元中",
                components=["Web Layer", "Business Layer", "Data Layer"],
                relationships={
                    "Web Layer": ["Business Layer"],
                    "Business Layer": ["Data Layer"]
                },
                best_practices=[
                    "分层架构",
                    "依赖注入",
                    "单元测试",
                    "模块化设计"
                ],
                trade_offs={
                    "优点": "简单部署，性能好，开发效率高",
                    "缺点": "技术栈固定，扩展性受限，部署风险大"
                }
            ),
            "layered": ArchitecturePattern(
                name="分层架构",
                description="按功能职责划分的层次结构",
                components=["Presentation", "Business", "Persistence", "Database"],
                relationships={
                    "Presentation": ["Business"],
                    "Business": ["Persistence"],
                    "Persistence": ["Database"]
                },
                best_practices=[
                    "层间依赖单向",
                    "接口隔离",
                    "关注点分离",
                    "依赖倒置"
                ],
                trade_offs={
                    "优点": "结构清晰，易于维护，职责分明",
                    "缺点": "可能过度设计，性能开销"
                }
            )
        }
    
    def _load_code_templates(self) -> Dict[str, Dict[str, str]]:
        """加载代码模板"""
        return {
            "fastapi": {
                "main.py": '''"""
FastAPI应用主入口文件
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
import uvicorn

from .config import settings
from .database import init_db
from .routes import api_router
from .middleware import setup_middleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时执行
    await init_db()
    yield
    # 关闭时执行
    pass


app = FastAPI(
    title="{project_name} API",
    description="高性能的{project_name}服务",
    version="1.0.0",
    lifespan=lifespan
)

# 设置中间件
setup_middleware(app)

# 添加路由
app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": "{{datetime.utcnow().isoformat()}}"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
''',
                "config.py": '''"""
应用配置管理
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 基础配置
    PROJECT_NAME: str = "{project_name}"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # 数据库配置
    DATABASE_URL: Optional[str] = None
    
    # 安全配置
    SECRET_KEY: str = "your-secret-key-here"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Redis配置
    REDIS_URL: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
''',
                "models.py": '''"""
数据模型定义
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()


class BaseModel(Base):
    __abstract__ = True
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class User(BaseModel):
    __tablename__ = "users"
    
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(128), nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
'''
            },
            "react": {
                "App.tsx": '''import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Provider } from 'react-redux';
import { store } from './store';
import { ThemeProvider } from './contexts/ThemeContext';
import Header from './components/Header';
import Home from './pages/Home';
import './App.css';

function App() {
  return (
    <Provider store={{store}}>
      <ThemeProvider>
        <Router>
          <div className="App">
            <Header />
            <main>
              <Routes>
                <Route path="/" element={{<Home />}} />
              </Routes>
            </main>
          </div>
        </Router>
      </ThemeProvider>
    </Provider>
  );
}

export default App;
''',
                "package.json": '''{
  "name": "{project_name}",
  "version": "1.0.0",
  "description": "{project_name} React应用",
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.8.0",
    "react-redux": "^8.0.5",
    "@reduxjs/toolkit": "^1.9.1",
    "axios": "^1.3.0",
    "typescript": "^4.9.4"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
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
  }
}
'''
            }
        }
    
    def _load_best_practices(self) -> Dict[str, List[str]]:
        """加载最佳实践"""
        return {
            "general": [
                "遵循SOLID原则",
                "编写清晰的文档",
                "实施自动化测试",
                "使用版本控制",
                "代码审查流程",
                "持续集成/部署"
            ],
            "security": [
                "输入验证和清理",
                "使用HTTPS",
                "实施认证和授权",
                "敏感数据加密",
                "定期安全审计",
                "最小权限原则"
            ],
            "performance": [
                "数据库查询优化",
                "缓存策略",
                "懒加载",
                "代码分割",
                "资源压缩",
                "CDN使用"
            ]
        }
    
    # 辅助方法实现...
    def _extract_functional_requirements(self, requirements: str) -> List[str]:
        """提取功能性需求"""
        # 简化实现，实际可以使用NLP技术
        keywords = ["用户", "功能", "接口", "API", "数据", "处理", "管理", "查询", "创建", "更新", "删除"]
        return [req.strip() for req in requirements.split('\n') if any(kw in req for kw in keywords)]
    
    def _extract_non_functional_requirements(self, requirements: str) -> List[str]:
        """提取非功能性需求"""
        nf_keywords = ["性能", "安全", "可用性", "扩展", "维护", "响应时间", "并发", "容错"]
        return [req.strip() for req in requirements.split('\n') if any(kw in req for kw in nf_keywords)]
    
    def _suggest_project_type(self, requirements: str) -> ProjectType:
        """根据需求建议项目类型"""
        if "API" in requirements or "接口" in requirements:
            return ProjectType.API_SERVICE
        elif "Web" in requirements or "网站" in requirements:
            return ProjectType.WEB_FULLSTACK
        elif "数据" in requirements or "分析" in requirements:
            return ProjectType.DATA_SCIENCE
        else:
            return ProjectType.API_SERVICE
    
    def _recommend_tech_stacks(self, requirements: str) -> List[TechStack]:
        """推荐技术栈"""
        stacks = []
        if "Python" in requirements or "FastAPI" in requirements:
            stacks.append(TechStack.FASTAPI)
        if "React" in requirements:
            stacks.append(TechStack.REACT)
        if not stacks:
            stacks = [TechStack.FASTAPI]  # 默认
        return stacks
    
    def _estimate_complexity(self, requirements: str) -> str:
        """估算复杂度"""
        req_count = len(requirements.split('\n'))
        if req_count > 20:
            return "high"
        elif req_count > 10:
            return "medium"
        else:
            return "low"
    
    def _estimate_timeline(self, requirements: str) -> Dict[str, int]:
        """估算时间线"""
        complexity = self._estimate_complexity(requirements)
        base_weeks = {"low": 4, "medium": 8, "high": 16}
        return {
            "weeks": base_weeks[complexity],
            "developer_weeks": base_weeks[complexity] * 2
        }
    
    def _recommend_team_size(self, requirements: str) -> Dict[str, int]:
        """推荐团队规模"""
        complexity = self._estimate_complexity(requirements)
        if complexity == "high":
            return {"developers": 4, "designers": 1, "devops": 1, "qa": 1}
        elif complexity == "medium":
            return {"developers": 2, "designers": 1, "devops": 0, "qa": 1}
        else:
            return {"developers": 1, "designers": 0, "devops": 0, "qa": 0}
    
    def _design_microservice_architecture(self, analysis: Dict[str, Any]) -> ArchitecturePattern:
        """设计微服务架构"""
        return self.patterns["microservice"]
    
    def _design_monolithic_architecture(self, analysis: Dict[str, Any]) -> ArchitecturePattern:
        """设计单体架构"""
        return self.patterns["monolithic"]
    
    def _design_api_architecture(self, analysis: Dict[str, Any]) -> ArchitecturePattern:
        """设计API架构"""
        return self.patterns["layered"]
    
    def _design_data_pipeline_architecture(self, analysis: Dict[str, Any]) -> ArchitecturePattern:
        """设计数据管道架构"""
        return ArchitecturePattern(
            name="数据管道架构",
            description="用于数据处理和分析的管道架构",
            components=["Data Ingestion", "Data Processing", "Data Storage", "Analytics"],
            relationships={
                "Data Ingestion": ["Data Processing"],
                "Data Processing": ["Data Storage"],
                "Data Storage": ["Analytics"]
            },
            best_practices=["数据质量检查", "错误处理", "监控", "版本控制"],
            trade_offs={"优点": "可扩展，可维护", "缺点": "复杂性"}
        )
    
    def _design_default_architecture(self, analysis: Dict[str, Any]) -> ArchitecturePattern:
        """设计默认架构"""
        return self.patterns["layered"]
    
    def _select_tech_stacks(self, analysis: Dict[str, Any], preferences: Optional[List[str]]) -> List[TechStack]:
        """选择技术栈"""
        if preferences:
            return [TechStack(pref) for pref in preferences if pref in [e.value for e in TechStack]]
        return analysis["recommended_tech_stacks"]
    
    def _create_directory_structure(self, project_type: ProjectType, tech_stacks: List[TechStack]) -> Dict[str, Any]:
        """创建目录结构"""
        if TechStack.FASTAPI in tech_stacks:
            return {
                "src": {
                    "__init__.py": "",
                    "main.py": "",
                    "config.py": "",
                    "models": {
                        "__init__.py": "",
                        "base.py": "",
                        "user.py": ""
                    },
                    "routes": {
                        "__init__.py": "",
                        "api.py": "",
                        "auth.py": ""
                    },
                    "services": {
                        "__init__.py": "",
                        "user_service.py": ""
                    },
                    "utils": {
                        "__init__.py": "",
                        "database.py": "",
                        "security.py": ""
                    }
                },
                "tests": {
                    "__init__.py": "",
                    "test_main.py": "",
                    "test_models.py": ""
                },
                "requirements.txt": "",
                "README.md": "",
                ".env.example": "",
                "Dockerfile": "",
                "docker-compose.yml": ""
            }
        else:
            return {"src": {}, "tests": {}, "README.md": ""}
    
    def _generate_core_files(
        self, 
        project_name: str, 
        project_type: ProjectType, 
        tech_stacks: List[TechStack], 
        architecture: ArchitecturePattern
    ) -> Dict[str, str]:
        """生成核心文件"""
        files = {}
        
        if TechStack.FASTAPI in tech_stacks:
            templates = self.templates["fastapi"]
            for filename, template in templates.items():
                files[f"src/{filename}"] = template.format(project_name=project_name)
        
        # 添加README
        files["README.md"] = self._generate_readme(project_name, project_type, tech_stacks, architecture)
        
        return files
    
    def _generate_readme(
        self, 
        project_name: str, 
        project_type: ProjectType, 
        tech_stacks: List[TechStack], 
        architecture: ArchitecturePattern
    ) -> str:
        """生成README文件"""
        return f"""# {project_name}

## 项目概述

{project_name} 是一个 {project_type.value} 项目，采用 {architecture.name} 架构模式。

## 技术栈

{chr(10).join(f"- {stack.value}" for stack in tech_stacks)}

## 架构说明

{architecture.description}

### 核心组件

{chr(10).join(f"- {component}" for component in architecture.components)}

### 最佳实践

{chr(10).join(f"- {practice}" for practice in architecture.best_practices)}

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 运行应用
python src/main.py
```

## 文档

- [API文档](docs/api.md)
- [部署指南](docs/deployment.md)
- [开发指南](docs/development.md)

## 许可证

MIT License
"""
    
    def _configure_dependencies(self, tech_stacks: List[TechStack]) -> Dict[str, List[str]]:
        """配置依赖"""
        deps = {}
        
        if TechStack.FASTAPI in tech_stacks:
            deps["python"] = [
                "fastapi>=0.104.0",
                "uvicorn[standard]>=0.24.0",
                "sqlalchemy>=2.0.0",
                "alembic>=1.12.0",
                "python-multipart>=0.0.6",
                "python-jose[cryptography]>=3.3.0",
                "passlib[bcrypt]>=1.7.4",
                "pydantic-settings>=2.0.0"
            ]
        
        return deps
    
    def _create_deployment_config(self, project_type: ProjectType, tech_stacks: List[TechStack]) -> Dict[str, Any]:
        """创建部署配置"""
        return {
            "docker": {
                "base_image": "python:3.11-slim" if TechStack.FASTAPI in tech_stacks else "node:18-alpine",
                "ports": [8000] if TechStack.FASTAPI in tech_stacks else [3000],
                "environment": ["PYTHONPATH=/app"] if TechStack.FASTAPI in tech_stacks else []
            },
            "kubernetes": {
                "replicas": 3,
                "resources": {
                    "requests": {"cpu": "100m", "memory": "128Mi"},
                    "limits": {"cpu": "500m", "memory": "512Mi"}
                }
            }
        }
    
    def _define_development_workflow(self, complexity: str) -> List[str]:
        """定义开发流程"""
        basic_workflow = [
            "需求分析和设计",
            "环境搭建",
            "核心功能开发",
            "测试编写",
            "代码审查",
            "部署准备"
        ]
        
        if complexity == "high":
            return basic_workflow + [
                "性能测试",
                "安全审计",
                "文档编写",
                "用户验收测试"
            ]
        
        return basic_workflow
    
    def _design_testing_strategy(self, project_type: ProjectType, tech_stacks: List[TechStack]) -> Dict[str, Any]:
        """设计测试策略"""
        return {
            "unit_tests": {
                "framework": "pytest" if TechStack.FASTAPI in tech_stacks else "jest",
                "coverage_target": 80,
                "test_files": "tests/"
            },
            "integration_tests": {
                "api_testing": True,
                "database_testing": True
            },
            "e2e_tests": {
                "framework": "playwright" if project_type == ProjectType.WEB_FULLSTACK else None
            }
        }
    
    def _create_documentation_plan(self, architecture: ArchitecturePattern) -> List[str]:
        """创建文档计划"""
        return [
            "项目概述和架构说明",
            "API接口文档",
            "数据库设计文档",
            "部署和运维指南",
            "开发者手册",
            "用户使用手册"
        ]
    
    def _generate_feature_tasks(self, blueprint: ProjectBlueprint) -> List[Dict[str, Any]]:
        """生成功能任务"""
        # 根据项目类型生成任务
        if blueprint.project_type == ProjectType.API_SERVICE:
            return [
                {"task": "实现用户认证模块", "priority": "high", "estimated_hours": 12},
                {"task": "设计数据模型", "priority": "high", "estimated_hours": 8},
                {"task": "实现CRUD操作", "priority": "high", "estimated_hours": 16},
                {"task": "添加API文档", "priority": "medium", "estimated_hours": 4},
                {"task": "实现数据验证", "priority": "high", "estimated_hours": 6}
            ]
        else:
            return [
                {"task": "实现核心业务逻辑", "priority": "high", "estimated_hours": 20}
            ]
    
    def _has_frontend(self, tech_stacks: List[TechStack]) -> bool:
        """检查是否包含前端技术栈"""
        frontend_stacks = {TechStack.REACT, TechStack.VUE, TechStack.ANGULAR, TechStack.SVELTE}
        return any(stack in frontend_stacks for stack in tech_stacks)


class CodeGenerator:
    """智能代码生成器"""
    
    def __init__(self, architecture_engine: ArchitectureEngine):
        self.arch_engine = architecture_engine
    
    def generate_from_blueprint(self, blueprint: ProjectBlueprint) -> Dict[str, str]:
        """从蓝图生成完整项目代码"""
        generated_files = {}
        
        # 1. 基础项目结构
        generated_files.update(self._generate_project_structure(blueprint))
        
        # 2. 核心文件
        generated_files.update(blueprint.core_files)
        
        # 3. 配置文件
        generated_files.update(self._generate_config_files(blueprint))
        
        # 4. 测试文件
        generated_files.update(self._generate_test_files(blueprint))
        
        # 5. 部署文件
        generated_files.update(self._generate_deployment_files(blueprint))
        
        return generated_files
    
    def _generate_project_structure(self, blueprint: ProjectBlueprint) -> Dict[str, str]:
        """生成项目结构文件"""
        files = {}
        
        def create_structure(structure: Dict[str, Any], base_path: str = ""):
            for name, content in structure.items():
                current_path = f"{base_path}/{name}" if base_path else name
                
                if isinstance(content, dict):
                    create_structure(content, current_path)
                else:
                    files[current_path] = content
        
        create_structure(blueprint.directory_structure)
        return files
    
    def _generate_config_files(self, blueprint: ProjectBlueprint) -> Dict[str, str]:
        """生成配置文件"""
        files = {}
        
        # requirements.txt for Python projects
        if TechStack.FASTAPI in blueprint.tech_stacks:
            deps = blueprint.dependencies.get("python", [])
            files["requirements.txt"] = "\n".join(deps)
        
        # Docker配置
        if blueprint.deployment_config.get("docker"):
            docker_config = blueprint.deployment_config["docker"]
            dockerfile_content = f"""FROM {docker_config['base_image']}

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE {docker_config['ports'][0]}

CMD ["python", "src/main.py"]
"""
            files["Dockerfile"] = dockerfile_content
        
        return files
    
    def _generate_test_files(self, blueprint: ProjectBlueprint) -> Dict[str, str]:
        """生成测试文件"""
        files = {}
        
        if TechStack.FASTAPI in blueprint.tech_stacks:
            files["tests/test_main.py"] = '''"""
主要功能测试
"""
import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_health_check():
    """测试健康检查接口"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_api_endpoints():
    """测试API接口"""
    # TODO: 添加具体的API测试
    pass
'''
        
        return files
    
    def _generate_deployment_files(self, blueprint: ProjectBlueprint) -> Dict[str, str]:
        """生成部署文件"""
        files = {}
        
        # docker-compose.yml
        if blueprint.deployment_config.get("docker"):
            docker_compose = f"""version: '3.8'

services:
  {blueprint.name}:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/{blueprint.name}
    depends_on:
      - db
  
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: {blueprint.name}
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

volumes:
  postgres_data:
"""
            files["docker-compose.yml"] = docker_compose
        
        return files

#!/usr/bin/env python3
"""
测试交付物保存功能
"""

import sys
from pathlib import Path

# 添加当前目录到路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_deliverables_save():
    """测试交付物保存"""
    print("🧪 测试交付物保存功能...")
    
    try:
        from enhanced_deepagent_cli import EnhancedDeepAgentCLI
        
        # 创建CLI实例
        cli = EnhancedDeepAgentCLI()
        cli.current_project = "鞋帽商城"
        
        # 模拟完整的项目数据
        cli.session_state['files'] = {
            'frontend/src/App.jsx': '''import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Header from './components/Header';
import ProductList from './pages/ProductList';
import Cart from './pages/Cart';
import Checkout from './pages/Checkout';

function App() {
  return (
    <Router>
      <div className="App">
        <Header />
        <main>
          <Routes>
            <Route path="/" element={<ProductList />} />
            <Route path="/cart" element={<Cart />} />
            <Route path="/checkout" element={<Checkout />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;''',
            'frontend/package.json': '''{
  "name": "shoes-hats-mall-frontend",
  "version": "1.0.0",
  "dependencies": {
    "react": "^18.0.0",
    "react-dom": "^18.0.0",
    "react-router-dom": "^6.0.0",
    "axios": "^1.0.0",
    "antd": "^5.0.0"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test"
  }
}''',
            'backend/main.py': '''from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from . import models, schemas, database
from .routers import products, users, orders, payments

app = FastAPI(title="鞋帽商城API", version="1.0.0")

# CORS设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 路由
app.include_router(products.router, prefix="/api/products")
app.include_router(users.router, prefix="/api/users")
app.include_router(orders.router, prefix="/api/orders")
app.include_router(payments.router, prefix="/api/payments")

@app.get("/")
def read_root():
    return {"message": "欢迎访问鞋帽商城API"}''',
            'backend/requirements.txt': '''fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
python-multipart==0.0.6
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
stripe==7.8.0
redis==5.0.1''',
            'backend/models/product.py': '''from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.sql import func
from ..database import Base

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    price = Column(Float, nullable=False)
    category = Column(String(100), nullable=False)  # 鞋类/帽类
    size = Column(String(50))
    color = Column(String(50))
    stock = Column(Integer, default=0)
    image_url = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())''',
            'README.md': '''# 鞋帽商城系统

一个现代化的前后端分离鞋帽电商平台

## 技术栈

### 前端
- React 18
- React Router
- Ant Design
- Axios

### 后端
- FastAPI
- SQLAlchemy
- PostgreSQL
- Redis
- Stripe支付

## 功能特性

- 🛍️ 商品浏览和搜索
- 👤 用户注册和登录
- 🛒 购物车管理
- 💳 在线支付（Stripe）
- 📱 响应式设计
- 🔐 JWT认证

## 部署说明

详细部署说明请参考 DEPLOYMENT.md
'''
        }
        
        # 模拟任务列表
        cli.session_state['todos'] = [
            {
                'id': 'task_1',
                'content': '需求分析 - 分析鞋帽商城的具体需求和功能',
                'status': 'completed',
                'category': 'analysis',
                'priority': 'high',
                'created_at': '2024-01-15T10:00:00',
                'completed_at': '2024-01-15T10:30:00'
            },
            {
                'id': 'task_2',
                'content': '技术选型 - 选择React+FastAPI技术栈',
                'status': 'completed',
                'category': 'architecture',
                'priority': 'high',
                'created_at': '2024-01-15T10:30:00',
                'completed_at': '2024-01-15T11:00:00'
            },
            {
                'id': 'task_3',
                'content': '架构设计 - 设计前后端分离架构',
                'status': 'completed',
                'category': 'architecture',
                'priority': 'high',
                'created_at': '2024-01-15T11:00:00',
                'completed_at': '2024-01-15T11:30:00'
            },
            {
                'id': 'task_4',
                'content': '数据库设计 - 设计商品、用户、订单表结构',
                'status': 'completed',
                'category': 'database',
                'priority': 'medium',
                'created_at': '2024-01-15T11:30:00',
                'completed_at': '2024-01-15T12:00:00'
            },
            {
                'id': 'task_5',
                'content': '前端开发 - 实现React商城界面',
                'status': 'completed',
                'category': 'frontend',
                'priority': 'high',
                'created_at': '2024-01-15T12:00:00',
                'completed_at': '2024-01-15T14:00:00'
            },
            {
                'id': 'task_6',
                'content': '后端API开发 - 实现FastAPI接口',
                'status': 'completed',
                'category': 'backend',
                'priority': 'high',
                'created_at': '2024-01-15T14:00:00',
                'completed_at': '2024-01-15T16:00:00'
            },
            {
                'id': 'task_7',
                'content': '支付集成 - 集成Stripe支付功能',
                'status': 'completed',
                'category': 'integration',
                'priority': 'high',
                'created_at': '2024-01-15T16:00:00',
                'completed_at': '2024-01-15T17:00:00'
            }
        ]
        
        # 添加一些会话记忆
        cli.memory.add_session_memory(
            "项目开始",
            "用户要求开发大型鞋帽商城网站，需要前后端分离和支付功能支持",
            "project"
        )
        
        cli.memory.add_session_memory(
            "技术选型决策", 
            "选择React作为前端框架，FastAPI作为后端框架，PostgreSQL作为数据库，Stripe作为支付网关",
            "decision"
        )
        
        cli.memory.add_session_memory(
            "开发完成",
            "所有7个任务已完成：需求分析、技术选型、架构设计、数据库设计、前端开发、后端API开发、支付集成",
            "milestone"
        )
        
        # 测试保存交付物
        print("📦 开始保存交付物...")
        cli.save_final_deliverables()
        
        # 检查output目录
        output_dir = Path("output")
        if output_dir.exists():
            files = list(output_dir.glob("鞋帽商城_*"))
            if files:
                print(f"✅ 成功生成 {len(files)} 个交付物文件")
                for file in files:
                    print(f"   📄 {file.name}")
                    if file.name.endswith('_20241215_220044'):  # 检查是否有项目目录
                        project_files = list(file.glob("**/*"))
                        print(f"      包含 {len(project_files)} 个项目文件")
            else:
                print("❌ 未找到交付物文件")
                return False
        else:
            print("❌ output目录不存在")
            return False
        
        print("✅ 交付物保存功能测试通过!")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_deliverables_save()
    print("\n" + "="*50)
    if success:
        print("🎉 所有交付物保存测试通过！")
        print("\n📂 您可以在 output/ 目录中找到：")
        print("  • 完整的项目源代码")
        print("  • 详细的任务执行报告") 
        print("  • 开发过程记忆文档")
        print("  • 项目使用说明")
        print("\n🚀 鞋帽商城项目开发完成！")
    else:
        print("❌ 测试失败，请检查问题")
    
    sys.exit(0 if success else 1)

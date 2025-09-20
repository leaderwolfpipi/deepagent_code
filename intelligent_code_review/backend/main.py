"""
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

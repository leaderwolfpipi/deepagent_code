"""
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

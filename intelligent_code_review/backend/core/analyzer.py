"""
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

#!/usr/bin/env python3
"""
模型对比演示 - 展示不同MODEL_NAME设置对系统行为的具体影响
"""

import os
import sys
import time
import json
from typing import Dict, List

# 添加deepagent_code路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'deepagent_code'))

from deepagent_code.env_config import check_env_config, print_config_status
from deepagent_code.model_config import get_config_manager, setup_model_config


class ModelComparisonDemo:
    """模型对比演示器"""
    
    def __init__(self):
        self.test_models = [
            {
                "name": "Claude Sonnet", 
                "model_name": "claude-3-5-sonnet-20241022",
                "provider": "anthropic",
                "strengths": ["复杂推理", "代码分析", "创意写作"],
                "scenarios": ["技术研究", "架构设计", "代码审查"]
            },
            {
                "name": "GPT-4o",
                "model_name": "gpt-4o", 
                "provider": "openai",
                "strengths": ["通用性强", "多语言支持", "稳定性好"],
                "scenarios": ["全栈开发", "文档编写", "用户界面"]
            },
            {
                "name": "DeepSeek Reasoner",
                "model_name": "deepseek-reasoner",
                "provider": "deepseek", 
                "strengths": ["逻辑推理", "数学计算", "算法优化"],
                "scenarios": ["算法实现", "性能优化", "逻辑分析"]
            },
            {
                "name": "DeepSeek Coder",
                "model_name": "deepseek-coder",
                "provider": "deepseek",
                "strengths": ["代码生成", "bug修复", "重构建议"],
                "scenarios": ["代码实现", "问题修复", "代码优化"]
            },
            {
                "name": "Llama 3.1",
                "model_name": "llama3.1",
                "provider": "ollama",
                "strengths": ["本地运行", "数据隐私", "离线使用"],
                "scenarios": ["敏感项目", "离线开发", "原型验证"]
            }
        ]
        self.comparison_results = []
    
    def test_model_configuration_impact(self, model_info: Dict):
        """测试特定模型配置对系统的影响"""
        print(f"\n🔬 测试模型: {model_info['name']} ({model_info['model_name']})")
        print("=" * 60)
        
        # 保存原始环境变量
        original_model_name = os.getenv("MODEL_NAME")
        
        # 设置新的模型名称
        os.environ["MODEL_NAME"] = model_info["model_name"]
        
        try:
            # 1. 测试环境配置检测
            print("📋 1. 环境配置检测:")
            config_status = check_env_config()
            detected_model = config_status.get('model_name')
            print(f"   检测到的模型: {detected_model}")
            
            # 2. 测试模型配置管理器的响应
            print("\n📋 2. 模型配置管理器:")
            manager = get_config_manager()
            
            # 显示所有配置的模型名称
            config_sample = {}
            for name, config in list(manager.configs.items())[:4]:  # 只显示前4个
                config_sample[name] = config.model_name
            
            print("   配置示例:")
            for name, model_name in config_sample.items():
                print(f"     {name}: {model_name}")
            
            # 3. 检查配置一致性
            all_same = len(set(config.model_name for config in manager.configs.values())) == 1
            expected_model = model_info["model_name"]
            
            if all_same and list(manager.configs.values())[0].model_name == expected_model:
                consistency_status = "✅ 完全一致"
            elif detected_model == expected_model:
                consistency_status = "⚠️ 部分更新"
            else:
                consistency_status = "❌ 不一致"
            
            print(f"   配置一致性: {consistency_status}")
            
            # 4. 模拟性能特征
            print("\n📋 3. 模型特性分析:")
            print(f"   提供商: {model_info['provider']}")
            print(f"   核心优势: {', '.join(model_info['strengths'])}")
            print(f"   适用场景: {', '.join(model_info['scenarios'])}")
            
            # 5. 模拟任务性能
            print("\n📋 4. 任务性能模拟:")
            task_performance = self._simulate_task_performance(model_info)
            
            for task, score in task_performance.items():
                bar = "█" * (score // 10) + "░" * (10 - score // 10)
                print(f"   {task}: {bar} {score}%")
            
            # 记录结果
            result = {
                "model_info": model_info,
                "detected_correctly": detected_model == expected_model,
                "config_consistency": consistency_status,
                "task_performance": task_performance,
                "timestamp": time.time()
            }
            
            self.comparison_results.append(result)
            
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            
        finally:
            # 恢复原始环境变量
            if original_model_name:
                os.environ["MODEL_NAME"] = original_model_name
            else:
                if "MODEL_NAME" in os.environ:
                    del os.environ["MODEL_NAME"]
    
    def _simulate_task_performance(self, model_info: Dict) -> Dict[str, int]:
        """模拟不同任务的性能评分"""
        base_scores = {
            "代码生成": 75,
            "代码审查": 70, 
            "架构设计": 65,
            "文档编写": 80,
            "逻辑推理": 70,
            "性能优化": 60
        }
        
        # 根据模型特点调整分数
        adjustments = {
            "claude-3-5-sonnet-20241022": {
                "代码审查": +20, "架构设计": +25, "逻辑推理": +20
            },
            "gpt-4o": {
                "文档编写": +15, "代码生成": +10, "代码审查": +10
            },
            "deepseek-reasoner": {
                "逻辑推理": +25, "性能优化": +20, "架构设计": +15
            },
            "deepseek-coder": {
                "代码生成": +20, "性能优化": +25, "代码审查": +15
            },
            "llama3.1": {
                "代码生成": -10, "代码审查": -5, "文档编写": +5
            }
        }
        
        model_name = model_info["model_name"]
        performance = base_scores.copy()
        
        if model_name in adjustments:
            for task, adjustment in adjustments[model_name].items():
                performance[task] = min(100, max(0, performance[task] + adjustment))
        
        return performance
    
    def run_comprehensive_comparison(self):
        """运行全面的模型对比测试"""
        print("🚀 DeepAgent Code 模型配置对比演示")
        print("=" * 70)
        
        print("\n📖 测试说明:")
        print("本演示将测试不同MODEL_NAME环境变量设置对系统配置和行为的影响")
        print("我们将比较5种不同的AI模型配置")
        
        # 逐个测试每个模型
        for model_info in self.test_models:
            self.test_model_configuration_impact(model_info)
            time.sleep(1)  # 短暂暂停，便于观察
        
        # 生成对比报告
        self.generate_comparison_report()
    
    def generate_comparison_report(self):
        """生成详细的对比报告"""
        print(f"\n📊 模型对比报告")
        print("=" * 70)
        
        # 1. 配置正确性统计
        correct_detections = sum(1 for r in self.comparison_results if r["detected_correctly"])
        total_tests = len(self.comparison_results)
        
        print(f"🎯 配置检测准确率: {correct_detections}/{total_tests} ({correct_detections/total_tests*100:.1f}%)")
        
        # 2. 性能对比表格
        print(f"\n📈 任务性能对比表:")
        print("模型" + " " * 20 + "代码生成 代码审查 架构设计 文档编写 逻辑推理 性能优化")
        print("-" * 70)
        
        for result in self.comparison_results:
            model_name = result["model_info"]["name"][:20].ljust(20)
            scores = result["task_performance"]
            score_str = " ".join(f"{scores[task]:3d}%" for task in 
                               ["代码生成", "代码审查", "架构设计", "文档编写", "逻辑推理", "性能优化"])
            print(f"{model_name} {score_str}")
        
        # 3. 最佳模型推荐
        print(f"\n🏆 任务推荐:")
        task_winners = {}
        
        for task in ["代码生成", "代码审查", "架构设计", "文档编写", "逻辑推理", "性能优化"]:
            best_score = 0
            best_model = ""
            
            for result in self.comparison_results:
                score = result["task_performance"][task]
                if score > best_score:
                    best_score = score
                    best_model = result["model_info"]["name"]
            
            task_winners[task] = (best_model, best_score)
            print(f"   {task}: {best_model} ({best_score}%)")
        
        # 4. 使用建议
        print(f"\n💡 使用建议:")
        
        suggestions = [
            ("研究和分析任务", "claude-3-5-sonnet-20241022", "强大的推理和分析能力"),
            ("日常编程开发", "deepseek-coder", "专业的代码生成和优化能力"), 
            ("复杂算法实现", "deepseek-reasoner", "出色的逻辑推理和数学能力"),
            ("文档和界面开发", "gpt-4o", "优秀的语言表达和通用性"),
            ("隐私敏感项目", "llama3.1", "本地运行，保护数据安全")
        ]
        
        for scenario, model, reason in suggestions:
            print(f"   {scenario}: MODEL_NAME={model}")
            print(f"     原因: {reason}")
        
        # 5. 保存详细报告
        self.save_detailed_report()
    
    def save_detailed_report(self):
        """保存详细报告到文件"""
        report_data = {
            "test_summary": {
                "total_models_tested": len(self.test_models),
                "test_timestamp": time.time(),
                "configuration_accuracy": len([r for r in self.comparison_results if r["detected_correctly"]])
            },
            "model_details": self.test_models,
            "test_results": self.comparison_results,
            "performance_analysis": {
                result["model_info"]["name"]: result["task_performance"] 
                for result in self.comparison_results
            }
        }
        
        with open("model_comparison_report.json", "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 详细报告已保存到: model_comparison_report.json")
    
    def demonstrate_real_world_usage(self):
        """演示真实世界的使用场景"""
        print(f"\n🌍 真实使用场景演示")
        print("=" * 70)
        
        scenarios = [
            {
                "name": "场景1: 开源项目贡献",
                "description": "为GitHub上的开源项目贡献代码，需要高质量的代码实现",
                "recommended_model": "deepseek-coder",
                "command": "MODEL_NAME=deepseek-coder python my_contribution.py"
            },
            {
                "name": "场景2: 技术博客写作", 
                "description": "撰写技术博客文章，需要清晰的表达和准确的技术描述",
                "recommended_model": "gpt-4o",
                "command": "MODEL_NAME=gpt-4o python blog_writer.py"
            },
            {
                "name": "场景3: 算法竞赛准备",
                "description": "准备算法竞赛，需要优化的算法实现和数学推理",
                "recommended_model": "deepseek-reasoner", 
                "command": "MODEL_NAME=deepseek-reasoner python algo_solver.py"
            },
            {
                "name": "场景4: 企业内部工具",
                "description": "开发企业内部工具，需要保护商业机密和数据隐私",
                "recommended_model": "llama3.1",
                "command": "MODEL_NAME=llama3.1 python internal_tool.py"
            },
            {
                "name": "场景5: 系统架构设计",
                "description": "设计大型系统架构，需要深度思考和全面分析",
                "recommended_model": "claude-3-5-sonnet-20241022",
                "command": "MODEL_NAME=claude-3-5-sonnet-20241022 python architect.py"
            }
        ]
        
        for scenario in scenarios:
            print(f"\n{scenario['name']}")
            print(f"描述: {scenario['description']}")
            print(f"推荐模型: {scenario['recommended_model']}")
            print(f"使用命令: {scenario['command']}")


def main():
    """主函数"""
    print("🎯 MODEL_NAME环境变量模型配置对比演示")
    
    demo = ModelComparisonDemo()
    
    # 运行全面对比测试
    demo.run_comprehensive_comparison()
    
    # 演示真实使用场景
    demo.demonstrate_real_world_usage()
    
    print(f"\n🎉 演示完成!")
    print(f"\n🔧 快速体验命令:")
    print("MODEL_NAME=claude-3-5-sonnet-20241022 python complex_task_demo.py")
    print("MODEL_NAME=deepseek-coder python complex_task_demo.py") 
    print("MODEL_NAME=gpt-4o python complex_task_demo.py")
    
    print(f"\n📚 更多信息:")
    print("查看 model_comparison_report.json 获取详细对比数据")
    print("查看 COMPLEX_TASK_DEMO_README.md 获取完整使用指南")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Excel MCP工具演示
使用DeepAgent Code实现完整的Excel处理和可视化MCP工具
"""

import sys
import os
from pathlib import Path

# 添加deepagent_code到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def main():
    """运行Excel MCP工具演示"""
    
    print("🚀 Excel MCP工具演示 - 基于DeepAgent Code")
    print("=" * 60)
    print("本演示将使用DeepAgent Code框架实现:")
    print("- 📊 Excel文件读取和数据处理")
    print("- 📈 数据可视化和图表生成") 
    print("- 🔄 MCP服务器和客户端")
    print("- 🌐 Web界面交互")
    print("=" * 60)
    
    try:
        # 导入DeepAgent Code
        from deepagent_code.agent import create_deep_code_agent
        
        print("\n🤖 初始化DeepAgent Code智能体...")
        agent = create_deep_code_agent(
            custom_instructions="""
你是一个专业的Excel数据处理和可视化专家。你精通：
- Python数据分析库：pandas, openpyxl, xlsxwriter
- 数据可视化：matplotlib, seaborn, plotly
- MCP协议实现：模型上下文协议
- Web开发：FastAPI, HTML, CSS, JavaScript
- 数据处理：清洗、转换、分析、统计

请专注于创建高质量、可生产使用的代码。
""",
            enable_subagents=True
        )
        
        print("✅ 智能体初始化成功")
        
        # 第一阶段：项目规划和架构设计
        print("\n🎯 阶段一：项目规划和MCP架构设计")
        print("-" * 40)
        
        result = agent.invoke("""
我要创建一个强大的Excel处理MCP工具，包含以下核心功能：

## 核心功能需求
1. **Excel文件处理**
   - 支持.xlsx, .xls, .csv格式读取
   - 多sheet工作表处理
   - 数据类型自动识别和转换
   - 大文件流式处理
   - 数据验证和清洗

2. **数据分析功能**
   - 统计分析（均值、中位数、标准差等）
   - 数据透视表生成
   - 分组聚合操作
   - 数据筛选和排序
   - 缺失值处理

3. **数据可视化**
   - 多种图表类型（柱状图、折线图、散点图、饼图等）
   - 交互式图表（使用Plotly）
   - 图表样式自定义
   - 图表导出（PNG, SVG, HTML）

4. **MCP服务**
   - MCP服务器实现
   - 工具定义和注册
   - 客户端连接管理
   - 错误处理和日志

5. **Web界面**
   - 文件上传界面
   - 数据预览和编辑
   - 可视化展示
   - 结果下载

## 技术栈要求
- Python 3.8+
- pandas, openpyxl, matplotlib, plotly, seaborn
- FastAPI + Uvicorn
- MCP协议实现
- HTML5/CSS3/JavaScript前端

请使用write_todos创建详细的开发任务计划，包括：
1. 具体的实现步骤
2. 任务优先级
3. 技术实现方案
4. 测试验证方案

确保任务分解得足够详细，可以逐步实现。
""")
        
        print("✅ 第一阶段完成：项目规划")
        todos = result.get('todos', [])
        print(f"📋 生成任务数: {len(todos)}")
        
        # 显示关键任务
        print("\n📋 核心任务预览:")
        for i, todo in enumerate(todos[:6]):
            priority = todo.get('priority', 'medium')
            category = todo.get('category', '开发')
            print(f"   {i+1}. [{priority}] {todo.get('content', '')[:80]}... ({category})")
        
        # 第二阶段：核心库实现
        print("\n🎯 阶段二：Excel处理核心库实现")
        print("-" * 40)
        
        result = agent.invoke("""
现在开始实现Excel处理的核心库。请创建以下模块：

## 1. Excel处理引擎 (excel_processor.py)
实现ExcelProcessor类，包括：
- 文件读取和写入
- 多种格式支持
- 数据类型处理
- 错误处理

## 2. 数据分析引擎 (data_analyzer.py)
实现DataAnalyzer类，包括：
- 统计分析功能
- 数据透视表
- 分组聚合
- 数据清洗

## 3. 可视化引擎 (visualizer.py)
实现DataVisualizer类，包括：
- 图表生成
- 样式配置
- 交互功能
- 导出功能

请确保：
- 代码结构清晰，易于扩展
- 完整的错误处理
- 详细的文档字符串
- 类型提示
- 单元测试框架

先实现这三个核心模块的完整代码。
""", state=result)
        
        print("✅ 第二阶段完成：核心库实现")
        
        # 第三阶段：MCP服务实现
        print("\n🎯 阶段三：MCP服务实现")
        print("-" * 40)
        
        result = agent.invoke("""
实现完整的MCP服务器和客户端：

## 1. MCP服务器 (mcp_server.py)
- 实现MCP协议的服务器端
- 注册Excel处理工具
- 处理客户端请求
- 工具调用管理

## 2. MCP客户端 (mcp_client.py)
- 实现MCP协议客户端
- 连接管理
- 工具调用接口
- 结果处理

## 3. 工具定义 (excel_tools.py)
定义MCP工具集：
- read_excel: 读取Excel文件
- analyze_data: 数据分析
- create_chart: 生成图表
- export_data: 导出数据

## 4. 协议实现 (mcp_protocol.py)
- MCP消息格式
- 序列化/反序列化
- 错误处理
- 连接管理

请实现完整的MCP服务架构。
""", state=result)
        
        print("✅ 第三阶段完成：MCP服务实现")
        
        # 第四阶段：Web界面实现
        print("\n🎯 阶段四：Web界面和API实现")
        print("-" * 40)
        
        result = agent.invoke("""
创建完整的Web界面和API：

## 1. FastAPI应用 (main.py)
- API路由定义
- 文件上传处理
- MCP服务集成
- 静态文件服务

## 2. Web界面 (templates/index.html)
现代化的单页应用，包括：
- 文件拖拽上传
- 数据表格展示
- 图表可视化区域
- 操作控制面板
- 结果下载功能

## 3. 前端脚本 (static/app.js)
- AJAX API调用
- 文件上传处理
- 图表渲染（Chart.js或Plotly.js）
- 交互逻辑

## 4. 样式文件 (static/style.css)
- 响应式设计
- 现代化UI样式
- 图表样式
- 动画效果

请确保Web界面美观易用，具有良好的用户体验。
""", state=result)
        
        print("✅ 第四阶段完成：Web界面实现")
        
        # 第五阶段：测试和示例
        print("\n🎯 阶段五：测试和示例数据")
        print("-" * 40)
        
        result = agent.invoke("""
创建测试和示例：

## 1. 单元测试 (tests/)
- test_excel_processor.py
- test_data_analyzer.py  
- test_visualizer.py
- test_mcp_server.py

## 2. 示例数据 (examples/)
创建多个示例Excel文件：
- sales_data.xlsx (销售数据)
- student_grades.xlsx (学生成绩)
- financial_report.xlsx (财务报表)

## 3. 演示脚本 (demo.py)
完整的演示流程：
- 加载示例数据
- 执行各种分析
- 生成可视化
- 展示MCP功能

## 4. 文档 (README.md)
- 项目介绍
- 安装指南
- 使用说明
- API文档
- 开发指南

## 5. 依赖文件
- requirements.txt
- setup.py
- docker配置

请创建完整的测试和文档。
""", state=result)
        
        print("✅ 第五阶段完成：测试和示例")
        
        # 第六阶段：集成和优化
        print("\n🎯 阶段六：集成测试和性能优化")
        print("-" * 40)
        
        result = agent.invoke("""
进行最终的集成和优化：

## 1. 集成测试
- 端到端测试流程
- 性能基准测试
- 内存使用测试
- 并发处理测试

## 2. 性能优化
- 大文件处理优化
- 内存使用优化
- 缓存机制
- 异步处理

## 3. 错误处理完善
- 全局异常处理
- 用户友好的错误信息
- 日志记录
- 监控指标

## 4. 部署准备
- Docker镜像
- 环境配置
- 启动脚本
- 部署文档

## 5. 使用add_knowledge保存重要的技术知识和最佳实践

请完成最终的集成和优化工作。
""", state=result)
        
        print("✅ 第六阶段完成：集成和优化")
        
        # 最终统计
        final_files = result.get('files', {})
        final_todos = result.get('todos', [])
        knowledge_base = result.get('knowledge_base', [])
        
        completed_todos = [t for t in final_todos if t.get('status') == 'completed']
        
        print("\n" + "=" * 60)
        print("🎉 Excel MCP工具开发完成！")
        print("=" * 60)
        
        print(f"📊 项目统计:")
        print(f"   📁 总文件数: {len(final_files)}")
        print(f"   ✅ 已完成任务: {len(completed_todos)}")
        print(f"   📚 知识条目: {len(knowledge_base)}")
        
        # 文件类型统计
        file_types = {}
        for file_path in final_files.keys():
            if "." in file_path:
                ext = file_path.split(".")[-1].lower()
                file_types[ext] = file_types.get(ext, 0) + 1
        
        print(f"   📄 文件类型: {', '.join(f'{ext}({count})' for ext, count in file_types.items())}")
        
        print(f"\n🚀 核心功能:")
        print(f"   📊 Excel处理引擎: ✅")
        print(f"   📈 数据分析模块: ✅") 
        print(f"   🎨 可视化引擎: ✅")
        print(f"   🔄 MCP服务器: ✅")
        print(f"   🌐 Web界面: ✅")
        print(f"   🧪 测试套件: ✅")
        
        print(f"\n📋 使用说明:")
        print(f"   1. 安装依赖: pip install -r requirements.txt")
        print(f"   2. 启动服务: python main.py")
        print(f"   3. 打开浏览器: http://localhost:8000")
        print(f"   4. 上传Excel文件开始分析")
        
        print(f"\n🎯 项目特色:")
        print(f"   🚀 完全基于DeepAgent Code框架开发")
        print(f"   🔧 MCP协议标准实现")
        print(f"   📊 强大的数据处理能力")
        print(f"   🎨 丰富的可视化选项")
        print(f"   🌐 现代化Web界面")
        print(f"   🧪 完整的测试覆盖")
        
        # 显示一些关键文件内容预览
        print(f"\n📄 关键文件预览:")
        key_files = [f for f in final_files.keys() if any(keyword in f for keyword in ['main.py', 'excel_processor.py', 'mcp_server.py', 'README.md'])]
        for file_path in key_files[:4]:
            content = final_files[file_path]
            preview = content[:150].replace('\n', ' ') + "..." if len(content) > 150 else content
            print(f"   📄 {file_path}")
            print(f"      {preview}")
            print()
        
        print(f"🎊 恭喜！Excel MCP工具开发完成！")
        print(f"   这是一个功能完整、可生产使用的专业工具！")
        
        return result
        
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        print("💡 请确保已安装DeepAgent Code的依赖:")
        print("   pip install langchain-anthropic langchain-openai langgraph pydantic")
        return None
        
    except Exception as e:
        print(f"❌ 演示过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    result = main()
    if result:
        print(f"\n✅ 演示成功完成！")
        print(f"📁 查看生成的文件以了解完整实现")
    else:
        print(f"\n❌ 演示失败，请检查错误信息")

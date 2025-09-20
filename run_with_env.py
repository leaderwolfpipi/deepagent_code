"""
使用 deepagent_code/.env 配置运行电商平台演示
"""

import os
import sys
from pathlib import Path

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def load_env_file(env_path: str):
    """加载.env文件中的环境变量"""
    if not os.path.exists(env_path):
        print(f"❌ 环境文件不存在: {env_path}")
        return False
    
    print(f"📁 加载环境文件: {env_path}")
    
    with open(env_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                try:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    # 移除引号
                    if value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    elif value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    
                    os.environ[key] = value
                    print(f"✅ 设置环境变量: {key}")
                    
                except Exception as e:
                    print(f"⚠️ 第{line_num}行格式错误: {line} - {e}")
    
    return True

def main():
    """主函数"""
    print("🚀 DeepAgent Code 电商平台演示 (使用 .env 配置)")
    print("=" * 60)
    
    # 加载 deepagent_code/.env 文件
    env_path = "deepagent_code/.env"
    if not load_env_file(env_path):
        return
    
    print("\n🔍 检查环境变量配置:")
    
    # 检查关键环境变量
    required_vars = ["OPENAI_API_KEY", "OPENAI_BASE_URL"]
    missing_vars = []
    
    for var in required_vars:
        value = os.environ.get(var)
        if value:
            # 隐藏API密钥的部分内容
            if "API_KEY" in var:
                display_value = value[:10] + "..." + value[-5:] if len(value) > 15 else "***"
            else:
                display_value = value
            print(f"✅ {var}: {display_value}")
        else:
            print(f"❌ {var}: 未设置")
            missing_vars.append(var)
    
    # 检查可选环境变量
    optional_vars = ["MODEL_NAME", "ANTHROPIC_API_KEY"]
    for var in optional_vars:
        value = os.environ.get(var)
        if value:
            if "API_KEY" in var:
                display_value = value[:10] + "..." + value[-5:] if len(value) > 15 else "***"
            else:
                display_value = value
            print(f"✅ {var}: {display_value}")
        else:
            print(f"⚪ {var}: 未设置 (可选)")
    
    if missing_vars:
        print(f"\n❌ 缺少必需的环境变量: {', '.join(missing_vars)}")
        print("请检查 deepagent_code/.env 文件配置")
        return
    
    print("\n🎯 开始运行电商平台演示...")
    print("-" * 40)
    
    # 导入并运行演示
    try:
        # 导入演示模块
        from deepagent_code.examples.working_ecommerce_demo import demonstrate_deepagent_ecommerce
        
        # 运行演示
        result = demonstrate_deepagent_ecommerce()
        
        print("\n✅ 演示完成!")
        if result:
            files_count = len(result.get('files', {}))
            todos_count = len(result.get('todos', []))
            print(f"📊 生成文件: {files_count} 个")
            print(f"📋 规划任务: {todos_count} 个")
            
    except Exception as e:
        print(f"\n❌ 演示运行失败: {str(e)}")
        import traceback
        traceback.print_exc()
        
        print(f"\n💡 故障排除建议:")
        print(f"1. 检查网络连接")
        print(f"2. 验证API密钥是否正确")
        print(f"3. 确认API端点是否可用")

if __name__ == "__main__":
    main()

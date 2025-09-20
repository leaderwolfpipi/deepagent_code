#!/bin/bash
# DeepAgent CLI 快速启动脚本

echo "🚀 DeepAgent CLI 快速启动"
echo "=========================="

# 检查Python版本
python_version=$(python3 --version 2>&1)
echo "✅ Python版本: $python_version"

# 检查文件是否存在
if [ ! -f "deepagent" ]; then
    echo "❌ 错误: deepagent 脚本不存在"
    exit 1
fi

# 给予可执行权限
chmod +x deepagent
echo "✅ 设置可执行权限"

# 检查是否已安装
if [ ! -f "$HOME/.local/bin/deepagent" ]; then
    echo "🔧 检测到未安装，正在运行安装脚本..."
    python3 install_deepagent_cli.py
fi

# 检查是否已配置
config_file="$HOME/.env"
if [ ! -f "$config_file" ]; then
    echo "⚙️ 检测到未配置API密钥，请配置..."
    ./deepagent configure
fi

# 测试配置
echo "🧪 测试配置..."
./deepagent test

echo ""
echo "🎉 准备完成！"
echo "📋 可用命令:"
echo "  ./deepagent          # 启动交互模式"
echo "  ./deepagent help     # 查看帮助"
echo "  ./deepagent version  # 查看版本"
echo ""
echo "💡 现在可以运行: ./deepagent"


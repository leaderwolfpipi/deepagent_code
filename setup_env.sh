#!/bin/bash
# DeepAgent CLI 环境变量设置脚本

echo "🔧 DeepAgent CLI 环境变量设置"
echo "=============================="

# 检查是否有现有的API密钥
if [ -n "$ANTHROPIC_API_KEY" ]; then
    echo "✅ 检测到 ANTHROPIC_API_KEY 环境变量"
    export ANTHROPIC_API_KEY="$ANTHROPIC_API_KEY"
fi

if [ -n "$OPENAI_API_KEY" ]; then
    echo "✅ 检测到 OPENAI_API_KEY 环境变量" 
    export OPENAI_API_KEY="$OPENAI_API_KEY"
fi

if [ -n "$OPENAI_BASE_URL" ]; then
    echo "✅ 检测到 OPENAI_BASE_URL 环境变量"
    export OPENAI_BASE_URL="$OPENAI_BASE_URL"
fi

# 如果没有任何API密钥，提示用户设置
if [ -z "$ANTHROPIC_API_KEY" ] && [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  未检测到API密钥环境变量"
    echo ""
    echo "请设置以下环境变量之一："
    echo "  export ANTHROPIC_API_KEY='your-anthropic-key'"
    echo "  export OPENAI_API_KEY='your-openai-key'"
    echo ""
    echo "或者使用DeepSeek:"
    echo "  export OPENAI_API_KEY='your-deepseek-key'"
    echo "  export OPENAI_BASE_URL='https://api.deepseek.com/v1'"
    echo ""
    echo "然后重新运行此脚本"
    exit 1
fi

echo ""
echo "🚀 环境变量已设置，现在可以使用 DeepAgent CLI："
echo "   ./deepagent"
echo ""

# 可选：直接启动CLI
read -p "是否现在启动 DeepAgent CLI? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    ./deepagent
fi

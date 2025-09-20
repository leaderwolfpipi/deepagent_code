#!/bin/bash
# 依赖项哈希验证脚本

# 预定义的哈希值（实际使用中应从可信来源获取）
EXPECTED_HASH="a1b2c3d4e5f6..."
FILE_TO_CHECK="dependency.tar.gz"

# 计算文件的哈希值
ACTUAL_HASH=$(sha256sum "$FILE_TO_CHECK" | cut -d ' ' -f 1)

# 比较哈希值
if [ "$EXPECTED_HASH" = "$ACTUAL_HASH" ]; then
  echo "验证成功：文件完整性已确认"
  exit 0
else
  echo "验证失败：文件可能已被篡改！"
  echo "预期哈希值: $EXPECTED_HASH"
  echo "实际哈希值: $ACTUAL_HASH"
  exit 1
fi
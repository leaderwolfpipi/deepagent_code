#!/usr/bin/env python3
"""
直接测试自动推进功能 - 模拟真实用户输入
"""

import subprocess
import sys
import time
import select
import os

def test_with_real_input():
    """用真实输入测试自动推进"""
    print("🚀 测试自动推进功能")
    
    # 创建管道
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("设计一个简单的计算器应用，包含基本的加减乘除功能\n/quit\n")
        input_file = f.name
    
    try:
        # 运行CLI并重定向输入
        process = subprocess.Popen([
            sys.executable, "enhanced_deepagent_cli.py"
        ],
        stdin=open(input_file, 'r'),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
        )
        
        # 读取输出，但限制时间
        output_lines = []
        start_time = time.time()
        
        while time.time() - start_time < 20:  # 20秒超时
            if process.poll() is not None:  # 进程结束
                break
                
            try:
                # 非阻塞读取
                line = process.stdout.readline()
                if line:
                    output_lines.append(line)
                    print(f"📝 {line.rstrip()}")  # 实时显示输出
                    
                    # 检查关键事件
                    if "执行任务:" in line:
                        print("🔄 发现任务执行！")
                    elif "任务进度:" in line and "0/" not in line:
                        print("📊 发现进度更新！")
                    elif "自动推进" in line or "自动继续" in line:
                        print("⚡ 发现自动推进！")
                else:
                    time.sleep(0.1)
                    
            except:
                break
        
        # 终止进程
        if process.poll() is None:
            process.terminate()
            time.sleep(1)
            if process.poll() is None:
                process.kill()
        
        # 收集剩余输出
        try:
            remaining, _ = process.communicate(timeout=2)
            if remaining:
                output_lines.extend(remaining.split('\n'))
        except:
            pass
            
        full_output = '\n'.join(output_lines)
        
        print("\n" + "="*60)
        print("📊 分析结果:")
        
        # 分析关键指标
        indicators = {
            "智能体初始化": "智能体初始化成功" in full_output,
            "自动模式启用": "自动执行模式已启用" in full_output,
            "需求分析": "正在分析需求" in full_output,
            "任务规划": any(keyword in full_output for keyword in ["任务列表", "规划", "分析项目", "设计", "实现"]),
            "任务执行": "执行任务:" in full_output,
            "自动推进": any(keyword in full_output for keyword in ["自动推进", "自动继续", "开始执行第一个任务"]),
            "进度更新": "任务进度:" in full_output
        }
        
        # 特别检查进度变化
        progress_lines = [line for line in full_output.split('\n') if '任务进度:' in line]
        progress_different = len(set(progress_lines)) > 1 if len(progress_lines) > 1 else False
        
        if progress_different:
            indicators["进度变化"] = True
            print("📈 发现进度变化：")
            for i, line in enumerate(set(progress_lines)):
                print(f"  {i+1}. {line.strip()}")
        
        passed = sum(indicators.values())
        total = len(indicators)
        
        print(f"\n✅ 通过指标: {passed}/{total}")
        for name, status in indicators.items():
            icon = "✅" if status else "❌"
            print(f"  {icon} {name}")
        
        success = passed >= total * 0.7  # 70%通过率
        
        print(f"\n{'🎉 测试通过！' if success else '⚠️ 测试部分通过' if passed >= total * 0.5 else '❌ 测试失败'}")
        
        if not success:
            print("\n🔍 输出样本（最后300字符）:")
            print("-" * 30)
            print(full_output[-300:])
        
        return success
        
    finally:
        # 清理临时文件
        if os.path.exists(input_file):
            os.unlink(input_file)

if __name__ == "__main__":
    success = test_with_real_input()
    sys.exit(0 if success else 1)

#!/usr/bin/env python3
"""
快速测试自动推进功能
"""
import subprocess
import sys
import signal
import time
import threading

def run_quick_test():
    print("🚀 快速测试Enhanced DeepAgent CLI")
    
    # 测试输入
    test_input = """设计一个简单的计算器应用
/quit
"""
    
    process = subprocess.Popen([
        sys.executable, "enhanced_deepagent_cli.py"
    ], 
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,  # 合并stderr到stdout
    text=True
    )
    
    # 10秒后强制终止
    def timeout_kill():
        time.sleep(10)
        if process.poll() is None:
            print("\n⏰ 10秒超时，终止进程")
            process.terminate()
            time.sleep(1)
            if process.poll() is None:
                process.kill()
    
    timeout_thread = threading.Thread(target=timeout_kill)
    timeout_thread.daemon = True
    timeout_thread.start()
    
    # 发送输入并获取输出
    try:
        stdout, _ = process.communicate(input=test_input, timeout=12)
        output = stdout
    except subprocess.TimeoutExpired:
        process.kill()
        output = "测试超时"
    
    print("📋 CLI输出:")
    print("=" * 50)
    print(output)
    print("=" * 50)
    
    # 分析关键指标
    auto_indicators = [
        "⚡ 自动执行模式已启用",
        "⚡ 自动执行模式已启用，开始执行任务",
        "⚡ 开始执行第一个任务",
        "执行任务:",
        "自动推进",
        "自动继续"
    ]
    
    task_indicators = [
        "分析项目需求",
        "设计系统架构", 
        "实现用户界面",
        "任务进度:",
        "📋 任务进度:"
    ]
    
    auto_count = sum(1 for indicator in auto_indicators if indicator in output)
    task_count = sum(1 for indicator in task_indicators if indicator in output)
    
    # 检查进度变化
    progress_lines = [line for line in output.split('\n') if '任务进度:' in line]
    progress_changed = len(set(progress_lines)) > 1 if len(progress_lines) > 1 else False
    
    print(f"""
🔍 分析结果:
  ⚡ 自动推进指标: {auto_count}/{len(auto_indicators)}
  📋 任务规划指标: {task_count}/{len(task_indicators)} 
  📊 进度更新: {len(progress_lines)} 次 {'(有变化)' if progress_changed else '(无变化)'}
  
{'🎉 自动推进功能正常!' if auto_count >= 1 and (task_count >= 2 or progress_changed) else '⚠️ 自动推进需要改进' if auto_count >= 1 else '❌ 自动推进未启动'}
""")
    
    return auto_count >= 1 and (task_count >= 2 or progress_changed)

if __name__ == "__main__":
    success = run_quick_test()
    sys.exit(0 if success else 1)

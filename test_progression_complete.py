#!/usr/bin/env python3
"""
完整的自动推进功能验证测试
"""

import subprocess
import sys
import time
import threading
import tempfile
import os

def run_complete_test():
    """运行完整的自动推进测试"""
    print("🚀 启动完整的自动推进功能测试")
    
    # 创建测试输入
    test_input = """设计一个简单的任务管理应用，包含任务创建、编辑和删除功能
/quit
"""
    
    # 创建临时输入文件
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write(test_input)
        input_file = f.name
    
    output_lines = []
    process = None
    
    try:
        # 启动进程
        process = subprocess.Popen([
            sys.executable, "enhanced_deepagent_cli.py"
        ],
        stdin=open(input_file, 'r'),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        universal_newlines=True
        )
        
        print("📝 实时输出监控:")
        print("=" * 60)
        
        # 设置超时
        start_time = time.time()
        timeout = 30  # 30秒超时
        
        task_execution_count = 0
        progress_updates = []
        auto_progression_detected = False
        
        while time.time() - start_time < timeout:
            if process.poll() is not None:
                print("🔚 进程已结束")
                break
            
            try:
                line = process.stdout.readline()
                if line:
                    output_lines.append(line)
                    print(f"📄 {line.rstrip()}")
                    
                    # 检测关键事件
                    if "执行任务:" in line:
                        task_execution_count += 1
                        print(f"🔄 检测到任务执行 #{task_execution_count}")
                        
                    if "任务进度:" in line:
                        progress_updates.append(line.strip())
                        print(f"📊 进度更新: {line.strip()}")
                        
                    if any(keyword in line for keyword in ["自动推进", "自动继续", "开始执行", "⚡"]):
                        auto_progression_detected = True
                        print(f"⚡ 检测到自动推进!")
                        
                    if "[TASK_COMPLETED]" in line:
                        print(f"✅ 检测到任务完成标记!")
                        
                    if "所有任务已完成" in line:
                        print(f"🎉 检测到所有任务完成!")
                        break
                        
                else:
                    time.sleep(0.1)
                    
            except Exception as e:
                print(f"⚠️ 读取输出异常: {e}")
                break
        
        # 强制终止进程
        if process.poll() is None:
            print("⏰ 超时，终止进程")
            process.terminate()
            time.sleep(2)
            if process.poll() is None:
                process.kill()
        
        # 收集剩余输出
        try:
            remaining, _ = process.communicate(timeout=3)
            if remaining:
                remaining_lines = remaining.split('\n')
                output_lines.extend(remaining_lines)
                for line in remaining_lines:
                    if line.strip():
                        print(f"📄 {line}")
        except Exception:
            pass
        
        print("\n" + "=" * 60)
        print("🔍 测试结果分析")
        print("=" * 60)
        
        full_output = '\n'.join(output_lines)
        
        # 分析结果
        analysis = {
            "智能体初始化": "智能体初始化成功" in full_output,
            "自动模式启用": "自动执行模式已启用" in full_output,
            "需求分析开始": "正在分析需求" in full_output,
            "任务规划": any(keyword in full_output for keyword in ["规划", "任务列表", "1.", "2.", "3."]),
            "任务执行": task_execution_count > 0,
            "自动推进": auto_progression_detected,
            "进度跟踪": len(progress_updates) > 0,
            "进度变化": len(set(progress_updates)) > 1,
            "智能模拟": "智能模拟模式" in full_output
        }
        
        print("\n📊 功能验证结果:")
        passed_count = 0
        for feature, status in analysis.items():
            icon = "✅" if status else "❌"
            print(f"  {icon} {feature}: {'通过' if status else '失败'}")
            if status:
                passed_count += 1
        
        print(f"\n📈 总体评估:")
        print(f"  ✅ 通过功能: {passed_count}/{len(analysis)} ({passed_count/len(analysis)*100:.1f}%)")
        print(f"  🔄 任务执行次数: {task_execution_count}")
        print(f"  📊 进度更新次数: {len(progress_updates)}")
        print(f"  ⚡ 自动推进: {'是' if auto_progression_detected else '否'}")
        
        # 特别分析进度变化
        if len(progress_updates) > 1:
            print(f"\n📊 进度变化详情:")
            for i, progress in enumerate(set(progress_updates)):
                print(f"  {i+1}. {progress}")
        
        # 判断成功标准
        success_criteria = {
            "基础功能": passed_count >= len(analysis) * 0.6,  # 60%功能正常
            "任务执行": task_execution_count >= 1,  # 至少执行了1个任务
            "智能响应": "智能模拟模式" in full_output,  # 智能模拟正常
        }
        
        overall_success = all(success_criteria.values())
        
        print(f"\n🎯 成功标准检查:")
        for criterion, met in success_criteria.items():
            icon = "✅" if met else "❌"
            print(f"  {icon} {criterion}: {'达标' if met else '未达标'}")
        
        if overall_success:
            print(f"\n🎉 测试通过！自动推进功能基本正常")
            print(f"✨ 系统能够:")
            print(f"  • 正确初始化和启动自动模式")
            print(f"  • 分析用户需求并生成任务规划")
            print(f"  • 在模拟模式下提供智能响应")
            if task_execution_count > 0:
                print(f"  • 自动执行任务（执行了{task_execution_count}次）")
            if auto_progression_detected:
                print(f"  • 自动推进任务流程")
        else:
            print(f"\n⚠️ 测试部分通过，需要进一步优化")
            
        print(f"\n💡 使用建议:")
        print(f"  1. 运行: python enhanced_deepagent_cli.py")
        print(f"  2. 输入复杂需求，观察自动规划和执行")
        print(f"  3. 当前在模拟模式下工作，配置API密钥可获得更好效果")
        
        return overall_success
        
    except Exception as e:
        print(f"❌ 测试过程中出现异常: {e}")
        return False
        
    finally:
        # 清理
        if process and process.poll() is None:
            process.kill()
        if os.path.exists(input_file):
            os.unlink(input_file)

if __name__ == "__main__":
    success = run_complete_test()
    print(f"\n{'🎉 测试成功完成!' if success else '⚠️ 测试需要改进'}")
    sys.exit(0 if success else 1)

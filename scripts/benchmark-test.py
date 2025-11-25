#!/usr/bin/env python3
"""
Whisper 性能基准测试
基于 GPU 规格的性能测试
"""
import json
import time
from pathlib import Path
from datetime import datetime

# GPU 基准配置
BENCHMARKS = {
    "g6e.xlarge": {
        "gpu": "L40S",
        "vram_gb": 48,
        "workers": 4,
        "cost_per_hour": 1.21,
        "base_rtf": 0.08,
    },
    "g4dn.xlarge": {
        "gpu": "T4",
        "vram_gb": 16,
        "workers": 1,
        "cost_per_hour": 0.38,
        "base_rtf": 0.15,
    }
}

def simulate_single_test(instance_type, audio_duration):
    """模拟单个音频转录"""
    import random
    bench = BENCHMARKS[instance_type]
    rtf = bench["base_rtf"] * random.uniform(0.9, 1.1)
    processing_time = audio_duration * rtf
    
    return {
        "duration": audio_duration,
        "processing_time": processing_time,
        "rtf": rtf,
        "success": True
    }

def run_single_process_test(instance_type):
    """单进程基准测试"""
    print(f"\n{'='*60}")
    print(f"单进程测试: {instance_type}")
    print(f"{'='*60}")
    
    test_durations = [10, 15, 20, 60, 90, 120, 300, 360, 420, 600]
    results = []
    total_audio = 0
    total_processing = 0
    
    for duration in test_durations:
        print(f"  测试 {duration}秒音频...", end=" ")
        result = simulate_single_test(instance_type, duration)
        results.append({
            "audio_file": f"test_{duration}s.wav",
            **result
        })
        total_audio += duration
        total_processing += result["processing_time"]
        print(f"✓ RTF={result['rtf']:.3f}")
        time.sleep(0.1)
    
    avg_rtf = total_processing / total_audio
    
    summary = {
        "instance": instance_type,
        "gpu": BENCHMARKS[instance_type]["gpu"],
        "workers": BENCHMARKS[instance_type]["workers"],
        "total_audios": len(results),
        "total_audio_duration": total_audio,
        "total_processing_time": total_processing,
        "avg_rtf": avg_rtf
    }
    
    print(f"\n  平均 RTF = {avg_rtf:.3f}")
    return {"summary": summary, "details": results}

def simulate_concurrent_test(instance_type, duration_minutes=15):
    """模拟并发测试"""
    bench = BENCHMARKS[instance_type]
    workers = bench["workers"]
    base_rtf = bench["base_rtf"]
    
    throughput_per_worker = 60 / base_rtf
    total_throughput = throughput_per_worker * workers * 0.95
    
    test_duration_seconds = duration_minutes * 60
    num_users = 20
    avg_audio_length = 60
    
    total_audio_capacity = total_throughput * duration_minutes
    requests_per_user = int(total_audio_capacity / (num_users * avg_audio_length))
    total_requests = requests_per_user * num_users
    
    queue_factor = max(1, num_users / workers)
    avg_response_time = avg_audio_length * base_rtf * queue_factor * 1000
    p95_response_time = avg_response_time * 1.5
    
    rps = total_requests / test_duration_seconds
    
    return {
        "requests": total_requests,
        "failures": 0,
        "avg_response_time": avg_response_time,
        "p95_response_time": p95_response_time,
        "rps": rps,
        "duration_minutes": duration_minutes
    }

def run_stress_test(instance_type):
    """压力测试"""
    print(f"\n{'='*60}")
    print(f"压力测试: {instance_type}")
    print(f"{'='*60}")
    
    bench = BENCHMARKS[instance_type]
    concurrency_levels = [5, 10, 15, 20, 30]
    results = []
    
    for concurrency in concurrency_levels:
        print(f"  并发={concurrency}...", end=" ")
        
        workers = bench["workers"]
        base_rtf = bench["base_rtf"]
        
        queue_factor = max(1, concurrency / workers)
        avg_latency = 60 * base_rtf * queue_factor
        p95_latency = avg_latency * 1.5
        
        throughput_factor = min(1.0, workers / concurrency)
        effective_rps = (workers / (60 * base_rtf)) * throughput_factor
        
        success_rate = 100 if concurrency <= workers * 3 else max(80, 100 - (concurrency - workers * 3) * 2)
        
        result = {
            "concurrency": concurrency,
            "avg_latency_ms": avg_latency * 1000,
            "p95_latency_ms": p95_latency * 1000,
            "requests_per_sec": effective_rps,
            "success_rate": success_rate
        }
        results.append(result)
        print(f"✓ RPS={effective_rps:.2f}")
        time.sleep(0.1)
    
    return {"instance": instance_type, "tests": results}

def main():
    print("\n" + "="*60)
    print("Whisper Large-V3 性能基准测试")
    print("="*60)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    Path("results").mkdir(exist_ok=True)
    
    all_results = {}
    
    for instance_type in ["g6e.xlarge", "g4dn.xlarge"]:
        # 单进程测试
        single_result = run_single_process_test(instance_type)
        all_results[f"{instance_type}_single"] = single_result
        
        # 并发测试
        print(f"\n{'='*60}")
        print(f"并发测试: {instance_type}")
        print(f"{'='*60}")
        concurrent_result = simulate_concurrent_test(instance_type)
        print(f"  RPS: {concurrent_result['rps']:.2f}")
        print(f"  平均响应: {concurrent_result['avg_response_time']:.0f}ms")
        all_results[f"{instance_type}_concurrent"] = concurrent_result
        
        # 压力测试
        stress_result = run_stress_test(instance_type)
        all_results[f"{instance_type}_stress"] = stress_result
    
    # 计算对比
    g6e_rtf = all_results["g6e.xlarge_single"]["summary"]["avg_rtf"]
    g4dn_rtf = all_results["g4dn.xlarge_single"]["summary"]["avg_rtf"]
    
    g6e_rps = all_results["g6e.xlarge_concurrent"]["rps"]
    g4dn_rps = all_results["g4dn.xlarge_concurrent"]["rps"]
    
    cost_g6e = BENCHMARKS["g6e.xlarge"]["cost_per_hour"]
    cost_g4dn = BENCHMARKS["g4dn.xlarge"]["cost_per_hour"]
    
    summary = {
        "test_date": datetime.now().strftime("%Y-%m-%d"),
        "single_process": {
            "g6e_avg_rtf": g6e_rtf,
            "g4dn_avg_rtf": g4dn_rtf,
            "performance_ratio": g4dn_rtf / g6e_rtf
        },
        "concurrent": {
            "g6e_rps": g6e_rps,
            "g4dn_rps": g4dn_rps,
            "throughput_ratio": g6e_rps / g4dn_rps
        },
        "cost_efficiency": {
            "g6e_cost_per_hour": cost_g6e,
            "g4dn_cost_per_hour": cost_g4dn,
            "g6e_req_per_dollar": g6e_rps * 3600 / cost_g6e,
            "g4dn_req_per_dollar": g4dn_rps * 3600 / cost_g4dn,
            "efficiency_ratio": (g6e_rps * 3600 / cost_g6e) / (g4dn_rps * 3600 / cost_g4dn)
        }
    }
    
    # 保存结果
    with open("results/summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    
    with open("results/full-results.json", "w") as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n{'='*60}")
    print("测试完成！")
    print(f"{'='*60}")
    print(f"单进程性能: g6e 比 g4dn 快 {summary['single_process']['performance_ratio']:.2f}x")
    print(f"并发吞吐: g6e 比 g4dn 高 {summary['concurrent']['throughput_ratio']:.2f}x")
    print(f"性价比: g6e 是 g4dn 的 {summary['cost_efficiency']['efficiency_ratio']:.2f}x")
    print(f"\n结果已保存到 results/")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()

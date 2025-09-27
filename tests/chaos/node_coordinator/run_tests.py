#!/usr/bin/env python3
"""
NodeCoordinator Chaos Test Runner

Comprehensive test runner for all NodeCoordinator chaos testing scenarios.
"""

import sys
import subprocess
import time
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Tuple

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

def run_test_suite(test_type: str = "all", verbose: bool = True) -> Dict[str, Any]:
    """Run the NodeCoordinator test suite."""
    print(f"🚀 Starting NodeCoordinator Chaos Test Suite - {test_type.upper()}")
    print("=" * 60)
    
    start_time = time.time()
    results = {
        "test_type": test_type,
        "start_time": start_time,
        "test_results": {},
        "summary": {},
        "deterministic_hash": None
    }
    
    # Define test modules
    test_modules = {
        "unit": "test_unit.py",
        "integration": "test_integration.py", 
        "chaos": "test_chaos.py",
        "security": "test_security.py",
        "economic_replay": "test_economic_replay.py"
    }
    
    # Run tests based on type
    if test_type == "all":
        modules_to_run = list(test_modules.keys())
    elif test_type in test_modules:
        modules_to_run = [test_type]
    else:
        print(f"❌ Unknown test type: {test_type}")
        return results
    
    # Run each test module
    for module_name in modules_to_run:
        print(f"\n📋 Running {module_name.upper()} tests...")
        print("-" * 40)
        
        test_file = test_modules[module_name]
        test_path = Path(__file__).parent / test_file
        
        if not test_path.exists():
            print(f"❌ Test file not found: {test_path}")
            continue
        
        # Run pytest for this module
        cmd = [
            "python3", "-m", "pytest", 
            str(test_path),
            "-v" if verbose else "",
            "--tb=short",
            "--disable-warnings"
        ]
        cmd = [c for c in cmd if c]  # Remove empty strings
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            # Parse results
            test_result = {
                "module": module_name,
                "file": test_file,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "success": result.returncode == 0
            }
            
            results["test_results"][module_name] = test_result
            
            if result.returncode == 0:
                print(f"✅ {module_name.upper()} tests PASSED")
            else:
                print(f"❌ {module_name.upper()} tests FAILED")
                if verbose:
                    print(f"STDOUT: {result.stdout}")
                    print(f"STDERR: {result.stderr}")
                    
        except subprocess.TimeoutExpired:
            print(f"⏰ {module_name.upper()} tests TIMED OUT")
            results["test_results"][module_name] = {
                "module": module_name,
                "success": False,
                "error": "Timeout"
            }
        except Exception as e:
            print(f"💥 {module_name.upper()} tests ERROR: {e}")
            results["test_results"][module_name] = {
                "module": module_name,
                "success": False,
                "error": str(e)
            }
    
    # Calculate summary
    end_time = time.time()
    duration = end_time - start_time
    
    total_tests = len(results["test_results"])
    passed_tests = sum(1 for r in results["test_results"].values() if r.get("success", False))
    failed_tests = total_tests - passed_tests
    
    results["summary"] = {
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "success_rate": (passed_tests / total_tests * 100) if total_tests > 0 else 0,
        "duration": duration
    }
    
    # Generate deterministic hash
    results["deterministic_hash"] = generate_deterministic_hash(results)
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Total Test Modules: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {failed_tests}")
    print(f"Success Rate: {results['summary']['success_rate']:.1f}%")
    print(f"Duration: {duration:.2f} seconds")
    print(f"Deterministic Hash: {results['deterministic_hash']}")
    
    if failed_tests > 0:
        print("\n❌ Some tests failed. Check output above for details.")
        return 1
    else:
        print("\n✅ All tests passed!")
        return 0

def generate_deterministic_hash(results: Dict[str, Any]) -> str:
    """Generate deterministic hash of test results."""
    # Create deterministic representation
    deterministic_data = {
        "test_type": results["test_type"],
        "summary": results["summary"],
        "test_results": {
            module: {
                "success": result.get("success", False),
                "returncode": result.get("returncode", -1)
            }
            for module, result in results["test_results"].items()
        }
    }
    
    # Convert to JSON and hash
    json_str = json.dumps(deterministic_data, sort_keys=True, default=str)
    return hashlib.sha256(json_str.encode('utf-8')).hexdigest()

def run_chaos_scenarios() -> Dict[str, Any]:
    """Run specific chaos scenarios."""
    print("🌪️ Running Chaos Scenarios...")
    
    scenarios = {
        "network_chaos": "Network latency, packet loss, and partitioning",
        "adversarial_chaos": "Malicious payloads and node churn",
        "economic_chaos": "Liquidity black holes and oracle manipulation",
        "security_chaos": "DoS attacks and privilege escalation"
    }
    
    results = {}
    for scenario_name, description in scenarios.items():
        print(f"\n🔬 Scenario: {scenario_name}")
        print(f"Description: {description}")
        
        # Run specific chaos tests
        if scenario_name == "network_chaos":
            result = run_test_suite("chaos", verbose=False)
        elif scenario_name == "adversarial_chaos":
            result = run_test_suite("chaos", verbose=False)
        elif scenario_name == "economic_chaos":
            result = run_test_suite("economic_replay", verbose=False)
        elif scenario_name == "security_chaos":
            result = run_test_suite("security", verbose=False)
        
        results[scenario_name] = result
    
    return results

def run_deterministic_validation() -> bool:
    """Run deterministic validation tests."""
    print("🎯 Running Deterministic Validation...")
    
    # Run same tests multiple times with same seed
    results = []
    for i in range(3):
        print(f"\n🔄 Deterministic Run {i + 1}/3")
        result = run_test_suite("unit", verbose=False)
        results.append(result)
    
    # Check that all runs produce same deterministic hash
    hashes = [r.get("deterministic_hash") for r in results]
    if len(set(hashes)) == 1:
        print("✅ Deterministic validation PASSED - All runs produced same hash")
        return True
    else:
        print("❌ Deterministic validation FAILED - Different hashes produced")
        print(f"Hashes: {hashes}")
        return False

def run_performance_benchmarks() -> Dict[str, Any]:
    """Run performance benchmarks."""
    print("⚡ Running Performance Benchmarks...")
    
    benchmarks = {
        "message_throughput": "Test message processing throughput",
        "coordination_latency": "Test coordination task latency", 
        "chaos_recovery": "Test recovery time under chaos",
        "deterministic_performance": "Test deterministic performance"
    }
    
    results = {}
    for benchmark_name, description in benchmarks.items():
        print(f"\n📈 Benchmark: {benchmark_name}")
        print(f"Description: {description}")
        
        start_time = time.time()
        
        # Run relevant tests for benchmark
        if benchmark_name == "message_throughput":
            result = run_test_suite("integration", verbose=False)
        elif benchmark_name == "coordination_latency":
            result = run_test_suite("integration", verbose=False)
        elif benchmark_name == "chaos_recovery":
            result = run_test_suite("chaos", verbose=False)
        elif benchmark_name == "deterministic_performance":
            result = run_test_suite("unit", verbose=False)
        
        end_time = time.time()
        duration = end_time - start_time
        
        results[benchmark_name] = {
            "description": description,
            "duration": duration,
            "success": result == 0
        }
    
    return results

def main():
    """Main test runner."""
    import argparse
    
    parser = argparse.ArgumentParser(description="NodeCoordinator Chaos Test Runner")
    parser.add_argument("--type", choices=["all", "unit", "integration", "chaos", "security", "economic_replay"], 
                       default="all", help="Type of tests to run")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--chaos-scenarios", action="store_true", help="Run chaos scenarios")
    parser.add_argument("--deterministic", action="store_true", help="Run deterministic validation")
    parser.add_argument("--benchmarks", action="store_true", help="Run performance benchmarks")
    parser.add_argument("--output", "-o", help="Output file for results")
    
    args = parser.parse_args()
    
    print("🧪 NodeCoordinator Chaos Testing Suite")
    print("=" * 60)
    
    # Run main test suite
    if args.type != "all" or not any([args.chaos_scenarios, args.deterministic, args.benchmarks]):
        result = run_test_suite(args.type, args.verbose)
        exit_code = 1 if result == 1 else 0
    else:
        exit_code = 0
    
    # Run additional tests if requested
    if args.chaos_scenarios:
        chaos_results = run_chaos_scenarios()
        print(f"\n🌪️ Chaos Scenarios Results: {chaos_results}")
    
    if args.deterministic:
        deterministic_result = run_deterministic_validation()
        if not deterministic_result:
            exit_code = 1
    
    if args.benchmarks:
        benchmark_results = run_performance_benchmarks()
        print(f"\n⚡ Benchmark Results: {benchmark_results}")
    
    # Save results if output file specified
    if args.output:
        results = {
            "test_suite": result if 'result' in locals() else None,
            "chaos_scenarios": chaos_results if args.chaos_scenarios else None,
            "deterministic_validation": deterministic_result if args.deterministic else None,
            "benchmarks": benchmark_results if args.benchmarks else None
        }
        
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        print(f"\n💾 Results saved to {args.output}")
    
    print(f"\n🏁 Test suite completed with exit code: {exit_code}")
    return exit_code

if __name__ == "__main__":
    sys.exit(main())

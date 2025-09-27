#!/usr/bin/env python3
"""
Mission-Critical Test Runner

Deterministic test runner for aerospace-grade NodeCoordinator with scenarios A-E.
All tests must produce identical results across multiple runs.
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

def run_scenario_test(scenario: str, seed: int, runs: int = 3) -> Dict[str, Any]:
    """Run a specific scenario test with deterministic behavior."""
    print(f"🚀 Running {scenario} with seed {seed} ({runs} runs)")
    print("=" * 60)
    
    results = {
        "scenario": scenario,
        "seed": seed,
        "runs": runs,
        "hashes": [],
        "canonical_snapshots": [],
        "test_results": [],
        "deterministic": True,
        "start_time": int(time.time())
    }
    
    for run in range(runs):
        print(f"\n🔄 Run {run + 1}/{runs}")
        print("-" * 40)
        
        # Run specific test
        test_name = f"test_{scenario.lower()}"
        cmd = [
            "python3", "-m", "pytest", 
            f"tests/chaos/node_coordinator/test_mission_critical.py::Test{scenario}::{test_name}",
            "-v", "--tb=short", "--disable-warnings", "-s"
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60  # 1 minute timeout
            )
            
            if result.returncode == 0:
                print(f"✅ Run {run + 1} PASSED")
                
                # Extract hash from output (if available)
                output_lines = result.stdout.split('\n')
                hash_line = None
                for line in output_lines:
                    if "Cycle Hash:" in line:
                        hash_line = line
                        break
                
                if hash_line:
                    hash_value = hash_line.split("Cycle Hash:")[1].strip()
                    results["hashes"].append(hash_value)
                    print(f"   Hash: {hash_value}")
                else:
                    print(f"   Hash: Not found in output")
                
                results["test_results"].append({
                    "run": run + 1,
                    "success": True,
                    "returncode": result.returncode,
                    "stdout": result.stdout,
                    "stderr": result.stderr
                })
            else:
                print(f"❌ Run {run + 1} FAILED")
                print(f"   Error: {result.stderr}")
                
                results["test_results"].append({
                    "run": run + 1,
                    "success": False,
                    "returncode": result.returncode,
                    "stdout": result.stdout,
                    "stderr": result.stderr
                })
                
        except subprocess.TimeoutExpired:
            print(f"⏰ Run {run + 1} TIMED OUT")
            results["test_results"].append({
                "run": run + 1,
                "success": False,
                "error": "Timeout"
            })
        except Exception as e:
            print(f"💥 Run {run + 1} ERROR: {e}")
            results["test_results"].append({
                "run": run + 1,
                "success": False,
                "error": str(e)
            })
    
    # Check deterministic behavior
    if len(results["hashes"]) > 1:
        unique_hashes = set(results["hashes"])
        if len(unique_hashes) == 1:
            print(f"\n✅ {scenario} is DETERMINISTIC - All runs produced identical hash")
            results["deterministic"] = True
        else:
            print(f"\n❌ {scenario} is NON-DETERMINISTIC - Different hashes produced")
            print(f"   Hashes: {list(unique_hashes)}")
            results["deterministic"] = False
    else:
        print(f"\n⚠️  {scenario} - Insufficient hash data for determinism check")
        results["deterministic"] = False
    
    results["end_time"] = int(time.time())
    results["duration"] = results["end_time"] - results["start_time"]
    
    return results

def run_all_scenarios() -> Dict[str, Any]:
    """Run all scenarios A-E with deterministic validation."""
    print("🧪 Mission-Critical NodeCoordinator Test Suite")
    print("=" * 60)
    
    scenarios = {
        "ScenarioA": {"seed": 1001, "description": "drop_rate=0.2, delay_range=(50,300)ms, reorder_window=3"},
        "ScenarioB": {"seed": 2002, "description": "partition between node_001 & node_002 for 10 cycles"},
        "ScenarioC": {"seed": 3003, "description": "duplication_rate=0.1 + corruption_rate=0.05"},
        "ScenarioD": {"seed": 4004, "description": "Byzantine node sends conflicting liquidity_info"},
        "ScenarioE": {"seed": 5005, "description": "economic replay + network chaos (ETH flash crash)"}
    }
    
    all_results = {}
    deterministic_count = 0
    total_scenarios = len(scenarios)
    
    for scenario_name, config in scenarios.items():
        print(f"\n🎯 {scenario_name}: {config['description']}")
        print(f"   Seed: {config['seed']}")
        
        result = run_scenario_test(scenario_name, config["seed"], runs=3)
        all_results[scenario_name] = result
        
        if result["deterministic"]:
            deterministic_count += 1
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 MISSION-CRITICAL TEST SUMMARY")
    print("=" * 60)
    print(f"Total Scenarios: {total_scenarios}")
    print(f"Deterministic Scenarios: {deterministic_count}")
    print(f"Non-Deterministic Scenarios: {total_scenarios - deterministic_count}")
    print(f"Success Rate: {(deterministic_count / total_scenarios) * 100:.1f}%")
    
    if deterministic_count == total_scenarios:
        print("\n✅ ALL SCENARIOS ARE DETERMINISTIC - MISSION SUCCESS!")
        return 0
    else:
        print(f"\n❌ {total_scenarios - deterministic_count} SCENARIOS ARE NON-DETERMINISTIC - MISSION FAILURE!")
        return 1

def generate_deterministic_reports(all_results: Dict[str, Any], output_dir: str = "tests/reports"):
    """Generate deterministic reports for all scenarios."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"\n📄 Generating deterministic reports in {output_dir}")
    
    # Generate individual scenario reports
    for scenario_name, result in all_results.items():
        if result["deterministic"] and result["hashes"]:
            # Save canonical snapshot
            snapshot_data = {
                "scenario": scenario_name,
                "seed": result["seed"],
                "runs": result["runs"],
                "cycle_hash": result["hashes"][0],  # All should be identical
                "deterministic": result["deterministic"],
                "duration": result["duration"],
                "test_results": result["test_results"]
            }
            
            snapshot_file = output_path / f"canonical_snapshot_{scenario_name.lower()}.json"
            with open(snapshot_file, 'w') as f:
                json.dump(snapshot_data, f, indent=2, default=str)
            
            # Save cycle hash
            hash_file = output_path / f"sha256_cycle_hash_{scenario_name.lower()}.txt"
            with open(hash_file, 'w') as f:
                f.write(result["hashes"][0])
            
            print(f"   ✅ {scenario_name}: {snapshot_file.name}, {hash_file.name}")
    
    # Generate summary report
    summary_data = {
        "test_suite": "Mission-Critical NodeCoordinator",
        "version": "1.0.0",
        "total_scenarios": len(all_results),
        "deterministic_scenarios": sum(1 for r in all_results.values() if r["deterministic"]),
        "scenarios": all_results,
        "generated_at": int(time.time())
    }
    
    summary_file = output_path / "deterministic_test_summary.json"
    with open(summary_file, 'w') as f:
        json.dump(summary_data, f, indent=2, default=str)
    
    print(f"   📊 Summary: {summary_file.name}")

def main():
    """Main test runner."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Mission-Critical NodeCoordinator Test Runner")
    parser.add_argument("--scenario", choices=["A", "B", "C", "D", "E"], help="Run specific scenario")
    parser.add_argument("--all", action="store_true", help="Run all scenarios")
    parser.add_argument("--reports", action="store_true", help="Generate deterministic reports")
    parser.add_argument("--output-dir", default="tests/reports", help="Output directory for reports")
    
    args = parser.parse_args()
    
    if args.scenario:
        # Run specific scenario
        scenario_name = f"Scenario{args.scenario}"
        seeds = {"A": 1001, "B": 2002, "C": 3003, "D": 4004, "E": 5005}
        seed = seeds[args.scenario]
        
        result = run_scenario_test(scenario_name, seed, runs=3)
        
        if result["deterministic"]:
            print(f"\n✅ {scenario_name} is DETERMINISTIC")
            return 0
        else:
            print(f"\n❌ {scenario_name} is NON-DETERMINISTIC")
            return 1
    
    elif args.all:
        # Run all scenarios
        all_results = run_all_scenarios()
        
        if args.reports:
            generate_deterministic_reports(all_results, args.output_dir)
        
        return 0 if all(r["deterministic"] for r in all_results.values()) else 1
    
    else:
        print("Please specify --scenario <A|B|C|D|E> or --all")
        return 1

if __name__ == "__main__":
    sys.exit(main())

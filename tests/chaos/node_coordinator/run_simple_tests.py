#!/usr/bin/env python3
"""
Simple Mission-Critical Test Runner

Direct test execution for aerospace-grade NodeCoordinator scenarios.
"""

import subprocess
import sys
import time
from pathlib import Path

def run_scenario_test(scenario: str, seed: int, runs: int = 3):
    """Run a specific scenario test with deterministic behavior."""
    print(f"🚀 Running {scenario} with seed {seed} ({runs} runs)")
    print("=" * 60)
    
    hashes = []
    all_passed = True
    
    for run in range(runs):
        print(f"\n🔄 Run {run + 1}/{runs}")
        print("-" * 40)
        
        # Run specific test
        test_class = f"Test{scenario}"
        test_method = f"test_{scenario.lower().replace('scenario', 'scenario_')}"
        cmd = [
            "python3", "-m", "pytest", 
            f"tests/chaos/node_coordinator/test_mission_critical.py::{test_class}::{test_method}",
            "-v", "--tb=short", "--disable-warnings", "-s"
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                print(f"✅ Run {run + 1} PASSED")
                
                # Extract hash from output
                output_lines = result.stdout.split('\n')
                hash_value = None
                for line in output_lines:
                    if "Cycle Hash:" in line:
                        hash_value = line.split("Cycle Hash:")[1].strip()
                        break
                
                if hash_value:
                    hashes.append(hash_value)
                    print(f"   Hash: {hash_value}")
                else:
                    print(f"   Hash: Not found in output")
            else:
                print(f"❌ Run {run + 1} FAILED")
                print(f"   Error: {result.stderr}")
                all_passed = False
                
        except subprocess.TimeoutExpired:
            print(f"⏰ Run {run + 1} TIMED OUT")
            all_passed = False
        except Exception as e:
            print(f"💥 Run {run + 1} ERROR: {e}")
            all_passed = False
    
    # Check deterministic behavior
    if len(hashes) > 1:
        unique_hashes = set(hashes)
        if len(unique_hashes) == 1:
            print(f"\n✅ {scenario} is DETERMINISTIC - All runs produced identical hash")
            print(f"   Hash: {hashes[0]}")
            return True, hashes[0]
        else:
            print(f"\n❌ {scenario} is NON-DETERMINISTIC - Different hashes produced")
            print(f"   Hashes: {list(unique_hashes)}")
            return False, hashes
    else:
        print(f"\n⚠️  {scenario} - Insufficient hash data for determinism check")
        return False, hashes

def main():
    """Main test runner."""
    scenarios = {
        "ScenarioA": {"seed": 1001, "description": "drop_rate=0.2, delay_range=(50,300)ms, reorder_window=3"},
        "ScenarioB": {"seed": 2002, "description": "partition between node_001 & node_002 for 10 cycles"},
        "ScenarioC": {"seed": 3003, "description": "duplication_rate=0.1 + corruption_rate=0.05"},
        "ScenarioD": {"seed": 4004, "description": "Byzantine node sends conflicting liquidity_info"},
        "ScenarioE": {"seed": 5005, "description": "economic replay + network chaos (ETH flash crash)"}
    }
    
    print("🧪 Mission-Critical NodeCoordinator Test Suite")
    print("=" * 60)
    
    deterministic_count = 0
    total_scenarios = len(scenarios)
    results = {}
    
    for scenario_name, config in scenarios.items():
        print(f"\n🎯 {scenario_name}: {config['description']}")
        print(f"   Seed: {config['seed']}")
        
        is_deterministic, hash_result = run_scenario_test(scenario_name, config["seed"], runs=3)
        results[scenario_name] = {
            "deterministic": is_deterministic,
            "hash": hash_result,
            "seed": config["seed"]
        }
        
        if is_deterministic:
            deterministic_count += 1
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 MISSION-CRITICAL TEST SUMMARY")
    print("=" * 60)
    print(f"Total Scenarios: {total_scenarios}")
    print(f"Deterministic Scenarios: {deterministic_count}")
    print(f"Non-Deterministic Scenarios: {total_scenarios - deterministic_count}")
    print(f"Success Rate: {(deterministic_count / total_scenarios) * 100:.1f}%")
    
    # Print deterministic hashes
    print("\n🔐 DETERMINISTIC HASHES:")
    for scenario, result in results.items():
        if result["deterministic"]:
            print(f"   {scenario}: {result['hash']}")
    
    if deterministic_count == total_scenarios:
        print("\n✅ ALL SCENARIOS ARE DETERMINISTIC - MISSION SUCCESS!")
        return 0
    else:
        print(f"\n❌ {total_scenarios - deterministic_count} SCENARIOS ARE NON-DETERMINISTIC - MISSION FAILURE!")
        return 1

if __name__ == "__main__":
    sys.exit(main())

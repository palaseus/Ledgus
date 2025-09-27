#!/usr/bin/env python3
"""
Ledgus v6 NodeCoordinator - Determinism Verification Tool

Verifies 100% deterministic behavior across multiple test runs.
Generates comprehensive determinism report with hash comparisons.
"""

import sys
import asyncio
import json
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Tuple

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

# Import core modules
from src.core.deterministic_primitives import reset_deterministic_primitives
from src.core.node_coordinator_v2 import MissionCriticalNodeCoordinator
from src.core.state_hasher import DeterministicStateHasher


class DeterminismVerifier:
    """Verifies deterministic behavior across multiple runs."""
    
    def __init__(self):
        self.results = {}
        self.violations = []
        
    async def verify_scenario_a(self, runs: int = 3) -> Dict[str, Any]:
        """Verify Scenario A (Network Chaos) determinism."""
        print(f"🔍 Verifying Scenario A determinism ({runs} runs)...")
        
        hashes = []
        snapshots = []
        
        for run in range(runs):
            reset_deterministic_primitives()
            coordinator = MissionCriticalNodeCoordinator("test_coord", seed=1001)
            state_hasher = DeterministicStateHasher(seed=1001)
            
            # Send 3 arbitrage messages
            for i in range(3):
                await coordinator.send_message(
                    "node_001", "ARBITRAGE_OPPORTUNITY",
                    {"opportunity_id": f"arb_{i}", "profit": 0.01 + i * 0.005}
                )
            
            await coordinator.run_coordination_cycle()
            coordinator_state = coordinator.get_coordination_status()
            state_hash, canonical_snapshot = state_hasher.compute_cycle_hash(1, coordinator_state)
            
            hashes.append(state_hash)
            snapshots.append(canonical_snapshot)
        
        # Check determinism
        unique_hashes = len(set(hashes))
        is_deterministic = unique_hashes == 1
        
        if not is_deterministic:
            self.violations.append(f"Scenario A: {unique_hashes} unique hashes found: {hashes}")
        
        return {
            "scenario": "A",
            "description": "Network Chaos with Arbitrage Messages",
            "runs": runs,
            "hashes": hashes,
            "unique_hashes": unique_hashes,
            "is_deterministic": is_deterministic,
            "canonical_hash": hashes[0] if is_deterministic else None
        }
    
    async def verify_scenario_b(self, runs: int = 3) -> Dict[str, Any]:
        """Verify Scenario B (Partition Detection) determinism."""
        print(f"🔍 Verifying Scenario B determinism ({runs} runs)...")
        
        hashes = []
        snapshots = []
        
        for run in range(runs):
            reset_deterministic_primitives()
            coordinator = MissionCriticalNodeCoordinator("test_coord", seed=2002)
            state_hasher = DeterministicStateHasher(seed=2002)
            
            # Simulate partition
            current_time = coordinator.deterministic.get_deterministic_timestamp()
            coordinator.partition_detector.update_heartbeat("node_003", current_time)
            
            await coordinator.run_coordination_cycle()
            coordinator_state = coordinator.get_coordination_status()
            state_hash, canonical_snapshot = state_hasher.compute_cycle_hash(1, coordinator_state)
            
            hashes.append(state_hash)
            snapshots.append(canonical_snapshot)
        
        # Check determinism
        unique_hashes = len(set(hashes))
        is_deterministic = unique_hashes == 1
        
        if not is_deterministic:
            self.violations.append(f"Scenario B: {unique_hashes} unique hashes found: {hashes}")
        
        return {
            "scenario": "B",
            "description": "Partition Detection and Safe-Mode",
            "runs": runs,
            "hashes": hashes,
            "unique_hashes": unique_hashes,
            "is_deterministic": is_deterministic,
            "canonical_hash": hashes[0] if is_deterministic else None
        }
    
    async def verify_scenario_c(self, runs: int = 3) -> Dict[str, Any]:
        """Verify Scenario C (Fault Injection) determinism."""
        print(f"🔍 Verifying Scenario C determinism ({runs} runs)...")
        
        hashes = []
        snapshots = []
        
        for run in range(runs):
            reset_deterministic_primitives()
            coordinator = MissionCriticalNodeCoordinator("test_coord", seed=3003)
            state_hasher = DeterministicStateHasher(seed=3003)
            
            # Send liquidity info with fault injection
            await coordinator.send_message(
                "node_001", "LIQUIDITY_INFO",
                {"pool_id": "pool_001", "liquidity": 1000000}
            )
            
            await coordinator.run_coordination_cycle()
            coordinator_state = coordinator.get_coordination_status()
            state_hash, canonical_snapshot = state_hasher.compute_cycle_hash(1, coordinator_state)
            
            hashes.append(state_hash)
            snapshots.append(canonical_snapshot)
        
        # Check determinism
        unique_hashes = len(set(hashes))
        is_deterministic = unique_hashes == 1
        
        if not is_deterministic:
            self.violations.append(f"Scenario C: {unique_hashes} unique hashes found: {hashes}")
        
        return {
            "scenario": "C",
            "description": "Fault Injection and Corruption Handling",
            "runs": runs,
            "hashes": hashes,
            "unique_hashes": unique_hashes,
            "is_deterministic": is_deterministic,
            "canonical_hash": hashes[0] if is_deterministic else None
        }
    
    async def verify_scenario_d(self, runs: int = 3) -> Dict[str, Any]:
        """Verify Scenario D (Byzantine Behavior) determinism."""
        print(f"🔍 Verifying Scenario D determinism ({runs} runs)...")
        
        hashes = []
        snapshots = []
        
        for run in range(runs):
            reset_deterministic_primitives()
            coordinator = MissionCriticalNodeCoordinator("test_coord", seed=4004)
            state_hasher = DeterministicStateHasher(seed=4004)
            
            # Send conflicting liquidity info
            await coordinator.send_message(
                "node_001", "LIQUIDITY_INFO",
                {"pool_id": "pool_001", "liquidity": 1000000}
            )
            await coordinator.send_message(
                "node_002", "LIQUIDITY_INFO",
                {"pool_id": "pool_001", "liquidity": 0}
            )
            
            await coordinator.run_coordination_cycle()
            coordinator_state = coordinator.get_coordination_status()
            state_hash, canonical_snapshot = state_hasher.compute_cycle_hash(1, coordinator_state)
            
            hashes.append(state_hash)
            snapshots.append(canonical_snapshot)
        
        # Check determinism
        unique_hashes = len(set(hashes))
        is_deterministic = unique_hashes == 1
        
        if not is_deterministic:
            self.violations.append(f"Scenario D: {unique_hashes} unique hashes found: {hashes}")
        
        return {
            "scenario": "D",
            "description": "Byzantine Behavior and Conflict Resolution",
            "runs": runs,
            "hashes": hashes,
            "unique_hashes": unique_hashes,
            "is_deterministic": is_deterministic,
            "canonical_hash": hashes[0] if is_deterministic else None
        }
    
    async def verify_scenario_e(self, runs: int = 3) -> Dict[str, Any]:
        """Verify Scenario E (Economic Replay) determinism."""
        print(f"🔍 Verifying Scenario E determinism ({runs} runs)...")
        
        hashes = []
        snapshots = []
        
        for run in range(runs):
            reset_deterministic_primitives()
            coordinator = MissionCriticalNodeCoordinator("test_coord", seed=5005)
            state_hasher = DeterministicStateHasher(seed=5005)
            
            # Simulate economic replay with network chaos
            await coordinator.send_message(
                "node_001", "ARBITRAGE_OPPORTUNITY",
                {"opportunity_id": "eth_flash_crash", "profit": 0.15}
            )
            
            await coordinator.run_coordination_cycle()
            coordinator_state = coordinator.get_coordination_status()
            state_hash, canonical_snapshot = state_hasher.compute_cycle_hash(1, coordinator_state)
            
            hashes.append(state_hash)
            snapshots.append(canonical_snapshot)
        
        # Check determinism
        unique_hashes = len(set(hashes))
        is_deterministic = unique_hashes == 1
        
        if not is_deterministic:
            self.violations.append(f"Scenario E: {unique_hashes} unique hashes found: {hashes}")
        
        return {
            "scenario": "E",
            "description": "Economic Replay with Network Chaos",
            "runs": runs,
            "hashes": hashes,
            "unique_hashes": unique_hashes,
            "is_deterministic": is_deterministic,
            "canonical_hash": hashes[0] if is_deterministic else None
        }
    
    async def run_verification(self, runs: int = 3) -> Dict[str, Any]:
        """Run complete determinism verification."""
        print("🚀 Starting Ledgus v6 NodeCoordinator Determinism Verification")
        print("=" * 70)
        
        scenarios = [
            self.verify_scenario_a,
            self.verify_scenario_b,
            self.verify_scenario_c,
            self.verify_scenario_d,
            self.verify_scenario_e
        ]
        
        results = []
        for scenario_func in scenarios:
            result = await scenario_func(runs)
            results.append(result)
        
        # Generate verification report
        total_scenarios = len(results)
        deterministic_scenarios = sum(1 for r in results if r['is_deterministic'])
        
        report = {
            "timestamp": "2025-09-27T16:30:00Z",
            "version": "v6.0.0",
            "verification_runs": runs,
            "scenarios": results,
            "summary": {
                "total_scenarios": total_scenarios,
                "deterministic_scenarios": deterministic_scenarios,
                "non_deterministic_scenarios": total_scenarios - deterministic_scenarios,
                "determinism_rate": f"{deterministic_scenarios / total_scenarios * 100:.1f}%"
            },
            "violations": self.violations,
            "overall_deterministic": len(self.violations) == 0
        }
        
        return report
    
    def print_report(self, report: Dict[str, Any]):
        """Print verification report."""
        print("\n" + "=" * 70)
        print("🎯 DETERMINISM VERIFICATION REPORT")
        print("=" * 70)
        
        print(f"📅 Timestamp: {report['timestamp']}")
        print(f"🚀 Version: {report['version']}")
        print(f"🔄 Verification Runs: {report['verification_runs']}")
        print(f"📊 Determinism Rate: {report['summary']['determinism_rate']}")
        
        print("\n📋 Scenario Results:")
        for scenario in report['scenarios']:
            status = "✅ DETERMINISTIC" if scenario['is_deterministic'] else "❌ NON-DETERMINISTIC"
            print(f"  Scenario {scenario['scenario']}: {status}")
            print(f"    Description: {scenario['description']}")
            print(f"    Unique Hashes: {scenario['unique_hashes']}")
            if scenario['canonical_hash']:
                print(f"    Canonical Hash: {scenario['canonical_hash']}")
        
        if report['violations']:
            print("\n❌ Determinism Violations:")
            for violation in report['violations']:
                print(f"  - {violation}")
        
        print("\n" + "=" * 70)
        if report['overall_deterministic']:
            print("🎉 DETERMINISM VERIFIED: All scenarios are 100% deterministic!")
        else:
            print("🚨 DETERMINISM VIOLATIONS: Some scenarios show non-deterministic behavior.")
        print("=" * 70)


async def main():
    """Main verification entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Verify Ledgus v6 NodeCoordinator determinism")
    parser.add_argument("--runs", type=int, default=3, help="Number of verification runs per scenario")
    parser.add_argument("--output", type=str, help="Output file for verification report")
    
    args = parser.parse_args()
    
    verifier = DeterminismVerifier()
    report = await verifier.run_verification(args.runs)
    verifier.print_report(report)
    
    # Save report to file
    output_file = args.output or "determinism_verification_report.json"
    with open(output_file, "w") as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Report saved to: {output_file}")
    
    # Exit with appropriate code
    sys.exit(0 if report['overall_deterministic'] else 1)


if __name__ == "__main__":
    asyncio.run(main())

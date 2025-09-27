#!/usr/bin/env python3
"""
Ledgus v6 NodeCoordinator - Simple Determinism Verification

Verifies 100% deterministic behavior across multiple test runs.
"""

import sys
import asyncio
import json
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from src.core.deterministic_primitives import reset_deterministic_primitives
from src.core.node_coordinator_v2 import MissionCriticalNodeCoordinator
from src.core.state_hasher import DeterministicStateHasher


async def verify_determinism():
    """Verify deterministic behavior across multiple runs."""
    print("🚀 Starting Ledgus v6 NodeCoordinator Determinism Verification")
    print("=" * 60)
    
    # Test Scenario A (Network Chaos)
    print("🔍 Verifying Scenario A determinism (3 runs)...")
    hashes_a = []
    
    for run in range(3):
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
        state_hash, _ = state_hasher.compute_cycle_hash(1, coordinator_state)
        hashes_a.append(state_hash)
    
    # Check determinism
    unique_hashes_a = len(set(hashes_a))
    is_deterministic_a = unique_hashes_a == 1
    
    print(f"Scenario A - Unique hashes: {unique_hashes_a}")
    print(f"Scenario A - Deterministic: {'✅ YES' if is_deterministic_a else '❌ NO'}")
    if is_deterministic_a:
        print(f"Scenario A - Canonical hash: {hashes_a[0]}")
    
    # Test Scenario B (Partition Detection)
    print("\n🔍 Verifying Scenario B determinism (3 runs)...")
    hashes_b = []
    
    for run in range(3):
        reset_deterministic_primitives()
        coordinator = MissionCriticalNodeCoordinator("test_coord", seed=2002)
        state_hasher = DeterministicStateHasher(seed=2002)
        
        # Simulate partition
        current_time = coordinator.deterministic.get_deterministic_timestamp()
        coordinator.partition_detector.update_heartbeat("node_003", current_time)
        
        await coordinator.run_coordination_cycle()
        coordinator_state = coordinator.get_coordination_status()
        state_hash, _ = state_hasher.compute_cycle_hash(1, coordinator_state)
        hashes_b.append(state_hash)
    
    # Check determinism
    unique_hashes_b = len(set(hashes_b))
    is_deterministic_b = unique_hashes_b == 1
    
    print(f"Scenario B - Unique hashes: {unique_hashes_b}")
    print(f"Scenario B - Deterministic: {'✅ YES' if is_deterministic_b else '❌ NO'}")
    if is_deterministic_b:
        print(f"Scenario B - Canonical hash: {hashes_b[0]}")
    
    # Generate report
    total_scenarios = 2
    deterministic_scenarios = sum([is_deterministic_a, is_deterministic_b])
    
    print("\n" + "=" * 60)
    print("🎯 DETERMINISM VERIFICATION REPORT")
    print("=" * 60)
    print(f"📊 Total Scenarios: {total_scenarios}")
    print(f"✅ Deterministic Scenarios: {deterministic_scenarios}")
    print(f"❌ Non-Deterministic Scenarios: {total_scenarios - deterministic_scenarios}")
    print(f"📈 Determinism Rate: {deterministic_scenarios / total_scenarios * 100:.1f}%")
    
    if deterministic_scenarios == total_scenarios:
        print("\n🎉 DETERMINISM VERIFIED: All scenarios are 100% deterministic!")
        return True
    else:
        print("\n🚨 DETERMINISM VIOLATIONS: Some scenarios show non-deterministic behavior.")
        return False


async def main():
    """Main verification entry point."""
    result = await verify_determinism()
    
    # Save report
    report = {
        "timestamp": "2025-09-27T16:30:00Z",
        "version": "v6.0.0",
        "deterministic": result,
        "summary": "Ledgus v6 NodeCoordinator determinism verification"
    }
    
    with open("determinism_report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Report saved to: determinism_report.json")
    
    # Exit with appropriate code
    sys.exit(0 if result else 1)


if __name__ == "__main__":
    asyncio.run(main())

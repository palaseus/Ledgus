"""
Test Global State Isolation

Comprehensive tests for global state isolation and deterministic reproducibility
across all scenarios A-E with 3x reproducibility validation.
"""

import pytest
import asyncio
import json
import hashlib
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.core.deterministic_primitives import reset_deterministic_primitives
from src.core.node_coordinator_v2 import MissionCriticalNodeCoordinator, MessageType, Priority
from src.core.state_hasher import DeterministicStateHasher
from src.core.network_fault_injector import DeterministicFaultInjector, FaultProfile
from tests.tools.compare_snapshots import SnapshotComparator

class TestGlobalStateIsolation:
    """Test global state isolation across all scenarios."""
    
    @pytest.mark.asyncio
    async def test_scenario_a_global_state_isolation(self):
        """Test Scenario A with global state isolation."""
        print("\n🔍 Testing Scenario A - Global State Isolation")
        
        hashes = []
        snapshots = []
        
        for run in range(3):
            print(f"   Run {run + 1}/3")
            
            # Reset deterministic primitives for complete isolation
            reset_deterministic_primitives()
            
            # Create fresh coordinator and state hasher
            coordinator = MissionCriticalNodeCoordinator("scenario_a_coord", seed=1001)
            state_hasher = DeterministicStateHasher(seed=1001)
            
            # Send 3 arbitrage messages
            for i in range(3):
                await coordinator.send_message(
                    "node_001",
                    MessageType.ARBITRAGE_OPPORTUNITY,
                    {"opportunity_id": f"arb_{i}", "profit": 0.01 + i * 0.005},
                    Priority.HIGH
                )
            
            # Run coordination cycle
            await coordinator.run_coordination_cycle()
            
            # Compute cycle hash
            coordinator_state = coordinator.get_coordination_status()
            state_hash, canonical_snapshot = state_hasher.compute_cycle_hash(1, coordinator_state)
            hashes.append(state_hash)
            snapshots.append(canonical_snapshot)
            
            print(f"   Hash: {state_hash[:16]}...")
        
        # All hashes should be identical
        assert len(set(hashes)) == 1, f"Non-deterministic behavior detected: {hashes}"
        
        # All snapshots should be identical
        snapshot_json1 = json.dumps(snapshots[0], sort_keys=True, default=str)
        snapshot_json2 = json.dumps(snapshots[1], sort_keys=True, default=str)
        snapshot_json3 = json.dumps(snapshots[2], sort_keys=True, default=str)
        
        assert snapshot_json1 == snapshot_json2 == snapshot_json3, "Snapshots should be identical"
        
        print(f"✅ Scenario A - All 3 runs produced identical hash: {hashes[0]}")
        return hashes[0], snapshots[0]
    
    @pytest.mark.asyncio
    async def test_scenario_b_global_state_isolation(self):
        """Test Scenario B with global state isolation."""
        print("\n🔍 Testing Scenario B - Global State Isolation")
        
        hashes = []
        snapshots = []
        
        for run in range(3):
            print(f"   Run {run + 1}/3")
            
            # Reset deterministic primitives for complete isolation
            reset_deterministic_primitives()
            
            # Create fresh coordinator and state hasher
            coordinator = MissionCriticalNodeCoordinator("scenario_b_coord", seed=2002)
            state_hasher = DeterministicStateHasher(seed=2002)
            
            # Simulate partition between node_001 and node_002
            current_time = coordinator.deterministic.get_deterministic_timestamp()
            coordinator.partition_detector.update_heartbeat("node_003", current_time)
            old_time = current_time - 400
            coordinator.partition_detector.update_heartbeat("node_001", old_time)
            coordinator.partition_detector.update_heartbeat("node_002", old_time)
            
            # Run 10 cycles
            for cycle in range(1, 11):
                await coordinator.run_coordination_cycle()
            
            # Compute cycle hash
            coordinator_state = coordinator.get_coordination_status()
            state_hash, canonical_snapshot = state_hasher.compute_cycle_hash(10, coordinator_state)
            hashes.append(state_hash)
            snapshots.append(canonical_snapshot)
            
            print(f"   Hash: {state_hash[:16]}...")
        
        # All hashes should be identical
        assert len(set(hashes)) == 1, f"Non-deterministic behavior detected: {hashes}"
        
        # All snapshots should be identical
        snapshot_json1 = json.dumps(snapshots[0], sort_keys=True, default=str)
        snapshot_json2 = json.dumps(snapshots[1], sort_keys=True, default=str)
        snapshot_json3 = json.dumps(snapshots[2], sort_keys=True, default=str)
        
        assert snapshot_json1 == snapshot_json2 == snapshot_json3, "Snapshots should be identical"
        
        print(f"✅ Scenario B - All 3 runs produced identical hash: {hashes[0]}")
        return hashes[0], snapshots[0]
    
    @pytest.mark.asyncio
    async def test_scenario_c_global_state_isolation(self):
        """Test Scenario C with global state isolation."""
        print("\n🔍 Testing Scenario C - Global State Isolation")
        
        hashes = []
        snapshots = []
        
        for run in range(3):
            print(f"   Run {run + 1}/3")
            
            # Reset deterministic primitives for complete isolation
            reset_deterministic_primitives()
            
            # Create fresh coordinator, fault injector, and state hasher
            coordinator = MissionCriticalNodeCoordinator("scenario_c_coord", seed=3003)
            fault_injector = DeterministicFaultInjector(seed=3003)
            state_hasher = DeterministicStateHasher(seed=3003)
            
            # Configure fault profile for Scenario C
            profile = FaultProfile(
                seed=3003,
                duplication_rate=0.1,
                corruption_rate=0.05,
                byzantine_behavior=False
            )
            fault_injector.configure_fault_profile(profile)
            
            # Send messages with fault injection
            for i in range(5):
                message = {
                    "message_id": f"msg_{i}",
                    "sender_node": "scenario_c_coord",
                    "receiver_node": "node_001",
                    "message_type": "heartbeat",
                    "payload": {"data": f"test_{i}"},
                    "timestamp": coordinator.deterministic.get_deterministic_timestamp()
                }
                
                # Apply fault injection
                faulted_messages = fault_injector.inject_faults(message)
                for faulted_message in faulted_messages:
                    if faulted_message.get("message_id"):
                        await coordinator.send_message(
                            "node_001",
                            MessageType.HEARTBEAT,
                            faulted_message.get("payload", {}),
                            Priority.MEDIUM
                        )
            
            # Run coordination cycle
            await coordinator.run_coordination_cycle()
            
            # Compute cycle hash
            coordinator_state = coordinator.get_coordination_status()
            state_hash, canonical_snapshot = state_hasher.compute_cycle_hash(1, coordinator_state)
            hashes.append(state_hash)
            snapshots.append(canonical_snapshot)
            
            print(f"   Hash: {state_hash[:16]}...")
        
        # All hashes should be identical
        assert len(set(hashes)) == 1, f"Non-deterministic behavior detected: {hashes}"
        
        # All snapshots should be identical
        snapshot_json1 = json.dumps(snapshots[0], sort_keys=True, default=str)
        snapshot_json2 = json.dumps(snapshots[1], sort_keys=True, default=str)
        snapshot_json3 = json.dumps(snapshots[2], sort_keys=True, default=str)
        
        assert snapshot_json1 == snapshot_json2 == snapshot_json3, "Snapshots should be identical"
        
        print(f"✅ Scenario C - All 3 runs produced identical hash: {hashes[0]}")
        return hashes[0], snapshots[0]
    
    @pytest.mark.asyncio
    async def test_scenario_d_global_state_isolation(self):
        """Test Scenario D with global state isolation."""
        print("\n🔍 Testing Scenario D - Global State Isolation")
        
        hashes = []
        snapshots = []
        
        for run in range(3):
            print(f"   Run {run + 1}/3")
            
            # Reset deterministic primitives for complete isolation
            reset_deterministic_primitives()
            
            # Create fresh coordinator, fault injector, and state hasher
            coordinator = MissionCriticalNodeCoordinator("scenario_d_coord", seed=4004)
            fault_injector = DeterministicFaultInjector(seed=4004)
            state_hasher = DeterministicStateHasher(seed=4004)
            
            # Configure fault profile for Scenario D
            profile = FaultProfile(
                seed=4004,
                byzantine_behavior=True,
                duplication_rate=0.0,
                corruption_rate=0.0
            )
            fault_injector.configure_fault_profile(profile)
            
            # Send conflicting liquidity info
            for i in range(3):
                message = {
                    "message_id": f"liquidity_{i}",
                    "sender_node": "scenario_d_coord",
                    "receiver_node": "node_001",
                    "message_type": "liquidity_info",
                    "payload": {"liquidity": 1000 + i * 100, "chain": "ethereum"},
                    "timestamp": coordinator.deterministic.get_deterministic_timestamp()
                }
                
                # Apply Byzantine behavior
                faulted_messages = fault_injector.inject_faults(message)
                for faulted_message in faulted_messages:
                    if faulted_message.get("message_id"):
                        await coordinator.send_message(
                            "node_001",
                            MessageType.LIQUIDITY_INFO,
                            faulted_message.get("payload", {}),
                            Priority.MEDIUM
                        )
            
            # Run coordination cycle
            await coordinator.run_coordination_cycle()
            
            # Compute cycle hash
            coordinator_state = coordinator.get_coordination_status()
            state_hash, canonical_snapshot = state_hasher.compute_cycle_hash(1, coordinator_state)
            hashes.append(state_hash)
            snapshots.append(canonical_snapshot)
            
            print(f"   Hash: {state_hash[:16]}...")
        
        # All hashes should be identical
        assert len(set(hashes)) == 1, f"Non-deterministic behavior detected: {hashes}"
        
        # All snapshots should be identical
        snapshot_json1 = json.dumps(snapshots[0], sort_keys=True, default=str)
        snapshot_json2 = json.dumps(snapshots[1], sort_keys=True, default=str)
        snapshot_json3 = json.dumps(snapshots[2], sort_keys=True, default=str)
        
        assert snapshot_json1 == snapshot_json2 == snapshot_json3, "Snapshots should be identical"
        
        print(f"✅ Scenario D - All 3 runs produced identical hash: {hashes[0]}")
        return hashes[0], snapshots[0]
    
    @pytest.mark.asyncio
    async def test_scenario_e_global_state_isolation(self):
        """Test Scenario E with global state isolation."""
        print("\n🔍 Testing Scenario E - Global State Isolation")
        
        hashes = []
        snapshots = []
        
        for run in range(3):
            print(f"   Run {run + 1}/3")
            
            # Reset deterministic primitives for complete isolation
            reset_deterministic_primitives()
            
            # Create fresh coordinator, fault injector, and state hasher
            coordinator = MissionCriticalNodeCoordinator("scenario_e_coord", seed=5005)
            fault_injector = DeterministicFaultInjector(seed=5005)
            state_hasher = DeterministicStateHasher(seed=5005)
            
            # Configure fault profile for Scenario E
            profile = FaultProfile(
                seed=5005,
                drop_rate=0.15,
                delay_range_ms=(100, 500),
                duplication_rate=0.05,
                corruption_rate=0.02,
                byzantine_behavior=False
            )
            fault_injector.configure_fault_profile(profile)
            
            # Simulate economic replay with network chaos
            for i in range(10):
                message = {
                    "message_id": f"replay_{i}",
                    "sender_node": "scenario_e_coord",
                    "receiver_node": "node_001",
                    "message_type": "arbitrage_opportunity",
                    "payload": {"profit": 0.01 + i * 0.001, "chain": "ethereum"},
                    "timestamp": coordinator.deterministic.get_deterministic_timestamp()
                }
                
                # Apply fault injection
                faulted_messages = fault_injector.inject_faults(message)
                for faulted_message in faulted_messages:
                    if faulted_message.get("message_id"):
                        await coordinator.send_message(
                            "node_001",
                            MessageType.ARBITRAGE_OPPORTUNITY,
                            faulted_message.get("payload", {}),
                            Priority.HIGH
                        )
            
            # Run coordination cycle
            await coordinator.run_coordination_cycle()
            
            # Compute cycle hash
            coordinator_state = coordinator.get_coordination_status()
            state_hash, canonical_snapshot = state_hasher.compute_cycle_hash(1, coordinator_state)
            hashes.append(state_hash)
            snapshots.append(canonical_snapshot)
            
            print(f"   Hash: {state_hash[:16]}...")
        
        # All hashes should be identical
        assert len(set(hashes)) == 1, f"Non-deterministic behavior detected: {hashes}"
        
        # All snapshots should be identical
        snapshot_json1 = json.dumps(snapshots[0], sort_keys=True, default=str)
        snapshot_json2 = json.dumps(snapshots[1], sort_keys=True, default=str)
        snapshot_json3 = json.dumps(snapshots[2], sort_keys=True, default=str)
        
        assert snapshot_json1 == snapshot_json2 == snapshot_json3, "Snapshots should be identical"
        
        print(f"✅ Scenario E - All 3 runs produced identical hash: {hashes[0]}")
        return hashes[0], snapshots[0]
    
    @pytest.mark.asyncio
    async def test_multi_scenario_back_to_back_isolation(self):
        """Test multi-scenario back-to-back runs with no state leakage."""
        print("\n🔍 Testing Multi-Scenario Back-to-Back Isolation")
        
        # Run all scenarios back-to-back
        scenario_hashes = {}
        
        scenarios = [
            ("A", 1001, self.test_scenario_a_global_state_isolation),
            ("B", 2002, self.test_scenario_b_global_state_isolation),
            ("C", 3003, self.test_scenario_c_global_state_isolation),
            ("D", 4004, self.test_scenario_d_global_state_isolation),
            ("E", 5005, self.test_scenario_e_global_state_isolation)
        ]
        
        for scenario_name, seed, test_func in scenarios:
            print(f"\n   Running Scenario {scenario_name} (seed={seed})")
            
            # Reset deterministic primitives between scenarios
            reset_deterministic_primitives()
            
            # Run scenario
            hash_result, snapshot = await test_func()
            scenario_hashes[scenario_name] = hash_result
            
            print(f"   Scenario {scenario_name} hash: {hash_result[:16]}...")
        
        # All scenarios should produce different hashes (different seeds)
        unique_hashes = set(scenario_hashes.values())
        assert len(unique_hashes) == 5, f"All scenarios should produce unique hashes: {scenario_hashes}"
        
        print(f"✅ Multi-scenario isolation test passed")
        print(f"   Scenario hashes: {scenario_hashes}")
        
        return scenario_hashes

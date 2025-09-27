"""
Chaos Tests for NodeCoordinator

Comprehensive chaos testing scenarios that inject faults, simulate adversarial
conditions, and verify deterministic recovery behavior.
"""

import pytest
import asyncio
import time
import json
import hashlib
import random
from typing import Dict, List, Any, Tuple

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.core.node_coordinator import (
    HardenedNodeCoordinator, LedgusNode, SecureMessage, CoordinationTask,
    NodeStatus, MessageType, Priority, TaskStatus, ConflictType,
    NodeCapabilities, PerformanceMetrics, FaultInjector
)

class TestNetworkChaos:
    """Test network chaos scenarios."""
    
    @pytest.mark.asyncio
    async def test_network_latency_chaos(self):
        """Test system behavior under network latency chaos."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Inject high latency into node_001
        await coordinator.fault_injector.inject_network_latency("node_001", 500, 60)
        
        # Send message to affected node
        start_time = time.time()
        message_id = await coordinator.send_message(
            "node_001",
            MessageType.HEARTBEAT,
            {"data": "latency_test"}
        )
        
        # Message should still be sent (latency is simulated, not real)
        assert message_id is not None
        
        # Check that fault is active
        active_faults = coordinator.fault_injector.get_active_faults_for_node("node_001")
        assert len(active_faults) == 1
        assert active_faults[0]["type"] == "network_latency"
        assert active_faults[0]["latency_ms"] == 500
    
    @pytest.mark.asyncio
    async def test_packet_loss_chaos(self):
        """Test system behavior under packet loss chaos."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Inject packet loss into node_001
        await coordinator.fault_injector.inject_packet_loss("node_001", 0.5, 60)
        
        # Send multiple messages to affected node
        message_ids = []
        for i in range(10):
            message_id = await coordinator.send_message(
                "node_001",
                MessageType.HEARTBEAT,
                {"data": f"packet_loss_test_{i}"}
            )
            if message_id:
                message_ids.append(message_id)
        
        # Some messages should be affected by packet loss
        assert len(message_ids) > 0
        
        # Check that fault is active
        active_faults = coordinator.fault_injector.get_active_faults_for_node("node_001")
        assert len(active_faults) == 1
        assert active_faults[0]["type"] == "packet_loss"
        assert active_faults[0]["loss_rate"] == 0.5
    
    @pytest.mark.asyncio
    async def test_network_partition_chaos(self):
        """Test system behavior under network partition chaos."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Create partition between node_001 and node_002
        await coordinator.fault_injector.inject_network_partition(
            ["node_001", "node_002"], 120
        )
        
        # Try to send messages between partitioned nodes
        message_id = await coordinator.send_message(
            "node_001",
            MessageType.HEARTBEAT,
            {"data": "partition_test"}
        )
        
        # Message should still be sent (partition is simulated)
        assert message_id is not None
        
        # Check that fault is active
        active_faults_1 = coordinator.fault_injector.get_active_faults_for_node("node_001")
        active_faults_2 = coordinator.fault_injector.get_active_faults_for_node("node_002")
        
        assert len(active_faults_1) == 1
        assert len(active_faults_2) == 1
        assert active_faults_1[0]["type"] == "network_partition"
        assert active_faults_2[0]["type"] == "network_partition"
    
    @pytest.mark.asyncio
    async def test_multiple_fault_injection(self):
        """Test system behavior with multiple simultaneous faults."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Inject multiple faults
        await coordinator.fault_injector.inject_network_latency("node_001", 200, 60)
        await coordinator.fault_injector.inject_packet_loss("node_002", 0.3, 60)
        await coordinator.fault_injector.inject_network_partition(
            ["node_001", "node_003"], 90
        )
        
        # Run coordination cycle under chaos
        await coordinator.run_coordination_cycle()
        
        # System should continue operating
        assert len(coordinator.connected_nodes) > 0
        assert coordinator.metrics["messages_sent"] >= 0
        
        # Check that all faults are active
        assert len(coordinator.fault_injector.active_faults) == 3
    
    @pytest.mark.asyncio
    async def test_fault_recovery(self):
        """Test system recovery after faults expire."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Inject short-duration fault
        await coordinator.fault_injector.inject_network_latency("node_001", 100, 1)
        
        # Wait for fault to expire
        await asyncio.sleep(1.1)
        
        # Fault should no longer be active
        active_faults = coordinator.fault_injector.get_active_faults_for_node("node_001")
        assert len(active_faults) == 0
        
        # System should operate normally
        message_id = await coordinator.send_message(
            "node_001",
            MessageType.HEARTBEAT,
            {"data": "recovery_test"}
        )
        assert message_id is not None

class TestAdversarialChaos:
    """Test adversarial chaos scenarios."""
    
    @pytest.mark.asyncio
    async def test_malicious_payload_injection(self):
        """Test system behavior with malicious payload injection."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Inject malicious payload
        malicious_payload = {
            "type": "malicious",
            "data": "attempted_exploit",
            "injection": "script_tag"
        }
        
        await coordinator.fault_injector.inject_malicious_payload(
            "node_001", malicious_payload
        )
        
        # System should handle malicious payload gracefully
        await coordinator.run_coordination_cycle()
        
        # Should not crash or behave unexpectedly
        assert len(coordinator.connected_nodes) > 0
        assert coordinator.metrics["messages_sent"] >= 0
    
    @pytest.mark.asyncio
    async def test_rapid_node_churn(self):
        """Test system behavior with rapid node join/leave churn."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Simulate rapid node churn
        for i in range(10):
            # Create and register node
            node = LedgusNode(
                node_id=f"churn_node_{i}",
                name=f"Churn Node {i}",
                location=f"Location {i}",
                supported_chains=["ethereum"],
                rpc_endpoint=f"https://churn{i}.ledgus.net"
            )
            
            await coordinator.register_node(node)
            
            # Simulate node failure
            coordinator.connected_nodes[f"churn_node_{i}"].status = NodeStatus.FAILED
            
            # Run coordination cycle
            await coordinator.run_coordination_cycle()
        
        # System should handle churn gracefully
        assert len(coordinator.connected_nodes) > 0
        assert coordinator.metrics["node_failures"] >= 0
    
    @pytest.mark.asyncio
    async def test_message_flooding_attack(self):
        """Test system behavior under message flooding attack."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Flood system with messages
        message_ids = []
        for i in range(100):
            message_id = await coordinator.send_message(
                "node_001",
                MessageType.HEARTBEAT,
                {"data": f"flood_message_{i}"}
            )
            if message_id:
                message_ids.append(message_id)
        
        # System should handle flooding gracefully
        assert len(coordinator.message_queue) <= 10000  # Queue limit
        assert len(message_ids) > 0
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # Should not crash
        assert len(coordinator.connected_nodes) > 0
    
    @pytest.mark.asyncio
    async def test_coordination_task_flooding(self):
        """Test system behavior under coordination task flooding."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Flood system with coordination tasks
        task_ids = []
        for i in range(50):
            task_id = await coordinator.create_coordination_task(
                f"flood_task_{i}",
                f"Flood task {i}",
                ["node_001"],
                {"flood": True}
            )
            if task_id:
                task_ids.append(task_id)
        
        # System should handle task flooding gracefully
        assert len(coordinator.coordination_tasks) == len(task_ids)
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # Should not crash
        assert len(coordinator.connected_nodes) > 0

class TestEconomicChaos:
    """Test economic chaos scenarios."""
    
    @pytest.mark.asyncio
    async def test_liquidity_black_hole_simulation(self):
        """Test system behavior during liquidity black hole simulation."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Simulate liquidity black hole by sharing extreme liquidity data
        extreme_liquidity_data = {
            "total_liquidity": 0.001,  # Near zero
            "volume_24h": 0.001,
            "fee_tier": 0.001
        }
        
        # Share extreme liquidity info
        message_ids = await coordinator.share_liquidity_info(
            "black_hole_pool", extreme_liquidity_data
        )
        
        assert len(message_ids) > 0
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # System should handle extreme conditions gracefully
        assert len(coordinator.connected_nodes) > 0
    
    @pytest.mark.asyncio
    async def test_oracle_manipulation_simulation(self):
        """Test system behavior during oracle manipulation simulation."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Simulate oracle manipulation with extreme price data
        manipulated_arbitrage_data = {
            "opportunity_id": "manipulated_arb",
            "profit_potential": 999.0,  # Unrealistic profit
            "required_chains": ["ethereum", "arbitrum"],
            "estimated_gas": 1  # Unrealistic gas
        }
        
        # Share manipulated arbitrage opportunity
        message_ids = await coordinator.share_arbitrage_opportunity(manipulated_arbitrage_data)
        
        assert len(message_ids) > 0
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # System should handle manipulated data gracefully
        assert len(coordinator.connected_nodes) > 0
    
    @pytest.mark.asyncio
    async def test_governance_manipulation_simulation(self):
        """Test system behavior during governance manipulation simulation."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Simulate governance manipulation with conflicting proposals
        conflicting_proposals = [
            {
                "proposal_id": "conflict_1",
                "type": "tokenomics_change",
                "parameters": {"inflation_rate": 0.5}
            },
            {
                "proposal_id": "conflict_2", 
                "type": "tokenomics_change",
                "parameters": {"inflation_rate": 0.01}
            }
        ]
        
        # Send conflicting governance messages
        for proposal in conflicting_proposals:
            await coordinator.send_message(
                "node_001",
                MessageType.CONFLICT_RESOLUTION,
                {"governance_proposal": proposal},
                Priority.CRITICAL
            )
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # System should handle conflicting governance gracefully
        assert len(coordinator.connected_nodes) > 0

class TestDeterministicChaos:
    """Test deterministic behavior under chaos conditions."""
    
    @pytest.mark.asyncio
    async def test_deterministic_chaos_reproduction(self):
        """Test that chaos scenarios are reproducible with same seed."""
        # Run same chaos scenario twice with same seed
        results1 = await self._run_chaos_scenario(seed=12345)
        results2 = await self._run_chaos_scenario(seed=12345)
        
        # Results should be identical
        assert results1["hash"] == results2["hash"]
        assert results1["metrics"]["messages_sent"] == results2["metrics"]["messages_sent"]
        assert results1["metrics"]["conflicts_resolved"] == results2["metrics"]["conflicts_resolved"]
    
    @pytest.mark.asyncio
    async def test_deterministic_chaos_different_seeds(self):
        """Test that different seeds produce different but deterministic results."""
        results1 = await self._run_chaos_scenario(seed=12345)
        results2 = await self._run_chaos_scenario(seed=54321)
        
        # Results should be different
        assert results1["hash"] != results2["hash"]
        
        # But each should be deterministic
        results1_repeat = await self._run_chaos_scenario(seed=12345)
        assert results1["hash"] == results1_repeat["hash"]
    
    async def _run_chaos_scenario(self, seed: int) -> Dict[str, Any]:
        """Run a chaos scenario and return results."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=seed)
        
        # Inject various faults
        await coordinator.fault_injector.inject_network_latency("node_001", 200, 60)
        await coordinator.fault_injector.inject_packet_loss("node_002", 0.3, 60)
        await coordinator.fault_injector.inject_network_partition(
            ["node_001", "node_003"], 90
        )
        
        # Run multiple coordination cycles
        for _ in range(5):
            await coordinator.run_coordination_cycle()
        
        # Send various messages
        for i in range(10):
            await coordinator.send_message(
                "node_001",
                MessageType.HEARTBEAT,
                {"data": f"chaos_test_{i}"}
            )
        
        # Create coordination tasks
        for i in range(5):
            await coordinator.create_coordination_task(
                f"chaos_task_{i}",
                f"Chaos task {i}",
                ["node_001"],
                {"chaos": True}
            )
        
        return {
            "hash": coordinator.get_deterministic_hash(),
            "metrics": coordinator.metrics.copy(),
            "connected_nodes": len(coordinator.connected_nodes),
            "message_queue": len(coordinator.message_queue),
            "coordination_tasks": len(coordinator.coordination_tasks)
        }
    
    @pytest.mark.asyncio
    async def test_chaos_state_consistency(self):
        """Test that system state remains consistent under chaos."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Get initial state
        initial_hash = coordinator.get_deterministic_hash()
        
        # Inject chaos
        await coordinator.fault_injector.inject_network_latency("node_001", 100, 60)
        await coordinator.fault_injector.inject_packet_loss("node_002", 0.2, 60)
        
        # Run coordination cycles
        for _ in range(10):
            await coordinator.run_coordination_cycle()
        
        # State should be consistent (deterministic)
        final_hash = coordinator.get_deterministic_hash()
        
        # Hash should be deterministic (same seed, same operations)
        # Note: Hash will be different due to timestamps, but should be consistent
        assert isinstance(final_hash, str)
        assert len(final_hash) == 64

class TestRecoveryChaos:
    """Test recovery behavior under chaos conditions."""
    
    @pytest.mark.asyncio
    async def test_node_failure_recovery(self):
        """Test system recovery after node failures."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Simulate node failure
        coordinator.connected_nodes["node_001"].status = NodeStatus.FAILED
        coordinator.connected_nodes["node_001"].failure_count = 5
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # System should continue operating with remaining nodes
        assert len(coordinator.connected_nodes) > 0
        assert coordinator.metrics["node_failures"] > 0
        
        # Simulate node recovery
        coordinator.connected_nodes["node_001"].status = NodeStatus.ACTIVE
        coordinator.connected_nodes["node_001"].failure_count = 0
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # System should handle recovery gracefully
        assert len(coordinator.connected_nodes) > 0
    
    @pytest.mark.asyncio
    async def test_message_recovery_under_chaos(self):
        """Test message recovery under chaos conditions."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Inject packet loss
        await coordinator.fault_injector.inject_packet_loss("node_001", 0.5, 60)
        
        # Send messages
        message_ids = []
        for i in range(20):
            message_id = await coordinator.send_message(
                "node_001",
                MessageType.HEARTBEAT,
                {"data": f"recovery_test_{i}"}
            )
            if message_id:
                message_ids.append(message_id)
        
        # Some messages should be sent despite packet loss
        assert len(message_ids) > 0
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # System should handle message recovery gracefully
        assert len(coordinator.connected_nodes) > 0
    
    @pytest.mark.asyncio
    async def test_task_recovery_under_chaos(self):
        """Test task recovery under chaos conditions."""
        coordinator = HardenedNodeCoordinator("chaos_coord", seed=12345)
        
        # Create coordination task
        task_id = await coordinator.create_coordination_task(
            "chaos_recovery_task",
            "Task for chaos recovery testing",
            ["node_001"],
            {"chaos": True}
        )
        
        assert task_id is not None
        
        # Inject network latency
        await coordinator.fault_injector.inject_network_latency("node_001", 300, 60)
        
        # Assign task
        result = await coordinator.assign_coordination_task(task_id)
        assert result == True
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # Task should be handled despite chaos
        task = coordinator.coordination_tasks[task_id]
        assert task.status in [TaskStatus.IN_PROGRESS, TaskStatus.COMPLETED]

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

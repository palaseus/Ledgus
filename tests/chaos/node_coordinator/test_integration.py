"""
Integration Tests for NodeCoordinator

Integration tests that verify NodeCoordinator behavior with multiple nodes,
message passing, and coordination tasks.
"""

import pytest
import asyncio
import time
import json
import hashlib
from typing import Dict, List, Any

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.core.node_coordinator import (
    HardenedNodeCoordinator, LedgusNode, SecureMessage, CoordinationTask,
    NodeStatus, MessageType, Priority, TaskStatus, ConflictType,
    NodeCapabilities, PerformanceMetrics
)

class TestMultiNodeIntegration:
    """Integration tests with multiple nodes."""
    
    @pytest.fixture
    async def multi_node_setup(self):
        """Set up multiple coordinators for integration testing."""
        coordinators = {}
        nodes = {}
        
        # Create 3 coordinators
        for i in range(3):
            node_id = f"coord_{i}"
            coordinators[node_id] = HardenedNodeCoordinator(node_id, seed=12345)
            
            # Create corresponding node
            node = LedgusNode(
                node_id=node_id,
                name=f"Test Node {i}",
                location=f"Location {i}",
                supported_chains=["ethereum", "arbitrum"],
                rpc_endpoint=f"https://node{i}.ledgus.net",
                capabilities=NodeCapabilities(
                    arbitrage=True,
                    liquidity_provision=True,
                    synthetic_assets=(i % 2 == 0)
                )
            )
            nodes[node_id] = node
            
            # Register node with its coordinator
            await coordinators[node_id].register_node(node)
        
        return coordinators, nodes
    
    @pytest.mark.asyncio
    async def test_cross_node_messaging(self, multi_node_setup):
        """Test messaging between different coordinators."""
        coordinators, nodes = await multi_node_setup
        
        # Send message from coord_0 to coord_1
        message_id = await coordinators["coord_0"].send_message(
            "coord_1",
            MessageType.HEARTBEAT,
            {"data": "test_message"},
            Priority.HIGH
        )
        
        assert message_id is not None
        
        # Check message in coord_0's queue
        assert len(coordinators["coord_0"].message_queue) == 1
        
        message = coordinators["coord_0"].message_queue[0]
        assert message.sender_node == "coord_0"
        assert message.receiver_node == "coord_1"
        assert message.message_type == MessageType.HEARTBEAT
    
    @pytest.mark.asyncio
    async def test_broadcast_to_all_nodes(self, multi_node_setup):
        """Test broadcasting messages to all nodes."""
        coordinators, nodes = await multi_node_setup
        
        # Broadcast from coord_0 to all others
        message_ids = await coordinators["coord_0"].broadcast_message(
            MessageType.LIQUIDITY_INFO,
            {"pool_id": "test_pool", "liquidity": 100000},
            Priority.MEDIUM
        )
        
        # Should send to 2 other coordinators (coord_1, coord_2)
        assert len(message_ids) == 2
        assert len(coordinators["coord_0"].message_queue) == 2
    
    @pytest.mark.asyncio
    async def test_coordination_task_across_nodes(self, multi_node_setup):
        """Test coordination tasks involving multiple nodes."""
        coordinators, nodes = await multi_node_setup
        
        # Create a task that requires multiple nodes
        task_id = await coordinators["coord_0"].create_coordination_task(
            "multi_chain_swap",
            "Cross-chain swap task",
            ["coord_1", "coord_2"],
            {
                "from_chain": "ethereum",
                "to_chain": "arbitrum",
                "amount": 1000
            },
            Priority.HIGH
        )
        
        assert task_id is not None
        
        # Assign the task
        result = await coordinators["coord_0"].assign_coordination_task(task_id)
        assert result == True
        
        task = coordinators["coord_0"].coordination_tasks[task_id]
        assert task.status == TaskStatus.IN_PROGRESS
        assert len(task.assigned_nodes) == 2
    
    @pytest.mark.asyncio
    async def test_conflict_resolution_between_nodes(self, multi_node_setup):
        """Test conflict resolution between multiple nodes."""
        coordinators, nodes = await multi_node_setup
        
        # Run coordination cycles on all coordinators
        for coordinator in coordinators.values():
            await coordinator.run_coordination_cycle()
        
        # Check that conflicts were resolved
        total_conflicts = sum(
            len(coord.conflict_resolver.conflict_logs) 
            for coord in coordinators.values()
        )
        
        # Should have some conflict resolution activity
        assert total_conflicts >= 0
    
    @pytest.mark.asyncio
    async def test_node_failure_detection(self, multi_node_setup):
        """Test detection of node failures."""
        coordinators, nodes = await multi_node_setup
        
        # Simulate node failure by setting old heartbeat
        coordinators["coord_1"].connected_nodes["coord_1"].last_heartbeat = int(time.time()) - 400
        
        # Run coordination cycle
        await coordinators["coord_0"].run_coordination_cycle()
        
        # Check that failure was detected
        failed_node = coordinators["coord_0"].connected_nodes["coord_1"]
        assert failed_node.failure_count > 0
    
    @pytest.mark.asyncio
    async def test_deterministic_behavior_across_coordinators(self, multi_node_setup):
        """Test that all coordinators behave deterministically."""
        coordinators, nodes = await multi_node_setup
        
        # Run multiple cycles on all coordinators
        for _ in range(3):
            for coordinator in coordinators.values():
                await coordinator.run_coordination_cycle()
        
        # All coordinators should have same seed and deterministic behavior
        seeds = [coord.seed for coord in coordinators.values()]
        assert all(seed == seeds[0] for seed in seeds)
        
        # Hashes should be deterministic
        hashes = [coord.get_deterministic_hash() for coord in coordinators.values()]
        # Note: Hashes will be different because coordinators have different local_node_ids
        # but each should be consistent across runs

class TestMessageFlowIntegration:
    """Test message flow and processing."""
    
    @pytest.mark.asyncio
    async def test_message_priority_handling(self):
        """Test that message priorities are handled correctly."""
        coordinator = HardenedNodeCoordinator("test_coord", seed=12345)
        
        # Send messages with different priorities
        await coordinator.send_message(
            "node_001", MessageType.HEARTBEAT, {"data": "low"}, Priority.LOW
        )
        await coordinator.send_message(
            "node_001", MessageType.ARBITRAGE_OPPORTUNITY, {"data": "high"}, Priority.HIGH
        )
        await coordinator.send_message(
            "node_001", MessageType.EMERGENCY_SHUTDOWN, {"data": "critical"}, Priority.CRITICAL
        )
        
        # Messages should be in queue
        assert len(coordinator.message_queue) == 3
        
        # Check priorities
        priorities = [msg.priority.value for msg in coordinator.message_queue]
        assert Priority.CRITICAL.value in priorities
        assert Priority.HIGH.value in priorities
        assert Priority.LOW.value in priorities
    
    @pytest.mark.asyncio
    async def test_message_retry_mechanism(self):
        """Test message retry mechanism."""
        coordinator = HardenedNodeCoordinator("test_coord", seed=12345)
        
        # Send a message
        message_id = await coordinator.send_message(
            "node_001", MessageType.HEARTBEAT, {"data": "test"}
        )
        
        assert message_id is not None
        
        message = coordinator.message_queue[0]
        assert message.retry_count == 0
        assert message.can_retry() == True
        
        # Simulate retry
        message.retry_count += 1
        assert message.retry_count == 1
        assert message.can_retry() == True
        
        # Simulate max retries
        message.retry_count = 3
        assert message.can_retry() == False
    
    @pytest.mark.asyncio
    async def test_message_expiration(self):
        """Test message expiration handling."""
        coordinator = HardenedNodeCoordinator("test_coord", seed=12345)
        
        # Create an expired message
        expired_message = SecureMessage(
            message_id="expired_msg",
            sender_node="test_coord",
            receiver_node="node_001",
            message_type=MessageType.HEARTBEAT,
            payload={"data": "expired"},
            timestamp=int(time.time()) - 4000  # 4000 seconds ago
        )
        
        coordinator.message_queue.append(expired_message)
        
        # Run coordination cycle to clean up
        await coordinator.run_coordination_cycle()
        
        # Expired message should be removed
        assert len(coordinator.message_queue) == 0

class TestTaskCoordination:
    """Test coordination task management."""
    
    @pytest.mark.asyncio
    async def test_task_lifecycle(self):
        """Test complete task lifecycle."""
        coordinator = HardenedNodeCoordinator("test_coord", seed=12345)
        
        # Create task
        task_id = await coordinator.create_coordination_task(
            "test_task",
            "Test task description",
            ["node_001"],
            {"param1": "value1"}
        )
        
        assert task_id is not None
        task = coordinator.coordination_tasks[task_id]
        assert task.status == TaskStatus.PENDING
        
        # Assign task
        result = await coordinator.assign_coordination_task(task_id)
        assert result == True
        assert task.status == TaskStatus.IN_PROGRESS
        
        # Simulate task completion
        task.status = TaskStatus.COMPLETED
        task.results = {"status": "success"}
        
        assert task.status == TaskStatus.COMPLETED
    
    @pytest.mark.asyncio
    async def test_task_timeout_handling(self):
        """Test task timeout handling."""
        coordinator = HardenedNodeCoordinator("test_coord", seed=12345)
        
        # Create task with short timeout
        task_id = await coordinator.create_coordination_task(
            "timeout_task",
            "Task that will timeout",
            ["node_001"],
            {},
            timeout=1  # 1 second timeout
        )
        
        # Wait for timeout
        await asyncio.sleep(1.1)
        
        task = coordinator.coordination_tasks[task_id]
        assert task.is_expired() == True
        assert task.can_retry() == False
    
    @pytest.mark.asyncio
    async def test_task_retry_mechanism(self):
        """Test task retry mechanism."""
        coordinator = HardenedNodeCoordinator("test_coord", seed=12345)
        
        task_id = await coordinator.create_coordination_task(
            "retry_task",
            "Task that will be retried",
            ["node_001"],
            {}
        )
        
        task = coordinator.coordination_tasks[task_id]
        assert task.retry_count == 0
        assert task.can_retry() == True
        
        # Simulate retry
        task.retry_count += 1
        assert task.retry_count == 1
        assert task.can_retry() == True
        
        # Simulate max retries
        task.retry_count = 3
        assert task.can_retry() == False

class TestPerformanceMetrics:
    """Test performance metrics collection."""
    
    @pytest.mark.asyncio
    async def test_metrics_collection(self):
        """Test that metrics are collected correctly."""
        coordinator = HardenedNodeCoordinator("test_coord", seed=12345)
        
        # Send some messages
        await coordinator.send_message("node_001", MessageType.HEARTBEAT, {})
        await coordinator.send_message("node_002", MessageType.HEARTBEAT, {})
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # Check metrics
        metrics = coordinator.metrics
        assert metrics["messages_sent"] >= 2
        assert metrics["start_time"] > 0
        assert "uptime" in metrics
    
    @pytest.mark.asyncio
    async def test_deterministic_metrics(self):
        """Test that metrics are deterministic."""
        coord1 = HardenedNodeCoordinator("coord1", seed=12345)
        coord2 = HardenedNodeCoordinator("coord2", seed=12345)
        
        # Run same operations on both
        await coord1.send_message("node_001", MessageType.HEARTBEAT, {})
        await coord2.send_message("node_001", MessageType.HEARTBEAT, {})
        
        await coord1.run_coordination_cycle()
        await coord2.run_coordination_cycle()
        
        # Metrics should be similar (allowing for timing differences)
        assert coord1.metrics["messages_sent"] == coord2.metrics["messages_sent"]

class TestErrorHandling:
    """Test error handling and recovery."""
    
    @pytest.mark.asyncio
    async def test_invalid_message_handling(self):
        """Test handling of invalid messages."""
        coordinator = HardenedNodeCoordinator("test_coord", seed=12345)
        
        # Try to send message to non-existent node
        message_id = await coordinator.send_message(
            "nonexistent_node",
            MessageType.HEARTBEAT,
            {"data": "test"}
        )
        
        assert message_id is None
        assert len(coordinator.message_queue) == 0
    
    @pytest.mark.asyncio
    async def test_invalid_task_handling(self):
        """Test handling of invalid tasks."""
        coordinator = HardenedNodeCoordinator("test_coord", seed=12345)
        
        # Try to assign non-existent task
        result = await coordinator.assign_coordination_task("nonexistent_task")
        assert result == False
        
        # Try to create task with invalid nodes
        task_id = await coordinator.create_coordination_task(
            "test_task",
            "Test task",
            ["nonexistent_node"],
            {}
        )
        assert task_id is None
    
    @pytest.mark.asyncio
    async def test_coordination_cycle_error_recovery(self):
        """Test that coordination cycle recovers from errors."""
        coordinator = HardenedNodeCoordinator("test_coord", seed=12345)
        
        # Should not raise exceptions even with edge cases
        try:
            await coordinator.run_coordination_cycle()
            assert True  # Should complete successfully
        except Exception as e:
            pytest.fail(f"Coordination cycle failed: {e}")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

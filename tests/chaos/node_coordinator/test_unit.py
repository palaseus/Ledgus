"""
Unit Tests for NodeCoordinator

Comprehensive unit tests for all NodeCoordinator components with deterministic behavior.
"""

import pytest
import asyncio
import time
import json
import hashlib
from typing import Dict, List, Any
from unittest.mock import Mock, patch

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.core.node_coordinator import (
    HardenedNodeCoordinator, LedgusNode, SecureMessage, CoordinationTask,
    NodeStatus, MessageType, Priority, TaskStatus, ConflictType,
    NodeCapabilities, PerformanceMetrics, DeterministicConflictResolver,
    FaultInjector
)

class TestLedgusNode:
    """Test cases for LedgusNode class."""
    
    def test_node_creation_valid(self):
        """Test valid node creation."""
        node = LedgusNode(
            node_id="test_node",
            name="Test Node",
            location="Test Location",
            supported_chains=["ethereum", "arbitrum"],
            rpc_endpoint="https://test.ledgus.net"
        )
        
        assert node.node_id == "test_node"
        assert node.name == "Test Node"
        assert node.status == NodeStatus.ACTIVE
        assert node.failure_count == 0
        assert len(node.partitioned_from) == 0
    
    def test_node_creation_invalid_rpc(self):
        """Test node creation with invalid RPC endpoint."""
        with pytest.raises(ValueError):
            LedgusNode(
                node_id="test_node",
                name="Test Node", 
                location="Test Location",
                supported_chains=["ethereum"],
                rpc_endpoint="invalid-endpoint"
            )
    
    def test_node_heartbeat_update(self):
        """Test node heartbeat update and failure detection."""
        node = LedgusNode(
            node_id="test_node",
            name="Test Node",
            location="Test Location", 
            supported_chains=["ethereum"],
            rpc_endpoint="https://test.ledgus.net"
        )
        
        # Simulate multiple old heartbeats to trigger failure
        for _ in range(4):  # Need 4 failures to trigger FAILED status
            node.last_heartbeat = int(time.time()) - 400  # 400 seconds ago
            node.update_heartbeat()
        
        assert node.status == NodeStatus.FAILED
    
    def test_node_health_check(self):
        """Test node health checking."""
        node = LedgusNode(
            node_id="test_node",
            name="Test Node",
            location="Test Location",
            supported_chains=["ethereum"],
            rpc_endpoint="https://test.ledgus.net"
        )
        
        # Healthy node
        assert node.is_healthy() == True
        
        # Unhealthy node (high error rate)
        node.performance_metrics.error_rate = 0.5
        assert node.is_healthy() == False
        
        # Failed node
        node.status = NodeStatus.FAILED
        assert node.is_healthy() == False
    
    def test_node_to_dict(self):
        """Test node serialization."""
        node = LedgusNode(
            node_id="test_node",
            name="Test Node",
            location="Test Location",
            supported_chains=["ethereum"],
            rpc_endpoint="https://test.ledgus.net"
        )
        
        node_dict = node.to_dict()
        
        assert "node_id" in node_dict
        assert "performance_metrics" in node_dict
        assert "capabilities" in node_dict
        assert node_dict["node_id"] == "test_node"

class TestSecureMessage:
    """Test cases for SecureMessage class."""
    
    def test_message_creation_valid(self):
        """Test valid message creation."""
        message = SecureMessage(
            message_id="550e8400-e29b-41d4-a716-446655440000",
            sender_node="node_001",
            receiver_node="node_002",
            message_type=MessageType.HEARTBEAT,
            payload={"data": "test"},
            priority=Priority.HIGH
        )
        
        assert message.message_id == "550e8400-e29b-41d4-a716-446655440000"
        assert message.sender_node == "node_001"
        assert message.receiver_node == "node_002"
        assert message.message_type == MessageType.HEARTBEAT
        assert message.priority == Priority.HIGH
        assert message.status == "pending"
        assert message.retry_count == 0
    
    def test_message_creation_invalid_id(self):
        """Test message creation with invalid message ID."""
        with pytest.raises(ValueError):
            SecureMessage(
                message_id="invalid-id",
                sender_node="node_001",
                receiver_node="node_002",
                message_type=MessageType.HEARTBEAT,
                payload={"data": "test"}
            )
    
    def test_message_expiration(self):
        """Test message expiration logic."""
        message = SecureMessage(
            message_id="550e8400-e29b-41d4-a716-446655440001",
            sender_node="node_001",
            receiver_node="node_002",
            message_type=MessageType.HEARTBEAT,
            payload={"data": "test"},
            timestamp=int(time.time()) - 4000  # 4000 seconds ago
        )
        
        assert message.is_expired() == True
        assert message.can_retry() == False
    
    def test_message_retry_logic(self):
        """Test message retry logic."""
        message = SecureMessage(
            message_id="550e8400-e29b-41d4-a716-446655440002",
            sender_node="node_001",
            receiver_node="node_002",
            message_type=MessageType.HEARTBEAT,
            payload={"data": "test"}
        )
        
        # Should be able to retry initially
        assert message.can_retry() == True
        
        # After max retries, should not be able to retry
        message.retry_count = 3
        assert message.can_retry() == False
    
    def test_message_to_dict(self):
        """Test message serialization."""
        message = SecureMessage(
            message_id="550e8400-e29b-41d4-a716-446655440003",
            sender_node="node_001",
            receiver_node="node_002",
            message_type=MessageType.HEARTBEAT,
            payload={"data": "test"}
        )
        
        message_dict = message.to_dict()
        
        assert "message_id" in message_dict
        assert "sender_node" in message_dict
        assert "receiver_node" in message_dict
        assert message_dict["message_id"] == "550e8400-e29b-41d4-a716-446655440003"

class TestCoordinationTask:
    """Test cases for CoordinationTask class."""
    
    def test_task_creation(self):
        """Test task creation."""
        task = CoordinationTask(
            task_id="task_001",
            task_type="multi_chain_swap",
            description="Test task",
            required_nodes=["node_001", "node_002"],
            parameters={"amount": 100}
        )
        
        assert task.task_id == "task_001"
        assert task.task_type == "multi_chain_swap"
        assert task.status == TaskStatus.PENDING
        assert len(task.assigned_nodes) == 0
    
    def test_task_expiration(self):
        """Test task expiration logic."""
        task = CoordinationTask(
            task_id="task_001",
            task_type="multi_chain_swap",
            description="Test task",
            required_nodes=["node_001"],
            parameters={},
            created_at=int(time.time()) - 4000,  # 4000 seconds ago
            timeout=3600
        )
        
        assert task.is_expired() == True
        assert task.can_retry() == False
    
    def test_task_retry_logic(self):
        """Test task retry logic."""
        task = CoordinationTask(
            task_id="task_001",
            task_type="multi_chain_swap",
            description="Test task",
            required_nodes=["node_001"],
            parameters={}
        )
        
        # Should be able to retry initially
        assert task.can_retry() == True
        
        # After max retries, should not be able to retry
        task.retry_count = 3
        assert task.can_retry() == False
    
    def test_task_to_dict(self):
        """Test task serialization."""
        task = CoordinationTask(
            task_id="task_001",
            task_type="multi_chain_swap",
            description="Test task",
            required_nodes=["node_001"],
            parameters={}
        )
        
        task_dict = task.to_dict()
        
        assert "task_id" in task_dict
        assert "task_type" in task_dict
        assert "status" in task_dict
        assert task_dict["task_id"] == "task_001"

class TestDeterministicConflictResolver:
    """Test cases for DeterministicConflictResolver."""
    
    def test_resolver_initialization(self):
        """Test conflict resolver initialization."""
        resolver = DeterministicConflictResolver(seed=12345)
        
        assert resolver.seed == 12345
        assert len(resolver.conflict_logs) == 0
        assert len(resolver.resolution_history) == 0
    
    @pytest.mark.asyncio
    async def test_arbitrage_conflict_resolution(self):
        """Test arbitrage conflict resolution."""
        resolver = DeterministicConflictResolver(seed=12345)
        
        # Create mock node metrics
        node_metrics = {
            "node_001": PerformanceMetrics(error_rate=0.01, network_latency=50, message_throughput=100),
            "node_002": PerformanceMetrics(error_rate=0.05, network_latency=100, message_throughput=80)
        }
        
        winner = await resolver.resolve_arbitrage_conflict(
            "arb_001", ["node_001", "node_002"], node_metrics
        )
        
        # Should return one of the competing nodes
        assert winner in ["node_001", "node_002"]
        
        # Should be deterministic with same seed
        winner2 = await resolver.resolve_arbitrage_conflict(
            "arb_002", ["node_001", "node_002"], node_metrics
        )
        
        # With same seed and same metrics, should get same result
        assert winner == winner2
    
    @pytest.mark.asyncio
    async def test_liquidity_conflict_resolution(self):
        """Test liquidity conflict resolution."""
        resolver = DeterministicConflictResolver(seed=12345)
        
        node_metrics = {
            "node_001": PerformanceMetrics(error_rate=0.01, uptime=3600, cpu_usage=50),
            "node_002": PerformanceMetrics(error_rate=0.05, uptime=1800, cpu_usage=80)
        }
        
        winner = await resolver.resolve_liquidity_conflict(
            "pool_001", ["node_001", "node_002"], node_metrics
        )
        
        assert winner in ["node_001", "node_002"]
    
    @pytest.mark.asyncio
    async def test_conflict_resolution_no_nodes(self):
        """Test conflict resolution with no competing nodes."""
        resolver = DeterministicConflictResolver(seed=12345)
        
        with pytest.raises(ValueError):
            await resolver.resolve_arbitrage_conflict("arb_001", [], {})

class TestFaultInjector:
    """Test cases for FaultInjector."""
    
    def test_fault_injector_initialization(self):
        """Test fault injector initialization."""
        injector = FaultInjector(seed=12345)
        
        assert injector.seed == 12345
        assert len(injector.active_faults) == 0
        assert len(injector.fault_history) == 0
    
    @pytest.mark.asyncio
    async def test_network_latency_injection(self):
        """Test network latency fault injection."""
        injector = FaultInjector(seed=12345)
        
        await injector.inject_network_latency("node_001", 100, 60)
        
        assert len(injector.active_faults) == 1
        assert len(injector.fault_history) == 1
        
        fault_id = list(injector.active_faults.keys())[0]
        fault = injector.active_faults[fault_id]
        
        assert fault["type"] == "network_latency"
        assert fault["node_id"] == "node_001"
        assert fault["latency_ms"] == 100
    
    @pytest.mark.asyncio
    async def test_packet_loss_injection(self):
        """Test packet loss fault injection."""
        injector = FaultInjector(seed=12345)
        
        await injector.inject_packet_loss("node_001", 0.1, 60)
        
        assert len(injector.active_faults) == 1
        
        fault_id = list(injector.active_faults.keys())[0]
        fault = injector.active_faults[fault_id]
        
        assert fault["type"] == "packet_loss"
        assert fault["node_id"] == "node_001"
        assert fault["loss_rate"] == 0.1
    
    @pytest.mark.asyncio
    async def test_network_partition_injection(self):
        """Test network partition fault injection."""
        injector = FaultInjector(seed=12345)
        
        await injector.inject_network_partition(["node_001", "node_002"], 120)
        
        assert len(injector.active_faults) == 1
        
        fault_id = list(injector.active_faults.keys())[0]
        fault = injector.active_faults[fault_id]
        
        assert fault["type"] == "network_partition"
        assert "node_001" in fault["node_ids"]
        assert "node_002" in fault["node_ids"]
    
    def test_fault_active_check(self):
        """Test fault active status checking."""
        injector = FaultInjector(seed=12345)
        
        # No faults initially
        assert injector.is_fault_active("nonexistent") == False
    
    def test_get_active_faults_for_node(self):
        """Test getting active faults for a specific node."""
        injector = FaultInjector(seed=12345)
        
        # No faults initially
        faults = injector.get_active_faults_for_node("node_001")
        assert len(faults) == 0

class TestHardenedNodeCoordinator:
    """Test cases for HardenedNodeCoordinator."""
    
    @pytest.fixture
    def coordinator(self):
        """Create a test coordinator."""
        return HardenedNodeCoordinator("test_coordinator", seed=12345)
    
    def test_coordinator_initialization(self):
        """Test coordinator initialization."""
        coordinator = HardenedNodeCoordinator("test_coordinator", seed=12345)
        
        assert coordinator.local_node_id == "test_coordinator"
        assert coordinator.seed == 12345
        assert len(coordinator.connected_nodes) == 3  # Seeded nodes
        assert len(coordinator.message_queue) == 0
        assert len(coordinator.coordination_tasks) == 0
    
    @pytest.mark.asyncio
    async def test_register_node_valid(self, coordinator):
        """Test valid node registration."""
        node = LedgusNode(
            node_id="new_node",
            name="New Node",
            location="New Location",
            supported_chains=["ethereum"],
            rpc_endpoint="https://new.ledgus.net"
        )
        
        result = await coordinator.register_node(node)
        
        assert result == True
        assert "new_node" in coordinator.connected_nodes
    
    @pytest.mark.asyncio
    async def test_register_node_invalid_rpc(self, coordinator):
        """Test node registration with invalid RPC."""
        node = LedgusNode(
            node_id="invalid_node",
            name="Invalid Node",
            location="Invalid Location",
            supported_chains=["ethereum"],
            rpc_endpoint="invalid-endpoint"
        )
        
        result = await coordinator.register_node(node)
        
        assert result == False
        assert "invalid_node" not in coordinator.connected_nodes
    
    @pytest.mark.asyncio
    async def test_register_node_duplicate(self, coordinator):
        """Test duplicate node registration."""
        # Try to register a node with existing ID
        node = LedgusNode(
            node_id="node_001",  # This ID already exists from seeding
            name="Duplicate Node",
            location="Duplicate Location",
            supported_chains=["ethereum"],
            rpc_endpoint="https://duplicate.ledgus.net"
        )
        
        result = await coordinator.register_node(node)
        
        assert result == False
    
    @pytest.mark.asyncio
    async def test_send_message_valid(self, coordinator):
        """Test valid message sending."""
        message_id = await coordinator.send_message(
            "node_001",
            MessageType.HEARTBEAT,
            {"data": "test"},
            Priority.HIGH
        )
        
        assert message_id is not None
        assert len(coordinator.message_queue) == 1
        
        message = coordinator.message_queue[0]
        assert message.message_id == message_id
        assert message.sender_node == "test_coordinator"
        assert message.receiver_node == "node_001"
    
    @pytest.mark.asyncio
    async def test_send_message_invalid_receiver(self, coordinator):
        """Test message sending to invalid receiver."""
        message_id = await coordinator.send_message(
            "nonexistent_node",
            MessageType.HEARTBEAT,
            {"data": "test"}
        )
        
        assert message_id is None
    
    @pytest.mark.asyncio
    async def test_broadcast_message(self, coordinator):
        """Test message broadcasting."""
        message_ids = await coordinator.broadcast_message(
            MessageType.LIQUIDITY_INFO,
            {"pool_id": "test_pool"},
            Priority.MEDIUM
        )
        
        # Should send to all connected nodes except self
        assert len(message_ids) == 3  # 3 seeded nodes
        assert len(coordinator.message_queue) == 3
    
    @pytest.mark.asyncio
    async def test_create_coordination_task(self, coordinator):
        """Test coordination task creation."""
        task_id = await coordinator.create_coordination_task(
            "multi_chain_swap",
            "Test task",
            ["node_001", "node_002"],
            {"amount": 100}
        )
        
        assert task_id is not None
        assert task_id in coordinator.coordination_tasks
        
        task = coordinator.coordination_tasks[task_id]
        assert task.task_type == "multi_chain_swap"
        assert task.status == TaskStatus.PENDING
    
    @pytest.mark.asyncio
    async def test_create_coordination_task_invalid_nodes(self, coordinator):
        """Test coordination task creation with invalid nodes."""
        task_id = await coordinator.create_coordination_task(
            "multi_chain_swap",
            "Test task",
            ["nonexistent_node"],
            {"amount": 100}
        )
        
        assert task_id is None
    
    @pytest.mark.asyncio
    async def test_assign_coordination_task(self, coordinator):
        """Test coordination task assignment."""
        # First create a task
        task_id = await coordinator.create_coordination_task(
            "multi_chain_swap",
            "Test task",
            ["node_001"],
            {"amount": 100}
        )
        
        assert task_id is not None
        
        # Then assign it
        result = await coordinator.assign_coordination_task(task_id)
        
        assert result == True
        
        task = coordinator.coordination_tasks[task_id]
        assert task.status == TaskStatus.IN_PROGRESS
        assert len(task.assigned_nodes) > 0
    
    @pytest.mark.asyncio
    async def test_assign_coordination_task_invalid(self, coordinator):
        """Test coordination task assignment with invalid task ID."""
        result = await coordinator.assign_coordination_task("nonexistent_task")
        
        assert result == False
    
    @pytest.mark.asyncio
    async def test_resolve_conflicts(self, coordinator):
        """Test conflict resolution."""
        resolved_conflicts = await coordinator.resolve_conflicts()
        
        # Should return a list (may be empty)
        assert isinstance(resolved_conflicts, list)
    
    @pytest.mark.asyncio
    async def test_coordination_cycle(self, coordinator):
        """Test complete coordination cycle."""
        # Should not raise any exceptions
        await coordinator.run_coordination_cycle()
        
        # Should have processed some tasks or messages
        assert len(coordinator.coordination_logs) > 0
    
    def test_get_coordination_status(self, coordinator):
        """Test getting coordination status."""
        status = coordinator.get_coordination_status()
        
        assert "local_node_id" in status
        assert "connected_nodes" in status
        assert "message_queue" in status
        assert "coordination_tasks" in status
        assert "metrics" in status
        assert status["local_node_id"] == "test_coordinator"
    
    def test_get_deterministic_hash(self, coordinator):
        """Test deterministic hash generation."""
        hash1 = coordinator.get_deterministic_hash()
        hash2 = coordinator.get_deterministic_hash()
        
        # Should be deterministic
        assert hash1 == hash2
        assert len(hash1) == 64  # SHA256 hex length
    
    def test_deterministic_behavior(self):
        """Test that coordinator behavior is deterministic with same seed."""
        coord1 = HardenedNodeCoordinator("coord1", seed=12345)
        coord2 = HardenedNodeCoordinator("coord2", seed=12345)
        
        # Should have same initial state
        assert coord1.seed == coord2.seed
        assert len(coord1.connected_nodes) == len(coord2.connected_nodes)
        
        # Should have same deterministic hash
        assert coord1.get_deterministic_hash() == coord2.get_deterministic_hash()

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

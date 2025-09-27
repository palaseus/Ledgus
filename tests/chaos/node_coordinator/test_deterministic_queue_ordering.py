"""
Test Deterministic Queue Ordering

Unit tests for deterministic message processing queue ordering.
"""

import pytest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.core.deterministic_queue import DeterministicQueue, DeterministicMessage

class TestDeterministicQueueOrdering:
    """Test deterministic queue ordering."""
    
    def test_deterministic_queue_ordering(self):
        """Test that queue produces deterministic ordering."""
        queue = DeterministicQueue(seed=12345)
        
        # Create test messages with different priorities and timestamps
        test_messages = [
            {
                "message_id": "msg_001",
                "sender_node": "node_001",
                "receiver_node": "node_002",
                "message_type": "arbitrage_opportunity",
                "priority": 1,  # High priority
                "payload": {"profit": 0.05},
                "deterministic_timestamp": 1600000000,
                "sequence_number": 1
            },
            {
                "message_id": "msg_002", 
                "sender_node": "node_002",
                "receiver_node": "node_001",
                "message_type": "liquidity_info",
                "priority": 0,  # Low priority
                "payload": {"liquidity": 1000},
                "deterministic_timestamp": 1600000001,
                "sequence_number": 2
            },
            {
                "message_id": "msg_003",
                "sender_node": "node_001", 
                "receiver_node": "node_003",
                "message_type": "governance_vote",
                "priority": 1,  # Same priority as msg_001
                "payload": {"proposal_id": "prop_001"},
                "deterministic_timestamp": 1600000000,  # Same timestamp as msg_001
                "sequence_number": 3
            }
        ]
        
        # Enqueue messages
        for message in test_messages:
            queue.enqueue(message)
        
        # Dequeue messages and collect order
        dequeued_order = []
        while not queue.is_empty():
            msg = queue.dequeue()
            if msg:
                dequeued_order.append(msg["message_id"])
        
        # Expected order: msg_001, msg_003 (same priority/timestamp, sorted by sender), msg_002
        expected_order = ["msg_001", "msg_003", "msg_002"]
        
        assert dequeued_order == expected_order, f"Expected {expected_order}, got {dequeued_order}"
        
        print(f"✅ Deterministic queue ordering test passed")
        print(f"   Dequeued order: {dequeued_order}")
    
    def test_queue_reproducibility(self):
        """Test that queue produces identical ordering across runs."""
        # Test with randomized but seed-controlled messages
        test_messages = []
        for i in range(10):
            test_messages.append({
                "message_id": f"msg_{i:03d}",
                "sender_node": f"node_{(i % 3) + 1:03d}",
                "receiver_node": f"node_{((i + 1) % 3) + 1:03d}",
                "message_type": ["arbitrage_opportunity", "liquidity_info", "governance_vote"][i % 3],
                "priority": i % 3,
                "payload": {"data": f"test_{i}"},
                "deterministic_timestamp": 1600000000 + i,
                "sequence_number": i + 1
            })
        
        # Run twice with same seed
        queue1 = DeterministicQueue(seed=12345)
        queue2 = DeterministicQueue(seed=12345)
        
        # Enqueue to both queues
        for message in test_messages:
            queue1.enqueue(message)
            queue2.enqueue(message)
        
        # Dequeue from both queues
        order1 = []
        order2 = []
        
        while not queue1.is_empty():
            msg = queue1.dequeue()
            if msg:
                order1.append(msg["message_id"])
        
        while not queue2.is_empty():
            msg = queue2.dequeue()
            if msg:
                order2.append(msg["message_id"])
        
        # Orders should be identical
        assert order1 == order2, f"Queue ordering should be reproducible: {order1} != {order2}"
        
        print(f"✅ Queue reproducibility test passed")
        print(f"   Order 1: {order1}")
        print(f"   Order 2: {order2}")
    
    def test_queue_state_hashing(self):
        """Test that queue state produces deterministic hash."""
        queue = DeterministicQueue(seed=12345)
        
        # Add some messages
        test_messages = [
            {
                "message_id": "msg_001",
                "sender_node": "node_001",
                "receiver_node": "node_002", 
                "message_type": "arbitrage_opportunity",
                "priority": 1,
                "payload": {"profit": 0.05},
                "deterministic_timestamp": 1600000000,
                "sequence_number": 1
            },
            {
                "message_id": "msg_002",
                "sender_node": "node_002",
                "receiver_node": "node_001",
                "message_type": "liquidity_info", 
                "priority": 0,
                "payload": {"liquidity": 1000},
                "deterministic_timestamp": 1600000001,
                "sequence_number": 2
            }
        ]
        
        for message in test_messages:
            queue.enqueue(message)
        
        # Get queue state
        state1 = queue.get_queue_state()
        state2 = queue.get_queue_state()
        
        # States should be identical
        assert state1 == state2, "Queue state should be deterministic"
        
        # Check that state contains expected fields
        assert "seed" in state1
        assert "message_counter" in state1
        assert "queue_size" in state1
        assert "messages" in state1
        assert len(state1["messages"]) == 2
        
        print(f"✅ Queue state hashing test passed")
        print(f"   Queue state: {state1}")
    
    def test_verify_deterministic_ordering(self):
        """Test the verify_deterministic_ordering method."""
        queue = DeterministicQueue(seed=12345)
        
        test_messages = [
            {
                "message_id": "msg_001",
                "sender_node": "node_001",
                "receiver_node": "node_002",
                "message_type": "arbitrage_opportunity",
                "priority": 1,
                "payload": {"profit": 0.05},
                "deterministic_timestamp": 1600000000,
                "sequence_number": 1
            },
            {
                "message_id": "msg_002",
                "sender_node": "node_002", 
                "receiver_node": "node_001",
                "message_type": "liquidity_info",
                "priority": 0,
                "payload": {"liquidity": 1000},
                "deterministic_timestamp": 1600000001,
                "sequence_number": 2
            }
        ]
        
        # Verify deterministic ordering
        is_deterministic = queue.verify_deterministic_ordering(test_messages)
        assert is_deterministic, "Queue should produce deterministic ordering"
        
        print(f"✅ Verify deterministic ordering test passed")

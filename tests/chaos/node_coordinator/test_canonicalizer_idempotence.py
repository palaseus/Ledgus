"""
Test State Canonicalizer Idempotence

Unit tests for state canonicalizer idempotence verification.
"""

import pytest
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.core.state_canonicalizer import StateCanonicalizer

class TestStateCanonicalizerIdempotence:
    """Test state canonicalizer idempotence."""
    
    def test_canonicalizer_idempotence(self):
        """Test that canonicalization is idempotent."""
        canonicalizer = StateCanonicalizer(seed=12345)
        
        # Test state with various data types
        test_state = {
            "local_node_id": "test_node",
            "connected_nodes": {
                "node_001": {
                    "node_id": "node_001",
                    "name": "Node 1",
                    "status": "active",
                    "capabilities": ["arbitrage", "governance"],
                    "supported_chains": ["ethereum", "polygon"],
                    "last_heartbeat": 1600000000,
                    "created_at": 1600000000
                },
                "node_002": {
                    "node_id": "node_002", 
                    "name": "Node 2",
                    "status": "inactive",
                    "capabilities": ["liquidity"],
                    "supported_chains": ["ethereum"],
                    "last_heartbeat": 1600000001,
                    "created_at": 1600000001
                }
            },
            "message_queue": [
                {
                    "message_id": "msg_001",
                    "sender_node": "node_001",
                    "receiver_node": "node_002",
                    "message_type": "arbitrage_opportunity",
                    "priority": 1,
                    "payload": {"profit": 0.05, "chain": "ethereum"},
                    "deterministic_timestamp": 1600000000,
                    "sequence_number": 1
                }
            ],
            "metrics": {
                "messages_sent": 10,
                "messages_finalized": 8,
                "retries_total": 2,
                "avg_retry_time_seeded": 150.5
            },
            "seed": 12345
        }
        
        # Test idempotence
        is_idempotent = canonicalizer.verify_idempotence(test_state)
        assert is_idempotent, "Canonicalization should be idempotent"
        
        # Test canonical hash consistency
        hash1 = canonicalizer.get_canonical_hash(test_state)
        hash2 = canonicalizer.get_canonical_hash(test_state)
        assert hash1 == hash2, "Canonical hash should be consistent"
        
        # Test canonicalization removes ephemeral fields
        canonical_state = canonicalizer.canonicalize_state(test_state)
        
        # Check that ephemeral fields are removed
        for node_data in canonical_state["connected_nodes"].values():
            assert "last_heartbeat" not in node_data
            assert "created_at" not in node_data
        
        # Check that floats are normalized
        for metric_value in canonical_state["metrics"].values():
            if isinstance(metric_value, str) and "." in metric_value:
                # Should be normalized to fixed precision
                decimal_places = len(metric_value.split(".")[1])
                assert decimal_places <= 12, "Float precision should be normalized"
        
        print(f"✅ Canonicalizer idempotence test passed")
        print(f"   Hash: {hash1}")
        print(f"   Canonical state keys: {list(canonical_state.keys())}")
    
    def test_deterministic_ordering(self):
        """Test that canonicalization produces deterministic ordering."""
        canonicalizer = StateCanonicalizer(seed=12345)
        
        # Test state with unordered data
        test_state = {
            "z_field": "last",
            "a_field": "first", 
            "m_field": "middle",
            "connected_nodes": {
                "node_003": {"node_id": "node_003", "name": "Node 3"},
                "node_001": {"node_id": "node_001", "name": "Node 1"},
                "node_002": {"node_id": "node_002", "name": "Node 2"}
            }
        }
        
        canonical_state = canonicalizer.canonicalize_state(test_state)
        
        # Check that keys are sorted
        assert list(canonical_state.keys()) == ["a_field", "connected_nodes", "m_field", "z_field"]
        assert list(canonical_state["connected_nodes"].keys()) == ["node_001", "node_002", "node_003"]
        
        print(f"✅ Deterministic ordering test passed")
        print(f"   Ordered keys: {list(canonical_state.keys())}")
    
    def test_float_normalization(self):
        """Test that floats are normalized to fixed precision."""
        canonicalizer = StateCanonicalizer(seed=12345)
        
        test_state = {
            "metrics": {
                "profit": 0.1234567890123456789,
                "loss": -0.9876543210987654321,
                "ratio": 1.0 / 3.0
            }
        }
        
        canonical_state = canonicalizer.canonicalize_state(test_state)
        
        # Check that floats are normalized to strings with fixed precision
        for key, value in canonical_state["metrics"].items():
            assert isinstance(value, str), f"Float {key} should be normalized to string"
            if "." in value:
                decimal_places = len(value.split(".")[1])
                assert decimal_places <= 12, f"Float {key} should have <= 12 decimal places"
        
        print(f"✅ Float normalization test passed")
        print(f"   Normalized metrics: {canonical_state['metrics']}")

"""
State Canonicalizer - Mission-Critical State Sanitization

Aerospace-grade canonical serializer and sanitizer for deterministic state hashing.
Eliminates all non-deterministic elements and ensures bitwise identical serialization.
"""

import json
import hashlib
from typing import Dict, List, Any, Union, Tuple
from dataclasses import dataclass
import structlog

logger = structlog.get_logger("state_canonicalizer")

@dataclass
class CanonicalizationRules:
    """Deterministic canonicalization rules."""
    float_precision: int = 12
    timestamp_normalization: bool = True
    remove_ephemeral: bool = True
    deterministic_ordering: bool = True
    utf8_normalization: bool = True

class StateCanonicalizer:
    """Mission-critical state canonicalizer for deterministic serialization."""
    
    def __init__(self, seed: int):
        self.seed = seed
        self.rules = CanonicalizationRules()
        
        logger.info("StateCanonicalizer initialized", seed=seed)
    
    def canonicalize_state(self, raw_state: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize raw state to deterministic format."""
        logger.info("Canonicalizing state", state_keys=list(raw_state.keys()))
        
        # Deep copy to avoid modifying original
        canonical_state = self._deep_copy_state(raw_state)
        
        # Apply canonicalization rules
        canonical_state = self._canonicalize_nodes(canonical_state)
        canonical_state = self._canonicalize_messages(canonical_state)
        canonical_state = self._canonicalize_tasks(canonical_state)
        canonical_state = self._canonicalize_metrics(canonical_state)
        canonical_state = self._canonicalize_partitions(canonical_state)
        canonical_state = self._canonicalize_journal_entries(canonical_state)
        
        # Remove ephemeral fields
        if self.rules.remove_ephemeral:
            canonical_state = self._remove_ephemeral_fields(canonical_state)
        
        # Normalize timestamps
        if self.rules.timestamp_normalization:
            canonical_state = self._normalize_timestamps(canonical_state)
        
        # Normalize floats
        canonical_state = self._normalize_floats(canonical_state)
        
        # Ensure deterministic ordering
        if self.rules.deterministic_ordering:
            canonical_state = self._apply_deterministic_ordering(canonical_state)
        
        logger.info("State canonicalized", 
                   original_keys=len(raw_state),
                   canonical_keys=len(canonical_state))
        
        return canonical_state
    
    def _deep_copy_state(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Deep copy state to avoid modifying original."""
        return json.loads(json.dumps(state, default=str))
    
    def _canonicalize_nodes(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize connected nodes with deterministic ordering."""
        if "connected_nodes" not in state:
            return state
        
        nodes = state["connected_nodes"]
        canonical_nodes = {}
        
        # Sort nodes by node_id for deterministic ordering
        for node_id in sorted(nodes.keys()):
            node_data = nodes[node_id].copy()
            
            # Remove ephemeral fields
            node_data.pop("last_heartbeat", None)
            node_data.pop("created_at", None)
            node_data.pop("performance_metrics", None)
            node_data.pop("failure_count", None)
            node_data.pop("partitioned_from", None)
            node_data.pop("message_history", None)
            
            # Normalize status
            if "status" in node_data:
                if hasattr(node_data["status"], 'value'):
                    node_data["status"] = node_data["status"].value
                node_data["status"] = str(node_data["status"]).lower()
            
            # Sort capabilities and supported_chains
            if "capabilities" in node_data:
                node_data["capabilities"] = sorted(node_data["capabilities"])
            if "supported_chains" in node_data:
                node_data["supported_chains"] = sorted(node_data["supported_chains"])
            
            canonical_nodes[node_id] = node_data
        
        state["connected_nodes"] = canonical_nodes
        return state
    
    def _canonicalize_messages(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize message queue with deterministic ordering."""
        if "message_queue" not in state:
            return state
        
        messages = state["message_queue"]
        canonical_messages = []
        
        # Sort messages by deterministic priority
        sorted_messages = sorted(messages, key=self._message_sort_key)
        
        for message in sorted_messages:
            canonical_message = self._canonicalize_single_message(message)
            canonical_messages.append(canonical_message)
        
        state["message_queue"] = canonical_messages
        return state
    
    def _message_sort_key(self, message: Dict[str, Any]) -> Tuple[int, str, str, int]:
        """Generate deterministic sort key for message."""
        # Priority (higher number = higher priority)
        priority = message.get("priority", 0)
        if hasattr(priority, 'value'):
            priority = priority.value
        
        # Deterministic timestamp (use seed-based timestamp)
        timestamp = message.get("deterministic_timestamp", 0)
        
        # Sender node for tie-breaking
        sender = message.get("sender_node", "")
        
        # Sequence number for final tie-breaking
        sequence = message.get("sequence_number", 0)
        
        return (priority, timestamp, sender, sequence)
    
    def _canonicalize_single_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize single message."""
        canonical_message = {}
        
        # Core fields
        for field in ["message_id", "sender_node", "receiver_node", "message_type", 
                      "priority", "sequence_number", "idempotency_key", "status"]:
            if field in message:
                value = message[field]
                if hasattr(value, 'value'):
                    value = value.value
                canonical_message[field] = str(value)
        
        # Payload canonicalization
        if "payload" in message:
            canonical_message["payload"] = self._canonicalize_payload(message["payload"])
        
        # Timestamps (use deterministic timestamps only)
        for field in ["created_at", "deterministic_timestamp", "last_retry_timestamp"]:
            if field in message:
                canonical_message[field] = message[field]
        
        # Retry information
        for field in ["retry_count", "last_retry_seed"]:
            if field in message:
                canonical_message[field] = message[field]
        
        # Signatures and hashes
        for field in ["sender_signature", "message_hash"]:
            if field in message:
                canonical_message[field] = str(message[field])
        
        # Boolean fields
        for field in ["partition_safe"]:
            if field in message:
                canonical_message[field] = bool(message[field])
        
        # Receipt canonicalization
        if "receipt" in message and message["receipt"]:
            canonical_message["receipt"] = self._canonicalize_receipt(message["receipt"])
        
        return canonical_message
    
    def _canonicalize_payload(self, payload: Any) -> Any:
        """Canonicalize message payload."""
        if isinstance(payload, dict):
            canonical_payload = {}
            for key in sorted(payload.keys()):
                canonical_payload[key] = self._canonicalize_payload(payload[key])
            return canonical_payload
        elif isinstance(payload, list):
            return [self._canonicalize_payload(item) for item in payload]
        elif isinstance(payload, float):
            return self._normalize_float(payload)
        else:
            return payload
    
    def _canonicalize_receipt(self, receipt: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize message receipt."""
        canonical_receipt = {}
        
        for field in ["message_id", "receiver_node", "processed_at", 
                      "receipt_signature", "deterministic_timestamp", "sequence_number"]:
            if field in receipt:
                canonical_receipt[field] = receipt[field]
        
        return canonical_receipt
    
    def _canonicalize_tasks(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize coordination tasks."""
        if "coordination_tasks" not in state:
            return state
        
        tasks = state["coordination_tasks"]
        canonical_tasks = {}
        
        # Sort tasks by task_id
        for task_id in sorted(tasks.keys()):
            task_data = tasks[task_id].copy()
            
            # Remove ephemeral fields
            task_data.pop("created_at", None)
            task_data.pop("updated_at", None)
            task_data.pop("last_heartbeat", None)
            
            # Sort arrays
            for field in ["required_nodes", "assigned_nodes"]:
                if field in task_data:
                    task_data[field] = sorted(task_data[field])
            
            # Canonicalize parameters and results
            for field in ["parameters", "results"]:
                if field in task_data:
                    task_data[field] = self._canonicalize_payload(task_data[field])
            
            canonical_tasks[task_id] = task_data
        
        state["coordination_tasks"] = canonical_tasks
        return state
    
    def _canonicalize_metrics(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize metrics with deterministic ordering."""
        if "metrics" not in state:
            return state
        
        metrics = state["metrics"]
        canonical_metrics = {}
        
        # Sort metrics by key
        for key in sorted(metrics.keys()):
            value = metrics[key]
            if isinstance(value, float):
                canonical_metrics[key] = self._normalize_float(value)
            else:
                canonical_metrics[key] = value
        
        state["metrics"] = canonical_metrics
        return state
    
    def _canonicalize_partitions(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize partitions with deterministic ordering."""
        if "partitions" not in state:
            return state
        
        partitions = state["partitions"]
        canonical_partitions = []
        
        # Sort partitions by partition_id
        sorted_partitions = sorted(partitions, key=lambda x: x.get("partition_id", ""))
        
        for partition in sorted_partitions:
            canonical_partition = {}
            
            for field in ["partition_id", "affected_nodes", "detected_at", 
                          "quorum_available", "safe_mode_triggered"]:
                if field in partition:
                    value = partition[field]
                    if field == "affected_nodes":
                        value = sorted(value)
                    canonical_partition[field] = value
            
            canonical_partitions.append(canonical_partition)
        
        state["partitions"] = canonical_partitions
        return state
    
    def _canonicalize_journal_entries(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize journal entries with deterministic ordering."""
        if "journal_entries" not in state:
            return state
        
        entries = state["journal_entries"]
        canonical_entries = []
        
        # Sort entries by timestamp, then by message_id
        sorted_entries = sorted(entries, key=lambda x: (x.get("timestamp", 0), x.get("message_id", "")))
        
        for entry in sorted_entries:
            canonical_entry = {}
            
            for field in ["timestamp", "message_id", "sender_node", "receiver_node", 
                          "message_type", "sequence_number", "idempotency_key", 
                          "receipt_signature", "deterministic_timestamp", "message_hash"]:
                if field in entry:
                    canonical_entry[field] = entry[field]
            
            canonical_entries.append(canonical_entry)
        
        state["journal_entries"] = canonical_entries
        return state
    
    def _remove_ephemeral_fields(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Remove ephemeral fields that change between runs."""
        ephemeral_fields = [
            "uptime", "start_time", "cycle_start_time", "last_heartbeat",
            "created_at", "updated_at", "performance_metrics", "failure_count",
            "partitioned_from", "message_history", "ack_pending_since"
        ]
        
        def remove_ephemeral_recursive(obj):
            if isinstance(obj, dict):
                return {k: remove_ephemeral_recursive(v) for k, v in obj.items() 
                       if k not in ephemeral_fields}
            elif isinstance(obj, list):
                return [remove_ephemeral_recursive(item) for item in obj]
            else:
                return obj
        
        return remove_ephemeral_recursive(state)
    
    def _normalize_timestamps(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize timestamps to deterministic values."""
        def normalize_timestamp_recursive(obj):
            if isinstance(obj, dict):
                result = {}
                for k, v in obj.items():
                    if k.endswith("_timestamp") or k.endswith("_at"):
                        # Replace with seed-based deterministic timestamp
                        result[k] = self._compute_deterministic_timestamp()
                    else:
                        result[k] = normalize_timestamp_recursive(v)
                return result
            elif isinstance(obj, list):
                return [normalize_timestamp_recursive(item) for item in obj]
            else:
                return obj
        
        return normalize_timestamp_recursive(state)
    
    def _compute_deterministic_timestamp(self) -> int:
        """Compute deterministic timestamp based on seed."""
        # Use seed-based deterministic timestamp
        base_time = 1600000000
        return base_time + (self.seed % 3600)
    
    def _normalize_floats(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize floating point numbers to fixed precision."""
        def normalize_float_recursive(obj):
            if isinstance(obj, float):
                return self._normalize_float(obj)
            elif isinstance(obj, dict):
                return {k: normalize_float_recursive(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [normalize_float_recursive(item) for item in obj]
            else:
                return obj
        
        return normalize_float_recursive(state)
    
    def _normalize_float(self, value: float) -> str:
        """Normalize float to fixed precision string."""
        return f"{value:.{self.rules.float_precision}f}"
    
    def _apply_deterministic_ordering(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Apply deterministic ordering to all collections."""
        def order_recursive(obj):
            if isinstance(obj, dict):
                # Sort dictionary keys
                return {k: order_recursive(v) for k, v in sorted(obj.items())}
            elif isinstance(obj, list):
                # Sort list items if they're comparable
                try:
                    return sorted([order_recursive(item) for item in obj])
                except TypeError:
                    # If items aren't comparable, just recurse
                    return [order_recursive(item) for item in obj]
            else:
                return obj
        
        return order_recursive(state)
    
    def verify_idempotence(self, state: Dict[str, Any]) -> bool:
        """Verify that canonicalization is idempotent."""
        canonical_once = self.canonicalize_state(state)
        canonical_twice = self.canonicalize_state(canonical_once)
        
        # Compare JSON serialization
        json_once = json.dumps(canonical_once, sort_keys=True, default=str, separators=(',', ':'))
        json_twice = json.dumps(canonical_twice, sort_keys=True, default=str, separators=(',', ':'))
        
        is_idempotent = json_once == json_twice
        
        logger.info("Idempotence verification", 
                   is_idempotent=is_idempotent,
                   json_length=len(json_once))
        
        return is_idempotent
    
    def get_canonical_hash(self, state: Dict[str, Any]) -> str:
        """Get deterministic hash of canonicalized state."""
        canonical_state = self.canonicalize_state(state)
        canonical_json = json.dumps(canonical_state, sort_keys=True, default=str, separators=(',', ':'))
        return hashlib.sha256(canonical_json.encode('utf-8')).hexdigest()

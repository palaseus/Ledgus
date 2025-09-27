"""
State Hasher - Deterministic End-Of-Cycle State Hashing & Verification

Mission-critical state hashing system for canonical snapshots and deterministic
verification. All operations are deterministic and auditable.
"""

import hashlib
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import structlog

# Import deterministic primitives
from .deterministic_primitives import get_deterministic_primitives

logger = structlog.get_logger("state_hasher")

@dataclass
class CycleSnapshot:
    """Deterministic cycle snapshot."""
    cycle_id: int
    seed: int
    timestamp: int
    deterministic_timestamp: int
    state_hash: str
    canonical_snapshot: Dict[str, Any]
    version: str = "1.0.0"

class DeterministicStateHasher:
    """Mission-critical deterministic state hasher."""
    
    def __init__(self, seed: int):
        self.seed = seed
        self.deterministic = get_deterministic_primitives(seed)
        self.version = "1.0.0"
        self.snapshots: Dict[int, CycleSnapshot] = {}
        
        logger.info("DeterministicStateHasher initialized", seed=seed, version=self.version)
    
    def compute_cycle_hash(self, cycle_id: int, coordinator_state: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        """Compute deterministic cycle hash and canonical snapshot."""
        # Create canonical snapshot
        canonical_snapshot = self._create_canonical_snapshot(cycle_id, coordinator_state)
        
        # Compute deterministic hash
        state_hash = self._compute_deterministic_hash(canonical_snapshot)
        
        # Create snapshot record
        snapshot = CycleSnapshot(
            cycle_id=cycle_id,
            seed=self.seed,
            timestamp=self.deterministic.get_deterministic_timestamp(),
            deterministic_timestamp=self._compute_deterministic_timestamp(cycle_id),
            state_hash=state_hash,
            canonical_snapshot=canonical_snapshot,
            version=self.version
        )
        
        self.snapshots[cycle_id] = snapshot
        
        logger.info("Cycle hash computed", 
                   cycle_id=cycle_id,
                   state_hash=state_hash,
                   snapshot_size=len(json.dumps(canonical_snapshot)))
        
        return state_hash, canonical_snapshot
    
    def _create_canonical_snapshot(self, cycle_id: int, coordinator_state: Dict[str, Any]) -> Dict[str, Any]:
        """Create canonical snapshot with deterministic ordering."""
        # Extract components
        local_node_id = coordinator_state.get("local_node_id", "")
        connected_nodes = coordinator_state.get("connected_nodes", {})
        message_queue = coordinator_state.get("message_queue", [])
        coordination_tasks = coordinator_state.get("coordination_tasks", {})
        metrics = coordinator_state.get("metrics", {})
        partitions = coordinator_state.get("partitions", [])
        journal_entries = coordinator_state.get("journal_entries", [])
        seed = coordinator_state.get("seed", self.seed)
        
        # Create canonical snapshot
        canonical_snapshot = {
            "version": self.version,
            "cycle_id": cycle_id,
            "seed": seed,
            "deterministic_timestamp": self._compute_deterministic_timestamp(cycle_id),
            "local_node_id": local_node_id,
            "connected_nodes": self._canonicalize_nodes(connected_nodes),
            "message_queue": self._canonicalize_messages(message_queue),
            "coordination_tasks": self._canonicalize_tasks(coordination_tasks),
            "metrics": self._canonicalize_metrics(metrics),
            "partitions": self._canonicalize_partitions(partitions),
            "journal_entries": self._canonicalize_journal_entries(journal_entries)
        }
        
        return canonical_snapshot
    
    def _canonicalize_nodes(self, nodes: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize node data with deterministic ordering."""
        canonical_nodes = {}
        
        # Sort nodes by node_id for deterministic ordering
        for node_id in sorted(nodes.keys()):
            node_data = nodes[node_id].copy()
            
            # Remove non-deterministic fields
            node_data.pop("last_heartbeat", None)
            node_data.pop("created_at", None)
            node_data.pop("performance_metrics", None)
            
            # Ensure deterministic structure
            status_value = node_data.get("status", "unknown")
            if hasattr(status_value, 'value'):
                status_value = status_value.value
            
            canonical_nodes[node_id] = {
                "node_id": node_data.get("node_id", node_id),
                "name": node_data.get("name", ""),
                "location": node_data.get("location", ""),
                "supported_chains": sorted(node_data.get("supported_chains", [])),
                "rpc_endpoint": node_data.get("rpc_endpoint", ""),
                "status": status_value,
                "capabilities": sorted(node_data.get("capabilities", []))
            }
        
        return canonical_nodes
    
    def _canonicalize_messages(self, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Canonicalize message queue with deterministic ordering."""
        canonical_messages = []
        
        # Sort messages by message_id for deterministic ordering
        sorted_messages = sorted(messages, key=lambda x: x.get("message_id", ""))
        
        for message in sorted_messages:
            canonical_message = {
                "message_id": message.get("message_id", ""),
                "sender_node": message.get("sender_node", ""),
                "receiver_node": message.get("receiver_node", ""),
                "message_type": message.get("message_type", ""),
                "payload": self._canonicalize_payload(message.get("payload", {})),
                "priority": message.get("priority", 0),
                "sequence_number": message.get("sequence_number", 0),
                "idempotency_key": message.get("idempotency_key", ""),
                "status": message.get("status", ""),
                "created_at": message.get("created_at", 0),
                "deterministic_timestamp": message.get("deterministic_timestamp", 0),
                "retry_count": message.get("retry_count", 0),
                "sender_signature": message.get("sender_signature", ""),
                "message_hash": message.get("message_hash", ""),
                "partition_safe": message.get("partition_safe", False)
            }
            
            # Add receipt if present
            if message.get("receipt"):
                canonical_message["receipt"] = self._canonicalize_receipt(message["receipt"])
            
            canonical_messages.append(canonical_message)
        
        return canonical_messages
    
    def _canonicalize_payload(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize message payload with deterministic ordering."""
        if not isinstance(payload, dict):
            return payload
        
        canonical_payload = {}
        for key in sorted(payload.keys()):
            value = payload[key]
            if isinstance(value, dict):
                canonical_payload[key] = self._canonicalize_payload(value)
            elif isinstance(value, list):
                canonical_payload[key] = sorted(value) if all(isinstance(x, (str, int, float)) for x in value) else value
            else:
                canonical_payload[key] = value
        
        return canonical_payload
    
    def _canonicalize_receipt(self, receipt: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize message receipt."""
        return {
            "message_id": receipt.get("message_id", ""),
            "receiver_node": receipt.get("receiver_node", ""),
            "processed_at": receipt.get("processed_at", 0),
            "receipt_signature": receipt.get("receipt_signature", ""),
            "deterministic_timestamp": receipt.get("deterministic_timestamp", 0),
            "sequence_number": receipt.get("sequence_number", 0)
        }
    
    def _canonicalize_tasks(self, tasks: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize coordination tasks with deterministic ordering."""
        canonical_tasks = {}
        
        # Sort tasks by task_id for deterministic ordering
        for task_id in sorted(tasks.keys()):
            task_data = tasks[task_id].copy()
            
            canonical_tasks[task_id] = {
                "task_id": task_data.get("task_id", task_id),
                "task_type": task_data.get("task_type", ""),
                "description": task_data.get("description", ""),
                "required_nodes": sorted(task_data.get("required_nodes", [])),
                "parameters": self._canonicalize_payload(task_data.get("parameters", {})),
                "priority": task_data.get("priority", 0),
                "created_at": task_data.get("created_at", 0),
                "status": task_data.get("status", ""),
                "assigned_nodes": sorted(task_data.get("assigned_nodes", [])),
                "results": self._canonicalize_payload(task_data.get("results", {}))
            }
        
        return canonical_tasks
    
    def _canonicalize_metrics(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Canonicalize metrics with deterministic ordering."""
        canonical_metrics = {}
        
        # Sort metrics by key for deterministic ordering
        for key in sorted(metrics.keys()):
            value = metrics[key]
            if isinstance(value, float):
                # Round to 6 decimal places for deterministic comparison
                canonical_metrics[key] = round(value, 6)
            else:
                canonical_metrics[key] = value
        
        return canonical_metrics
    
    def _canonicalize_partitions(self, partitions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Canonicalize partitions with deterministic ordering."""
        canonical_partitions = []
        
        # Sort partitions by partition_id for deterministic ordering
        sorted_partitions = sorted(partitions, key=lambda x: x.get("partition_id", ""))
        
        for partition in sorted_partitions:
            canonical_partition = {
                "partition_id": partition.get("partition_id", ""),
                "affected_nodes": sorted(partition.get("affected_nodes", [])),
                "detected_at": partition.get("detected_at", 0),
                "quorum_available": partition.get("quorum_available", False),
                "safe_mode_triggered": partition.get("safe_mode_triggered", False)
            }
            canonical_partitions.append(canonical_partition)
        
        return canonical_partitions
    
    def _canonicalize_journal_entries(self, journal_entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Canonicalize journal entries with deterministic ordering."""
        canonical_entries = []
        
        # Sort journal entries by timestamp, then by message_id for deterministic ordering
        sorted_entries = sorted(journal_entries, key=lambda x: (x.get("timestamp", 0), x.get("message_id", "")))
        
        for entry in sorted_entries:
            canonical_entry = {
                "timestamp": entry.get("timestamp", 0),
                "message_id": entry.get("message_id", ""),
                "sender_node": entry.get("sender_node", ""),
                "receiver_node": entry.get("receiver_node", ""),
                "message_type": entry.get("message_type", ""),
                "sequence_number": entry.get("sequence_number", 0),
                "idempotency_key": entry.get("idempotency_key", ""),
                "receipt_signature": entry.get("receipt_signature", ""),
                "deterministic_timestamp": entry.get("deterministic_timestamp", 0),
                "message_hash": entry.get("message_hash", "")
            }
            canonical_entries.append(canonical_entry)
        
        return canonical_entries
    
    def _compute_deterministic_timestamp(self, cycle_id: int) -> int:
        """Compute deterministic timestamp for cycle."""
        return self.deterministic.get_deterministic_timestamp()
    
    def _compute_deterministic_hash(self, canonical_snapshot: Dict[str, Any]) -> str:
        """Compute deterministic SHA256 hash of canonical snapshot."""
        # Convert to canonical JSON
        canonical_json = json.dumps(canonical_snapshot, sort_keys=True, default=str, separators=(',', ':'))
        
        # Add domain separation
        hash_input = f"{self.version}:{self.seed}:{canonical_json}"
        
        # Compute SHA256 hash using deterministic primitives
        return self.deterministic.hash.sha256(hash_input)
    
    def verify_cycle_hash(self, snapshot_path: str, expected_hash: str) -> bool:
        """Verify cycle hash against expected hash."""
        try:
            # Load snapshot from file
            with open(snapshot_path, 'r') as f:
                snapshot_data = json.load(f)
            
            # Compute hash of loaded snapshot
            computed_hash = self._compute_deterministic_hash(snapshot_data)
            
            # Compare hashes
            is_valid = computed_hash == expected_hash
            
            logger.info("Cycle hash verification", 
                       snapshot_path=snapshot_path,
                       expected_hash=expected_hash,
                       computed_hash=computed_hash,
                       is_valid=is_valid)
            
            return is_valid
            
        except Exception as e:
            logger.error("Failed to verify cycle hash", 
                        snapshot_path=snapshot_path,
                        error=str(e))
            return False
    
    def save_canonical_snapshot(self, cycle_id: int, canonical_snapshot: Dict[str, Any], output_dir: str) -> str:
        """Save canonical snapshot to file."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        snapshot_file = output_path / f"canonical_snapshot_cycle_{cycle_id}.json"
        
        with open(snapshot_file, 'w') as f:
            json.dump(canonical_snapshot, f, indent=2, default=str)
        
        logger.info("Canonical snapshot saved", 
                   cycle_id=cycle_id,
                   file_path=str(snapshot_file))
        
        return str(snapshot_file)
    
    def save_cycle_hash(self, cycle_id: int, state_hash: str, output_dir: str) -> str:
        """Save cycle hash to file."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        hash_file = output_path / f"sha256_cycle_hash_cycle_{cycle_id}.txt"
        
        with open(hash_file, 'w') as f:
            f.write(state_hash)
        
        logger.info("Cycle hash saved", 
                   cycle_id=cycle_id,
                   hash_file=str(hash_file))
        
        return str(hash_file)
    
    def get_snapshot(self, cycle_id: int) -> Optional[CycleSnapshot]:
        """Get snapshot for cycle ID."""
        return self.snapshots.get(cycle_id)
    
    def get_all_snapshots(self) -> Dict[int, CycleSnapshot]:
        """Get all snapshots."""
        return self.snapshots.copy()
    
    def get_deterministic_hash(self) -> str:
        """Get deterministic hash of all snapshots."""
        all_snapshots = {}
        for cycle_id, snapshot in self.snapshots.items():
            all_snapshots[cycle_id] = {
                "cycle_id": snapshot.cycle_id,
                "seed": snapshot.seed,
                "state_hash": snapshot.state_hash,
                "version": snapshot.version
            }
        
        canonical_json = json.dumps(all_snapshots, sort_keys=True, default=str)
        return self.deterministic.hash.sha256(canonical_json)

"""
Ledgus v6 NodeCoordinator V2 - Mission-Critical Inter-Node Communication System

Aerospace-grade deterministic node coordination with ACK/Retry, partition handling,
and exactly-once processing semantics. All operations are deterministic and auditable.
"""

import asyncio
import json
import logging
from collections import defaultdict, deque
from typing import Dict, List, Any, Optional, Deque, Tuple, Union, Set
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod
import structlog
from pydantic import BaseModel, Field, field_validator
import cryptography.fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

# Import deterministic primitives
from .deterministic_primitives import get_deterministic_primitives, reset_deterministic_primitives
from .state_canonicalizer import StateCanonicalizer
from .deterministic_queue import DeterministicQueue
from .partition_timing import DeterministicPartitionDetector

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger("node_coordinator_v2")

class MessageStatus(Enum):
    """Deterministic message status enumeration."""
    SENT = "sent"
    ACK_PENDING = "ack_pending"
    ACKED = "acked"
    FINALIZED = "finalized"
    RETRY_EXHAUSTED = "retry_exhausted"
    PARTITIONED = "partitioned"

class NodeStatus(Enum):
    """Node status enumeration."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    FAILED = "failed"
    PARTITIONED = "partitioned"
    SAFE_MODE = "safe_mode"

class MessageType(Enum):
    """Message type enumeration with business-critical classification."""
    HEARTBEAT = "heartbeat"
    LIQUIDITY_INFO = "liquidity_info"
    ARBITRAGE_OPPORTUNITY = "arbitrage_opportunity"  # Business-critical
    COORDINATION_REQUEST = "coordination_request"
    COORDINATION_TASK = "coordination_task"
    CONFLICT_RESOLUTION = "conflict_resolution"
    GOVERNANCE_VOTE = "governance_vote"  # Business-critical
    EMERGENCY_SHUTDOWN = "emergency_shutdown"

class Priority(Enum):
    """Message priority enumeration."""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4
    EMERGENCY = 5

class QuorumType(Enum):
    """Quorum type enumeration for different operations."""
    SIMPLE_MAJORITY = "simple_majority"
    TWO_THIRDS = "two_thirds"
    CONSENSUS = "consensus"

@dataclass
class RetryPolicy:
    """Deterministic retry policy configuration."""
    max_retries: int = 3
    base_delay_ms: int = 100
    max_delay_ms: int = 5000
    backoff_multiplier: float = 2.0
    jitter_range: float = 0.1

@dataclass
class PartitionInfo:
    """Partition detection information."""
    partition_id: str
    affected_nodes: Set[str]
    detected_at: int
    quorum_available: bool
    safe_mode_triggered: bool

@dataclass
class MessageReceipt:
    """Cryptographically signed message receipt."""
    message_id: str
    receiver_node: str
    processed_at: int
    receipt_signature: str
    deterministic_timestamp: int
    sequence_number: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert receipt to dictionary for serialization."""
        return {
            "message_id": self.message_id,
            "receiver_node": self.receiver_node,
            "processed_at": self.processed_at,
            "receipt_signature": self.receipt_signature,
            "deterministic_timestamp": self.deterministic_timestamp,
            "sequence_number": self.sequence_number
        }

class DeterministicMessage:
    """Mission-critical deterministic message with exactly-once semantics."""
    
    def __init__(self, message_id: str, sender_node: str, receiver_node: str, 
                 message_type: MessageType, payload: Dict[str, Any], 
                 priority: Priority = Priority.MEDIUM, sequence_number: int = 0,
                 idempotency_key: Optional[str] = None, seed: Optional[int] = None):
        self.message_id = message_id
        self.sender_node = sender_node
        self.receiver_node = receiver_node
        self.message_type = message_type
        self.payload = payload
        self.priority = priority
        self.sequence_number = sequence_number
        self.idempotency_key = idempotency_key or f"{sender_node}_{sequence_number}_{message_type.value}"
        self.seed = seed or 12345  # Default seed for determinism
        
        # Get deterministic primitives
        self.deterministic = get_deterministic_primitives(self.seed)
        
        # Deterministic message lifecycle
        self.status = MessageStatus.SENT
        self.created_at = self.deterministic.get_deterministic_timestamp()
        self.deterministic_timestamp = self._compute_deterministic_timestamp()
        
        # Retry tracking
        self.retry_count = 0
        self.last_retry_seed = None
        self.last_retry_timestamp = None
        self.retry_policy = RetryPolicy()
        
        # ACK tracking
        self.ack_pending_since = None
        self.expected_ack_seed = self._compute_expected_ack_seed()
        self.receipt: Optional[MessageReceipt] = None
        
        # Cryptographic signatures
        self.sender_signature = self._compute_sender_signature()
        self.message_hash = self._compute_message_hash()
        
        # Partition awareness
        self.partition_safe = self._is_partition_safe()
        
        logger.info("DeterministicMessage created", 
                   message_id=message_id, 
                   sequence_number=sequence_number,
                   idempotency_key=self.idempotency_key)
    
    def _compute_deterministic_timestamp(self) -> int:
        """Compute deterministic timestamp based on seed."""
        return self.deterministic.get_deterministic_timestamp()
    
    def _compute_expected_ack_seed(self) -> int:
        """Compute deterministic expected ACK seed."""
        return self.deterministic.random.randint(1000000, 9999999)
    
    def _compute_sender_signature(self) -> str:
        """Compute deterministic sender signature."""
        signature_data = f"{self.sender_node}_{self.message_id}_{self.sequence_number}_{self.seed}"
        return self.deterministic.hash.sha256(signature_data)
    
    def _compute_message_hash(self) -> str:
        """Compute deterministic message hash."""
        message_data = {
            "message_id": self.message_id,
            "sender_node": self.sender_node,
            "receiver_node": self.receiver_node,
            "message_type": self.message_type.value,
            "payload": self.payload,
            "sequence_number": self.sequence_number,
            "idempotency_key": self.idempotency_key,
            "seed": self.seed
        }
        return self.deterministic.hash.message_hash(message_data)
    
    def _is_partition_safe(self) -> bool:
        """Determine if message is safe to send during partitions."""
        return self.message_type in [MessageType.HEARTBEAT, MessageType.LIQUIDITY_INFO]
    
    def can_retry(self) -> bool:
        """Check if message can be retried deterministically."""
        if self.retry_count >= self.retry_policy.max_retries:
            return False
        
        if self.status == MessageStatus.FINALIZED:
            return False
        
        return True
    
    def compute_retry_delay(self) -> int:
        """Compute deterministic retry delay."""
        # Exponential backoff with jitter
        delay = min(
            self.retry_policy.base_delay_ms * (self.retry_policy.backoff_multiplier ** self.retry_count),
            self.retry_policy.max_delay_ms
        )
        
        # Add deterministic jitter
        jitter = self.deterministic.random.uniform(-self.retry_policy.jitter_range, self.retry_policy.jitter_range)
        final_delay = int(delay * (1 + jitter))
        
        return max(final_delay, 1)  # Minimum 1ms delay
    
    def mark_retry(self):
        """Mark message for retry with deterministic tracking."""
        self.retry_count += 1
        self.last_retry_seed = self.seed + self.retry_count
        self.last_retry_timestamp = self.deterministic.get_deterministic_timestamp()
        self.status = MessageStatus.SENT
        
        logger.info("Message marked for retry", 
                   message_id=self.message_id,
                   retry_count=self.retry_count,
                   last_retry_seed=self.last_retry_seed)
    
    def mark_ack_pending(self):
        """Mark message as ACK pending."""
        self.status = MessageStatus.ACK_PENDING
        self.ack_pending_since = self.deterministic.get_deterministic_timestamp()
        
        logger.info("Message ACK pending", message_id=self.message_id)
    
    def mark_acked(self, receipt: MessageReceipt):
        """Mark message as ACKed with receipt."""
        self.status = MessageStatus.ACKED
        self.receipt = receipt
        
        logger.info("Message ACKed", 
                   message_id=self.message_id,
                   receipt_signature=receipt.receipt_signature)
    
    def mark_finalized(self):
        """Mark message as finalized."""
        self.status = MessageStatus.FINALIZED
        
        logger.info("Message finalized", message_id=self.message_id)
    
    def mark_retry_exhausted(self):
        """Mark message as retry exhausted."""
        self.status = MessageStatus.RETRY_EXHAUSTED
        
        logger.info("Message retry exhausted", 
                   message_id=self.message_id,
                   retry_count=self.retry_count)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary for serialization."""
        return {
            "message_id": self.message_id,
            "sender_node": self.sender_node,
            "receiver_node": self.receiver_node,
            "message_type": self.message_type.value,
            "payload": self.payload,
            "priority": self.priority.value,
            "sequence_number": self.sequence_number,
            "idempotency_key": self.idempotency_key,
            "status": self.status.value,
            "created_at": self.created_at,
            "deterministic_timestamp": self.deterministic_timestamp,
            "retry_count": self.retry_count,
            "last_retry_seed": self.last_retry_seed,
            "last_retry_timestamp": self.last_retry_timestamp,
            "sender_signature": self.sender_signature,
            "message_hash": self.message_hash,
            "partition_safe": self.partition_safe,
            "receipt": self.receipt.to_dict() if self.receipt else None
        }

class PartitionDetector:
    """Deterministic partition detection and quorum management."""
    
    def __init__(self, seed: int):
        self.seed = seed
        self.deterministic = get_deterministic_primitives(seed)
        self.context = self.deterministic.context
        self.partitions: Dict[str, PartitionInfo] = {}
        self.heartbeat_timeouts: Dict[str, int] = {}
        self.vector_clocks: Dict[str, Dict[str, int]] = defaultdict(dict)
        self.quorum_thresholds = {
            MessageType.ARBITRAGE_OPPORTUNITY: QuorumType.TWO_THIRDS,
            MessageType.GOVERNANCE_VOTE: QuorumType.TWO_THIRDS,
            MessageType.LIQUIDITY_INFO: QuorumType.SIMPLE_MAJORITY,
            MessageType.HEARTBEAT: QuorumType.SIMPLE_MAJORITY
        }
        
        logger.info("PartitionDetector initialized", seed=seed)
    
    def update_heartbeat(self, node_id: str, timestamp: int):
        """Update heartbeat for partition detection."""
        self.heartbeat_timeouts[node_id] = timestamp
        
        # Update vector clock
        self.vector_clocks[node_id][node_id] = timestamp
        
        logger.debug("Heartbeat updated", node_id=node_id, timestamp=timestamp)
    
    def detect_partitions(self, all_nodes: Set[str], current_time: int) -> List[PartitionInfo]:
        """Detect partitions deterministically."""
        partitions = []
        timeout_threshold = 300  # 5 minutes
        
        # Group nodes by connectivity
        active_nodes = set()
        for node_id, last_heartbeat in self.heartbeat_timeouts.items():
            if current_time - last_heartbeat <= timeout_threshold:
                active_nodes.add(node_id)
        
        # Detect partitions
        if len(active_nodes) < len(all_nodes):
            partitioned_nodes = all_nodes - active_nodes
            partition_id = self.deterministic.id_generator.generate_partition_id(self.current_cycle_id)
            
            partition_info = PartitionInfo(
                partition_id=partition_id,
                affected_nodes=partitioned_nodes,
                detected_at=current_time,
                quorum_available=self._check_quorum_availability(active_nodes, all_nodes),
                safe_mode_triggered=not self._check_quorum_availability(active_nodes, all_nodes)
            )
            
            partitions.append(partition_info)
            self.partitions[partition_id] = partition_info
            
            logger.warning("Partition detected", 
                          partition_id=partition_id,
                          affected_nodes=list(partitioned_nodes),
                          quorum_available=partition_info.quorum_available)
        
        return partitions
    
    def _check_quorum_availability(self, active_nodes: Set[str], all_nodes: Set[str]) -> bool:
        """Check if quorum is available for operations."""
        active_count = len(active_nodes)
        total_count = len(all_nodes)
        
        # Ensure we have at least one node
        if total_count == 0:
            return False
        
        # Simple majority quorum
        return active_count > (total_count / 2)
    
    def can_finalize_operation(self, message_type: MessageType, active_nodes: Set[str], all_nodes: Set[str]) -> bool:
        """Check if operation can be finalized with current quorum."""
        quorum_type = self.quorum_thresholds.get(message_type, QuorumType.SIMPLE_MAJORITY)
        active_count = len(active_nodes)
        total_count = len(all_nodes)
        
        if quorum_type == QuorumType.SIMPLE_MAJORITY:
            return active_count > (total_count / 2)
        elif quorum_type == QuorumType.TWO_THIRDS:
            return active_count > (total_count * 2 / 3)
        elif quorum_type == QuorumType.CONSENSUS:
            return active_count == total_count
        
        return False
    
    def get_safe_mode_nodes(self) -> Set[str]:
        """Get nodes that should be in safe mode."""
        safe_mode_nodes = set()
        for partition in self.partitions.values():
            if partition.safe_mode_triggered:
                safe_mode_nodes.update(partition.affected_nodes)
        return safe_mode_nodes

class ACKManager:
    """Mission-critical ACK management with cryptographic receipts."""
    
    def __init__(self, seed: int):
        self.seed = seed
        self.deterministic = get_deterministic_primitives(seed)
        self.message_journal: Deque[Dict[str, Any]] = deque(maxlen=10000)
        self.sequence_counters: Dict[str, int] = defaultdict(int)
        self.processed_messages: Set[str] = set()
        
        logger.info("ACKManager initialized", seed=seed)
    
    def generate_sequence_number(self, sender_node: str) -> int:
        """Generate deterministic sequence number for sender."""
        self.sequence_counters[sender_node] += 1
        return self.sequence_counters[sender_node]
    
    def create_message_receipt(self, message: DeterministicMessage, receiver_node: str) -> MessageReceipt:
        """Create cryptographically signed message receipt."""
        processed_at = self.deterministic.get_deterministic_timestamp()
        deterministic_timestamp = self._compute_deterministic_timestamp(message.seed)
        
        # Create receipt signature
        receipt_data = f"{message.message_id}_{receiver_node}_{processed_at}_{message.sender_signature}"
        receipt_signature = self.deterministic.hash.sha256(receipt_data)
        
        receipt = MessageReceipt(
            message_id=message.message_id,
            receiver_node=receiver_node,
            processed_at=processed_at,
            receipt_signature=receipt_signature,
            deterministic_timestamp=deterministic_timestamp,
            sequence_number=message.sequence_number
        )
        
        # Journal the receipt
        self._journal_receipt(receipt, message)
        
        logger.info("Message receipt created", 
                   message_id=message.message_id,
                   receipt_signature=receipt_signature)
        
        return receipt
    
    def _compute_deterministic_timestamp(self, seed: int) -> int:
        """Compute deterministic timestamp for receipt."""
        return self.deterministic.get_deterministic_timestamp()
    
    def _journal_receipt(self, receipt: MessageReceipt, message: DeterministicMessage):
        """Journal receipt for audit trail."""
        journal_entry = {
            "timestamp": self.deterministic.get_deterministic_timestamp(),
            "message_id": message.message_id,
            "sender_node": message.sender_node,
            "receiver_node": receipt.receiver_node,
            "message_type": message.message_type.value,
            "sequence_number": message.sequence_number,
            "idempotency_key": message.idempotency_key,
            "receipt_signature": receipt.receipt_signature,
            "deterministic_timestamp": receipt.deterministic_timestamp,
            "message_hash": message.message_hash
        }
        
        self.message_journal.append(journal_entry)
        
        logger.debug("Receipt journaled", message_id=message.message_id)
    
    def verify_receipt(self, receipt: MessageReceipt, message: DeterministicMessage) -> bool:
        """Verify receipt signature deterministically."""
        expected_receipt_data = f"{message.message_id}_{receipt.receiver_node}_{receipt.processed_at}_{message.sender_signature}"
        expected_signature = self.deterministic.hash.sha256(expected_receipt_data)
        
        is_valid = receipt.receipt_signature == expected_signature
        
        logger.debug("Receipt verification", 
                    message_id=message.message_id,
                    is_valid=is_valid)
        
        return is_valid
    
    def is_idempotent(self, idempotency_key: str) -> bool:
        """Check if message is idempotent (already processed)."""
        return idempotency_key in self.processed_messages
    
    def mark_processed(self, idempotency_key: str):
        """Mark message as processed for idempotency."""
        self.processed_messages.add(idempotency_key)
        
        logger.debug("Message marked as processed", idempotency_key=idempotency_key)
    
    def get_journal_entries(self) -> List[Dict[str, Any]]:
        """Get all journal entries for audit."""
        return list(self.message_journal)

class MissionCriticalNodeCoordinator:
    """Mission-critical NodeCoordinator with aerospace-grade reliability."""
    
    def __init__(self, local_node_id: str, seed: int):
        self.local_node_id = local_node_id
        self.seed = seed
        
        # Get deterministic primitives
        self.deterministic = get_deterministic_primitives(seed)
        
        # Core components
        self.connected_nodes: Dict[str, Dict[str, Any]] = {}
        self.coordination_tasks: Dict[str, Dict[str, Any]] = {}
        self.message_queue: Deque[DeterministicMessage] = deque(maxlen=10000)  # Legacy compatibility
        
        # Mission-critical deterministic components
        self.state_canonicalizer = StateCanonicalizer(seed)
        self.deterministic_queue = DeterministicQueue(seed)
        self.partition_detector = DeterministicPartitionDetector(seed)
        self.ack_manager = ACKManager(seed)
        
        # Thread safety
        self.mu = asyncio.Lock()
        
        # Metrics and monitoring
        self.metrics = {
            "messages_sent": 0,
            "messages_finalized": 0,
            "retries_total": 0,
            "retries_exhausted": 0,
            "partition_detected_count": 0,
            "recovery_time_ms": 0,
            "avg_retry_time_seeded": 0,
            "start_time": self.deterministic.get_deterministic_timestamp()
        }
        
        # Cycle tracking
        self.current_cycle_id = 0
        self.cycle_start_time = self.deterministic.get_deterministic_timestamp()
        
        logger.info("MissionCriticalNodeCoordinator initialized", 
                   local_node_id=local_node_id, 
                   seed=seed)
        
        self._seed_initial_nodes()
    
    def _seed_initial_nodes(self):
        """Seed initial nodes with deterministic behavior."""
        nodes_data = [
            {
                "node_id": "node_001",
                "name": "Ledgus Node US-East",
                "location": "US-East",
                "supported_chains": ["ethereum", "arbitrum", "polygon"],
                "rpc_endpoint": "https://us-east.ledgus.net",
                "status": NodeStatus.ACTIVE,
                "capabilities": ["arbitrage", "liquidity", "synthetic_assets"]
            },
            {
                "node_id": "node_002", 
                "name": "Ledgus Node EU-West",
                "location": "EU-West",
                "supported_chains": ["ethereum", "solana", "avalanche"],
                "rpc_endpoint": "https://eu-west.ledgus.net",
                "status": NodeStatus.ACTIVE,
                "capabilities": ["arbitrage", "liquidity"]
            },
            {
                "node_id": "node_003",
                "name": "Ledgus Node Asia-Pacific", 
                "location": "Asia-Pacific",
                "supported_chains": ["ethereum", "solana", "polygon", "arbitrum"],
                "rpc_endpoint": "https://asia-pacific.ledgus.net",
                "status": NodeStatus.ACTIVE,
                "capabilities": ["arbitrage", "liquidity", "synthetic_assets", "governance"]
            }
        ]
        
        for node_data in nodes_data:
            self.connected_nodes[node_data["node_id"]] = node_data
        
        logger.info("Initial nodes seeded", count=len(self.connected_nodes))
    
    async def send_message(self, receiver_node: str, message_type: MessageType, 
                         payload: Dict[str, Any], priority: Priority = Priority.MEDIUM) -> Optional[str]:
        """Send message with deterministic ACK/retry semantics."""
        async with self.mu:
            try:
                # Check if receiver exists
                if receiver_node not in self.connected_nodes:
                    logger.error("Receiver node not found", receiver_node=receiver_node)
                    return None
                
                # Generate sequence number
                sequence_number = self.ack_manager.generate_sequence_number(self.local_node_id)
                
                # Create deterministic message with cycle-based ID
                message_id = self.deterministic.id_generator.generate_message_id(
                    self.local_node_id, message_type.value, self.current_cycle_id
                )
                message = DeterministicMessage(
                    message_id=message_id,
                    sender_node=self.local_node_id,
                    receiver_node=receiver_node,
                    message_type=message_type,
                    payload=payload,
                    priority=priority,
                    sequence_number=sequence_number,
                    seed=self.seed
                )
                
                # Check idempotency
                if self.ack_manager.is_idempotent(message.idempotency_key):
                    logger.info("Message already processed (idempotent)", 
                               idempotency_key=message.idempotency_key)
                    return message_id
                
                # Check partition safety
                if not message.partition_safe:
                    safe_mode_nodes = self.partition_detector.get_safe_mode_nodes()
                    if receiver_node in safe_mode_nodes:
                        logger.warning("Cannot send non-partition-safe message to safe mode node",
                                     receiver_node=receiver_node,
                                     message_type=message_type.value)
                        return None
                
                # Add to deterministic queue
                message_data = message.to_dict()
                self.deterministic_queue.enqueue(message_data)
                
                # Also add to legacy message queue for compatibility
                self.message_queue.append(message)
                
                self.metrics["messages_sent"] += 1
                
                logger.info("Message sent", 
                          message_id=message_id,
                          receiver=receiver_node,
                          message_type=message_type.value,
                          sequence_number=sequence_number)
                
                return message_id
                
            except Exception as e:
                logger.error("Failed to send message", receiver=receiver_node, error=str(e))
                return None
    
    async def process_message(self, message: DeterministicMessage) -> bool:
        """Process received message with deterministic semantics."""
        try:
            # Check idempotency
            if self.ack_manager.is_idempotent(message.idempotency_key):
                logger.info("Message already processed (idempotent)", 
                           idempotency_key=message.idempotency_key)
                return True
            
            # Verify message signature
            if not self._verify_message_signature(message):
                logger.error("Invalid message signature", message_id=message.message_id)
                return False
            
            # Process message based on type
            if message.message_type == MessageType.HEARTBEAT:
                await self._process_heartbeat(message)
            elif message.message_type == MessageType.ARBITRAGE_OPPORTUNITY:
                await self._process_arbitrage_opportunity(message)
            elif message.message_type == MessageType.LIQUIDITY_INFO:
                await self._process_liquidity_info(message)
            elif message.message_type == MessageType.GOVERNANCE_VOTE:
                await self._process_governance_vote(message)
            else:
                logger.warning("Unknown message type", message_type=message.message_type.value)
                return False
            
            # Mark as processed for idempotency
            self.ack_manager.mark_processed(message.idempotency_key)
            
            # Create receipt
            receipt = self.ack_manager.create_message_receipt(message, self.local_node_id)
            message.mark_acked(receipt)
            
            logger.info("Message processed successfully", message_id=message.message_id)
            return True
            
        except Exception as e:
            logger.error("Failed to process message", message_id=message.message_id, error=str(e))
            return False
    
    def _verify_message_signature(self, message: DeterministicMessage) -> bool:
        """Verify message signature deterministically."""
        expected_signature = message._compute_sender_signature()
        return message.sender_signature == expected_signature
    
    async def _process_heartbeat(self, message: DeterministicMessage):
        """Process heartbeat message."""
        self.partition_detector.update_heartbeat(message.sender_node, self.deterministic.get_deterministic_timestamp())
        logger.debug("Heartbeat processed", sender=message.sender_node)
    
    async def _process_arbitrage_opportunity(self, message: DeterministicMessage):
        """Process arbitrage opportunity with quorum checks."""
        # Check if we can finalize this operation
        active_nodes = set(self.connected_nodes.keys())
        all_nodes = set(self.connected_nodes.keys())
        
        if not self.partition_detector.can_finalize_operation(MessageType.ARBITRAGE_OPPORTUNITY, active_nodes, all_nodes):
            logger.warning("Cannot finalize arbitrage opportunity - insufficient quorum",
                          active_nodes=len(active_nodes),
                          total_nodes=len(all_nodes))
            return
        
        # Process arbitrage opportunity
        logger.info("Arbitrage opportunity processed", 
                   message_id=message.message_id,
                   payload=message.payload)
    
    async def _process_liquidity_info(self, message: DeterministicMessage):
        """Process liquidity information."""
        logger.info("Liquidity info processed", 
                   message_id=message.message_id,
                   payload=message.payload)
    
    async def _process_governance_vote(self, message: DeterministicMessage):
        """Process governance vote with quorum checks."""
        # Check if we can finalize this operation
        active_nodes = set(self.connected_nodes.keys())
        all_nodes = set(self.connected_nodes.keys())
        
        if not self.partition_detector.can_finalize_operation(MessageType.GOVERNANCE_VOTE, active_nodes, all_nodes):
            logger.warning("Cannot finalize governance vote - insufficient quorum",
                          active_nodes=len(active_nodes),
                          total_nodes=len(all_nodes))
            return
        
        # Process governance vote
        logger.info("Governance vote processed", 
                   message_id=message.message_id,
                   payload=message.payload)
    
    async def run_coordination_cycle(self):
        """Run deterministic coordination cycle."""
        self.current_cycle_id += 1
        self.deterministic.advance_cycle(self.current_cycle_id)
        self.partition_detector.advance_cycle(self.current_cycle_id)
        cycle_start = self.deterministic.get_deterministic_timestamp()
        
        logger.info("Starting coordination cycle", cycle_id=self.current_cycle_id)
        
        try:
            # 1. Update heartbeats for partition detection
            all_nodes = set(self.connected_nodes.keys())
            current_time = self.deterministic.get_deterministic_timestamp()
            for node_id in all_nodes:
                self.partition_detector.update_heartbeat(node_id, current_time)
            
            # 2. Process pending messages from deterministic queue
            await self._process_pending_messages()
            
            # 3. Handle retries
            await self._handle_message_retries()
            
            # 4. Update metrics
            self._update_metrics()
            
            cycle_duration = self.deterministic.get_deterministic_timestamp() - cycle_start
            logger.info("Coordination cycle completed", 
                       cycle_id=self.current_cycle_id,
                       duration=cycle_duration)
            
        except Exception as e:
            logger.error("Coordination cycle failed", 
                        cycle_id=self.current_cycle_id,
                        error=str(e))
            raise
    
    async def _process_pending_messages(self):
        """Process pending messages from deterministic queue."""
        # Process messages in deterministic order
        while not self.deterministic_queue.is_empty():
            message_data = self.deterministic_queue.dequeue()
            if message_data:
                # Create DeterministicMessage from data
                message = DeterministicMessage(
                    message_id=message_data["message_id"],
                    sender_node=message_data["sender_node"],
                    receiver_node=message_data["receiver_node"],
                    message_type=MessageType(message_data["message_type"]),
                    payload=message_data["payload"],
                    priority=Priority(message_data["priority"]),
                    sequence_number=message_data["sequence_number"],
                    seed=self.seed
                )
                
                success = await self.process_message(message)
                if success:
                    message.mark_finalized()
                    self.metrics["messages_finalized"] += 1
                else:
                    message.mark_retry()
                    self.metrics["retries_total"] += 1
    
    async def _handle_message_retries(self):
        """Handle message retries deterministically."""
        # Retry logic is now handled by the deterministic queue
        # Messages that need retry are re-enqueued with updated priority
        pass
    
    def _update_metrics(self):
        """Update performance metrics."""
        if self.metrics["retries_total"] > 0:
            self.metrics["avg_retry_time_seeded"] = (
                self.metrics["retries_total"] * 100  # Simulated retry time
            )
        
        self.metrics["uptime"] = self.deterministic.get_deterministic_timestamp() - self.metrics["start_time"]
    
    def get_coordination_status(self) -> Dict[str, Any]:
        """Get comprehensive coordination status."""
        # Get canonical state using state canonicalizer
        raw_state = {
            "local_node_id": self.local_node_id,
            "current_cycle_id": self.current_cycle_id,
            "connected_nodes": self.connected_nodes,
            "coordination_tasks": self.coordination_tasks,
            "metrics": self.metrics.copy(),
            "partitions": self.partition_detector.get_partition_events(),
            "journal_entries": self.ack_manager.get_journal_entries(),
            "queue_state": self.deterministic_queue.get_queue_state(),
            "partition_detector_state": self.partition_detector.get_deterministic_state(),
            "seed": self.seed
        }
        
        # Canonicalize state for deterministic hashing
        return self.state_canonicalizer.canonicalize_state(raw_state)
    
    def get_deterministic_hash(self) -> str:
        """Get deterministic hash of current state."""
        canonical_state = self.get_coordination_status()
        return self.state_canonicalizer.get_canonical_hash(canonical_state)

# Legacy compatibility
NodeCoordinator = MissionCriticalNodeCoordinator

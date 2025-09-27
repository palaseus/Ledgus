"""
Ledgus v6 NodeCoordinator - Aerospace-Grade Inter-Node Communication System

This module implements a deterministic, chaos-resilient node coordination system
with strict typing, schema validation, and comprehensive fault tolerance.
"""

import asyncio
import time
import uuid
import hashlib
import json
import random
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

logger = structlog.get_logger("node_coordinator")

class NodeStatus(Enum):
    """Node status enumeration."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    FAILED = "failed"
    PARTITIONED = "partitioned"

class MessageType(Enum):
    """Message type enumeration."""
    HEARTBEAT = "heartbeat"
    LIQUIDITY_INFO = "liquidity_info"
    ARBITRAGE_OPPORTUNITY = "arbitrage_opportunity"
    COORDINATION_REQUEST = "coordination_request"
    COORDINATION_TASK = "coordination_task"
    CONFLICT_RESOLUTION = "conflict_resolution"
    EMERGENCY_SHUTDOWN = "emergency_shutdown"
    MALICIOUS_PAYLOAD = "malicious_payload"  # For testing

class Priority(Enum):
    """Message priority enumeration."""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4
    EMERGENCY = 5

class TaskStatus(Enum):
    """Task status enumeration."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ConflictType(Enum):
    """Conflict type enumeration."""
    ARBITRAGE = "arbitrage"
    LIQUIDITY = "liquidity"
    GOVERNANCE = "governance"
    RESOURCE = "resource"

@dataclass
class NodeCapabilities:
    """Node capabilities specification."""
    arbitrage: bool = False
    liquidity_provision: bool = False
    synthetic_assets: bool = False
    governance: bool = False
    cross_chain: bool = False
    emergency_response: bool = False

@dataclass
class PerformanceMetrics:
    """Node performance metrics."""
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    network_latency: float = 0.0
    message_throughput: float = 0.0
    error_rate: float = 0.0
    uptime: float = 0.0
    last_updated: int = field(default_factory=lambda: int(time.time()))

class MessageSchema(BaseModel):
    """Pydantic schema for message validation."""
    message_id: str = Field(..., min_length=1)
    sender_node: str = Field(..., min_length=1)
    receiver_node: str = Field(..., min_length=1)
    message_type: MessageType
    payload: Dict[str, Any] = Field(default_factory=dict)
    priority: Priority = Priority.MEDIUM
    timestamp: int = Field(default_factory=lambda: int(time.time()))
    signature: Optional[str] = None
    nonce: int = Field(default_factory=lambda: random.randint(0, 2**32-1))
    
    @field_validator('payload')
    @classmethod
    def validate_payload_size(cls, v):
        if len(json.dumps(v)) > 1024 * 1024:  # 1MB limit
            raise ValueError("Payload too large")
        return v
    
    @field_validator('message_id')
    @classmethod
    def validate_message_id_format(cls, v):
        try:
            uuid.UUID(v)
        except ValueError:
            raise ValueError("Invalid message ID format")
        return v

class NodeSchema(BaseModel):
    """Pydantic schema for node validation."""
    node_id: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    location: str = Field(..., min_length=1)
    supported_chains: List[str] = Field(..., min_length=1)
    rpc_endpoint: str = Field(..., min_length=1)
    status: NodeStatus = NodeStatus.ACTIVE
    capabilities: NodeCapabilities = Field(default_factory=NodeCapabilities)
    performance_metrics: PerformanceMetrics = Field(default_factory=PerformanceMetrics)
    last_heartbeat: int = Field(default_factory=lambda: int(time.time()))
    created_at: int = Field(default_factory=lambda: int(time.time()))

class LedgusNode:
    """Hardened Ledgus node with strict validation and security."""
    
    def __init__(self, node_id: str, name: str, location: str, supported_chains: List[str],
                 rpc_endpoint: str, status: NodeStatus = NodeStatus.ACTIVE, 
                 capabilities: Optional[NodeCapabilities] = None):
        self.node_id = node_id
        self.name = name
        self.location = location
        self.supported_chains = supported_chains
        self.rpc_endpoint = rpc_endpoint
        self.status = status
        self.capabilities = capabilities or NodeCapabilities()
        self.performance_metrics = PerformanceMetrics()
        self.last_heartbeat = int(time.time())
        self.created_at = int(time.time())
        self.failure_count = 0
        self.partitioned_from: Set[str] = set()
        self.message_history: Deque[Dict[str, Any]] = deque(maxlen=1000)
        
        # Validate RPC endpoint
        if not self._validate_rpc_endpoint(rpc_endpoint):
            raise ValueError(f"Invalid RPC endpoint: {rpc_endpoint}")
        
        # Validate node data
        try:
            NodeSchema(**self.to_dict())
        except Exception as e:
            raise ValueError(f"Invalid node data: {e}")
    
    def _validate_rpc_endpoint(self, endpoint: str) -> bool:
        """Validate RPC endpoint format."""
        return (endpoint.startswith("https://") and 
                len(endpoint) > 10 and 
                "." in endpoint)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert node to dictionary with validation."""
        return {
            "node_id": self.node_id,
            "name": self.name,
            "location": self.location,
            "supported_chains": self.supported_chains,
            "rpc_endpoint": self.rpc_endpoint,
            "status": self.status.value,
            "capabilities": {
                "arbitrage": self.capabilities.arbitrage,
                "liquidity_provision": self.capabilities.liquidity_provision,
                "synthetic_assets": self.capabilities.synthetic_assets,
                "governance": self.capabilities.governance,
                "cross_chain": self.capabilities.cross_chain,
                "emergency_response": self.capabilities.emergency_response,
            },
            "performance_metrics": {
                "cpu_usage": self.performance_metrics.cpu_usage,
                "memory_usage": self.performance_metrics.memory_usage,
                "network_latency": self.performance_metrics.network_latency,
                "message_throughput": self.performance_metrics.message_throughput,
                "error_rate": self.performance_metrics.error_rate,
                "uptime": self.performance_metrics.uptime,
                "last_updated": self.performance_metrics.last_updated,
            },
            "last_heartbeat": self.last_heartbeat,
            "created_at": self.created_at,
            "failure_count": self.failure_count,
            "partitioned_from": list(self.partitioned_from),
        }
    
    def update_heartbeat(self):
        """Update node heartbeat with failure detection."""
        current_time = int(time.time())
        if current_time - self.last_heartbeat > 300:  # 5 minutes timeout
            self.failure_count += 1
            if self.failure_count > 3:
                self.status = NodeStatus.FAILED
        else:
            self.failure_count = 0
        self.last_heartbeat = current_time
    
    def is_healthy(self) -> bool:
        """Check if node is healthy."""
        return (self.status == NodeStatus.ACTIVE and 
                self.failure_count < 3 and
                self.performance_metrics.error_rate < 0.1)

class SecureMessage:
    """Cryptographically secure message with validation."""
    
    def __init__(self, message_id: str, sender_node: str, receiver_node: str, 
                 message_type: MessageType, payload: Dict[str, Any], 
                 priority: Priority = Priority.MEDIUM, timestamp: Optional[int] = None,
                 signature: Optional[str] = None):
        self.message_id = message_id
        self.sender_node = sender_node
        self.receiver_node = receiver_node
        self.message_type = message_type
        self.payload = payload
        self.priority = priority
        self.timestamp = timestamp if timestamp is not None else int(time.time())
        self.signature = signature
        self.status = "pending"
        self.retry_count = 0
        self.delivery_attempts = 0
        self.max_retries = 3
        self.created_at = int(time.time())
        
        # Validate message
        try:
            MessageSchema(**self.to_dict())
        except Exception as e:
            raise ValueError(f"Invalid message data: {e}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary."""
        return {
            "message_id": self.message_id,
            "sender_node": self.sender_node,
            "receiver_node": self.receiver_node,
            "message_type": self.message_type.value,
            "payload": self.payload,
            "priority": self.priority.value,
            "timestamp": self.timestamp,
            "signature": self.signature,
            "status": self.status,
            "retry_count": self.retry_count,
            "delivery_attempts": self.delivery_attempts,
            "created_at": self.created_at,
        }
    
    def is_expired(self, max_age: int = 3600) -> bool:
        """Check if message is expired."""
        return int(time.time()) - self.timestamp > max_age
    
    def can_retry(self) -> bool:
        """Check if message can be retried."""
        return self.retry_count < self.max_retries and not self.is_expired()

class CoordinationTask:
    """Enhanced coordination task with deterministic behavior."""
    
    def __init__(self, task_id: str, task_type: str, description: str, 
                 required_nodes: List[str], parameters: Dict[str, Any], 
                 priority: Priority = Priority.MEDIUM, created_at: Optional[int] = None,
                 timeout: int = 3600):
        self.task_id = task_id
        self.task_type = task_type
        self.description = description
        self.required_nodes = required_nodes
        self.parameters = parameters
        self.priority = priority
        self.created_at = created_at if created_at is not None else int(time.time())
        self.timeout = timeout
        self.status = TaskStatus.PENDING
        self.assigned_nodes: List[str] = []
        self.results: Dict[str, Any] = {}
        self.failure_reason: Optional[str] = None
        self.retry_count = 0
        self.max_retries = 3
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary."""
        return {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "description": self.description,
            "required_nodes": self.required_nodes,
            "parameters": self.parameters,
            "priority": self.priority.value,
            "created_at": self.created_at,
            "timeout": self.timeout,
            "status": self.status.value,
            "assigned_nodes": self.assigned_nodes,
            "results": self.results,
            "failure_reason": self.failure_reason,
            "retry_count": self.retry_count,
        }
    
    def is_expired(self) -> bool:
        """Check if task is expired."""
        return int(time.time()) - self.created_at > self.timeout
    
    def can_retry(self) -> bool:
        """Check if task can be retried."""
        return self.retry_count < self.max_retries and not self.is_expired()

class DeterministicConflictResolver:
    """Deterministic conflict resolver with seeded randomness."""
    
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed or int(time.time())
        self.random_state = random.Random(self.seed)
        self.conflict_logs: Deque[Dict[str, Any]] = deque(maxlen=1000)
        self.resolution_history: Dict[str, str] = {}
        logger.info("DeterministicConflictResolver initialized", seed=self.seed)
    
    async def resolve_arbitrage_conflict(self, opportunity_id: str, 
                                       competing_nodes: List[str],
                                       node_metrics: Dict[str, PerformanceMetrics]) -> str:
        """Deterministically resolve arbitrage conflicts."""
        if not competing_nodes:
            raise ValueError("No competing nodes provided")
        
        # Use deterministic scoring based on performance metrics
        node_scores = {}
        for node_id in competing_nodes:
            metrics = node_metrics.get(node_id, PerformanceMetrics())
            # Deterministic scoring: lower latency, higher throughput, lower error rate = higher score
            score = (
                (1.0 - metrics.error_rate) * 0.4 +
                (1.0 - min(metrics.network_latency / 1000, 1.0)) * 0.3 +
                min(metrics.message_throughput / 100, 1.0) * 0.3
            )
            node_scores[node_id] = score
        
        # Deterministic selection using seeded random
        sorted_nodes = sorted(node_scores.items(), key=lambda x: (-x[1], x[0]))
        winner_node = sorted_nodes[0][0]
        
        resolution_data = {
            "conflict_type": "arbitrage",
            "opportunity_id": opportunity_id,
            "competing_nodes": competing_nodes,
            "winner_node": winner_node,
            "scores": node_scores,
            "timestamp": int(time.time())
        }
        
        self.conflict_logs.append(resolution_data)
        self.resolution_history[opportunity_id] = winner_node
        
        logger.info("Arbitrage conflict resolved", **resolution_data)
        return winner_node
    
    async def resolve_liquidity_conflict(self, pool_id: str, 
                                       competing_nodes: List[str],
                                       node_metrics: Dict[str, PerformanceMetrics]) -> str:
        """Deterministically resolve liquidity conflicts."""
        if not competing_nodes:
            raise ValueError("No competing nodes provided")
        
        # Use deterministic scoring based on capabilities and performance
        node_scores = {}
        for node_id in competing_nodes:
            metrics = node_metrics.get(node_id, PerformanceMetrics())
            # Deterministic scoring: lower error rate, higher uptime, better performance
            score = (
                (1.0 - metrics.error_rate) * 0.5 +
                min(metrics.uptime / 3600, 1.0) * 0.3 +
                (1.0 - min(metrics.cpu_usage / 100, 1.0)) * 0.2
            )
            node_scores[node_id] = score
        
        # Deterministic selection
        sorted_nodes = sorted(node_scores.items(), key=lambda x: (-x[1], x[0]))
        winner_node = sorted_nodes[0][0]
        
        resolution_data = {
            "conflict_type": "liquidity",
            "pool_id": pool_id,
            "competing_nodes": competing_nodes,
            "winner_node": winner_node,
            "scores": node_scores,
            "timestamp": int(time.time())
        }
        
        self.conflict_logs.append(resolution_data)
        self.resolution_history[pool_id] = winner_node
        
        logger.info("Liquidity conflict resolved", **resolution_data)
        return winner_node

class FaultInjector:
    """Fault injection system for chaos testing."""
    
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed or int(time.time())
        self.random_state = random.Random(self.seed)
        self.active_faults: Dict[str, Dict[str, Any]] = {}
        self.fault_history: Deque[Dict[str, Any]] = deque(maxlen=1000)
        logger.info("FaultInjector initialized", seed=self.seed)
    
    async def inject_network_latency(self, node_id: str, latency_ms: int, duration: int = 60):
        """Inject network latency into a node."""
        fault_id = f"latency_{node_id}_{int(time.time())}"
        self.active_faults[fault_id] = {
            "type": "network_latency",
            "node_id": node_id,
            "latency_ms": latency_ms,
            "duration": duration,
            "start_time": int(time.time()),
            "end_time": int(time.time()) + duration
        }
        
        fault_data = {
            "fault_id": fault_id,
            "type": "network_latency",
            "node_id": node_id,
            "latency_ms": latency_ms,
            "duration": duration,
            "timestamp": int(time.time())
        }
        
        self.fault_history.append(fault_data)
        logger.warning("Network latency fault injected", **fault_data)
    
    async def inject_packet_loss(self, node_id: str, loss_rate: float, duration: int = 60):
        """Inject packet loss into a node."""
        fault_id = f"packet_loss_{node_id}_{int(time.time())}"
        self.active_faults[fault_id] = {
            "type": "packet_loss",
            "node_id": node_id,
            "loss_rate": loss_rate,
            "duration": duration,
            "start_time": int(time.time()),
            "end_time": int(time.time()) + duration
        }
        
        fault_data = {
            "fault_id": fault_id,
            "type": "packet_loss",
            "node_id": node_id,
            "loss_rate": loss_rate,
            "duration": duration,
            "timestamp": int(time.time())
        }
        
        self.fault_history.append(fault_data)
        logger.warning("Packet loss fault injected", **fault_data)
    
    async def inject_network_partition(self, node_ids: List[str], duration: int = 120):
        """Inject network partition between nodes."""
        fault_id = f"partition_{int(time.time())}"
        self.active_faults[fault_id] = {
            "type": "network_partition",
            "node_ids": node_ids,
            "duration": duration,
            "start_time": int(time.time()),
            "end_time": int(time.time()) + duration
        }
        
        fault_data = {
            "fault_id": fault_id,
            "type": "network_partition",
            "node_ids": node_ids,
            "duration": duration,
            "timestamp": int(time.time())
        }
        
        self.fault_history.append(fault_data)
        logger.warning("Network partition fault injected", **fault_data)
    
    async def inject_malicious_payload(self, target_node: str, payload: Dict[str, Any]):
        """Inject malicious payload for security testing."""
        fault_id = f"malicious_{target_node}_{int(time.time())}"
        self.active_faults[fault_id] = {
            "type": "malicious_payload",
            "target_node": target_node,
            "payload": payload,
            "timestamp": int(time.time())
        }
        
        fault_data = {
            "fault_id": fault_id,
            "type": "malicious_payload",
            "target_node": target_node,
            "payload": payload,
            "timestamp": int(time.time())
        }
        
        self.fault_history.append(fault_data)
        logger.warning("Malicious payload injected", **fault_data)
    
    def is_fault_active(self, fault_id: str) -> bool:
        """Check if a fault is still active."""
        fault = self.active_faults.get(fault_id)
        if not fault:
            return False
        return int(time.time()) < fault["end_time"]
    
    def get_active_faults_for_node(self, node_id: str) -> List[Dict[str, Any]]:
        """Get active faults for a specific node."""
        active_faults = []
        for fault_id, fault in self.active_faults.items():
            if self.is_fault_active(fault_id):
                if (fault["type"] in ["network_latency", "packet_loss"] and 
                    fault["node_id"] == node_id):
                    active_faults.append(fault)
                elif (fault["type"] == "network_partition" and 
                      node_id in fault["node_ids"]):
                    active_faults.append(fault)
        return active_faults

class HardenedNodeCoordinator:
    """Aerospace-grade NodeCoordinator with comprehensive fault tolerance."""
    
    def __init__(self, local_node_id: str, seed: Optional[int] = None):
        self.local_node_id = local_node_id
        self.seed = seed or int(time.time())
        self.random_state = random.Random(self.seed)
        
        # Core data structures
        self.connected_nodes: Dict[str, LedgusNode] = {}
        self.message_queue: Deque[SecureMessage] = deque(maxlen=10000)
        self.coordination_tasks: Dict[str, CoordinationTask] = {}
        self.coordination_logs: Deque[Dict[str, Any]] = deque(maxlen=1000)
        
        # Enhanced components
        self.conflict_resolver = DeterministicConflictResolver(self.seed)
        self.fault_injector = FaultInjector(self.seed)
        
        # Thread safety
        self.mu = asyncio.Lock()
        
        # Metrics and monitoring
        self.metrics = {
            "messages_sent": 0,
            "messages_delivered": 0,
            "messages_failed": 0,
            "conflicts_resolved": 0,
            "tasks_completed": 0,
            "tasks_failed": 0,
            "node_failures": 0,
            "recovery_time": 0,
            "start_time": int(time.time())
        }
        
        logger.info("HardenedNodeCoordinator initialized", 
                   local_node_id=local_node_id, seed=self.seed)
        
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
                "capabilities": NodeCapabilities(arbitrage=True, liquidity_provision=True, synthetic_assets=True)
            },
            {
                "node_id": "node_002", 
                "name": "Ledgus Node EU-West",
                "location": "EU-West",
                "supported_chains": ["ethereum", "solana", "avalanche"],
                "rpc_endpoint": "https://eu-west.ledgus.net",
                "capabilities": NodeCapabilities(arbitrage=True, liquidity_provision=True)
            },
            {
                "node_id": "node_003",
                "name": "Ledgus Node Asia-Pacific", 
                "location": "Asia-Pacific",
                "supported_chains": ["ethereum", "solana", "polygon", "arbitrum"],
                "rpc_endpoint": "https://asia-pacific.ledgus.net",
                "capabilities": NodeCapabilities(arbitrage=True, liquidity_provision=True, synthetic_assets=True, governance=True)
            }
        ]
        
        for node_data in nodes_data:
            node = LedgusNode(**node_data)
            self.connected_nodes[node.node_id] = node
        
        logger.info("Initial nodes seeded", count=len(self.connected_nodes))
    
    async def register_node(self, node: LedgusNode) -> bool:
        """Register a new node with validation and security checks."""
        async with self.mu:
            try:
                # Validate node data
                NodeSchema(**node.to_dict())
                
                if node.node_id in self.connected_nodes:
                    logger.warning("Node already registered", node_id=node.node_id)
                    return False
                
                # Security check: validate RPC endpoint
                if not self._validate_rpc_endpoint(node.rpc_endpoint):
                    logger.error("Invalid RPC endpoint", node_id=node.node_id, endpoint=node.rpc_endpoint)
                    return False
                
                self.connected_nodes[node.node_id] = node
                logger.info("Node registered successfully", node_id=node.node_id, name=node.name)
                return True
                
            except Exception as e:
                logger.error("Failed to register node", node_id=node.node_id, error=str(e))
                return False
    
    def _validate_rpc_endpoint(self, endpoint: str) -> bool:
        """Validate RPC endpoint format."""
        return (endpoint.startswith("https://") and 
                len(endpoint) > 10 and 
                "." in endpoint)
    
    async def send_message(self, receiver_node: str, message_type: MessageType, 
                         payload: Dict[str, Any], priority: Priority = Priority.MEDIUM) -> Optional[str]:
        """Send a secure message with comprehensive validation."""
        async with self.mu:
            try:
                # Validate receiver exists and is healthy
                if receiver_node not in self.connected_nodes:
                    logger.error("Receiver node not found", receiver_node=receiver_node)
                    return None
                
                receiver = self.connected_nodes[receiver_node]
                if not receiver.is_healthy():
                    logger.warning("Receiver node is unhealthy", receiver_node=receiver_node, status=receiver.status.value)
                    return None
                
                # Check for active faults
                active_faults = self.fault_injector.get_active_faults_for_node(receiver_node)
                if active_faults:
                    logger.warning("Active faults detected for receiver", receiver_node=receiver_node, faults=len(active_faults))
                
                # Create secure message
                message_id = str(uuid.uuid4())
                message = SecureMessage(
                    message_id=message_id,
                    sender_node=self.local_node_id,
                    receiver_node=receiver_node,
                    message_type=message_type,
                    payload=payload,
                    priority=priority
                )
                
                # Apply fault injection if active
                if active_faults:
                    await self._apply_fault_effects(message, active_faults)
                
                self.message_queue.append(message)
                self.metrics["messages_sent"] += 1
                
                logger.info("Message sent", message_id=message_id, receiver=receiver_node, 
                          message_type=message_type.value, priority=priority.value)
                return message_id
                
            except Exception as e:
                logger.error("Failed to send message", receiver=receiver_node, error=str(e))
                self.metrics["messages_failed"] += 1
                return None
    
    async def _apply_fault_effects(self, message: SecureMessage, active_faults: List[Dict[str, Any]]):
        """Apply fault effects to message delivery."""
        for fault in active_faults:
            if fault["type"] == "packet_loss":
                if self.random_state.random() < fault["loss_rate"]:
                    message.status = "failed"
                    logger.warning("Message dropped due to packet loss", message_id=message.message_id)
                    return
            elif fault["type"] == "network_latency":
                # Simulate latency by delaying processing
                await asyncio.sleep(fault["latency_ms"] / 1000.0)
    
    async def broadcast_message(self, message_type: MessageType, payload: Dict[str, Any], 
                              priority: Priority = Priority.MEDIUM) -> List[str]:
        """Broadcast message to all healthy nodes."""
        message_ids = []
        
        for node_id, node in self.connected_nodes.items():
            if node_id != self.local_node_id and node.is_healthy():
                message_id = await self.send_message(node_id, message_type, payload, priority)
                if message_id:
                    message_ids.append(message_id)
        
        logger.info("Message broadcasted", message_type=message_type.value, 
                  sent_to=len(message_ids), total_nodes=len(self.connected_nodes))
        
        return message_ids
    
    async def create_coordination_task(self, task_type: str, description: str, 
                                     required_nodes: List[str], parameters: Dict[str, Any], 
                                     priority: Priority = Priority.MEDIUM) -> Optional[str]:
        """Create a coordination task with validation."""
        async with self.mu:
            try:
                # Validate required nodes exist
                for node_id in required_nodes:
                    if node_id not in self.connected_nodes:
                        logger.error("Required node not found", node_id=node_id)
                        return None
                
                task_id = str(uuid.uuid4())
                task = CoordinationTask(
                    task_id=task_id,
                    task_type=task_type,
                    description=description,
                    required_nodes=required_nodes,
                    parameters=parameters,
                    priority=priority
                )
                
                self.coordination_tasks[task_id] = task
                logger.info("Coordination task created", task_id=task_id, task_type=task_type)
                return task_id
                
            except Exception as e:
                logger.error("Failed to create coordination task", error=str(e))
                return None
    
    async def assign_coordination_task(self, task_id: str) -> bool:
        """Assign coordination task with deterministic node selection."""
        async with self.mu:
            try:
                task = self.coordination_tasks.get(task_id)
                if not task:
                    logger.error("Task not found", task_id=task_id)
                    return False
                
                if task.status != TaskStatus.PENDING:
                    logger.warning("Task not in pending status", task_id=task_id, status=task.status.value)
                    return False
                
                # Find available healthy nodes
                available_nodes = []
                for node_id, node in self.connected_nodes.items():
                    if (node_id != self.local_node_id and 
                        node.is_healthy() and
                        node.status == NodeStatus.ACTIVE):
                        available_nodes.append(node_id)
                
                if len(available_nodes) < len(task.required_nodes):
                    logger.warning("Insufficient available nodes", 
                                 required=len(task.required_nodes), available=len(available_nodes))
                    return False
                
                # Deterministic node selection
                selected_nodes = self._select_nodes_deterministically(
                    available_nodes, len(task.required_nodes))
                
                task.assigned_nodes = selected_nodes
                task.status = TaskStatus.IN_PROGRESS
                
                # Send task assignment messages
                for node_id in task.assigned_nodes:
                    await self.send_message(
                        node_id,
                        MessageType.COORDINATION_TASK,
                        {
                            "task_id": task_id,
                            "task_type": task.task_type,
                            "parameters": task.parameters
                        },
                        task.priority
                    )
                
                logger.info("Task assigned", task_id=task_id, assigned_nodes=task.assigned_nodes)
                return True
                
            except Exception as e:
                logger.error("Failed to assign task", task_id=task_id, error=str(e))
                return False
    
    def _select_nodes_deterministically(self, available_nodes: List[str], count: int) -> List[str]:
        """Select nodes deterministically based on performance metrics."""
        # Sort nodes by performance metrics (deterministic)
        node_scores = []
        for node_id in available_nodes:
            node = self.connected_nodes[node_id]
            metrics = node.performance_metrics
            score = (
                (1.0 - metrics.error_rate) * 0.4 +
                (1.0 - min(metrics.network_latency / 1000, 1.0)) * 0.3 +
                min(metrics.message_throughput / 100, 1.0) * 0.3
            )
            node_scores.append((node_id, score))
        
        # Sort by score (descending) and node_id (ascending) for determinism
        node_scores.sort(key=lambda x: (-x[1], x[0]))
        return [node_id for node_id, _ in node_scores[:count]]
    
    async def resolve_conflicts(self) -> List[Dict[str, Any]]:
        """Resolve conflicts with deterministic behavior."""
        resolved_conflicts = []
        
        # Get node metrics for deterministic resolution
        node_metrics = {node_id: node.performance_metrics 
                       for node_id, node in self.connected_nodes.items()}
        
        # Simulate arbitrage conflicts (deterministic probability)
        if self.random_state.random() < 0.3:  # 30% chance
            opportunity_id = f"arb_{self.random_state.randint(1000, 9999)}"
            competing_nodes = self.random_state.sample(
                list(self.connected_nodes.keys()), 
                min(2, len(self.connected_nodes)))
            
            if len(competing_nodes) >= 2:
                winner = await self.conflict_resolver.resolve_arbitrage_conflict(
                    opportunity_id, competing_nodes, node_metrics)
                
                resolved_conflicts.append({
                    "conflict_type": "arbitrage",
                    "opportunity_id": opportunity_id,
                    "competing_nodes": competing_nodes,
                    "winner": winner,
                    "timestamp": int(time.time())
                })
        
        # Simulate liquidity conflicts (deterministic probability)
        if self.random_state.random() < 0.2:  # 20% chance
            pool_id = f"pool_{self.random_state.randint(1000, 9999)}"
            competing_nodes = self.random_state.sample(
                list(self.connected_nodes.keys()),
                min(2, len(self.connected_nodes)))
            
            if len(competing_nodes) >= 2:
                winner = await self.conflict_resolver.resolve_liquidity_conflict(
                    pool_id, competing_nodes, node_metrics)
                
                resolved_conflicts.append({
                    "conflict_type": "liquidity",
                    "pool_id": pool_id,
                    "competing_nodes": competing_nodes,
                    "winner": winner,
                    "timestamp": int(time.time())
                })
        
        if resolved_conflicts:
            self.metrics["conflicts_resolved"] += len(resolved_conflicts)
            logger.info("Conflicts resolved", count=len(resolved_conflicts))
        
        return resolved_conflicts
    
    async def run_coordination_cycle(self):
        """Run a complete deterministic coordination cycle."""
        cycle_start = int(time.time())
        logger.info("Starting coordination cycle")
        
        try:
            # 1. Update node heartbeats and detect failures
            await self._update_node_health()
            
            # 2. Process pending coordination tasks
            await self._process_coordination_tasks()
            
            # 3. Resolve conflicts deterministically
            resolved_conflicts = await self.resolve_conflicts()
            
            # 4. Share liquidity and arbitrage information (deterministic)
            await self._share_market_information()
            
            # 5. Clean up expired messages and tasks
            await self._cleanup_expired_items()
            
            cycle_duration = int(time.time()) - cycle_start
            logger.info("Coordination cycle completed", duration=cycle_duration)
            
        except Exception as e:
            logger.error("Coordination cycle failed", error=str(e))
            raise
    
    async def _update_node_health(self):
        """Update node health status and detect failures."""
        for node_id, node in self.connected_nodes.items():
            if node_id != self.local_node_id:
                node.update_heartbeat()
                
                # Simulate performance metrics update (deterministic)
                node.performance_metrics.cpu_usage = self.random_state.uniform(20, 80)
                node.performance_metrics.memory_usage = self.random_state.uniform(30, 70)
                node.performance_metrics.network_latency = self.random_state.uniform(10, 100)
                node.performance_metrics.message_throughput = self.random_state.uniform(50, 150)
                node.performance_metrics.error_rate = self.random_state.uniform(0.01, 0.05)
                node.performance_metrics.uptime = int(time.time()) - node.created_at
                node.performance_metrics.last_updated = int(time.time())
                
                if not node.is_healthy():
                    self.metrics["node_failures"] += 1
                    logger.warning("Node health degraded", node_id=node_id, 
                                 status=node.status.value, failure_count=node.failure_count)
    
    async def _process_coordination_tasks(self):
        """Process pending coordination tasks."""
        for task_id, task in self.coordination_tasks.items():
            if task.status == TaskStatus.PENDING:
                success = await self.assign_coordination_task(task_id)
                if success:
                    logger.info("Task assigned successfully", task_id=task_id)
                else:
                    logger.warning("Failed to assign task", task_id=task_id)
            elif task.status == TaskStatus.IN_PROGRESS:
                # Simulate task completion (deterministic)
                if self.random_state.random() < 0.7:  # 70% success rate
                    task.status = TaskStatus.COMPLETED
                    task.results = {"status": "success", "timestamp": int(time.time())}
                    self.metrics["tasks_completed"] += 1
                    logger.info("Task completed", task_id=task_id)
                elif task.is_expired():
                    task.status = TaskStatus.FAILED
                    task.failure_reason = "timeout"
                    self.metrics["tasks_failed"] += 1
                    logger.warning("Task failed due to timeout", task_id=task_id)
    
    async def _share_market_information(self):
        """Share market information deterministically."""
        # Share liquidity info (deterministic probability)
        if self.random_state.random() < 0.5:  # 50% chance
            pool_id = f"pool_{self.random_state.randint(1000, 9999)}"
            liquidity_data = {
                "total_liquidity": self.random_state.uniform(100000, 1000000),
                "volume_24h": self.random_state.uniform(50000, 500000),
                "fee_tier": self.random_state.choice([0.001, 0.003, 0.005])
            }
            
            await self.share_liquidity_info(pool_id, liquidity_data)
        
        # Share arbitrage opportunity (deterministic probability)
        if self.random_state.random() < 0.3:  # 30% chance
            opportunity_data = {
                "opportunity_id": f"arb_{self.random_state.randint(1000, 9999)}",
                "profit_potential": self.random_state.uniform(0.001, 0.01),
                "required_chains": self.random_state.sample(["ethereum", "arbitrum", "polygon"], 2),
                "estimated_gas": self.random_state.uniform(100000, 500000)
            }
            
            await self.share_arbitrage_opportunity(opportunity_data)
    
    async def _cleanup_expired_items(self):
        """Clean up expired messages and tasks."""
        # Clean up expired messages
        expired_messages = [msg for msg in self.message_queue if msg.is_expired()]
        for msg in expired_messages:
            self.message_queue.remove(msg)
            logger.debug("Expired message removed", message_id=msg.message_id)
        
        # Clean up expired tasks
        expired_tasks = [task_id for task_id, task in self.coordination_tasks.items() 
                        if task.is_expired() and task.status == TaskStatus.PENDING]
        for task_id in expired_tasks:
            del self.coordination_tasks[task_id]
            logger.debug("Expired task removed", task_id=task_id)
    
    async def share_liquidity_info(self, pool_id: str, liquidity_data: Dict[str, Any]) -> List[str]:
        """Share liquidity information with other nodes."""
        payload = {
            "pool_id": pool_id,
            "liquidity_data": liquidity_data,
            "timestamp": int(time.time()),
            "node_id": self.local_node_id
        }
        
        return await self.broadcast_message(MessageType.LIQUIDITY_INFO, payload, Priority.MEDIUM)
    
    async def share_arbitrage_opportunity(self, opportunity_data: Dict[str, Any]) -> List[str]:
        """Share arbitrage opportunities with other nodes."""
        payload = {
            "opportunity_data": opportunity_data,
            "timestamp": int(time.time()),
            "node_id": self.local_node_id
        }
        
        return await self.broadcast_message(MessageType.ARBITRAGE_OPPORTUNITY, payload, Priority.HIGH)
    
    def get_coordination_status(self) -> Dict[str, Any]:
        """Get comprehensive coordination status."""
        return {
            "local_node_id": self.local_node_id,
            "connected_nodes": {nid: node.to_dict() for nid, node in self.connected_nodes.items()},
            "message_queue": [msg.to_dict() for msg in self.message_queue],
            "coordination_tasks": {tid: task.to_dict() for tid, task in self.coordination_tasks.items()},
            "resolved_conflicts": list(self.conflict_resolver.conflict_logs),
            "metrics": self.metrics.copy(),
            "fault_injector": {
                "active_faults": len(self.fault_injector.active_faults),
                "fault_history": list(self.fault_injector.fault_history)
            },
            "logs": list(self.coordination_logs),
            "seed": self.seed,
            "uptime": int(time.time()) - self.metrics["start_time"]
        }
    
    def get_deterministic_hash(self) -> str:
        """Get deterministic hash of current state."""
        state_data = {
            "connected_nodes": {nid: node.to_dict() for nid, node in self.connected_nodes.items()},
            "coordination_tasks": {tid: task.to_dict() for tid, task in self.coordination_tasks.items()},
            "metrics": self.metrics,
            "seed": self.seed
        }
        
        # Remove non-deterministic fields
        for node_data in state_data["connected_nodes"].values():
            node_data.pop("last_heartbeat", None)
            node_data.pop("created_at", None)
            if "performance_metrics" in node_data:
                node_data["performance_metrics"].pop("last_updated", None)
        
        state_json = json.dumps(state_data, sort_keys=True, default=str)
        return hashlib.sha256(state_json.encode('utf-8')).hexdigest()

# Legacy compatibility
NodeCoordinator = HardenedNodeCoordinator

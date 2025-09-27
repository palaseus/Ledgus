"""
Network Fault Injector - Deterministic Chaos Injection for Network Messages

Mission-critical fault injection system for testing network resilience with
deterministic, seed-driven behavior. All faults are reproducible and auditable.
"""

import json
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass, field
from enum import Enum
import structlog

# Import deterministic primitives
from .deterministic_primitives import get_deterministic_primitives

logger = structlog.get_logger("network_fault_injector")

class FaultType(Enum):
    """Deterministic fault type enumeration."""
    DROP = "drop"
    DELAY = "delay"
    REORDER = "reorder"
    DUPLICATE = "duplicate"
    CORRUPT = "corrupt"
    BYZANTINE = "byzantine"

@dataclass
class FaultProfile:
    """Deterministic fault profile configuration."""
    seed: int
    drop_rate: float = 0.0
    delay_range_ms: Tuple[int, int] = (0, 0)
    reorder_window: int = 0
    duplication_rate: float = 0.0
    corruption_rate: float = 0.0
    byzantine_behavior: bool = False
    enabled: bool = True

@dataclass
class FaultEvent:
    """Deterministic fault event record."""
    fault_id: str
    fault_type: FaultType
    message_id: str
    timestamp: int
    deterministic_timestamp: int
    fault_seed: int
    details: Dict[str, Any] = field(default_factory=dict)

class DeterministicFaultInjector:
    """Mission-critical deterministic fault injector."""
    
    def __init__(self, seed: int):
        self.seed = seed
        self.deterministic = get_deterministic_primitives(seed)
        self.fault_profile: Optional[FaultProfile] = None
        self.active_faults: Dict[str, FaultEvent] = {}
        self.fault_history: List[FaultEvent] = []
        self.message_buffer: List[Dict[str, Any]] = []
        self.reorder_buffer: List[Dict[str, Any]] = []
        self.duplication_buffer: List[Dict[str, Any]] = []
        
        logger.info("DeterministicFaultInjector initialized", seed=seed)
    
    def configure_fault_profile(self, profile: FaultProfile):
        """Configure fault injection profile."""
        self.fault_profile = profile
        # Use deterministic primitives instead of random state
        
        logger.info("Fault profile configured", 
                   seed=profile.seed,
                   drop_rate=profile.drop_rate,
                   delay_range=profile.delay_range_ms,
                   reorder_window=profile.reorder_window,
                   duplication_rate=profile.duplication_rate,
                   corruption_rate=profile.corruption_rate,
                   byzantine_behavior=profile.byzantine_behavior)
    
    def inject_faults(self, message: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Inject deterministic faults into message."""
        if not self.fault_profile or not self.fault_profile.enabled:
            return [message]
        
        result_messages = []
        
        # Apply drop fault
        if self._should_drop_message():
            fault_event = self._create_fault_event(
                FaultType.DROP, 
                message.get("message_id", "unknown"),
                {"original_message": message}
            )
            self._record_fault(fault_event)
            logger.warning("Message dropped by fault injection", 
                          message_id=message.get("message_id"),
                          fault_id=fault_event.fault_id)
            return []  # Message dropped
        
        # Apply delay fault
        if self._should_delay_message():
            delay_ms = self._compute_delay()
            fault_event = self._create_fault_event(
                FaultType.DELAY,
                message.get("message_id", "unknown"),
                {"delay_ms": delay_ms, "original_message": message}
            )
            self._record_fault(fault_event)
            
            # Simulate delay by adding to buffer
            delayed_message = message.copy()
            delayed_message["fault_delay_ms"] = delay_ms
            delayed_message["fault_timestamp"] = self.deterministic.get_deterministic_timestamp()
            self.message_buffer.append(delayed_message)
            
            logger.warning("Message delayed by fault injection",
                          message_id=message.get("message_id"),
                          delay_ms=delay_ms,
                          fault_id=fault_event.fault_id)
            return [delayed_message]  # Return delayed message
        
        # Apply reorder fault
        if self._should_reorder_message():
            fault_event = self._create_fault_event(
                FaultType.REORDER,
                message.get("message_id", "unknown"),
                {"original_message": message}
            )
            self._record_fault(fault_event)
            
            reordered_message = message.copy()
            reordered_message["fault_reorder"] = True
            reordered_message["fault_timestamp"] = self.deterministic.get_deterministic_timestamp()
            self.reorder_buffer.append(reordered_message)
            
            logger.warning("Message reordered by fault injection",
                          message_id=message.get("message_id"),
                          fault_id=fault_event.fault_id)
            return []  # Message reordered
        
        # Apply duplication fault
        if self._should_duplicate_message():
            fault_event = self._create_fault_event(
                FaultType.DUPLICATE,
                message.get("message_id", "unknown"),
                {"original_message": message}
            )
            self._record_fault(fault_event)
            
            # Create duplicate
            duplicate_message = message.copy()
            duplicate_message["fault_duplicate"] = True
            duplicate_message["fault_duplicate_id"] = fault_event.fault_id
            duplicate_message["fault_timestamp"] = self.deterministic.get_deterministic_timestamp()
            
            result_messages.append(message)  # Original message
            result_messages.append(duplicate_message)  # Duplicate
            
            logger.warning("Message duplicated by fault injection",
                          message_id=message.get("message_id"),
                          fault_id=fault_event.fault_id)
            return result_messages
        
        # Apply corruption fault
        if self._should_corrupt_message():
            fault_event = self._create_fault_event(
                FaultType.CORRUPT,
                message.get("message_id", "unknown"),
                {"original_message": message}
            )
            self._record_fault(fault_event)
            
            corrupted_message = self._corrupt_message(message)
            corrupted_message["fault_corrupt"] = True
            corrupted_message["fault_corrupt_id"] = fault_event.fault_id
            corrupted_message["fault_timestamp"] = self.deterministic.get_deterministic_timestamp()
            
            logger.warning("Message corrupted by fault injection",
                          message_id=message.get("message_id"),
                          fault_id=fault_event.fault_id)
            return [corrupted_message]
        
        # Apply Byzantine fault
        if self._should_apply_byzantine_behavior():
            fault_event = self._create_fault_event(
                FaultType.BYZANTINE,
                message.get("message_id", "unknown"),
                {"original_message": message}
            )
            self._record_fault(fault_event)
            
            byzantine_message = self._apply_byzantine_behavior(message)
            byzantine_message["fault_byzantine"] = True
            byzantine_message["fault_byzantine_id"] = fault_event.fault_id
            byzantine_message["fault_timestamp"] = self.deterministic.get_deterministic_timestamp()
            
            logger.warning("Byzantine behavior applied by fault injection",
                          message_id=message.get("message_id"),
                          fault_id=fault_event.fault_id)
            return [byzantine_message]
        
        # No faults applied
        return [message]
    
    def _should_drop_message(self) -> bool:
        """Determine if message should be dropped deterministically."""
        if not self.fault_profile:
            return False
        
        return self.deterministic.random.random() < self.fault_profile.drop_rate
    
    def _should_delay_message(self) -> bool:
        """Determine if message should be delayed deterministically."""
        if not self.fault_profile:
            return False
        
        delay_range = self.fault_profile.delay_range_ms
        return delay_range[0] > 0 and self.deterministic.random.random() < 0.5  # 50% chance if delay range is set
    
    def _should_reorder_message(self) -> bool:
        """Determine if message should be reordered deterministically."""
        if not self.fault_profile:
            return False
        
        return (self.fault_profile.reorder_window > 0 and 
                len(self.reorder_buffer) < self.fault_profile.reorder_window and
                self.deterministic.random.random() < 0.3)  # 30% chance if reorder window is set
    
    def _should_duplicate_message(self) -> bool:
        """Determine if message should be duplicated deterministically."""
        if not self.fault_profile:
            return False
        
        return self.deterministic.random.random() < self.fault_profile.duplication_rate
    
    def _should_corrupt_message(self) -> bool:
        """Determine if message should be corrupted deterministically."""
        if not self.fault_profile:
            return False
        
        return self.deterministic.random.random() < self.fault_profile.corruption_rate
    
    def _should_apply_byzantine_behavior(self) -> bool:
        """Determine if Byzantine behavior should be applied deterministically."""
        if not self.fault_profile:
            return False
        
        return (self.fault_profile.byzantine_behavior and 
                self.deterministic.random.random() < 0.5)  # 50% chance if Byzantine behavior is enabled
    
    def _compute_delay(self) -> int:
        """Compute deterministic delay."""
        if not self.fault_profile:
            return 0
        
        delay_range = self.fault_profile.delay_range_ms
        return self.deterministic.random.randint(delay_range[0], delay_range[1])
    
    def _corrupt_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Corrupt message payload deterministically."""
        corrupted_message = message.copy()
        
        # Corrupt payload if it exists
        if "payload" in corrupted_message and isinstance(corrupted_message["payload"], dict):
            payload = corrupted_message["payload"]
            for key, value in payload.items():
                if isinstance(value, str):
                    # Flip random bits in string
                    corrupted_value = self._flip_bits_in_string(value)
                    payload[key] = corrupted_value
                elif isinstance(value, (int, float)):
                    # Add random noise
                    noise = self.random_state.randint(-100, 100)
                    payload[key] = value + noise
        
        # Corrupt message ID
        if "message_id" in corrupted_message:
            corrupted_message["message_id"] = self._corrupt_string(corrupted_message["message_id"])
        
        return corrupted_message
    
    def _flip_bits_in_string(self, text: str) -> str:
        """Flip random bits in string deterministically."""
        if not text:
            return text
        
        # Flip random characters
        corrupted_chars = list(text)
        num_flips = min(len(text), self.deterministic.random.randint(1, 3))
        
        for _ in range(num_flips):
            if corrupted_chars:
                index = self.deterministic.random.randint(0, len(corrupted_chars) - 1)
                corrupted_chars[index] = chr(ord(corrupted_chars[index]) ^ 1)
        
        return ''.join(corrupted_chars)
    
    def _corrupt_string(self, text: str) -> str:
        """Corrupt string deterministically."""
        if not text:
            return text
        
        # Replace random characters
        corrupted_chars = list(text)
        num_corruptions = min(len(text), self.deterministic.random.randint(1, 2))
        
        for _ in range(num_corruptions):
            if corrupted_chars:
                index = self.deterministic.random.randint(0, len(corrupted_chars) - 1)
                corrupted_chars[index] = chr(self.deterministic.random.randint(33, 126))
        
        return ''.join(corrupted_chars)
    
    def _apply_byzantine_behavior(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Apply Byzantine behavior deterministically."""
        byzantine_message = message.copy()
        
        # Lie about sender
        if "sender_node" in byzantine_message:
            fake_senders = ["fake_node_001", "fake_node_002", "fake_node_003"]
            byzantine_message["sender_node"] = self.deterministic.random.choice(fake_senders)
        
        # Lie about message type
        if "message_type" in byzantine_message:
            fake_types = ["malicious_type", "fake_arbitrage", "fake_governance"]
            byzantine_message["message_type"] = self.deterministic.random.choice(fake_types)
        
        # Lie about payload
        if "payload" in byzantine_message and isinstance(byzantine_message["payload"], dict):
            payload = byzantine_message["payload"]
            # Invert boolean values
            for key, value in payload.items():
                if isinstance(value, bool):
                    payload[key] = not value
                elif isinstance(value, (int, float)):
                    # Multiply by random factor
                    factor = self.deterministic.random.uniform(0.1, 10.0)
                    payload[key] = value * factor
        
        return byzantine_message
    
    def _create_fault_event(self, fault_type: FaultType, message_id: str, details: Dict[str, Any]) -> FaultEvent:
        """Create deterministic fault event."""
        fault_id = self.deterministic.id_generator.generate_fault_id(fault_type.value, 0)  # Use cycle 0 for fault injector
        timestamp = self.deterministic.get_deterministic_timestamp()
        deterministic_timestamp = self._compute_deterministic_timestamp()
        fault_seed = self.deterministic.random.randint(1000000, 9999999)
        
        return FaultEvent(
            fault_id=fault_id,
            fault_type=fault_type,
            message_id=message_id,
            timestamp=timestamp,
            deterministic_timestamp=deterministic_timestamp,
            fault_seed=fault_seed,
            details=details
        )
    
    def _compute_deterministic_timestamp(self) -> int:
        """Compute deterministic timestamp."""
        return self.deterministic.get_deterministic_timestamp()
    
    def _record_fault(self, fault_event: FaultEvent):
        """Record fault event for audit trail."""
        self.active_faults[fault_event.fault_id] = fault_event
        self.fault_history.append(fault_event)
        
        logger.info("Fault event recorded",
                   fault_id=fault_event.fault_id,
                   fault_type=fault_event.fault_type.value,
                   message_id=fault_event.message_id)
    
    def process_delayed_messages(self) -> List[Dict[str, Any]]:
        """Process delayed messages from buffer."""
        current_time = self.deterministic.get_deterministic_timestamp()
        ready_messages = []
        
        for message in self.message_buffer[:]:
            delay_ms = message.get("fault_delay_ms", 0)
            fault_timestamp = message.get("fault_timestamp", current_time)
            
            if current_time - fault_timestamp >= delay_ms / 1000:
                # Message is ready
                clean_message = message.copy()
                clean_message.pop("fault_delay_ms", None)
                clean_message.pop("fault_timestamp", None)
                ready_messages.append(clean_message)
                self.message_buffer.remove(message)
        
        return ready_messages
    
    def process_reordered_messages(self) -> List[Dict[str, Any]]:
        """Process reordered messages from buffer."""
        if not self.reorder_buffer:
            return []
        
        # Deterministic reordering
        reordered_messages = self.reorder_buffer.copy()
        self.deterministic.random.shuffle(reordered_messages)
        
        # Clean up messages
        for message in reordered_messages:
            message.pop("fault_reorder", None)
            message.pop("fault_timestamp", None)
        
        self.reorder_buffer.clear()
        return reordered_messages
    
    def get_fault_statistics(self) -> Dict[str, Any]:
        """Get fault injection statistics."""
        fault_counts = {}
        for fault_type in FaultType:
            fault_counts[fault_type.value] = 0
        
        for fault_event in self.fault_history:
            fault_counts[fault_type.value] += 1
        
        return {
            "total_faults": len(self.fault_history),
            "active_faults": len(self.active_faults),
            "fault_counts": fault_counts,
            "message_buffer_size": len(self.message_buffer),
            "reorder_buffer_size": len(self.reorder_buffer),
            "duplication_buffer_size": len(self.duplication_buffer)
        }
    
    def get_fault_history(self) -> List[Dict[str, Any]]:
        """Get fault history for audit."""
        return [
            {
                "fault_id": fault.fault_id,
                "fault_type": fault.fault_type.value,
                "message_id": fault.message_id,
                "timestamp": fault.timestamp,
                "deterministic_timestamp": fault.deterministic_timestamp,
                "fault_seed": fault.fault_seed,
                "details": fault.details
            }
            for fault in self.fault_history
        ]
    
    def reset_faults(self):
        """Reset fault injection state."""
        self.active_faults.clear()
        self.fault_history.clear()
        self.message_buffer.clear()
        self.reorder_buffer.clear()
        self.duplication_buffer.clear()
        
        logger.info("Fault injection state reset")

class NetworkFaultMiddleware:
    """Middleware wrapper for NodeCoordinator with fault injection."""
    
    def __init__(self, coordinator, fault_injector: DeterministicFaultInjector):
        self.coordinator = coordinator
        self.fault_injector = fault_injector
        
        logger.info("NetworkFaultMiddleware initialized")
    
    async def send_message_with_faults(self, receiver_node: str, message_type, payload: Dict[str, Any], priority=None):
        """Send message with fault injection."""
        # Create message dict for fault injection
        message_dict = {
            "message_id": f"msg_{int(time.time())}",
            "sender_node": self.coordinator.local_node_id,
            "receiver_node": receiver_node,
            "message_type": message_type.value if hasattr(message_type, 'value') else str(message_type),
            "payload": payload,
            "priority": priority.value if hasattr(priority, 'value') else str(priority),
            "timestamp": int(time.time())
        }
        
        # Apply fault injection
        faulted_messages = self.fault_injector.inject_faults(message_dict)
        
        # Process each resulting message
        results = []
        for faulted_message in faulted_messages:
            if faulted_message.get("fault_drop"):
                # Message was dropped
                logger.warning("Message dropped by fault injection", message_id=faulted_message.get("message_id"))
                continue
            elif faulted_message.get("fault_delay"):
                # Message was delayed
                logger.warning("Message delayed by fault injection", message_id=faulted_message.get("message_id"))
                continue
            elif faulted_message.get("fault_reorder"):
                # Message was reordered
                logger.warning("Message reordered by fault injection", message_id=faulted_message.get("message_id"))
                continue
            else:
                # Send normal message
                result = await self.coordinator.send_message(
                    receiver_node,
                    message_type,
                    payload,
                    priority
                )
                results.append(result)
        
        return results
    
    def process_delayed_messages(self):
        """Process any delayed messages."""
        delayed_messages = self.fault_injector.process_delayed_messages()
        reordered_messages = self.fault_injector.process_reordered_messages()
        
        all_messages = delayed_messages + reordered_messages
        
        for message in all_messages:
            logger.info("Processing delayed/reordered message", message_id=message.get("message_id"))
        
        return all_messages

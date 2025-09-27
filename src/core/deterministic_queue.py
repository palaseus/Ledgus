"""
Deterministic Queue - Mission-Critical Message Processing Order

Aerospace-grade deterministic message processing queue with guaranteed
stable ordering across runs. No wallclock dependencies, pure seed-based ordering.
"""

import heapq
from typing import Dict, List, Any, Optional, Tuple, Deque
from dataclasses import dataclass, field
from collections import deque
import structlog

logger = structlog.get_logger("deterministic_queue")

@dataclass
class DeterministicMessage:
    """Deterministic message with canonical ordering keys."""
    message_id: str
    sender_node: str
    receiver_node: str
    message_type: str
    payload: Dict[str, Any]
    priority: int
    deterministic_timestamp: int
    sender_node_id: str
    deterministic_sequence: int
    original_message: Any = field(default=None)
    
    def __lt__(self, other):
        """Deterministic comparison for heap ordering."""
        return self._comparison_key() < other._comparison_key()
    
    def _comparison_key(self) -> Tuple[int, int, str, int]:
        """Generate deterministic comparison key."""
        return (
            -self.priority,  # Higher priority first (negative for max-heap)
            self.deterministic_timestamp,
            self.sender_node_id,
            self.deterministic_sequence
        )

class DeterministicQueue:
    """Mission-critical deterministic message processing queue."""
    
    def __init__(self, seed: int):
        self.seed = seed
        self.message_counter = 0
        self.heap: List[DeterministicMessage] = []
        self.message_map: Dict[str, DeterministicMessage] = {}
        
        logger.info("DeterministicQueue initialized", seed=seed)
    
    def enqueue(self, message_data: Dict[str, Any]) -> str:
        """Enqueue message with deterministic ordering."""
        # Generate deterministic sequence number
        self.message_counter += 1
        deterministic_sequence = self.message_counter
        
        # Extract message data
        message_id = message_data.get("message_id", f"msg_{self.seed}_{self.message_counter}")
        sender_node = message_data.get("sender_node", "")
        receiver_node = message_data.get("receiver_node", "")
        message_type = message_data.get("message_type", "")
        payload = message_data.get("payload", {})
        
        # Extract priority
        priority = message_data.get("priority", 0)
        if hasattr(priority, 'value'):
            priority = priority.value
        
        # Get deterministic timestamp
        deterministic_timestamp = message_data.get("deterministic_timestamp", 
                                                 self._compute_deterministic_timestamp())
        
        # Create deterministic message
        det_message = DeterministicMessage(
            message_id=message_id,
            sender_node=sender_node,
            receiver_node=receiver_node,
            message_type=message_type,
            payload=payload,
            priority=priority,
            deterministic_timestamp=deterministic_timestamp,
            sender_node_id=sender_node,  # For tie-breaking
            deterministic_sequence=deterministic_sequence,
            original_message=message_data
        )
        
        # Add to heap
        heapq.heappush(self.heap, det_message)
        self.message_map[message_id] = det_message
        
        logger.debug("Message enqueued", 
                    message_id=message_id,
                    priority=priority,
                    deterministic_sequence=deterministic_sequence)
        
        return message_id
    
    def dequeue(self) -> Optional[Dict[str, Any]]:
        """Dequeue message with deterministic ordering."""
        if not self.heap:
            return None
        
        # Pop highest priority message
        det_message = heapq.heappop(self.heap)
        
        # Remove from message map
        if det_message.message_id in self.message_map:
            del self.message_map[det_message.message_id]
        
        logger.debug("Message dequeued", 
                    message_id=det_message.message_id,
                    priority=det_message.priority)
        
        # Return original message data
        return det_message.original_message
    
    def peek(self) -> Optional[Dict[str, Any]]:
        """Peek at next message without removing."""
        if not self.heap:
            return None
        
        return self.heap[0].original_message
    
    def size(self) -> int:
        """Get current queue size."""
        return len(self.heap)
    
    def is_empty(self) -> bool:
        """Check if queue is empty."""
        return len(self.heap) == 0
    
    def clear(self):
        """Clear all messages from queue."""
        self.heap.clear()
        self.message_map.clear()
        self.message_counter = 0
        
        logger.info("Queue cleared")
    
    def get_all_messages(self) -> List[Dict[str, Any]]:
        """Get all messages in deterministic order (without removing)."""
        # Sort heap by comparison key
        sorted_heap = sorted(self.heap, key=lambda x: x._comparison_key())
        return [msg.original_message for msg in sorted_heap]
    
    def get_queue_state(self) -> Dict[str, Any]:
        """Get deterministic queue state for hashing."""
        return {
            "seed": self.seed,
            "message_counter": self.message_counter,
            "queue_size": len(self.heap),
            "messages": [
                {
                    "message_id": msg.message_id,
                    "sender_node": msg.sender_node,
                    "receiver_node": msg.receiver_node,
                    "message_type": msg.message_type,
                    "priority": msg.priority,
                    "deterministic_timestamp": msg.deterministic_timestamp,
                    "deterministic_sequence": msg.deterministic_sequence
                }
                for msg in sorted(self.heap, key=lambda x: x._comparison_key())
            ]
        }
    
    def _compute_deterministic_timestamp(self) -> int:
        """Compute deterministic timestamp based on seed and counter."""
        base_time = 1600000000
        seed_offset = self.seed % 3600
        counter_offset = self.message_counter * 60  # 1 minute per message
        return base_time + seed_offset + counter_offset
    
    def verify_deterministic_ordering(self, messages: List[Dict[str, Any]]) -> bool:
        """Verify that messages are processed in deterministic order."""
        # Enqueue all messages
        for message in messages:
            self.enqueue(message)
        
        # Dequeue all messages and collect order
        dequeued_order = []
        while not self.is_empty():
            msg = self.dequeue()
            if msg:
                dequeued_order.append(msg["message_id"])
        
        # Re-enqueue and verify same order
        for message in messages:
            self.enqueue(message)
        
        second_dequeued_order = []
        while not self.is_empty():
            msg = self.dequeue()
            if msg:
                second_dequeued_order.append(msg["message_id"])
        
        is_deterministic = dequeued_order == second_dequeued_order
        
        logger.info("Deterministic ordering verification", 
                   is_deterministic=is_deterministic,
                   first_order=dequeued_order,
                   second_order=second_dequeued_order)
        
        return is_deterministic

class DeterministicQueueManager:
    """Manager for multiple deterministic queues."""
    
    def __init__(self, seed: int):
        self.seed = seed
        self.queues: Dict[str, DeterministicQueue] = {}
        
        logger.info("DeterministicQueueManager initialized", seed=seed)
    
    def get_queue(self, queue_name: str) -> DeterministicQueue:
        """Get or create queue for specific name."""
        if queue_name not in self.queues:
            self.queues[queue_name] = DeterministicQueue(self.seed)
        
        return self.queues[queue_name]
    
    def enqueue_to_queue(self, queue_name: str, message_data: Dict[str, Any]) -> str:
        """Enqueue message to specific queue."""
        queue = self.get_queue(queue_name)
        return queue.enqueue(message_data)
    
    def dequeue_from_queue(self, queue_name: str) -> Optional[Dict[str, Any]]:
        """Dequeue message from specific queue."""
        if queue_name not in self.queues:
            return None
        
        return self.queues[queue_name].dequeue()
    
    def get_all_queue_states(self) -> Dict[str, Any]:
        """Get state of all queues for hashing."""
        return {
            "seed": self.seed,
            "queues": {
                name: queue.get_queue_state()
                for name, queue in sorted(self.queues.items())
            }
        }
    
    def clear_all_queues(self):
        """Clear all queues."""
        for queue in self.queues.values():
            queue.clear()
        
        logger.info("All queues cleared")

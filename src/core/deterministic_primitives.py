"""
Deterministic Primitives - Mission-Critical Determinism Layer

Aerospace-grade deterministic replacements for all non-deterministic system primitives.
Every operation must be reproducible under the same seed.
"""

import random
import hashlib
import time
from typing import Dict, Any, Optional, Union
from dataclasses import dataclass
import structlog

logger = structlog.get_logger("deterministic_primitives")

@dataclass
class DeterministicContext:
    """Deterministic execution context with seeded primitives."""
    seed: int
    base_time: int = 1600000000  # Fixed base time for reproducibility
    cycle_id: int = 0
    message_counter: int = 0
    fault_counter: int = 0
    receipt_counter: int = 0
    
    def __post_init__(self):
        """Initialize deterministic random state."""
        self.random_state = random.Random(self.seed)
        logger.info("DeterministicContext initialized", seed=self.seed, base_time=self.base_time)

class DeterministicTime:
    """Deterministic time source - no system clock dependency."""
    
    def __init__(self, context: DeterministicContext):
        self.context = context
        self._time_offset = 0
    
    def now(self) -> int:
        """Get deterministic current time."""
        # Base time + seed-based offset + cycle progression
        deterministic_time = (
            self.context.base_time + 
            (self.context.seed % 3600) +  # Hour-based offset from seed
            (self.context.cycle_id * 60) +  # 1 minute per cycle
            self._time_offset
        )
        return deterministic_time
    
    def advance(self, seconds: int):
        """Advance deterministic time."""
        self._time_offset += seconds
        logger.debug("Deterministic time advanced", seconds=seconds, new_time=self.now())
    
    def set_cycle(self, cycle_id: int):
        """Set current cycle for time calculation."""
        self.context.cycle_id = cycle_id
        logger.debug("Deterministic time cycle set", cycle_id=cycle_id)

class DeterministicIDGenerator:
    """Deterministic ID generation - no UUID dependency."""
    
    def __init__(self, context: DeterministicContext):
        self.context = context
        self._id_counters: Dict[str, int] = {}
    
    def generate_message_id(self, sender_node: str, message_type: str, cycle_id: int = 0) -> str:
        """Generate deterministic message ID with cycle-based counter."""
        # Use cycle-based counter for full determinism
        counter_key = f"{sender_node}_{message_type}_{cycle_id}"
        if counter_key not in self._id_counters:
            self._id_counters[counter_key] = 0
        
        self._id_counters[counter_key] += 1
        counter = self._id_counters[counter_key]
        
        # Deterministic ID: seed_cycle_sender_type_counter
        message_id = f"msg_{self.context.seed}_{cycle_id}_{sender_node}_{message_type}_{counter}"
        
        logger.debug("Message ID generated", 
                    message_id=message_id, 
                    sender=sender_node, 
                    message_type=message_type,
                    cycle_id=cycle_id)
        return message_id
    
    def generate_fault_id(self, fault_type: str, cycle_id: int = 0) -> str:
        """Generate deterministic fault ID with cycle-based counter."""
        # Use cycle-based counter for full determinism
        counter_key = f"fault_{fault_type}_{cycle_id}"
        if counter_key not in self._id_counters:
            self._id_counters[counter_key] = 0
        
        self._id_counters[counter_key] += 1
        counter = self._id_counters[counter_key]
        
        # Deterministic fault ID
        fault_id = f"fault_{self.context.seed}_{cycle_id}_{fault_type}_{counter}"
        
        logger.debug("Fault ID generated", fault_id=fault_id, fault_type=fault_type, cycle_id=cycle_id)
        return fault_id
    
    def generate_receipt_id(self, message_id: str, cycle_id: int = 0) -> str:
        """Generate deterministic receipt ID with cycle-based counter."""
        # Use cycle-based counter for full determinism
        counter_key = f"receipt_{message_id}_{cycle_id}"
        if counter_key not in self._id_counters:
            self._id_counters[counter_key] = 0
        
        self._id_counters[counter_key] += 1
        counter = self._id_counters[counter_key]
        
        # Deterministic receipt ID
        receipt_id = f"receipt_{self.context.seed}_{cycle_id}_{message_id}_{counter}"
        
        logger.debug("Receipt ID generated", receipt_id=receipt_id, message_id=message_id, cycle_id=cycle_id)
        return receipt_id
    
    def generate_partition_id(self, cycle_id: int) -> str:
        """Generate deterministic partition ID with cycle-based counter."""
        # Use cycle-based counter for full determinism
        counter_key = f"partition_{cycle_id}"
        if counter_key not in self._id_counters:
            self._id_counters[counter_key] = 0
        
        self._id_counters[counter_key] += 1
        counter = self._id_counters[counter_key]
        
        # Deterministic partition ID
        partition_id = f"partition_{self.context.seed}_{cycle_id}_{counter}"
        
        logger.debug("Partition ID generated", partition_id=partition_id, cycle_id=cycle_id)
        return partition_id

class DeterministicRandom:
    """Deterministic random number generator with seeded operations."""
    
    def __init__(self, context: DeterministicContext):
        self.context = context
        self.random_state = random.Random(context.seed)
    
    def random(self) -> float:
        """Get deterministic random float [0.0, 1.0)."""
        return self.random_state.random()
    
    def randint(self, a: int, b: int) -> int:
        """Get deterministic random integer in range [a, b]."""
        return self.random_state.randint(a, b)
    
    def choice(self, seq):
        """Get deterministic random choice from sequence."""
        return self.random_state.choice(seq)
    
    def shuffle(self, x):
        """Deterministic shuffle of sequence in-place."""
        self.random_state.shuffle(x)
    
    def uniform(self, a: float, b: float) -> float:
        """Get deterministic random float in range [a, b)."""
        return self.random_state.uniform(a, b)
    
    def gauss(self, mu: float, sigma: float) -> float:
        """Get deterministic Gaussian random number."""
        return self.random_state.gauss(mu, sigma)
    
    def seed(self, seed: int):
        """Reseed the random state."""
        self.random_state.seed(seed)
        logger.debug("Random state reseeded", seed=seed)

class DeterministicAsync:
    """Deterministic async operations - no timing dependencies."""
    
    def __init__(self, context: DeterministicContext):
        self.context = context
        self.deterministic_time = DeterministicTime(context)
    
    async def sleep(self, delay_ms: int):
        """Deterministic sleep - advances time instead of waiting."""
        # Convert delay to seconds and advance deterministic time
        delay_seconds = delay_ms / 1000.0
        self.deterministic_time.advance(int(delay_seconds))
        
        # No actual sleep - just advance time deterministically
        logger.debug("Deterministic sleep", delay_ms=delay_ms, new_time=self.deterministic_time.now())
    
    async def delay(self, delay_ms: int):
        """Alias for deterministic sleep."""
        await self.sleep(delay_ms)

class DeterministicHash:
    """Deterministic hashing with seeded operations."""
    
    def __init__(self, context: DeterministicContext):
        self.context = context
    
    def sha256(self, data: Union[str, bytes, Dict[str, Any]]) -> str:
        """Generate deterministic SHA256 hash."""
        if isinstance(data, dict):
            # Canonical JSON serialization
            import json
            data_str = json.dumps(data, sort_keys=True, default=str, separators=(',', ':'))
        elif isinstance(data, bytes):
            data_str = data.decode('utf-8')
        else:
            data_str = str(data)
        
        # Add domain separation with seed
        hash_input = f"{self.context.seed}:{data_str}"
        return hashlib.sha256(hash_input.encode('utf-8')).hexdigest()
    
    def message_hash(self, message_data: Dict[str, Any]) -> str:
        """Generate deterministic message hash."""
        # Canonical message data for hashing
        canonical_data = {
            "message_id": message_data.get("message_id", ""),
            "sender_node": message_data.get("sender_node", ""),
            "receiver_node": message_data.get("receiver_node", ""),
            "message_type": message_data.get("message_type", ""),
            "payload": message_data.get("payload", {}),
            "sequence_number": message_data.get("sequence_number", 0),
            "seed": self.context.seed
        }
        return self.sha256(canonical_data)
    
    def receipt_hash(self, receipt_data: Dict[str, Any]) -> str:
        """Generate deterministic receipt hash."""
        canonical_data = {
            "message_id": receipt_data.get("message_id", ""),
            "receiver_node": receipt_data.get("receiver_node", ""),
            "processed_at": receipt_data.get("processed_at", 0),
            "sequence_number": receipt_data.get("sequence_number", 0),
            "seed": self.context.seed
        }
        return self.sha256(canonical_data)

class DeterministicPrimitives:
    """Master deterministic primitives container."""
    
    def __init__(self, seed: int):
        self.context = DeterministicContext(seed=seed)
        self.time = DeterministicTime(self.context)
        self.id_generator = DeterministicIDGenerator(self.context)
        self.random = DeterministicRandom(self.context)
        self.async_ops = DeterministicAsync(self.context)
        self.hash = DeterministicHash(self.context)
        
        logger.info("DeterministicPrimitives initialized", seed=seed)
    
    def advance_cycle(self, cycle_id: int):
        """Advance to next cycle."""
        self.context.cycle_id = cycle_id
        self.time.set_cycle(cycle_id)
        logger.info("Cycle advanced", cycle_id=cycle_id)
    
    def get_deterministic_timestamp(self) -> int:
        """Get current deterministic timestamp."""
        return self.time.now()
    
    def get_deterministic_hash(self) -> str:
        """Get deterministic hash of current context."""
        context_data = {
            "seed": self.context.seed,
            "cycle_id": self.context.cycle_id,
            "base_time": self.context.base_time,
            "message_counter": self.context.message_counter,
            "fault_counter": self.context.fault_counter,
            "receipt_counter": self.context.receipt_counter
        }
        return self.hash.sha256(context_data)

# Thread-local deterministic primitives container
import threading
_deterministic_primitives = threading.local()

def get_deterministic_primitives(seed: int) -> DeterministicPrimitives:
    """Get or create thread-local deterministic primitives instance."""
    if not hasattr(_deterministic_primitives, 'instance') or _deterministic_primitives.instance.context.seed != seed:
        _deterministic_primitives.instance = DeterministicPrimitives(seed)
    return _deterministic_primitives.instance

def reset_deterministic_primitives():
    """Reset thread-local deterministic primitives."""
    if hasattr(_deterministic_primitives, 'instance'):
        delattr(_deterministic_primitives, 'instance')
    logger.info("Thread-local deterministic primitives reset")

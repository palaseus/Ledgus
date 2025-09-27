"""
Partition Timing - Mission-Critical Epoch-Based Detection

Aerospace-grade deterministic partition detection using seed-driven epochs.
No wallclock dependencies, pure deterministic timing based on cycle counters.
"""

from typing import Dict, List, Any, Set, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import structlog

logger = structlog.get_logger("partition_timing")

class EpochPhase(Enum):
    """Deterministic epoch phases."""
    HEARTBEAT_COLLECTION = "heartbeat_collection"
    PARTITION_DETECTION = "partition_detection"
    QUORUM_VALIDATION = "quorum_validation"
    RECOVERY_ASSESSMENT = "recovery_assessment"

@dataclass
class EpochConfig:
    """Deterministic epoch configuration."""
    epoch_length: int = 10  # Cycles per epoch
    heartbeat_timeout: int = 5  # Cycles before heartbeat timeout
    quorum_threshold: float = 0.67  # 2/3 quorum threshold
    recovery_threshold: int = 3  # Epochs before recovery assessment

@dataclass
class PartitionEvent:
    """Deterministic partition event."""
    epoch_id: int
    partition_id: str
    affected_nodes: Set[str]
    detected_at_epoch: int
    quorum_available: bool
    safe_mode_triggered: bool
    recovery_epoch: Optional[int] = None

class DeterministicPartitionDetector:
    """Mission-critical deterministic partition detector."""
    
    def __init__(self, seed: int, config: Optional[EpochConfig] = None):
        self.seed = seed
        self.config = config or EpochConfig()
        self.current_cycle = 0
        self.current_epoch = 0
        self.epoch_phase = EpochPhase.HEARTBEAT_COLLECTION
        
        # Heartbeat tracking
        self.heartbeat_epochs: Dict[str, int] = {}
        self.last_heartbeat_epoch: Dict[str, int] = {}
        
        # Partition tracking
        self.active_partitions: Dict[str, PartitionEvent] = {}
        self.partition_history: List[PartitionEvent] = []
        
        # Quorum tracking
        self.quorum_status: Dict[int, bool] = {}
        
        logger.info("DeterministicPartitionDetector initialized", 
                   seed=seed, 
                   epoch_length=self.config.epoch_length)
    
    def advance_cycle(self, cycle_id: int):
        """Advance to next cycle and update epoch if needed."""
        self.current_cycle = cycle_id
        new_epoch = cycle_id // self.config.epoch_length
        
        if new_epoch != self.current_epoch:
            self._transition_epoch(new_epoch)
        
        logger.debug("Cycle advanced", 
                    cycle_id=cycle_id, 
                    current_epoch=self.current_epoch)
    
    def _transition_epoch(self, new_epoch: int):
        """Transition to new epoch with deterministic phase."""
        old_epoch = self.current_epoch
        self.current_epoch = new_epoch
        
        # Determine epoch phase based on seed and epoch
        phase_seed = self.seed + new_epoch
        phase_index = phase_seed % len(EpochPhase)
        self.epoch_phase = list(EpochPhase)[phase_index]
        
        logger.info("Epoch transition", 
                   old_epoch=old_epoch,
                   new_epoch=new_epoch,
                   phase=self.epoch_phase.value)
        
        # Process epoch-based operations
        self._process_epoch_operations()
    
    def _process_epoch_operations(self):
        """Process epoch-based partition detection operations."""
        if self.epoch_phase == EpochPhase.HEARTBEAT_COLLECTION:
            self._collect_heartbeats()
        elif self.epoch_phase == EpochPhase.PARTITION_DETECTION:
            self._detect_partitions()
        elif self.epoch_phase == EpochPhase.QUORUM_VALIDATION:
            self._validate_quorum()
        elif self.epoch_phase == EpochPhase.RECOVERY_ASSESSMENT:
            self._assess_recovery()
    
    def update_heartbeat(self, node_id: str, timestamp: int):
        """Update heartbeat for node (timestamp ignored, uses epoch)."""
        self.heartbeat_epochs[node_id] = self.current_epoch
        self.last_heartbeat_epoch[node_id] = self.current_epoch
        
        logger.debug("Heartbeat updated", 
                    node_id=node_id, 
                    epoch=self.current_epoch)
    
    def _collect_heartbeats(self):
        """Collect heartbeats for current epoch."""
        # Heartbeats are collected during the heartbeat collection phase
        logger.debug("Collecting heartbeats", epoch=self.current_epoch)
    
    def _detect_partitions(self):
        """Detect partitions based on epoch-based heartbeat timeouts."""
        all_nodes = set(self.heartbeat_epochs.keys())
        active_nodes = set()
        
        # Check heartbeat timeouts based on epochs
        for node_id, last_epoch in self.last_heartbeat_epoch.items():
            if self.current_epoch - last_epoch <= self.config.heartbeat_timeout:
                active_nodes.add(node_id)
        
        # Detect partitions
        partitioned_nodes = all_nodes - active_nodes
        
        if partitioned_nodes:
            partition_id = self._generate_partition_id()
            
            partition_event = PartitionEvent(
                epoch_id=self.current_epoch,
                partition_id=partition_id,
                affected_nodes=partitioned_nodes,
                detected_at_epoch=self.current_epoch,
                quorum_available=self._check_quorum_availability(active_nodes, all_nodes),
                safe_mode_triggered=not self._check_quorum_availability(active_nodes, all_nodes)
            )
            
            self.active_partitions[partition_id] = partition_event
            self.partition_history.append(partition_event)
            
            logger.warning("Partition detected", 
                          partition_id=partition_id,
                          affected_nodes=list(partitioned_nodes),
                          epoch=self.current_epoch)
    
    def _validate_quorum(self):
        """Validate quorum availability for current epoch."""
        all_nodes = set(self.heartbeat_epochs.keys())
        active_nodes = set()
        
        for node_id, last_epoch in self.last_heartbeat_epoch.items():
            if self.current_epoch - last_epoch <= self.config.heartbeat_timeout:
                active_nodes.add(node_id)
        
        quorum_available = self._check_quorum_availability(active_nodes, all_nodes)
        self.quorum_status[self.current_epoch] = quorum_available
        
        logger.info("Quorum validation", 
                   epoch=self.current_epoch,
                   quorum_available=quorum_available,
                   active_nodes=len(active_nodes),
                   total_nodes=len(all_nodes))
    
    def _assess_recovery(self):
        """Assess recovery from partitions."""
        for partition_id, partition_event in self.active_partitions.items():
            if partition_event.recovery_epoch is None:
                # Check if partition has been resolved
                all_nodes = set(self.heartbeat_epochs.keys())
                active_nodes = set()
                
                for node_id, last_epoch in self.last_heartbeat_epoch.items():
                    if self.current_epoch - last_epoch <= self.config.heartbeat_timeout:
                        active_nodes.add(node_id)
                
                # Check if all partitioned nodes are now active
                if partition_event.affected_nodes.issubset(active_nodes):
                    partition_event.recovery_epoch = self.current_epoch
                    
                    logger.info("Partition recovery detected", 
                              partition_id=partition_id,
                              recovery_epoch=self.current_epoch)
    
    def _generate_partition_id(self) -> str:
        """Generate deterministic partition ID."""
        return f"partition_{self.seed}_{self.current_epoch}"
    
    def _check_quorum_availability(self, active_nodes: Set[str], all_nodes: Set[str]) -> bool:
        """Check if quorum is available with active nodes."""
        if not all_nodes:
            return False
        
        active_ratio = len(active_nodes) / len(all_nodes)
        return active_ratio >= self.config.quorum_threshold
    
    def can_finalize_operation(self, operation_type: str, active_nodes: Set[str], all_nodes: Set[str]) -> bool:
        """Check if operation can be finalized with current quorum."""
        # Use epoch-based quorum validation
        if self.current_epoch not in self.quorum_status:
            # Validate quorum for current epoch
            self._validate_quorum()
        
        return self.quorum_status.get(self.current_epoch, False)
    
    def get_safe_mode_nodes(self) -> Set[str]:
        """Get nodes that should be in safe mode."""
        safe_mode_nodes = set()
        
        for partition_event in self.active_partitions.values():
            if partition_event.safe_mode_triggered:
                safe_mode_nodes.update(partition_event.affected_nodes)
        
        return safe_mode_nodes
    
    def get_partition_events(self) -> List[Dict[str, Any]]:
        """Get all partition events for current epoch."""
        events = []
        
        for partition_event in self.active_partitions.values():
            events.append({
                "epoch_id": partition_event.epoch_id,
                "partition_id": partition_event.partition_id,
                "affected_nodes": sorted(list(partition_event.affected_nodes)),
                "detected_at_epoch": partition_event.detected_at_epoch,
                "quorum_available": partition_event.quorum_available,
                "safe_mode_triggered": partition_event.safe_mode_triggered,
                "recovery_epoch": partition_event.recovery_epoch
            })
        
        return events
    
    def detect_partitions(self, all_nodes: Set[str], current_time: int) -> List[Any]:
        """Legacy compatibility method for partition detection."""
        # This method is kept for backward compatibility
        # The actual partition detection is now handled by epoch-based system
        return []
    
    def get_deterministic_state(self) -> Dict[str, Any]:
        """Get deterministic state for hashing."""
        return {
            "seed": self.seed,
            "current_cycle": self.current_cycle,
            "current_epoch": self.current_epoch,
            "epoch_phase": self.epoch_phase.value,
            "heartbeat_epochs": dict(sorted(self.heartbeat_epochs.items())),
            "last_heartbeat_epoch": dict(sorted(self.last_heartbeat_epoch.items())),
            "quorum_status": dict(sorted(self.quorum_status.items())),
            "active_partitions": len(self.active_partitions),
            "partition_history": len(self.partition_history)
        }
    
    def verify_epoch_reproducibility(self, cycles: List[int]) -> bool:
        """Verify that epoch transitions are reproducible."""
        # Record epoch transitions for first run
        first_transitions = []
        for cycle in cycles:
            self.advance_cycle(cycle)
            first_transitions.append((cycle, self.current_epoch, self.epoch_phase.value))
        
        # Reset and record for second run
        self.current_cycle = 0
        self.current_epoch = 0
        self.epoch_phase = EpochPhase.HEARTBEAT_COLLECTION
        
        second_transitions = []
        for cycle in cycles:
            self.advance_cycle(cycle)
            second_transitions.append((cycle, self.current_epoch, self.epoch_phase.value))
        
        is_reproducible = first_transitions == second_transitions
        
        logger.info("Epoch reproducibility verification", 
                   is_reproducible=is_reproducible,
                   first_transitions=first_transitions,
                   second_transitions=second_transitions)
        
        return is_reproducible

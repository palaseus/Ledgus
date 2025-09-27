"""
Test Partition Epoch Reproducibility

Unit tests for deterministic partition detection using epoch-based timing.
"""

import pytest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.core.partition_timing import DeterministicPartitionDetector, EpochConfig

class TestPartitionEpochReproducibility:
    """Test partition epoch reproducibility."""
    
    def test_partition_epoch_reproducibility(self):
        """Test that partition detection occurs at identical epoch indices."""
        config = EpochConfig(epoch_length=5, heartbeat_timeout=3)
        
        # Test cycles
        test_cycles = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
        
        # Run twice with same seed
        detector1 = DeterministicPartitionDetector(seed=12345, config=config)
        detector2 = DeterministicPartitionDetector(seed=12345, config=config)
        
        # Advance both detectors through same cycles
        for cycle in test_cycles:
            detector1.advance_cycle(cycle)
            detector2.advance_cycle(cycle)
        
        # Check that both detectors have same state
        state1 = detector1.get_deterministic_state()
        state2 = detector2.get_deterministic_state()
        
        assert state1 == state2, "Partition detector state should be reproducible"
        
        # Check epoch transitions
        assert detector1.current_epoch == detector2.current_epoch
        assert detector1.current_cycle == detector2.current_cycle
        
        print(f"✅ Partition epoch reproducibility test passed")
        print(f"   Final epoch: {detector1.current_epoch}")
        print(f"   Final cycle: {detector1.current_cycle}")
        print(f"   State: {state1}")
    
    def test_epoch_phase_determinism(self):
        """Test that epoch phases are deterministic."""
        config = EpochConfig(epoch_length=3)
        detector = DeterministicPartitionDetector(seed=12345, config=config)
        
        # Track epoch phases
        epoch_phases = []
        
        for cycle in range(1, 16):  # 5 epochs
            detector.advance_cycle(cycle)
            epoch_phases.append((cycle, detector.current_epoch, detector.epoch_phase.value))
        
        # Run again with same seed
        detector2 = DeterministicPartitionDetector(seed=12345, config=config)
        epoch_phases2 = []
        
        for cycle in range(1, 16):
            detector2.advance_cycle(cycle)
            epoch_phases2.append((cycle, detector2.current_epoch, detector2.epoch_phase.value))
        
        # Phases should be identical
        assert epoch_phases == epoch_phases2, "Epoch phases should be deterministic"
        
        print(f"✅ Epoch phase determinism test passed")
        print(f"   Epoch phases: {epoch_phases}")
    
    def test_heartbeat_timeout_determinism(self):
        """Test that heartbeat timeouts are deterministic."""
        config = EpochConfig(epoch_length=5, heartbeat_timeout=2)
        detector = DeterministicPartitionDetector(seed=12345, config=config)
        
        # Simulate heartbeats
        detector.update_heartbeat("node_001", 1600000000)
        detector.update_heartbeat("node_002", 1600000000)
        detector.update_heartbeat("node_003", 1600000000)
        
        # Advance cycles to trigger timeout
        for cycle in range(1, 8):
            detector.advance_cycle(cycle)
        
        # Check partition events
        partition_events = detector.get_partition_events()
        
        # Run again with same seed
        detector2 = DeterministicPartitionDetector(seed=12345, config=config)
        detector2.update_heartbeat("node_001", 1600000000)
        detector2.update_heartbeat("node_002", 1600000000)
        detector2.update_heartbeat("node_003", 1600000000)
        
        for cycle in range(1, 8):
            detector2.advance_cycle(cycle)
        
        partition_events2 = detector2.get_partition_events()
        
        # Partition events should be identical
        assert partition_events == partition_events2, "Partition events should be deterministic"
        
        print(f"✅ Heartbeat timeout determinism test passed")
        print(f"   Partition events: {partition_events}")
    
    def test_quorum_validation_determinism(self):
        """Test that quorum validation is deterministic."""
        config = EpochConfig(epoch_length=3, quorum_threshold=0.67)
        detector = DeterministicPartitionDetector(seed=12345, config=config)
        
        # Simulate nodes with different heartbeat patterns
        detector.update_heartbeat("node_001", 1600000000)
        detector.update_heartbeat("node_002", 1600000000)
        # node_003 doesn't send heartbeat (partitioned)
        
        # Advance cycles
        for cycle in range(1, 10):
            detector.advance_cycle(cycle)
        
        # Check quorum status
        quorum_status = detector.quorum_status
        
        # Run again with same seed
        detector2 = DeterministicPartitionDetector(seed=12345, config=config)
        detector2.update_heartbeat("node_001", 1600000000)
        detector2.update_heartbeat("node_002", 1600000000)
        
        for cycle in range(1, 10):
            detector2.advance_cycle(cycle)
        
        quorum_status2 = detector2.quorum_status
        
        # Quorum status should be identical
        assert quorum_status == quorum_status2, "Quorum status should be deterministic"
        
        print(f"✅ Quorum validation determinism test passed")
        print(f"   Quorum status: {quorum_status}")
    
    def test_verify_epoch_reproducibility(self):
        """Test the verify_epoch_reproducibility method."""
        config = EpochConfig(epoch_length=3)
        detector = DeterministicPartitionDetector(seed=12345, config=config)
        
        test_cycles = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        
        # Verify reproducibility
        is_reproducible = detector.verify_epoch_reproducibility(test_cycles)
        assert is_reproducible, "Epoch transitions should be reproducible"
        
        print(f"✅ Verify epoch reproducibility test passed")

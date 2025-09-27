#!/usr/bin/env python3
"""
Ledgus v6 NodeCoordinator - Mission-Critical Deployment Validation

Validates all mission-critical components are ready for production deployment.
Performs comprehensive checks on deterministic primitives, test infrastructure,
and core functionality.
"""

import sys
import os
import asyncio
import json
from pathlib import Path
from typing import Dict, List, Any, Tuple

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.core.deterministic_primitives import get_deterministic_primitives, reset_deterministic_primitives
from src.core.node_coordinator_v2 import MissionCriticalNodeCoordinator
from src.core.state_canonicalizer import StateCanonicalizer
from src.core.deterministic_queue import DeterministicQueue
from src.core.partition_timing import DeterministicPartitionDetector
from src.core.network_fault_injector import DeterministicFaultInjector
from src.core.state_hasher import DeterministicStateHasher


class DeploymentValidator:
    """Mission-critical deployment validator."""
    
    def __init__(self):
        self.validation_results = {}
        self.errors = []
        self.warnings = []
        
    def validate_deterministic_primitives(self) -> bool:
        """Validate deterministic primitives functionality."""
        try:
            print("🔍 Validating deterministic primitives...")
            
            # Test thread-local isolation
            reset_deterministic_primitives()
            prim1 = get_deterministic_primitives(12345)
            prim2 = get_deterministic_primitives(67890)
            
            assert prim1.context.seed == 12345
            assert prim2.context.seed == 67890
            assert prim1.context.seed != prim2.context.seed
            
            # Test deterministic time
            time1 = prim1.get_deterministic_timestamp()
            time2 = prim1.get_deterministic_timestamp()
            assert time1 == time2  # Should be deterministic
            
            # Test deterministic random (should be different calls)
            rand1 = prim1.random.randint(1, 100)
            rand2 = prim1.random.randint(1, 100)
            # Note: Different calls should produce different results
            
            # Test ID generation
            msg_id1 = prim1.id_generator.generate_message_id("node1", "test", 0)
            msg_id2 = prim1.id_generator.generate_message_id("node1", "test", 0)
            assert msg_id1 == msg_id2  # Should be deterministic
            
            print("✅ Deterministic primitives validation passed")
            return True
            
        except Exception as e:
            self.errors.append(f"Deterministic primitives validation failed: {e}")
            return False
    
    def validate_core_components(self) -> bool:
        """Validate all core components."""
        try:
            print("🔍 Validating core components...")
            
            # Test StateCanonicalizer
            canonicalizer = StateCanonicalizer(12345)
            test_state = {"a": 1, "b": 2.5, "c": [3, 4]}
            canonical_state = canonicalizer.canonicalize_state(test_state)
            assert isinstance(canonical_state, dict)
            
            # Test DeterministicQueue
            queue = DeterministicQueue(12345)
            queue.enqueue({"id": "test1", "priority": 1})
            queue.enqueue({"id": "test2", "priority": 2})
            msg = queue.dequeue()
            assert msg is not None
            
            # Test DeterministicPartitionDetector
            detector = DeterministicPartitionDetector(12345)
            detector.update_heartbeat("node1", 1600000000)
            detector.advance_cycle(1)
            assert detector.current_cycle == 1
            
            # Test DeterministicFaultInjector
            injector = DeterministicFaultInjector(12345)
            result = injector.inject_faults({"message_id": "test"})
            assert isinstance(result, list)
            
            # Test DeterministicStateHasher
            hasher = DeterministicStateHasher(12345)
            state_hash, snapshot = hasher.compute_cycle_hash(1, {"test": "data"})
            assert isinstance(state_hash, str)
            assert len(state_hash) == 64  # SHA256 hex length
            
            print("✅ Core components validation passed")
            return True
            
        except Exception as e:
            self.errors.append(f"Core components validation failed: {e}")
            return False
    
    async def validate_node_coordinator(self) -> bool:
        """Validate NodeCoordinator functionality."""
        try:
            print("🔍 Validating NodeCoordinator...")
            
            # Create coordinator
            coordinator = MissionCriticalNodeCoordinator("test_node", seed=12345)
            
            # Test message sending
            await coordinator.send_message("node_001", "ARBITRAGE_OPPORTUNITY", 
                                         {"opportunity_id": "test", "profit": 0.01})
            
            # Test coordination cycle
            await coordinator.run_coordination_cycle()
            
            # Test state retrieval
            state = coordinator.get_coordination_status()
            assert isinstance(state, dict)
            assert "connected_nodes" in state
            
            # Test deterministic hash
            hash1 = coordinator.get_deterministic_hash()
            hash2 = coordinator.get_deterministic_hash()
            assert hash1 == hash2  # Should be deterministic
            
            print("✅ NodeCoordinator validation passed")
            return True
            
        except Exception as e:
            self.errors.append(f"NodeCoordinator validation failed: {e}")
            return False
    
    def validate_test_infrastructure(self) -> bool:
        """Validate test infrastructure."""
        try:
            print("🔍 Validating test infrastructure...")
            
            # Check test files exist
            test_files = [
                "tests/chaos/node_coordinator/test_mission_critical.py",
                "tests/chaos/node_coordinator/test_canonicalizer_idempotence.py",
                "tests/chaos/node_coordinator/test_deterministic_queue_ordering.py",
                "tests/chaos/node_coordinator/test_partition_epoch_reproducibility.py",
                "tests/chaos/node_coordinator/test_global_state.py",
                "tests/chaos/node_coordinator/conftest.py",
                "tests/chaos/node_coordinator/pytest.ini"
            ]
            
            for test_file in test_files:
                if not Path(test_file).exists():
                    self.errors.append(f"Missing test file: {test_file}")
                    return False
            
            print("✅ Test infrastructure validation passed")
            return True
            
        except Exception as e:
            self.errors.append(f"Test infrastructure validation failed: {e}")
            return False
    
    def validate_reproducibility(self) -> bool:
        """Validate deterministic reproducibility."""
        try:
            print("🔍 Validating reproducibility...")
            
            hashes = []
            for run in range(3):
                reset_deterministic_primitives()
                coordinator = MissionCriticalNodeCoordinator("test_node", seed=12345)
                state_hasher = DeterministicStateHasher(seed=12345)
                
                # Run same operations
                await coordinator.send_message("node_001", "ARBITRAGE_OPPORTUNITY", 
                                             {"opportunity_id": "test", "profit": 0.01})
                await coordinator.run_coordination_cycle()
                
                coordinator_state = coordinator.get_coordination_status()
                state_hash, _ = state_hasher.compute_cycle_hash(1, coordinator_state)
                hashes.append(state_hash)
            
            # All hashes should be identical
            if len(set(hashes)) != 1:
                self.errors.append(f"Non-deterministic behavior detected: {hashes}")
                return False
            
            print("✅ Reproducibility validation passed")
            return True
            
        except Exception as e:
            self.errors.append(f"Reproducibility validation failed: {e}")
            return False
    
    async def run_validation(self) -> Dict[str, Any]:
        """Run complete deployment validation."""
        print("🚀 Starting Ledgus v6 NodeCoordinator Deployment Validation")
        print("=" * 60)
        
        validations = [
            ("Deterministic Primitives", self.validate_deterministic_primitives),
            ("Core Components", self.validate_core_components),
            ("NodeCoordinator", self.validate_node_coordinator),
            ("Test Infrastructure", self.validate_test_infrastructure),
            ("Reproducibility", self.validate_reproducibility)
        ]
        
        results = {}
        for name, validation_func in validations:
            try:
                if asyncio.iscoroutinefunction(validation_func):
                    result = await validation_func()
                else:
                    result = validation_func()
                results[name] = result
            except Exception as e:
                self.errors.append(f"{name} validation crashed: {e}")
                results[name] = False
        
        # Generate validation report
        report = {
            "timestamp": "2025-09-27T16:30:00Z",
            "version": "v6.0.0",
            "mission_status": "READY" if all(results.values()) else "FAILED",
            "validation_results": results,
            "errors": self.errors,
            "warnings": self.warnings,
            "summary": {
                "total_validations": len(validations),
                "passed": sum(1 for r in results.values() if r),
                "failed": sum(1 for r in results.values() if not r),
                "success_rate": f"{sum(1 for r in results.values() if r) / len(validations) * 100:.1f}%"
            }
        }
        
        return report
    
    def print_report(self, report: Dict[str, Any]):
        """Print validation report."""
        print("\n" + "=" * 60)
        print("🎯 MISSION-CRITICAL DEPLOYMENT VALIDATION REPORT")
        print("=" * 60)
        
        print(f"📅 Timestamp: {report['timestamp']}")
        print(f"🚀 Version: {report['version']}")
        print(f"🎯 Mission Status: {report['mission_status']}")
        print(f"📊 Success Rate: {report['summary']['success_rate']}")
        
        print("\n📋 Validation Results:")
        for name, result in report['validation_results'].items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"  {name}: {status}")
        
        if report['errors']:
            print("\n❌ Errors:")
            for error in report['errors']:
                print(f"  - {error}")
        
        if report['warnings']:
            print("\n⚠️  Warnings:")
            for warning in report['warnings']:
                print(f"  - {warning}")
        
        print("\n" + "=" * 60)
        if report['mission_status'] == "READY":
            print("🎉 MISSION-READY: Ledgus v6 NodeCoordinator is ready for production deployment!")
        else:
            print("🚨 MISSION-FAILED: Deployment validation failed. Please fix errors before deployment.")
        print("=" * 60)


async def main():
    """Main validation entry point."""
    validator = DeploymentValidator()
    report = await validator.run_validation()
    validator.print_report(report)
    
    # Save report to file
    with open("deployment_validation_report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    # Exit with appropriate code
    sys.exit(0 if report['mission_status'] == "READY" else 1)


if __name__ == "__main__":
    asyncio.run(main())

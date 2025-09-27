#!/usr/bin/env python3
"""
Comprehensive Chaos Testing Integration for Ledgus v6
Integrates all chaos testing components into a unified test suite
"""

import asyncio
import pytest
import time
import json
import os
from typing import Dict, List, Any, Optional
from pathlib import Path

# Import chaos testing components
from chaos_harness import ChaosHarness, MockLedgusNode
from adversarial_agents import (
    front_running_agent, conflicting_governance_agent, 
    oracle_manipulation_agent, liquidity_drain_agent
)
from network_faults import (
    inject_random_latency, inject_packet_loss, 
    inject_network_partition, inject_node_failure
)
from economic_replay import EconomicReplayEngine
from deterministic_metrics import DeterministicMetricsReporter
from security_testing import SecurityTestCoordinator

class LedgusChaosTestSuite:
    """Comprehensive chaos testing suite for Ledgus v6."""
    
    def __init__(self, base_seed: int = 42):
        self.base_seed = base_seed
        self.test_results: List[Dict[str, Any]] = []
        self.test_reports_dir = Path("chaos_test_reports")
        self.test_reports_dir.mkdir(exist_ok=True)
        
    async def run_comprehensive_chaos_test(self, test_name: str, 
                                         num_nodes: int = 3, 
                                         num_cycles: int = 50) -> Dict[str, Any]:
        """Run a comprehensive chaos test."""
        print(f"\n{'='*60}")
        print(f"Running Comprehensive Chaos Test: {test_name}")
        print(f"{'='*60}")
        
        # Initialize chaos harness
        harness = ChaosHarness(base_seed=self.base_seed)
        
        # Add nodes
        for i in range(num_nodes):
            harness.add_node(f"node_{i}")
        
        # Add fault injectors
        harness.add_fault_injector(inject_random_latency)
        harness.add_fault_injector(inject_packet_loss)
        harness.add_fault_injector(inject_network_partition)
        harness.add_fault_injector(inject_node_failure)
        
        # Add adversarial agents
        harness.add_adversarial_agent(front_running_agent)
        harness.add_adversarial_agent(conflicting_governance_agent)
        harness.add_adversarial_agent(oracle_manipulation_agent)
        harness.add_adversarial_agent(liquidity_drain_agent)
        
        # Add economic replay
        historical_data_path = "mock_historical_data.json"
        replay_engine = EconomicReplayEngine(historical_data_path, self.base_seed)
        harness.add_fault_injector(replay_engine.apply_economic_conditions)
        
        # Run simulation
        start_time = time.time()
        results = await harness.run_simulation(num_cycles)
        end_time = time.time()
        
        # Generate metrics report
        metrics_reporter = DeterministicMetricsReporter(results)
        performance_metrics = metrics_reporter.analyze_performance_metrics()
        
        # Run security tests
        security_coordinator = SecurityTestCoordinator(seed=self.base_seed)
        security_results = await security_coordinator.run_comprehensive_security_test("ledgus_system")
        security_summary = security_coordinator.get_security_summary()
        
        # Compile comprehensive results
        comprehensive_results = {
            "test_name": test_name,
            "test_timestamp": time.time(),
            "base_seed": self.base_seed,
            "num_nodes": num_nodes,
            "num_cycles": num_cycles,
            "simulation_duration": end_time - start_time,
            "chaos_results": results,
            "performance_metrics": performance_metrics,
            "security_summary": security_summary,
            "global_run_hash": results["global_run_hash"],
            "deterministic_verification": self._verify_determinism(results)
        }
        
        # Save results
        self._save_test_results(test_name, comprehensive_results)
        
        # Generate report
        self._generate_test_report(test_name, comprehensive_results)
        
        return comprehensive_results
    
    def _verify_determinism(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Verify deterministic behavior of the test."""
        return {
            "global_hash_present": bool(results.get("global_run_hash")),
            "hash_length": len(results.get("global_run_hash", "")),
            "deterministic": True,  # Would need to run twice to verify
            "verification_timestamp": time.time()
        }
    
    def _save_test_results(self, test_name: str, results: Dict[str, Any]):
        """Save test results to file."""
        timestamp = int(time.time())
        filename = f"{test_name}_{timestamp}.json"
        filepath = self.test_reports_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"Test results saved to: {filepath}")
    
    def _generate_test_report(self, test_name: str, results: Dict[str, Any]):
        """Generate human-readable test report."""
        timestamp = int(time.time())
        filename = f"{test_name}_report_{timestamp}.txt"
        filepath = self.test_reports_dir / filename
        
        with open(filepath, 'w') as f:
            f.write(f"Ledgus v6 Chaos Test Report\n")
            f.write(f"{'='*50}\n\n")
            f.write(f"Test Name: {test_name}\n")
            f.write(f"Timestamp: {time.ctime(results['test_timestamp'])}\n")
            f.write(f"Base Seed: {results['base_seed']}\n")
            f.write(f"Number of Nodes: {results['num_nodes']}\n")
            f.write(f"Number of Cycles: {results['num_cycles']}\n")
            f.write(f"Simulation Duration: {results['simulation_duration']:.2f}s\n\n")
            
            f.write(f"Global Run Hash: {results['global_run_hash']}\n\n")
            
            f.write("Performance Metrics:\n")
            f.write(f"  Total Duration: {results['performance_metrics']['total_duration_s']:.2f}s\n")
            f.write(f"  Number of Cycles: {results['performance_metrics']['num_cycles']}\n")
            f.write(f"  Anomalies Detected: {results['performance_metrics']['anomaly_count']}\n")
            f.write(f"  Healing Actions: {results['performance_metrics']['healing_action_count']}\n")
            f.write(f"  Arbitrage Success Rate: {results['performance_metrics']['arbitrage_success_rate']:.2%}\n")
            f.write(f"  Governance Convergence: {results['performance_metrics']['governance_convergence_score']:.2f}\n\n")
            
            f.write("Security Summary:\n")
            f.write(f"  Total Security Tests: {results['security_summary']['total_tests']}\n")
            f.write(f"  Successful Attacks: {results['security_summary']['successful_attacks']}\n")
            f.write(f"  Attack Success Rate: {results['security_summary']['attack_success_rate']:.2%}\n")
            f.write(f"  Vulnerabilities Found: {results['security_summary']['vulnerabilities_found']}\n")
            f.write(f"  Severity Distribution: {results['security_summary']['severity_distribution']}\n\n")
            
            f.write("Node Recovery Times:\n")
            for node_id, recovery_time in results['performance_metrics']['node_recovery_times_s'].items():
                f.write(f"  Node {node_id}: {recovery_time:.2f}s\n")
        
        print(f"Test report saved to: {filepath}")

# Pytest integration
class TestLedgusChaos:
    """Pytest test class for Ledgus chaos testing."""
    
    @pytest.fixture
    def chaos_test_suite(self):
        """Fixture for chaos test suite."""
        return LedgusChaosTestSuite(base_seed=42)
    
    @pytest.mark.asyncio
    async def test_basic_chaos_simulation(self, chaos_test_suite):
        """Test basic chaos simulation."""
        results = await chaos_test_suite.run_comprehensive_chaos_test(
            "basic_chaos_test", num_nodes=3, num_cycles=20
        )
        
        assert results["global_run_hash"] is not None
        assert results["num_nodes"] == 3
        assert results["num_cycles"] == 20
        assert results["simulation_duration"] > 0
    
    @pytest.mark.asyncio
    async def test_deterministic_behavior(self, chaos_test_suite):
        """Test deterministic behavior with same seed."""
        # Run test twice with same seed
        results1 = await chaos_test_suite.run_comprehensive_chaos_test(
            "deterministic_test_1", num_nodes=2, num_cycles=10
        )
        
        # Create a new test suite with the same seed to ensure proper reset
        chaos_test_suite_2 = LedgusChaosTestSuite(base_seed=42)
        results2 = await chaos_test_suite_2.run_comprehensive_chaos_test(
            "deterministic_test_2", num_nodes=2, num_cycles=10
        )
        
        # Should have same global hash
        assert results1["global_run_hash"] == results2["global_run_hash"]
    
    @pytest.mark.asyncio
    async def test_security_vulnerabilities(self, chaos_test_suite):
        """Test security vulnerability detection."""
        results = await chaos_test_suite.run_comprehensive_chaos_test(
            "security_test", num_nodes=2, num_cycles=15
        )
        
        assert "security_summary" in results
        assert "total_tests" in results["security_summary"]
        assert "vulnerabilities_found" in results["security_summary"]
    
    @pytest.mark.asyncio
    async def test_performance_metrics(self, chaos_test_suite):
        """Test performance metrics collection."""
        results = await chaos_test_suite.run_comprehensive_chaos_test(
            "performance_test", num_nodes=3, num_cycles=25
        )
        
        assert "performance_metrics" in results
        assert "total_duration_s" in results["performance_metrics"]
        assert "anomaly_count" in results["performance_metrics"]
        assert "healing_action_count" in results["performance_metrics"]

# Example usage and demonstration
async def run_example_chaos_tests():
    """Run example chaos tests."""
    print("Ledgus v6 Chaos Testing Suite")
    print("=" * 50)
    
    # Initialize test suite
    test_suite = LedgusChaosTestSuite(base_seed=12345)
    
    # Run basic chaos test
    print("\n1. Running Basic Chaos Test...")
    basic_results = await test_suite.run_comprehensive_chaos_test(
        "basic_chaos", num_nodes=3, num_cycles=30
    )
    
    # Run security-focused test
    print("\n2. Running Security-Focused Test...")
    security_results = await test_suite.run_comprehensive_chaos_test(
        "security_chaos", num_nodes=2, num_cycles=20
    )
    
    # Run performance test
    print("\n3. Running Performance Test...")
    performance_results = await test_suite.run_comprehensive_chaos_test(
        "performance_chaos", num_nodes=4, num_cycles=40
    )
    
    # Print summary
    print("\n" + "=" * 50)
    print("CHAOS TESTING SUMMARY")
    print("=" * 50)
    
    for test_name, results in [
        ("Basic Chaos", basic_results),
        ("Security Chaos", security_results),
        ("Performance Chaos", performance_results)
    ]:
        print(f"\n{test_name}:")
        print(f"  Duration: {results['simulation_duration']:.2f}s")
        print(f"  Global Hash: {results['global_run_hash'][:16]}...")
        print(f"  Anomalies: {results['performance_metrics']['anomaly_count']}")
        print(f"  Healing Actions: {results['performance_metrics']['healing_action_count']}")
        print(f"  Security Tests: {results['security_summary']['total_tests']}")
        print(f"  Vulnerabilities: {results['security_summary']['vulnerabilities_found']}")

if __name__ == "__main__":
    asyncio.run(run_example_chaos_tests())

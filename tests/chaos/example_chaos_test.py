#!/usr/bin/env python3
"""
Example Chaos Test for Ledgus v6
Demonstrates basic usage of the chaos testing suite
"""

import asyncio
import time
from test_chaos_integration import LedgusChaosTestSuite

async def run_example_chaos_test():
    """Run an example chaos test to demonstrate the suite."""
    
    print("🚀 Ledgus v6 Chaos Testing Suite - Example")
    print("=" * 60)
    
    # Initialize the chaos test suite
    test_suite = LedgusChaosTestSuite(base_seed=42)
    
    print("\n📋 Test Configuration:")
    print(f"  Base Seed: 42")
    print(f"  Number of Nodes: 3")
    print(f"  Number of Cycles: 30")
    print(f"  Test Name: example_chaos_test")
    
    # Run the comprehensive chaos test
    print("\n🔬 Running Comprehensive Chaos Test...")
    start_time = time.time()
    
    results = await test_suite.run_comprehensive_chaos_test(
        "example_chaos_test",
        num_nodes=3,
        num_cycles=30
    )
    
    end_time = time.time()
    
    # Display results
    print("\n📊 Test Results:")
    print("=" * 60)
    print(f"✅ Test Completed Successfully!")
    print(f"⏱️  Total Duration: {results['simulation_duration']:.2f} seconds")
    print(f"🔗 Global Run Hash: {results['global_run_hash']}")
    print(f"🏗️  Number of Nodes: {results['num_nodes']}")
    print(f"🔄 Number of Cycles: {results['num_cycles']}")
    
    # Performance metrics
    perf_metrics = results['performance_metrics']
    print(f"\n📈 Performance Metrics:")
    print(f"  🚨 Anomalies Detected: {perf_metrics['anomaly_count']}")
    print(f"  🔧 Healing Actions: {perf_metrics['healing_action_count']}")
    print(f"  💰 Arbitrage Success Rate: {perf_metrics['arbitrage_success_rate']:.2%}")
    print(f"  🏛️  Governance Convergence: {perf_metrics['governance_convergence_score']:.2f}")
    
    # Security metrics
    security_summary = results['security_summary']
    print(f"\n🔒 Security Summary:")
    print(f"  🧪 Total Security Tests: {security_summary['total_tests']}")
    print(f"  ⚔️  Successful Attacks: {security_summary['successful_attacks']}")
    print(f"  🎯 Attack Success Rate: {security_summary['attack_success_rate']:.2%}")
    print(f"  🚨 Vulnerabilities Found: {security_summary['vulnerabilities_found']}")
    
    # Node recovery times
    recovery_times = perf_metrics['node_recovery_times_s']
    if recovery_times:
        print(f"\n🔄 Node Recovery Times:")
        for node_id, recovery_time in recovery_times.items():
            print(f"  Node {node_id}: {recovery_time:.2f} seconds")
    else:
        print(f"\n🔄 Node Recovery Times: No node failures detected")
    
    # Severity distribution
    severity_dist = security_summary['severity_distribution']
    print(f"\n⚠️  Security Severity Distribution:")
    for severity, count in severity_dist.items():
        print(f"  {severity.upper()}: {count} tests")
    
    # Deterministic verification
    deterministic_verification = results['deterministic_verification']
    print(f"\n🔍 Deterministic Verification:")
    print(f"  Global Hash Present: {deterministic_verification['global_hash_present']}")
    print(f"  Hash Length: {deterministic_verification['hash_length']} characters")
    print(f"  Deterministic: {deterministic_verification['deterministic']}")
    
    print(f"\n📁 Test Reports Generated:")
    print(f"  📄 JSON Results: chaos_test_reports/example_chaos_test_{int(time.time())}.json")
    print(f"  📋 Text Report: chaos_test_reports/example_chaos_test_report_{int(time.time())}.txt")
    
    print(f"\n🎉 Example Chaos Test Completed Successfully!")
    print(f"⏱️  Total Time: {end_time - start_time:.2f} seconds")
    
    return results

async def run_deterministic_verification():
    """Run deterministic verification test."""
    
    print("\n🔍 Running Deterministic Verification Test...")
    print("=" * 60)
    
    # Run test twice with same seed
    test_suite1 = LedgusChaosTestSuite(base_seed=12345)
    test_suite2 = LedgusChaosTestSuite(base_seed=12345)
    
    print("🔄 Running first test with seed 12345...")
    results1 = await test_suite1.run_comprehensive_chaos_test(
        "deterministic_test_1", num_nodes=2, num_cycles=15
    )
    
    print("🔄 Running second test with same seed 12345...")
    results2 = await test_suite2.run_comprehensive_chaos_test(
        "deterministic_test_2", num_nodes=2, num_cycles=15
    )
    
    # Verify deterministic behavior
    hash1 = results1['global_run_hash']
    hash2 = results2['global_run_hash']
    
    print(f"\n📊 Deterministic Verification Results:")
    print(f"  First Run Hash:  {hash1}")
    print(f"  Second Run Hash: {hash2}")
    print(f"  Hashes Match: {hash1 == hash2}")
    
    if hash1 == hash2:
        print("  ✅ Deterministic behavior verified!")
    else:
        print("  ❌ Non-deterministic behavior detected!")
    
    return hash1 == hash2

async def run_security_focused_test():
    """Run security-focused chaos test."""
    
    print("\n🔒 Running Security-Focused Chaos Test...")
    print("=" * 60)
    
    test_suite = LedgusChaosTestSuite(base_seed=789)
    
    results = await test_suite.run_comprehensive_chaos_test(
        "security_focused_test",
        num_nodes=2,
        num_cycles=25
    )
    
    security_summary = results['security_summary']
    
    print(f"🔒 Security Test Results:")
    print(f"  🧪 Total Tests: {security_summary['total_tests']}")
    print(f"  ⚔️  Successful Attacks: {security_summary['successful_attacks']}")
    print(f"  🎯 Attack Success Rate: {security_summary['attack_success_rate']:.2%}")
    print(f"  🚨 Vulnerabilities: {security_summary['vulnerabilities_found']}")
    
    # Show vulnerability details
    vulnerabilities = security_summary.get('vulnerabilities', [])
    if vulnerabilities:
        print(f"\n🚨 Discovered Vulnerabilities:")
        for i, vuln in enumerate(vulnerabilities, 1):
            print(f"  {i}. {vuln.get('description', 'Unknown vulnerability')}")
            print(f"     Severity: {vuln.get('severity', 'Unknown')}")
            print(f"     Type: {vuln.get('test_type', 'Unknown')}")
    else:
        print(f"\n✅ No vulnerabilities discovered")
    
    return results

async def main():
    """Main function to run all example tests."""
    
    print("🎯 Ledgus v6 Chaos Testing Suite - Examples")
    print("=" * 80)
    
    try:
        # Run basic example
        await run_example_chaos_test()
        
        # Run deterministic verification
        deterministic_verified = await run_deterministic_verification()
        
        # Run security-focused test
        await run_security_focused_test()
        
        print(f"\n🎉 All Example Tests Completed Successfully!")
        print(f"📁 Check the 'chaos_test_reports' directory for detailed reports")
        
    except Exception as e:
        print(f"\n❌ Error running example tests: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())

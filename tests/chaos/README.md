# Ledgus v6 Chaos Testing & Validation Suite

A comprehensive adversarial testing and validation framework for Ledgus v6, designed to deterministically prove system resilience, stability, and correctness under extreme, randomized, and adversarial conditions.

## Core Objectives

1. **Deterministic Validation Harness** - Centralized testing harness for isolated Ledgus nodes
2. **Chaos Engineering Framework** - Controlled chaos injection during runtime
3. **Adversarial Agent Simulation** - RL-based and scripted malicious agents
4. **Economic Scenario Replay** - Historical market data replay during extreme events
5. **Deterministic Metrics & Reporting** - Comprehensive performance and security metrics
6. **Security & Fault Injection Testing** - Penetration testing and vulnerability assessment

## Architecture

```
tests/chaos/
├── chaos_harness.py          # Core chaos testing harness
├── adversarial_agents.py     # Malicious agents & strategies
├── network_faults.py         # Network partition & fault simulators
├── economic_replay.py        # Historical scenario replay engine
├── deterministic_metrics.py  # Metrics collection & reporting
├── security_testing.py       # Security & fault injection testing
├── test_chaos_integration.py # Comprehensive test integration
├── pytest.ini              # Pytest configuration
├── requirements.txt         # Dependencies
└── README.md               # This file
```

## Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Run basic chaos test
python test_chaos_integration.py

# Run full test suite
pytest -v
```

### Basic Usage

```python
import asyncio
from test_chaos_integration import LedgusChaosTestSuite

async def main():
    # Initialize test suite
    test_suite = LedgusChaosTestSuite(base_seed=42)
    
    # Run comprehensive chaos test
    results = await test_suite.run_comprehensive_chaos_test(
        "my_chaos_test", 
        num_nodes=3, 
        num_cycles=50
    )
    
    print(f"Global Run Hash: {results['global_run_hash']}")
    print(f"Anomalies Detected: {results['performance_metrics']['anomaly_count']}")

asyncio.run(main())
```

##   Components

### Chaos Harness (`chaos_harness.py`)

The core testing harness that orchestrates chaos testing:

- **MockLedgusNode**: Simulates Ledgus nodes with deterministic behavior
- **ChaosHarness**: Coordinates fault injection, adversarial agents, and node execution
- **Deterministic Seeding**: Ensures reproducible results with same seed

```python
from chaos_harness import ChaosHarness

harness = ChaosHarness(base_seed=12345)
harness.add_node("node_A")
harness.add_node("node_B")

# Add fault injectors and adversarial agents
harness.add_fault_injector(inject_network_latency)
harness.add_adversarial_agent(front_running_agent)

# Run simulation
results = await harness.run_simulation(num_cycles=100)
```

### Adversarial Agents (`adversarial_agents.py`)

Simulates malicious behavior:

- **Front-running Agent**: Attempts to front-run Ledgus swaps
- **Conflicting Governance Agent**: Submits malicious governance proposals
- **Oracle Manipulation Agent**: Attacks pricing oracles
- **Liquidity Drain Agent**: Rapidly drains liquidity pools

```python
from adversarial_agents import front_running_agent, oracle_manipulation_agent

# Add agents to harness
harness.add_adversarial_agent(front_running_agent)
harness.add_adversarial_agent(oracle_manipulation_agent)
```

### Network Faults (`network_faults.py`)

Simulates network-level failures:

- **Latency Injection**: Random network latency
- **Packet Loss**: Simulated packet drops
- **Network Partitioning**: Node isolation
- **Node Failures**: Sudden node unavailability

```python
from network_faults import inject_network_partition, inject_node_failure

# Add fault injectors
harness.add_fault_injector(inject_network_partition)
harness.add_fault_injector(inject_node_failure)
```

### Economic Replay (`economic_replay.py`)

Replays historical market conditions:

- **Historical Data Loading**: Loads market data from JSON files
- **Price Feed Simulation**: Applies historical prices to nodes
- **Event Injection**: Simulates flash crashes, depegging events
- **Liquidity Changes**: Historical liquidity fluctuations

```python
from economic_replay import EconomicReplayEngine

replay_engine = EconomicReplayEngine("historical_data.json", base_seed=42)
harness.add_fault_injector(replay_engine.apply_economic_conditions)
```

### Security Testing (`security_testing.py`)

Comprehensive security assessment:

- **Cryptographic Attacks**: Signature forgery, key recovery
- **Oracle Attacks**: Price manipulation, data poisoning
- **Governance Attacks**: Takeover attempts, malicious proposals
- **Protocol Exploits**: Reentrancy, flash loan attacks

```python
from security_testing import SecurityTestCoordinator

security_coordinator = SecurityTestCoordinator(seed=42)
security_results = await security_coordinator.run_comprehensive_security_test("ledgus_system")
```

### Deterministic Metrics (`deterministic_metrics.py`)

Performance and security metrics:

- **Performance Metrics**: Latency, recovery time, arbitrage success
- **Security Metrics**: Vulnerability counts, attack success rates
- **Deterministic Hashing**: Verifiable test reproducibility
- **Report Generation**: Human-readable and JSON reports

```python
from deterministic_metrics import DeterministicMetricsReporter

reporter = DeterministicMetricsReporter(results)
metrics = reporter.analyze_performance_metrics()
report = reporter.generate_report()
```

##   Test Scenarios

### Basic Chaos Test

```python
# 3 Ledgus nodes, cross-chain arbitrage during liquidity collapse
results = await test_suite.run_comprehensive_chaos_test(
    "basic_chaos", num_nodes=3, num_cycles=50
)
```

### Security-Focused Test

```python
# Focus on security vulnerabilities and attack resistance
results = await test_suite.run_comprehensive_chaos_test(
    "security_chaos", num_nodes=2, num_cycles=30
)
```

### Performance Test

```python
# Stress test with multiple nodes and extended cycles
results = await test_suite.run_comprehensive_chaos_test(
    "performance_chaos", num_nodes=4, num_cycles=100
)
```

##   Metrics & Reporting

### Performance Metrics

- **Total Duration**: Simulation runtime
- **Anomaly Count**: Detected anomalies and events
- **Healing Actions**: Self-healing mechanisms triggered
- **Arbitrage Success Rate**: Successful arbitrage operations
- **Governance Convergence**: Governance decision consistency

### Security Metrics

- **Total Security Tests**: Number of security tests executed
- **Successful Attacks**: Attacks that succeeded
- **Vulnerabilities Found**: Discovered security vulnerabilities
- **Severity Distribution**: Vulnerability severity breakdown

### Deterministic Verification

- **Global Run Hash**: Deterministic hash of entire test run
- **State Hashes**: Individual node state verification
- **Reproducibility**: Same seed = same results

##   Security Features

### Cryptographic Security

- **Signature Verification**: Tests signature validation mechanisms
- **Key Recovery Resistance**: Attempts to recover private keys
- **Encryption Strength**: Tests cryptographic implementations

### Protocol Security

- **Reentrancy Protection**: Tests reentrancy attack resistance
- **Flash Loan Attacks**: Simulates flash loan exploitation
- **MEV Protection**: Tests MEV attack resistance

### Governance Security

- **Takeover Resistance**: Tests governance takeover attempts
- **Malicious Proposals**: Tests proposal validation
- **Voting Manipulation**: Tests voting mechanism security

##   Advanced Features

### Reinforcement Learning Agents

```python
# RL-based adversarial agents that adapt during chaos runs
from adversarial_agents import RLAdversarialAgent

rl_agent = RLAdversarialAgent(learning_rate=0.001)
harness.add_adversarial_agent(rl_agent)
```

### Kubernetes Integration

```python
# Cluster-scale chaos testing
from kubernetes_chaos import KubernetesChaosOperator

k8s_operator = KubernetesChaosOperator()
await k8s_operator.run_cluster_chaos_test()
```

### Custom Test Scenarios

```python
# Define custom chaos scenarios
async def custom_chaos_scenario(nodes, cycle_id):
    # Custom chaos logic
    pass

harness.add_fault_injector(custom_chaos_scenario)
```

##   Monitoring & Dashboards

### Real-time Monitoring

- **Live Metrics**: Real-time performance and security metrics
- **Anomaly Detection**: Automatic anomaly detection and alerting
- **Recovery Tracking**: Self-healing mechanism monitoring

### Historical Analysis

- **Trend Analysis**: Long-term performance trends
- **Vulnerability Tracking**: Security vulnerability evolution
- **Recovery Patterns**: Self-healing pattern analysis

##    Development

### Adding New Chaos Types

```python
# Create custom fault injector
async def custom_fault_injector(nodes, cycle_id):
    # Implement custom fault logic
    pass

harness.add_fault_injector(custom_fault_injector)
```

### Adding New Adversarial Agents

```python
# Create custom adversarial agent
async def custom_adversarial_agent(nodes, cycle_id):
    # Implement custom attack logic
    pass

harness.add_adversarial_agent(custom_adversarial_agent)
```

### Custom Metrics

```python
# Add custom metrics
class CustomMetricsReporter(DeterministicMetricsReporter):
    def analyze_custom_metrics(self):
        # Implement custom metric analysis
        pass
```

##   Testing

### Running Tests

```bash
# Run all tests
pytest

# Run specific test categories
pytest -m chaos
pytest -m security
pytest -m performance

# Run with verbose output
pytest -v --tb=short
```

### Test Categories

- **Chaos Tests**: Basic chaos engineering tests
- **Security Tests**: Security vulnerability tests
- **Performance Tests**: Performance and stress tests
- **Integration Tests**: End-to-end integration tests

## 📚 Examples

### Example 1: Basic Chaos Test

```python
import asyncio
from test_chaos_integration import LedgusChaosTestSuite

async def basic_chaos_example():
    test_suite = LedgusChaosTestSuite(base_seed=42)
    
    results = await test_suite.run_comprehensive_chaos_test(
        "basic_chaos", num_nodes=3, num_cycles=50
    )
    
    print(f"Test completed in {results['simulation_duration']:.2f}s")
    print(f"Global hash: {results['global_run_hash']}")

asyncio.run(basic_chaos_example())
```

### Example 2: Security Testing

```python
import asyncio
from security_testing import SecurityTestCoordinator

async def security_test_example():
    coordinator = SecurityTestCoordinator(seed=42)
    
    results = await coordinator.run_comprehensive_security_test("ledgus_system")
    summary = coordinator.get_security_summary()
    
    print(f"Security tests: {summary['total_tests']}")
    print(f"Vulnerabilities: {summary['vulnerabilities_found']}")

asyncio.run(security_test_example())
```

### Example 3: Custom Chaos Scenario

```python
import asyncio
from chaos_harness import ChaosHarness

async def custom_chaos_example():
    harness = ChaosHarness(base_seed=12345)
    harness.add_node("node_A")
    harness.add_node("node_B")
    
    # Custom chaos scenario
    async def custom_chaos(nodes, cycle_id):
        if cycle_id == 10:
            # Inject custom chaos at cycle 10
            for node in nodes.values():
                node.state["custom_chaos"] = True
    
    harness.add_fault_injector(custom_chaos)
    results = await harness.run_simulation(num_cycles=20)
    
    print(f"Custom chaos test completed: {results['global_run_hash']}")

asyncio.run(custom_chaos_example())
```

##   Configuration

### Environment Variables

```bash
# Set base seed for deterministic testing
export CHAOS_BASE_SEED=42

# Set number of nodes
export CHAOS_NUM_NODES=3

# Set number of cycles
export CHAOS_NUM_CYCLES=50
```

### Configuration Files

```python
# chaos_config.json
{
    "base_seed": 42,
    "num_nodes": 3,
    "num_cycles": 50,
    "fault_injectors": ["network_latency", "packet_loss"],
    "adversarial_agents": ["front_running", "oracle_manipulation"],
    "security_tests": ["signature_forgery", "oracle_poisoning"]
}
```

##   Contributing

### Adding New Components

1. Create new module in `tests/chaos/`
2. Implement required interfaces
3. Add to integration tests
4. Update documentation

### Testing New Components

1. Write unit tests
2. Add integration tests
3. Verify deterministic behavior
4. Update performance benchmarks

##   Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
2. **Determinism Issues**: Check seed consistency
3. **Performance Issues**: Adjust cycle count and node count
4. **Security Test Failures**: Review test configuration

### Debug Mode

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Run with debug output
pytest -v --tb=long
```

##   License

This chaos testing suite is part of the Ledgus v6 project and follows the same licensing terms.

##   Support

For issues and questions:

1. Check the troubleshooting section
2. Review example code
3. Open an issue on the project repository
4. Contact the development team

---

**Note**: This chaos testing suite is designed for testing and validation purposes. Do not use in mission-critical environments without proper safeguards and monitoring.

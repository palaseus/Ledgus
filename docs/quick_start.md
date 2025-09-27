# Ledgus Quick Start Guide

## Overview

This guide will help you get the Ledgus zero-API cross-chain OS prototype running quickly. The system consists of three main modules: consensus ingestor, state mirror, and swap simulator.

## Prerequisites

- Python 3.8+
- Rust 1.70+
- Go 1.21+
- Node.js 16+ (for WASM compilation)
- Git

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/ledgus/ledgus.git
cd ledgus
```

### 2. Install Dependencies

```bash
# Install Python dependencies
cd consensus_ingestor
pip install -r requirements.txt

# Install Rust dependencies
cd ../state_mirror
cargo build

# Install Go dependencies
cd ../swap_simulator
go mod tidy

# Install test dependencies
cd ..
pip install -r test_requirements.txt
```

### 3. Build WASM Module

```bash
cd state_mirror/wasm
cargo build --target wasm32-unknown-unknown --release
```

## Running the System

### Option 1: Using Make (Recommended)

```bash
# Install all dependencies and run tests
make install

# Run all tests with coverage
make test

# Start all services
make run-all

# Generate test report
make test-report
```

### Option 2: Manual Startup

#### 1. Start Consensus Ingestor

```bash
cd consensus_ingestor
python main.py --mode continuous --chains ethereum solana polygon
```

#### 2. Start State Mirror

```bash
cd state_mirror
cargo run
```

#### 3. Start Swap Simulator

```bash
cd swap_simulator
go run main.go
```

## Quick Test

### 1. Run Test Scenario

```bash
# Test consensus ingestor
cd consensus_ingestor
python main.py --mode test

# Test state mirror
cd ../state_mirror
cargo test

# Test swap simulator
cd ../swap_simulator
go test -v
```

### 2. Run Integration Tests

```bash
# Run all integration tests
python -m pytest integration_tests/ -v
```

### 3. Generate Test Report

```bash
python generate_test_report.py
```

## Example Usage

### Python Query Interface

```python
from cursor_query import LedgusQuery

# Initialize query interface
query = LedgusQuery()

# Get token balance
balance = query.get_balance("0x123...", "USDC", "ethereum_goerli")
print(f"USDC Balance: {balance}")

# Simulate cross-chain swap
swap_result = query.simulate_swap(
    from_token="USDC",
    from_chain="ethereum_goerli", 
    to_token="SOL",
    to_chain="solana_devnet",
    amount=10000000  # 10 USDC
)

print(f"Swap Feasible: {swap_result.feasible}")
print(f"Output Amount: {swap_result.best_path.output_amount}")
print(f"Success Rate: {swap_result.best_path.success_rate}")
```

### HTTP API Usage

```bash
# Simulate a swap
curl -X POST http://localhost:8080/simulate \
  -H "Content-Type: application/json" \
  -d '{
    "from_token": "USDC",
    "from_chain": "ethereum_goerli",
    "to_token": "SOL", 
    "to_chain": "solana_devnet",
    "amount": "10000000",
    "slippage_tolerance": "0.01"
  }'

# Get available tokens
curl http://localhost:8080/tokens
```

## Configuration

### Environment Variables

```bash
# Consensus Ingestor
export ETHEREUM_RPC_URL="https://goerli.infura.io/v3/YOUR_PROJECT_ID"
export SOLANA_RPC_URL="https://api.devnet.solana.com"
export POLYGON_RPC_URL="https://polygon-mumbai.g.alchemy.com/v2/YOUR_API_KEY"

# State Mirror
export STATE_MIRROR_PORT=8001
export WASM_MEMORY_LIMIT=1024

# Swap Simulator
export SWAP_SIMULATOR_PORT=8080
export DATABASE_PATH="./swap_simulator.db"
```

### Configuration Files

#### consensus_ingestor/config.json
```json
{
  "chains": {
    "ethereum": {
      "rpc_url": "https://goerli.infura.io/v3/YOUR_PROJECT_ID",
      "chain_id": "ethereum_goerli"
    },
    "solana": {
      "rpc_url": "https://api.devnet.solana.com",
      "chain_id": "solana_devnet"
    }
  },
  "ingestion": {
    "block_count": 5,
    "interval_seconds": 30
  }
}
```

#### state_mirror/config.toml
```toml
[wasm]
memory_limit = 1024
timeout_seconds = 30

[chains]
ethereum_goerli = { enabled = true, priority = 1 }
solana_devnet = { enabled = true, priority = 2 }
polygon_mumbai = { enabled = true, priority = 3 }
```

## Troubleshooting

### Common Issues

#### 1. Port Conflicts
```bash
# Check if ports are in use
netstat -tulpn | grep :8080
netstat -tulpn | grep :8001

# Kill processes using ports
sudo kill -9 $(lsof -t -i:8080)
sudo kill -9 $(lsof -t -i:8001)
```

#### 2. RPC Connection Issues
```bash
# Test RPC connections
curl -X POST https://goerli.infura.io/v3/YOUR_PROJECT_ID \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}'
```

#### 3. WASM Compilation Issues
```bash
# Install WASM target
rustup target add wasm32-unknown-unknown

# Install wasm-pack
curl https://rustwasm.github.io/wasm-pack/installer/init.sh -sSf | sh
```

#### 4. Database Issues
```bash
# Clean up databases
rm -rf consensus_ingestor/*.db
rm -rf state_mirror/*.db
rm -rf swap_simulator/*.db
```

### Logs and Debugging

#### Enable Debug Logging
```bash
# Python modules
export PYTHONPATH=.
export LOG_LEVEL=DEBUG

# Rust modules
export RUST_LOG=debug

# Go modules
export GOLOG_LEVEL=debug
```

#### View Logs
```bash
# Consensus ingestor logs
tail -f consensus_ingestor/consensus_ingestor.log

# State mirror logs
journalctl -u state-mirror -f

# Swap simulator logs
tail -f swap_simulator/swap_simulator.log
```

## Performance Tuning

### Consensus Ingestor
```python
# Increase block processing batch size
BLOCK_BATCH_SIZE = 100

# Adjust ingestion interval
INGESTION_INTERVAL = 10  # seconds
```

### State Mirror
```rust
// Increase WASM memory limit
WASM_MEMORY_LIMIT = 2048  // MB

// Enable parallel processing
PARALLEL_CHAINS = true
```

### Swap Simulator
```go
// Increase concurrent simulations
MAX_CONCURRENT_SIMULATIONS = 100

// Adjust path finding timeout
PATH_FINDING_TIMEOUT = 5  // seconds
```

## Monitoring

### Health Checks
```bash
# Check service health
curl http://localhost:8000/health  # Consensus ingestor
curl http://localhost:8001/health  # State mirror
curl http://localhost:8080/health  # Swap simulator
```

### Metrics
```bash
# Get system metrics
curl http://localhost:8080/metrics

# Get chain statistics
curl http://localhost:8001/stats/ethereum_goerli
```

## Next Steps

1. **Explore the API**: Check out the [API Reference](api_reference.md)
2. **Understand Architecture**: Read the [Architecture Documentation](architecture.md)
3. **Run Tests**: Execute the comprehensive test suite
4. **Extend Functionality**: Add support for new chains or features
5. **Deploy**: Set up mission-critical deployment

## Support

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/ledgus/ledgus/issues)
- **Discussions**: [GitHub Discussions](https://github.com/ledgus/ledgus/discussions)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

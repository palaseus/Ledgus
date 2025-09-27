# Ledgus API Reference

## Overview

This document provides comprehensive API reference for all Ledgus modules, including consensus ingestor, state mirror, and swap simulator.

## Consensus Ingestor API

### Python Classes

#### `ConsensusIngestor`

Main orchestrator for multi-chain consensus ingestion.

```python
class ConsensusIngestor:
    def __init__(self)
    async def ingest_chain_state(chain_type: ChainType, block_count: int = 5) -> ChainState
    def validate_consensus(chain_type: ChainType) -> bool
    async def get_universal_tokens() -> List[UniversalToken]
```

**Methods**:

- `ingest_chain_state(chain_type, block_count)`: Ingest state from specified chain
- `validate_consensus(chain_type)`: Validate consensus integrity
- `get_universal_tokens()`: Get universal token representation

#### `EthereumParser`

Ethereum blockchain parser.

```python
class EthereumParser:
    def __init__(self, rpc_url: str = "https://goerli.infura.io/v3/YOUR_PROJECT_ID")
    async def get_latest_blocks(count: int = 5) -> List[BlockHeader]
    async def parse_transactions(block_number: int) -> List[Transaction]
    def validate_merkle_proof(block_hash: str, merkle_proof: List[str]) -> bool
```

#### `SolanaParser`

Solana blockchain parser.

```python
class SolanaParser:
    def __init__(self, rpc_url: str = "https://api.devnet.solana.com")
    async def get_latest_blocks(count: int = 5) -> List[BlockHeader]
    async def parse_transactions(slot: int) -> List[Transaction]
```

#### `PolygonParser`

Polygon blockchain parser.

```python
class PolygonParser:
    def __init__(self, rpc_url: str = "https://polygon-mumbai.g.alchemy.com/v2/YOUR_API_KEY")
    async def get_latest_blocks(count: int = 5) -> List[BlockHeader]
    async def parse_transactions(block_number: int) -> List[Transaction]
```

### Data Structures

#### `UniversalToken`

```python
@dataclass
class UniversalToken:
    chain_id: str
    token_symbol: str
    token_address: str
    decimals: int
    total_supply: int
    owner_ledger: Dict[str, int]
    contract_state: Dict[str, Any]
```

#### `BlockHeader`

```python
@dataclass
class BlockHeader:
    chain_id: str
    block_number: int
    block_hash: str
    parent_hash: str
    timestamp: int
    merkle_root: str
    validator: str
    difficulty: Optional[int] = None
    nonce: Optional[str] = None
```

#### `Transaction`

```python
@dataclass
class Transaction:
    tx_hash: str
    from_address: str
    to_address: str
    value: int
    gas_used: int
    gas_price: int
    nonce: int
    block_number: int
    status: str
    logs: List[Dict[str, Any]]
    token_transfers: List[Dict[str, Any]]
```

#### `ChainState`

```python
@dataclass
class ChainState:
    chain_id: str
    latest_block: BlockHeader
    token_balances: Dict[str, Dict[str, int]]
    contract_states: Dict[str, Dict[str, Any]]
    merkle_proofs: List[Dict[str, Any]]
```

## State Mirror API

### Rust Structs

#### `UniversalToken`

```rust
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct UniversalToken {
    pub id: String,
    pub chain_id: String,
    pub token_symbol: String,
    pub token_address: String,
    pub decimals: u8,
    pub total_supply: u128,
    pub owner_ledger: HashMap<String, u128>,
    pub contract_state: HashMap<String, serde_json::Value>,
    pub created_at: u64,
    pub updated_at: u64,
}
```

#### `StateMirrorWasm`

WASM runtime for state mirroring.

```rust
pub struct StateMirrorWasm {
    // Private fields
}

impl StateMirrorWasm {
    pub fn new() -> Result<Self>
    pub fn initialize(&mut self, initial_tokens: Vec<UniversalToken>) -> Result<()>
    pub fn add_token(&mut self, token: UniversalToken) -> Result<QueryResult<()>>
    pub fn update_balance(&mut self, address: String, token_id: String, balance: u128) -> Result<QueryResult<()>>
    pub fn get_balance(&mut self, address: String, token_id: String) -> Result<QueryResult<u128>>
    pub fn get_chain_tokens(&mut self, chain_id: String) -> Result<QueryResult<Vec<UniversalToken>>>
    pub fn create_snapshot(&mut self, chain_id: String) -> Result<QueryResult<ChainStateSnapshot>>
}
```

#### `StateMirrorManager`

Manages multiple WASM instances.

```rust
pub struct StateMirrorManager {
    instances: HashMap<String, StateMirrorWasm>,
}

impl StateMirrorManager {
    pub fn new() -> Self
    pub fn add_chain(&mut self, chain_id: String) -> Result<()>
    pub fn get_instance(&mut self, chain_id: &str) -> Result<&mut StateMirrorWasm>
    pub fn process_chain_state(&mut self, chain_id: String, tokens: Vec<UniversalToken>) -> Result<()>
    pub fn query_balance(&mut self, address: String, token_symbol: String) -> Result<Vec<QueryResult<u128>>>
    pub fn create_all_snapshots(&mut self) -> Result<HashMap<String, ChainStateSnapshot>>
}
```

#### `QueryResult<T>`

Generic query result wrapper.

```rust
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct QueryResult<T> {
    pub success: bool,
    pub data: Option<T>,
    pub error: Option<String>,
    pub execution_time_ms: u64,
}
```

#### `ChainStateSnapshot`

```rust
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ChainStateSnapshot {
    pub chain_id: String,
    pub block_number: u64,
    pub block_hash: String,
    pub timestamp: u64,
    pub tokens: Vec<UniversalToken>,
    pub balances: Vec<TokenBalance>,
}
```

### WASM Interface

#### JavaScript/TypeScript Interface

```typescript
interface StateMirrorWasm {
    initialize(tokensJson: string): Promise<void>;
    addToken(tokenJson: string): Promise<void>;
    updateBalance(address: string, tokenId: string, balance: number): Promise<void>;
    getBalance(address: string, tokenId: string): Promise<number>;
    getChainTokens(chainId: string): Promise<string>;
    getTokenBySymbol(symbol: string, chainId: string): Promise<string>;
    getAddressBalances(address: string): Promise<string>;
    createSnapshot(chainId: string): Promise<string>;
    getStats(): Promise<string>;
}
```

## Swap Simulator API

### Go Types

#### `SwapSimulator`

Main swap simulation engine.

```go
type SwapSimulator struct {
    tokens    map[string]*UniversalToken
    paths     map[string][]SwapPath
    db        *leveldb.DB
    exchanges map[string]Exchange
}

func NewSwapSimulator() (*SwapSimulator, error)
func (s *SwapSimulator) AddToken(token *UniversalToken) error
func (s *SwapSimulator) LoadTokensFromStateMirror(tokens []*UniversalToken) error
func (s *SwapSimulator) FindSwapPaths(request SwapRequest) ([]SwapPath, error)
func (s *SwapSimulator) SimulateSwap(request SwapRequest) (*SwapSimulation, error)
```

#### `SwapRequest`

```go
type SwapRequest struct {
    FromToken        string          `json:"from_token"`
    FromChain        string          `json:"from_chain"`
    ToToken          string          `json:"to_token"`
    ToChain          string          `json:"to_chain"`
    Amount           *big.Int        `json:"amount"`
    SlippageTolerance decimal.Decimal `json:"slippage_tolerance"`
    MaxFee           *big.Int        `json:"max_fee"`
    UserAddress      string          `json:"user_address"`
}
```

#### `SwapPath`

```go
type SwapPath struct {
    Steps       []SwapStep       `json:"steps"`
    TotalFee    *big.Int         `json:"total_fee"`
    OutputAmount *big.Int        `json:"output_amount"`
    Slippage    decimal.Decimal  `json:"slippage"`
    SuccessRate decimal.Decimal  `json:"success_rate"`
}
```

#### `SwapStep`

```go
type SwapStep struct {
    FromToken   string    `json:"from_token"`
    ToToken     string    `json:"to_token"`
    Chain       string    `json:"chain"`
    ExchangeRate decimal.Decimal `json:"exchange_rate"`
    Fee         *big.Int  `json:"fee"`
    Liquidity   *big.Int  `json:"liquidity"`
}
```

#### `SwapSimulation`

```go
type SwapSimulation struct {
    Request           SwapRequest   `json:"request"`
    BestPath          SwapPath      `json:"best_path"`
    AlternativePaths  []SwapPath    `json:"alternative_paths"`
    Feasible          bool          `json:"feasible"`
    EstimatedTime     int64         `json:"estimated_time_seconds"`
    RiskScore         decimal.Decimal `json:"risk_score"`
    GasEstimate       *big.Int      `json:"gas_estimate"`
    SuccessProbability decimal.Decimal `json:"success_probability"`
}
```

### Exchange Interface

```go
type Exchange interface {
    GetRate(fromToken, toToken string, amount *big.Int) (decimal.Decimal, error)
    GetLiquidity(token string) (*big.Int, error)
    GetFee(token string) (*big.Int, error)
    GetName() string
}
```

### HTTP API Endpoints

#### POST /simulate

Simulate a cross-chain swap.

**Request Body**:
```json
{
    "from_token": "USDC",
    "from_chain": "ethereum_goerli",
    "to_token": "SOL",
    "to_chain": "solana_devnet",
    "amount": "10000000",
    "slippage_tolerance": "0.01",
    "max_fee": "1000000",
    "user_address": "0x1234567890123456789012345678901234567890"
}
```

**Response**:
```json
{
    "request": { ... },
    "best_path": { ... },
    "alternative_paths": [ ... ],
    "feasible": true,
    "estimated_time_seconds": 45,
    "risk_score": "0.15",
    "gas_estimate": "150000",
    "success_probability": "0.92"
}
```

#### GET /tokens

Get all available tokens.

**Response**:
```json
[
    {
        "id": "eth_usdc_001",
        "chain_id": "ethereum_goerli",
        "token_symbol": "USDC",
        "token_address": "0xA0b86a33E6441b8c4C8C0d4CeB0aA1C2F4F4F4F4",
        "decimals": 6,
        "total_supply": "1000000000000",
        "owner_ledger": { ... },
        "contract_state": { ... },
        "created_at": 1640995200,
        "updated_at": 1640995200
    }
]
```

## Cursor Query Layer API

### Python Interface

#### `LedgusQuery`

Main query interface for unified state access.

```python
class LedgusQuery:
    def __init__(self)
    def get_balance(self, address: str, token_symbol: str, chain_id: str) -> int
    def get_token_info(self, token_symbol: str, chain_id: str) -> UniversalToken
    def get_chain_state(self, chain_id: str) -> ChainState
    def simulate_swap(self, from_token: str, from_chain: str, to_token: str, to_chain: str, amount: int) -> SwapSimulation
    def get_available_tokens(self, chain_id: str) -> List[UniversalToken]
    def get_swap_paths(self, from_token: str, from_chain: str, to_token: str, to_chain: str) -> List[SwapPath]
```

### Example Usage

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
print(f"Risk Score: {swap_result.risk_score}")
```

## Error Handling

### Common Error Types

#### `ConsensusError`
```python
class ConsensusError(Exception):
    """Error in consensus validation"""
    pass
```

#### `StateMirrorError`
```rust
#[derive(Debug, thiserror::Error)]
pub enum StateMirrorError {
    #[error("WASM runtime error: {0}")]
    WasmRuntime(String),
    #[error("Memory allocation error: {0}")]
    MemoryAllocation(String),
    #[error("Query execution error: {0}")]
    QueryExecution(String),
}
```

#### `SwapSimulationError`
```go
type SwapSimulationError struct {
    Type    string `json:"type"`
    Message string `json:"message"`
    Code    int    `json:"code"`
}

func (e *SwapSimulationError) Error() string {
    return fmt.Sprintf("[%s] %s (code: %d)", e.Type, e.Message, e.Code)
}
```

### Error Response Format

```json
{
    "error": {
        "type": "ValidationError",
        "message": "Invalid token symbol",
        "code": 400,
        "details": {
            "field": "from_token",
            "value": "INVALID",
            "expected": "Valid token symbol"
        }
    }
}
```

## Rate Limiting

### Limits

- **Consensus Ingestor**: 100 requests/minute per chain
- **State Mirror**: 1000 queries/minute per instance
- **Swap Simulator**: 100 simulations/minute per user
- **Query Layer**: 500 queries/minute per IP

### Rate Limit Headers

```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1640995200
```

## Authentication

### API Keys

```bash
curl -H "Authorization: Bearer YOUR_API_KEY" \
     -H "Content-Type: application/json" \
     https://api.ledgus.com/simulate
```

### Rate Limiting by API Key

- **Free Tier**: 100 requests/hour
- **Pro Tier**: 1000 requests/hour  
- **mission-critical**: Unlimited

## Webhooks

### Event Types

- `consensus.updated`: New block ingested
- `state.changed`: Token balance changed
- `swap.completed`: Swap simulation completed
- `error.occurred`: System error

### Webhook Payload

```json
{
    "event": "consensus.updated",
    "timestamp": 1640995200,
    "data": {
        "chain_id": "ethereum_goerli",
        "block_number": 12345,
        "block_hash": "0x123...",
        "tokens_updated": ["USDC", "ETH"]
    }
}
```

This comprehensive API reference provides all the necessary information for developers to integrate with and extend the Ledgus system.

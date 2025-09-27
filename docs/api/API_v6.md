# Ledgus v6 API Documentation

## Overview

The Ledgus v6 API provides comprehensive access to all autonomous cross-chain economy and synthetic asset layer capabilities. This documentation covers all endpoints, authentication, and usage examples.

## Base URL

```
Mission-Critical: https://api.ledgus.net/v6
Staging: https://staging-api.ledgus.net/v6
Development: http://localhost:8080/api/v6
```

## Authentication

### API Key Authentication

```bash
# Include API key in header
curl -H "Authorization: Bearer YOUR_API_KEY" \
     -H "Content-Type: application/json" \
     https://api.ledgus.net/v6/status
```

### JWT Token Authentication

```bash
# Include JWT token in header
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     -H "Content-Type: application/json" \
     https://api.ledgus.net/v6/status
```

## Rate Limiting

- **Rate Limit**: 1000 requests per hour per API key
- **Burst Limit**: 100 requests per minute
- **Headers**: Rate limit information included in response headers

```http
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1640995200
```

## Error Handling

### Error Response Format

```json
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "Invalid request parameters",
    "details": {
      "field": "amount",
      "reason": "Must be greater than 0"
    },
    "timestamp": "2024-01-01T00:00:00Z",
    "request_id": "req_123456789"
  }
}
```

### Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `INVALID_REQUEST` | 400 | Invalid request parameters |
| `UNAUTHORIZED` | 401 | Authentication required |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `RATE_LIMITED` | 429 | Rate limit exceeded |
| `SERVER_ERROR` | 500 | Internal server error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily unavailable |

## Endpoints

### System Status

#### Get System Status
```http
GET /status
```

**Response:**
```json
{
  "system": {
    "status": "running",
    "version": "6.0.0",
    "uptime": 3600,
    "timestamp": "2024-01-01T00:00:00Z"
  },
  "modules": {
    "synthetic_assets": {
      "status": "active",
      "assets_count": 15,
      "total_value": 1000000.0
    },
    "node_coordination": {
      "status": "active",
      "nodes_count": 5,
      "messages_sent": 1000
    },
    "protocol_generation": {
      "status": "active",
      "protocols_count": 8,
      "deployments_today": 2
    },
    "tokenomics": {
      "status": "active",
      "governance_active": true,
      "proposals_count": 3
    },
    "global_optimization": {
      "status": "active",
      "optimization_score": 0.85,
      "last_optimization": "2024-01-01T00:00:00Z"
    },
    "observability": {
      "status": "active",
      "metrics_collected": 50000,
      "alerts_active": 2
    }
  }
}
```

### Synthetic Assets

#### Create Synthetic Asset
```http
POST /synthetic-assets
```

**Request Body:**
```json
{
  "name": "Synthetic Gold",
  "symbol": "sGOLD",
  "underlying_assets": [
    {
      "asset": "ETH",
      "weight": 0.4,
      "chain": "ethereum"
    },
    {
      "asset": "USDC",
      "weight": 0.6,
      "chain": "ethereum"
    }
  ],
  "collateral_ratio": 1.6,
  "chain_id": "ethereum"
}
```

**Response:**
```json
{
  "asset_id": "sGOLD_v1",
  "name": "Synthetic Gold",
  "symbol": "sGOLD",
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z",
  "collateral_ratio": 1.6,
  "underlying_assets": [
    {
      "asset": "ETH",
      "weight": 0.4,
      "chain": "ethereum"
    },
    {
      "asset": "USDC",
      "weight": 0.6,
      "chain": "ethereum"
    }
  ]
}
```

#### Get Synthetic Assets
```http
GET /synthetic-assets
```

**Query Parameters:**
- `status` (optional): Filter by status (pending, active, paused, deprecated)
- `chain_id` (optional): Filter by chain
- `limit` (optional): Number of results (default: 100)
- `offset` (optional): Offset for pagination (default: 0)

**Response:**
```json
{
  "assets": [
    {
      "asset_id": "sGOLD_v1",
      "name": "Synthetic Gold",
      "symbol": "sGOLD",
      "status": "active",
      "created_at": "2024-01-01T00:00:00Z",
      "collateral_ratio": 1.6,
      "current_supply": 10000.0,
      "total_value": 500000.0
    }
  ],
  "total": 1,
  "limit": 100,
  "offset": 0
}
```

#### Mint Synthetic Asset
```http
POST /synthetic-assets/{asset_id}/mint
```

**Request Body:**
```json
{
  "amount": 1000.0,
  "collateral_assets": {
    "ETH": 0.5,
    "USDC": 1500.0
  },
  "user_address": "0xUser123",
  "chain_id": "ethereum"
}
```

**Response:**
```json
{
  "transaction_id": "tx_123456789",
  "asset_id": "sGOLD_v1",
  "amount": 1000.0,
  "collateral_used": {
    "ETH": 0.5,
    "USDC": 1500.0
  },
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### Burn Synthetic Asset
```http
POST /synthetic-assets/{asset_id}/burn
```

**Request Body:**
```json
{
  "amount": 500.0,
  "user_address": "0xUser123",
  "chain_id": "ethereum"
}
```

**Response:**
```json
{
  "transaction_id": "tx_123456790",
  "asset_id": "sGOLD_v1",
  "amount": 500.0,
  "collateral_returned": {
    "ETH": 0.25,
    "USDC": 750.0
  },
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Node Coordination

#### Register Node
```http
POST /nodes
```

**Request Body:**
```json
{
  "node_id": "node_001",
  "name": "Ethereum Node",
  "location": "US East",
  "supported_chains": ["ethereum", "arbitrum"],
  "rpc_endpoint": "https://eth.ledgus.net",
  "capabilities": ["arbitrage", "liquidity", "synthetic_assets"]
}
```

**Response:**
```json
{
  "node_id": "node_001",
  "name": "Ethereum Node",
  "status": "active",
  "registered_at": "2024-01-01T00:00:00Z",
  "supported_chains": ["ethereum", "arbitrum"],
  "capabilities": ["arbitrage", "liquidity", "synthetic_assets"]
}
```

#### Get Nodes
```http
GET /nodes
```

**Query Parameters:**
- `status` (optional): Filter by status (active, inactive, maintenance)
- `chain` (optional): Filter by supported chain
- `capability` (optional): Filter by capability
- `limit` (optional): Number of results (default: 100)
- `offset` (optional): Offset for pagination (default: 0)

**Response:**
```json
{
  "nodes": [
    {
      "node_id": "node_001",
      "name": "Ethereum Node",
      "status": "active",
      "status": "active,
      "registered_at": "2024-01-01T00:00:00Z",
      "supported_chains": ["ethereum", "arbitrum"],
      "capabilities": ["arbitrage", "liquidity", "synthetic_assets"],
      "last_heartbeat": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 1,
  "limit": 100,
  "offset": 0
}
```

#### Create Coordination Task
```http
POST /coordination/tasks
```

**Request Body:**
```json
{
  "task_type": "multi_chain_swap",
  "description": "Execute cross-chain ETH/USDC swap",
  "required_nodes": ["node_001", "node_002"],
  "parameters": {
    "from_chain": "ethereum",
    "to_chain": "arbitrum",
    "amount": 1000.0,
    "token": "USDC"
  },
  "priority": 3
}
```

**Response:**
```json
{
  "task_id": "task_123456789",
  "task_type": "multi_chain_swap",
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z",
  "required_nodes": ["node_001", "node_002"],
  "priority": 3
}
```

#### Get Coordination Tasks
```http
GET /coordination/tasks
```

**Query Parameters:**
- `status` (optional): Filter by status (pending, in_progress, completed, failed)
- `task_type` (optional): Filter by task type
- `node_id` (optional): Filter by node
- `limit` (optional): Number of results (default: 100)
- `offset` (optional): Offset for pagination (default: 0)

**Response:**
```json
{
  "tasks": [
    {
      "task_id": "task_123456789",
      "task_type": "multi_chain_swap",
      "status": "in_progress",
      "created_at": "2024-01-01T00:00:00Z",
      "required_nodes": ["node_001", "node_002"],
      "priority": 3,
      "progress": 0.5
    }
  ],
  "total": 1,
  "limit": 100,
  "offset": 0
}
```

### Protocol Generation

#### Generate Protocol Proposal
```http
POST /protocols/proposals
```

**Request Body:**
```json
{
  "market_conditions": {
    "liquidity_demand": 0.8,
    "lending_demand": 0.6,
    "synthetic_demand": 0.4,
    "gas_prices": 50,
    "chain_activity": 0.9
  }
}
```

**Response:**
```json
{
  "proposal_id": "prop_123456789",
  "template_id": "dex_v2",
  "chain_id": "arbitrum",
  "parameters": {
    "fee_tier": 0.003,
    "liquidity_target": 1000000,
    "trading_pairs": ["ETH/USDC", "BTC/USDC"]
  },
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### Deploy Protocol
```http
POST /protocols/deploy
```

**Request Body:**
```json
{
  "proposal_id": "prop_123456789",
  "chain_id": "arbitrum",
  "parameters": {
    "fee_tier": 0.003,
    "liquidity_target": 1000000
  }
}
```

**Response:**
```json
{
  "instance_id": "inst_123456789",
  "proposal_id": "prop_123456789",
  "chain_id": "arbitrum",
  "status": "deploying",
  "created_at": "2024-01-01T00:00:00Z",
  "estimated_completion": "2024-01-01T00:05:00Z"
}
```

#### Get Protocols
```http
GET /protocols
```

**Query Parameters:**
- `status` (optional): Filter by status (deploying, active, paused, deprecated)
- `chain_id` (optional): Filter by chain
- `template_id` (optional): Filter by template
- `limit` (optional): Number of results (default: 100)
- `offset` (optional): Offset for pagination (default: 0)

**Response:**
```json
{
  "protocols": [
    {
      "instance_id": "inst_123456789",
      "template_id": "dex_v2",
      "chain_id": "arbitrum",
      "status": "active",
      "created_at": "2024-01-01T00:00:00Z",
      "parameters": {
        "fee_tier": 0.003,
        "liquidity_target": 1000000
      },
      "performance": {
        "total_volume": 5000000.0,
        "total_fees": 15000.0,
        "active_users": 1000
      }
    }
  ],
  "total": 1,
  "limit": 100,
  "offset": 0
}
```

### Tokenomics and Governance

#### Create Governance Proposal
```http
POST /governance/proposals
```

**Request Body:**
```json
{
  "proposer": "0xProposer123",
  "title": "Adjust Token Supply",
  "description": "Increase token supply by 10%",
  "proposal_type": "tokenomics_change",
  "parameters": {
    "model_id": "ledgus_gov_v1",
    "inflation_rate": 0.06,
    "supply_adjustment": 0.1
  }
}
```

**Response:**
```json
{
  "proposal_id": "prop_123456789",
  "proposer": "0xProposer123",
  "title": "Adjust Token Supply",
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z",
  "voting_deadline": "2024-01-08T00:00:00Z"
}
```

#### Vote on Proposal
```http
POST /governance/proposals/{proposal_id}/vote
```

**Request Body:**
```json
{
  "voter": "0xVoter123",
  "vote": true,
  "reason": "Supports the proposal"
}
```

**Response:**
```json
{
  "vote_id": "vote_123456789",
  "proposal_id": "prop_123456789",
  "voter": "0xVoter123",
  "vote": true,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

#### Get Governance Proposals
```http
GET /governance/proposals
```

**Query Parameters:**
- `status` (optional): Filter by status (pending, active, passed, rejected)
- `proposer` (optional): Filter by proposer
- `proposal_type` (optional): Filter by proposal type
- `limit` (optional): Number of results (default: 100)
- `offset` (optional): Offset for pagination (default: 0)

**Response:**
```json
{
  "proposals": [
    {
      "proposal_id": "prop_123456789",
      "proposer": "0xProposer123",
      "title": "Adjust Token Supply",
      "status": "active",
      "created_at": "2024-01-01T00:00:00Z",
      "voting_deadline": "2024-01-08T00:00:00Z",
      "votes": {
        "for": 150,
        "against": 50,
        "abstain": 25
      }
    }
  ],
  "total": 1,
  "limit": 100,
  "offset": 0
}
```

### Global Optimization

#### Get Optimization Status
```http
GET /optimization/status
```

**Response:**
```json
{
  "optimization_score": 0.85,
  "last_optimization": "2024-01-01T00:00:00Z",
  "capital_allocations": [
    {
      "chain_id": "ethereum",
      "allocation": 0.4,
      "value": 400000.0
    },
    {
      "chain_id": "arbitrum",
      "allocation": 0.3,
      "value": 300000.0
    },
    {
      "chain_id": "solana",
      "allocation": 0.3,
      "value": 300000.0
    }
  ],
  "cross_chain_flows": [
    {
      "from_chain": "ethereum",
      "to_chain": "arbitrum",
      "amount": 100000.0,
      "token": "USDC"
    }
  ]
}
```

#### Run Optimization
```http
POST /optimization/run
```

**Request Body:**
```json
{
  "optimization_type": "capital_allocation",
  "parameters": {
    "total_capital": 1000000.0,
    "risk_tolerance": 0.1,
    "time_horizon": 30
  }
}
```

**Response:**
```json
{
  "optimization_id": "opt_123456789",
  "optimization_type": "capital_allocation",
  "status": "running",
  "created_at": "2024-01-01T00:00:00Z",
  "estimated_completion": "2024-01-01T00:02:00Z"
}
```

### Observability

#### Get Metrics
```http
GET /observability/metrics
```

**Query Parameters:**
- `metric_type` (optional): Filter by metric type
- `time_range` (optional): Time range (1h, 24h, 7d, 30d)
- `granularity` (optional): Data granularity (1m, 5m, 1h, 1d)

**Response:**
```json
{
  "metrics": {
    "system_health": 0.95,
    "synthetic_assets_count": 15,
    "total_value_locked": 1000000.0,
    "active_nodes": 5,
    "coordination_messages": 1000,
    "protocols_deployed": 8,
    "governance_proposals": 3,
    "optimization_score": 0.85
  },
  "time_range": "24h",
  "granularity": "1h",
  "data_points": [
    {
      "timestamp": "2024-01-01T00:00:00Z",
      "system_health": 0.95,
      "synthetic_assets_count": 15,
      "total_value_locked": 1000000.0
    }
  ]
}
```

#### Get Alerts
```http
GET /observability/alerts
```

**Query Parameters:**
- `status` (optional): Filter by status (active, resolved, acknowledged)
- `severity` (optional): Filter by severity (low, medium, high, critical)
- `limit` (optional): Number of results (default: 100)
- `offset` (optional): Offset for pagination (default: 0)

**Response:**
```json
{
  "alerts": [
    {
      "alert_id": "alert_123456789",
      "title": "High CPU Usage",
      "description": "CPU usage above 90%",
      "severity": "high",
      "status": "active",
      "created_at": "2024-01-01T00:00:00Z",
      "affected_components": ["node_001", "node_002"]
    }
  ],
  "total": 1,
  "limit": 100,
  "offset": 0
}
```

#### Get Dashboard Data
```http
GET /observability/dashboard
```

**Response:**
```json
{
  "dashboard": {
    "system_overview": {
      "status": "healthy",
      "uptime": 3600,
      "version": "6.0.0"
    },
    "synthetic_assets": {
      "total_assets": 15,
      "total_value": 1000000.0,
      "active_mints": 5,
      "active_burns": 2
    },
    "node_coordination": {
      "active_nodes": 5,
      "messages_sent": 1000,
      "coordination_tasks": 10
    },
    "protocols": {
      "total_protocols": 8,
      "active_protocols": 6,
      "deployments_today": 2
    },
    "governance": {
      "active_proposals": 3,
      "votes_cast": 200,
      "governance_score": 0.8
    },
    "optimization": {
      "optimization_score": 0.85,
      "last_optimization": "2024-01-01T00:00:00Z",
      "performance_improvement": 0.15
    }
  }
}
```

## WebSocket API

### Connection
```javascript
const ws = new WebSocket('wss://api.ledgus.net/v6/ws');

ws.onopen = function() {
    console.log('Connected to Ledgus v6 WebSocket');
};

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
};
```

### Subscribe to Events
```javascript
// Subscribe to synthetic asset events
ws.send(JSON.stringify({
    "action": "subscribe",
    "channel": "synthetic_assets",
    "events": ["created", "minted", "burned"]
}));

// Subscribe to node coordination events
ws.send(JSON.stringify({
    "action": "subscribe",
    "channel": "node_coordination",
    "events": ["task_created", "task_completed", "message_sent"]
}));

// Subscribe to protocol generation events
ws.send(JSON.stringify({
    "action": "subscribe",
    "channel": "protocols",
    "events": ["proposal_created", "deployment_started", "deployment_completed"]
}));
```

### Event Format
```json
{
  "event": "synthetic_asset_created",
  "timestamp": "2024-01-01T00:00:00Z",
  "data": {
    "asset_id": "sGOLD_v1",
    "name": "Synthetic Gold",
    "symbol": "sGOLD",
    "status": "active"
  }
}
```

## SDK Examples

### Python SDK
```python
from ledgus_v6 import LedgusV6

# Initialize client
client = LedgusV6(api_key="YOUR_API_KEY")

# Create synthetic asset
asset = client.synthetic_assets.create({
    "name": "Synthetic Gold",
    "symbol": "sGOLD",
    "underlying_assets": [
        {"asset": "ETH", "weight": 0.4, "chain": "ethereum"},
        {"asset": "USDC", "weight": 0.6, "chain": "ethereum"}
    ],
    "collateral_ratio": 1.6,
    "chain_id": "ethereum"
})

# Mint synthetic asset
mint_result = client.synthetic_assets.mint(asset["asset_id"], {
    "amount": 1000.0,
    "collateral_assets": {"ETH": 0.5, "USDC": 1500.0},
    "user_address": "0xUser123",
    "chain_id": "ethereum"
})

# Get system status
status = client.get_status()
print(f"System status: {status['system']['status']}")
```

### JavaScript SDK
```javascript
const LedgusV6 = require('ledgus-v6');

// Initialize client
const client = new LedgusV6({ apiKey: 'YOUR_API_KEY' });

// Create synthetic asset
const asset = await client.syntheticAssets.create({
    name: 'Synthetic Gold',
    symbol: 'sGOLD',
    underlyingAssets: [
        { asset: 'ETH', weight: 0.4, chain: 'ethereum' },
        { asset: 'USDC', weight: 0.6, chain: 'ethereum' }
    ],
    collateralRatio: 1.6,
    chainId: 'ethereum'
});

// Mint synthetic asset
const mintResult = await client.syntheticAssets.mint(asset.assetId, {
    amount: 1000.0,
    collateralAssets: { ETH: 0.5, USDC: 1500.0 },
    userAddress: '0xUser123',
    chainId: 'ethereum'
});

// Get system status
const status = await client.getStatus();
console.log(`System status: ${status.system.status}`);
```

## Testing

### Postman Collection
```json
{
  "info": {
    "name": "Ledgus v6 API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Get System Status",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer YOUR_API_KEY"
          }
        ],
        "url": {
          "raw": "{{base_url}}/status",
          "host": ["{{base_url}}"],
          "path": ["status"]
        }
      }
    }
  ]
}
```

### cURL Examples
```bash
# Get system status
curl -H "Authorization: Bearer YOUR_API_KEY" \
     -H "Content-Type: application/json" \
     https://api.ledgus.net/v6/status

# Create synthetic asset
curl -X POST \
     -H "Authorization: Bearer YOUR_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Synthetic Gold",
       "symbol": "sGOLD",
       "underlying_assets": [
         {"asset": "ETH", "weight": 0.4, "chain": "ethereum"},
         {"asset": "USDC", "weight": 0.6, "chain": "ethereum"}
       ],
       "collateral_ratio": 1.6,
       "chain_id": "ethereum"
     }' \
     https://api.ledgus.net/v6/synthetic-assets
```

## Conclusion

This API documentation provides comprehensive coverage of all Ledgus v6 endpoints and capabilities. For additional support, please refer to:

- [Documentation](https://docs.ledgus.net)
- [Community](https://discord.gg/ledgus)
- [Issues](https://github.com/ledgus/ledgus-v6/issues)
- [Email](support@ledgus.net)

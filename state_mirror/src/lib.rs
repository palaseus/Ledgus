//! Ledgus State Mirror - WASM Runtime for Universal Token Abstraction
//! 
//! This module provides a WASM-based runtime that mirrors the state of all ingested chains,
//! abstracting tokens, contracts, and balances into universal token objects.

use std::collections::HashMap;
use std::sync::Arc;
use std::time::{SystemTime, UNIX_EPOCH};
use serde::{Deserialize, Serialize};
use wasmtime::*;
use anyhow::{Result, Context};
use uuid::Uuid;

/// Universal token representation across all chains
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

/// Token balance for a specific address
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct TokenBalance {
    pub address: String,
    pub token_id: String,
    pub balance: u128,
    pub last_updated: u64,
}

/// Chain state snapshot
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ChainStateSnapshot {
    pub chain_id: String,
    pub block_number: u64,
    pub block_hash: String,
    pub timestamp: u64,
    pub tokens: Vec<UniversalToken>,
    pub balances: Vec<TokenBalance>,
}

/// Query result for token operations
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct QueryResult<T> {
    pub success: bool,
    pub data: Option<T>,
    pub error: Option<String>,
    pub execution_time_ms: u64,
}

/// WASM module for state mirroring
pub struct StateMirrorWasm {
    engine: Engine,
    store: Store<()>,
    instance: Instance,
}

impl StateMirrorWasm {
    /// Create a new WASM state mirror instance
    pub fn new() -> Result<Self> {
        let engine = Engine::default();
        let mut store = Store::new(&engine, ());
        
        // Load the state mirror WASM module
        let module = Module::from_file(&engine, "state_mirror.wasm")
            .context("Failed to load state mirror WASM module")?;
        
        let instance = Instance::new(&mut store, &module, &[])
            .context("Failed to instantiate WASM module")?;
        
        Ok(Self {
            engine,
            store,
            instance,
        })
    }
    
    /// Initialize the state mirror with initial data
    pub fn initialize(&mut self, initial_tokens: Vec<UniversalToken>) -> Result<()> {
        let init_func = self.instance
            .get_typed_func::<(), ()>(&mut self.store, "initialize")
            .context("Failed to get initialize function")?;
        
        // Serialize initial tokens
        let tokens_json = serde_json::to_string(&initial_tokens)
            .context("Failed to serialize initial tokens")?;
        
        // Call WASM initialize function
        init_func.call(&mut self.store, ())
            .context("Failed to call initialize function")?;
        
        Ok(())
    }
    
    /// Add a new universal token
    pub fn add_token(&mut self, token: UniversalToken) -> Result<QueryResult<()>> {
        let start_time = SystemTime::now();
        
        let add_func = self.instance
            .get_typed_func::<(i32, i32), i32>(&mut self.store, "add_token")
            .context("Failed to get add_token function")?;
        
        // Serialize token
        let token_json = serde_json::to_string(&token)
            .context("Failed to serialize token")?;
        
        // Allocate memory in WASM
        let memory = self.get_memory()?;
        let token_ptr = self.allocate_memory(token_json.len())?;
        
        // Write token data to WASM memory
        self.write_memory(token_ptr, token_json.as_bytes())?;
        
        // Call WASM function
        let result = add_func.call(&mut self.store, (token_ptr as i32, token_json.len() as i32))
            .context("Failed to call add_token function")?;
        
        let execution_time = start_time.elapsed().unwrap_or_default().as_millis() as u64;
        
        if result == 0 {
            Ok(QueryResult {
                success: true,
                data: Some(()),
                error: None,
                execution_time_ms: execution_time,
            })
        } else {
            Ok(QueryResult {
                success: false,
                data: None,
                error: Some("Failed to add token".to_string()),
                execution_time_ms: execution_time,
            })
        }
    }
    
    /// Update token balance
    pub fn update_balance(&mut self, address: String, token_id: String, balance: u128) -> Result<QueryResult<()>> {
        let start_time = SystemTime::now();
        
        let update_func = self.instance
            .get_typed_func::<(i32, i32, i32, i32, u64), i32>(&mut self.store, "update_balance")
            .context("Failed to get update_balance function")?;
        
        // Allocate memory for address and token_id
        let memory = self.get_memory()?;
        let address_ptr = self.allocate_memory(address.len())?;
        let token_id_ptr = self.allocate_memory(token_id.len())?;
        
        // Write data to WASM memory
        self.write_memory(address_ptr, address.as_bytes())?;
        self.write_memory(token_id_ptr, token_id.as_bytes())?;
        
        // Call WASM function
        let result = update_func.call(&mut self.store, (
            address_ptr as i32,
            address.len() as i32,
            token_id_ptr as i32,
            token_id.len() as i32,
            balance as u64,
        )).context("Failed to call update_balance function")?;
        
        let execution_time = start_time.elapsed().unwrap_or_default().as_millis() as u64;
        
        if result == 0 {
            Ok(QueryResult {
                success: true,
                data: Some(()),
                error: None,
                execution_time_ms: execution_time,
            })
        } else {
            Ok(QueryResult {
                success: false,
                data: None,
                error: Some("Failed to update balance".to_string()),
                execution_time_ms: execution_time,
            })
        }
    }
    
    /// Query token balance
    pub fn get_balance(&mut self, address: String, token_id: String) -> Result<QueryResult<u128>> {
        let start_time = SystemTime::now();
        
        let get_func = self.instance
            .get_typed_func::<(i32, i32, i32, i32), (i32, u64)>(&mut self.store, "get_balance")
            .context("Failed to get get_balance function")?;
        
        // Allocate memory for address and token_id
        let memory = self.get_memory()?;
        let address_ptr = self.allocate_memory(address.len())?;
        let token_id_ptr = self.allocate_memory(token_id.len())?;
        
        // Write data to WASM memory
        self.write_memory(address_ptr, address.as_bytes())?;
        self.write_memory(token_id_ptr, token_id.as_bytes())?;
        
        // Call WASM function
        let (result_ptr, balance) = get_func.call(&mut self.store, (
            address_ptr as i32,
            address.len() as i32,
            token_id_ptr as i32,
            token_id.len() as i32,
        )).context("Failed to call get_balance function")?;
        
        let execution_time = start_time.elapsed().unwrap_or_default().as_millis() as u64;
        
        if result_ptr == 0 {
            Ok(QueryResult {
                success: true,
                data: Some(balance as u128),
                error: None,
                execution_time_ms: execution_time,
            })
        } else {
            Ok(QueryResult {
                success: false,
                data: None,
                error: Some("Failed to get balance".to_string()),
                execution_time_ms: execution_time,
            })
        }
    }
    
    /// Get all tokens for a specific chain
    pub fn get_chain_tokens(&mut self, chain_id: String) -> Result<QueryResult<Vec<UniversalToken>>> {
        let start_time = SystemTime::now();
        
        let get_func = self.instance
            .get_typed_func::<(i32, i32), (i32, i32)>(&mut self.store, "get_chain_tokens")
            .context("Failed to get get_chain_tokens function")?;
        
        // Allocate memory for chain_id
        let memory = self.get_memory()?;
        let chain_id_ptr = self.allocate_memory(chain_id.len())?;
        
        // Write chain_id to WASM memory
        self.write_memory(chain_id_ptr, chain_id.as_bytes())?;
        
        // Call WASM function
        let (result_ptr, data_len) = get_func.call(&mut self.store, (
            chain_id_ptr as i32,
            chain_id.len() as i32,
        )).context("Failed to call get_chain_tokens function")?;
        
        let execution_time = start_time.elapsed().unwrap_or_default().as_millis() as u64;
        
        if result_ptr == 0 {
            Ok(QueryResult {
                success: false,
                data: None,
                error: Some("Failed to get chain tokens".to_string()),
                execution_time_ms: execution_time,
            })
        } else {
            // Read result from WASM memory
            let result_data = self.read_memory(result_ptr as usize, data_len as usize)?;
            let tokens: Vec<UniversalToken> = serde_json::from_slice(&result_data)
                .context("Failed to deserialize tokens")?;
            
            Ok(QueryResult {
                success: true,
                data: Some(tokens),
                error: None,
                execution_time_ms: execution_time,
            })
        }
    }
    
    /// Create a chain state snapshot
    pub fn create_snapshot(&mut self, chain_id: String) -> Result<QueryResult<ChainStateSnapshot>> {
        let start_time = SystemTime::now();
        
        let snapshot_func = self.instance
            .get_typed_func::<(i32, i32), (i32, i32)>(&mut self.store, "create_snapshot")
            .context("Failed to get create_snapshot function")?;
        
        // Allocate memory for chain_id
        let memory = self.get_memory()?;
        let chain_id_ptr = self.allocate_memory(chain_id.len())?;
        
        // Write chain_id to WASM memory
        self.write_memory(chain_id_ptr, chain_id.as_bytes())?;
        
        // Call WASM function
        let (result_ptr, data_len) = snapshot_func.call(&mut self.store, (
            chain_id_ptr as i32,
            chain_id.len() as i32,
        )).context("Failed to call create_snapshot function")?;
        
        let execution_time = start_time.elapsed().unwrap_or_default().as_millis() as u64;
        
        if result_ptr == 0 {
            Ok(QueryResult {
                success: false,
                data: None,
                error: Some("Failed to create snapshot".to_string()),
                execution_time_ms: execution_time,
            })
        } else {
            // Read result from WASM memory
            let result_data = self.read_memory(result_ptr as usize, data_len as usize)?;
            let snapshot: ChainStateSnapshot = serde_json::from_slice(&result_data)
                .context("Failed to deserialize snapshot")?;
            
            Ok(QueryResult {
                success: true,
                data: Some(snapshot),
                error: None,
                execution_time_ms: execution_time,
            })
        }
    }
    
    /// Get memory instance from WASM
    fn get_memory(&self) -> Result<Memory> {
        self.instance
            .get_memory(&mut self.store, "memory")
            .context("Failed to get WASM memory")
    }
    
    /// Allocate memory in WASM
    fn allocate_memory(&mut self, size: usize) -> Result<usize> {
        let alloc_func = self.instance
            .get_typed_func::<i32, i32>(&mut self.store, "allocate")
            .context("Failed to get allocate function")?;
        
        let ptr = alloc_func.call(&mut self.store, size as i32)
            .context("Failed to allocate memory")?;
        
        Ok(ptr as usize)
    }
    
    /// Write data to WASM memory
    fn write_memory(&mut self, ptr: usize, data: &[u8]) -> Result<()> {
        let memory = self.get_memory()?;
        let mut memory_view = memory.data_mut(&mut self.store);
        
        if ptr + data.len() > memory_view.len() {
            return Err(anyhow::anyhow!("Memory write out of bounds"));
        }
        
        memory_view[ptr..ptr + data.len()].copy_from_slice(data);
        Ok(())
    }
    
    /// Read data from WASM memory
    fn read_memory(&self, ptr: usize, len: usize) -> Result<Vec<u8>> {
        let memory = self.get_memory()?;
        let memory_view = memory.data(&self.store);
        
        if ptr + len > memory_view.len() {
            return Err(anyhow::anyhow!("Memory read out of bounds"));
        }
        
        Ok(memory_view[ptr..ptr + len].to_vec())
    }
}

/// State mirror manager for handling multiple WASM instances
pub struct StateMirrorManager {
    instances: HashMap<String, StateMirrorWasm>,
}

impl StateMirrorManager {
    /// Create a new state mirror manager
    pub fn new() -> Self {
        Self {
            instances: HashMap::new(),
        }
    }
    
    /// Add a new chain to the state mirror
    pub fn add_chain(&mut self, chain_id: String) -> Result<()> {
        let instance = StateMirrorWasm::new()?;
        self.instances.insert(chain_id, instance);
        Ok(())
    }
    
    /// Get state mirror instance for a chain
    pub fn get_instance(&mut self, chain_id: &str) -> Result<&mut StateMirrorWasm> {
        self.instances.get_mut(chain_id)
            .ok_or_else(|| anyhow::anyhow!("Chain {} not found", chain_id))
    }
    
    /// Process chain state from consensus ingestor
    pub fn process_chain_state(&mut self, chain_id: String, tokens: Vec<UniversalToken>) -> Result<()> {
        if !self.instances.contains_key(&chain_id) {
            self.add_chain(chain_id.clone())?;
        }
        
        let instance = self.get_instance(&chain_id)?;
        instance.initialize(tokens)?;
        
        Ok(())
    }
    
    /// Query balance across all chains
    pub fn query_balance(&mut self, address: String, token_symbol: String) -> Result<Vec<QueryResult<u128>>> {
        let mut results = Vec::new();
        
        for (chain_id, instance) in self.instances.iter_mut() {
            // Find token by symbol in this chain
            let chain_tokens = instance.get_chain_tokens(chain_id.clone())?;
            if let Some(tokens) = chain_tokens.data {
                for token in tokens {
                    if token.token_symbol == token_symbol {
                        let result = instance.get_balance(address.clone(), token.id)?;
                        results.push(result);
                        break;
                    }
                }
            }
        }
        
        Ok(results)
    }
    
    /// Create snapshot for all chains
    pub fn create_all_snapshots(&mut self) -> Result<HashMap<String, ChainStateSnapshot>> {
        let mut snapshots = HashMap::new();
        
        for (chain_id, instance) in self.instances.iter_mut() {
            let snapshot_result = instance.create_snapshot(chain_id.clone())?;
            if let Some(snapshot) = snapshot_result.data {
                snapshots.insert(chain_id.clone(), snapshot);
            }
        }
        
        Ok(snapshots)
    }
}

impl Default for StateMirrorManager {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    fn test_universal_token_creation() {
        let token = UniversalToken {
            id: Uuid::new_v4().to_string(),
            chain_id: "ethereum_goerli".to_string(),
            token_symbol: "USDC".to_string(),
            token_address: "0xusdc123".to_string(),
            decimals: 6,
            total_supply: 1000000000,
            owner_ledger: HashMap::new(),
            contract_state: HashMap::new(),
            created_at: SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs(),
            updated_at: SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs(),
        };
        
        assert_eq!(token.chain_id, "ethereum_goerli");
        assert_eq!(token.token_symbol, "USDC");
    }
    
    #[test]
    fn test_state_mirror_manager() {
        let mut manager = StateMirrorManager::new();
        assert!(manager.add_chain("ethereum_goerli".to_string()).is_ok());
        assert!(manager.get_instance("ethereum_goerli").is_ok());
        assert!(manager.get_instance("solana_devnet").is_err());
    }
}

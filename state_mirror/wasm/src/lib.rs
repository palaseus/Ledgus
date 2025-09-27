//! WASM module for state mirroring
//! 
//! This module contains the WASM implementation for state mirroring operations.

use std::collections::HashMap;
use serde::{Deserialize, Serialize};
use wasm_bindgen::prelude::*;

/// Universal token representation in WASM
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WasmUniversalToken {
    pub id: String,
    pub chain_id: String,
    pub token_symbol: String,
    pub token_address: String,
    pub decimals: u8,
    pub total_supply: u128,
    pub owner_ledger: HashMap<String, u128>,
    pub contract_state: HashMap<String, JsValue>,
    pub created_at: u64,
    pub updated_at: u64,
}

/// Token balance in WASM
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WasmTokenBalance {
    pub address: String,
    pub token_id: String,
    pub balance: u128,
    pub last_updated: u64,
}

/// State mirror WASM implementation
#[wasm_bindgen]
pub struct StateMirrorWasm {
    tokens: HashMap<String, WasmUniversalToken>,
    balances: HashMap<String, HashMap<String, u128>>, // address -> token_id -> balance
    chain_states: HashMap<String, Vec<String>>, // chain_id -> token_ids
}

#[wasm_bindgen]
impl StateMirrorWasm {
    /// Create a new state mirror instance
    #[wasm_bindgen(constructor)]
    pub fn new() -> Self {
        Self {
            tokens: HashMap::new(),
            balances: HashMap::new(),
            chain_states: HashMap::new(),
        }
    }
    
    /// Initialize with tokens
    #[wasm_bindgen]
    pub fn initialize(&mut self, tokens_json: &str) -> Result<(), JsValue> {
        let tokens: Vec<WasmUniversalToken> = serde_json::from_str(tokens_json)
            .map_err(|e| JsValue::from_str(&format!("Failed to parse tokens: {}", e)))?;
        
        for token in tokens {
            self.add_token_internal(token)?;
        }
        
        Ok(())
    }
    
    /// Add a new token
    #[wasm_bindgen]
    pub fn add_token(&mut self, token_json: &str) -> Result<(), JsValue> {
        let token: WasmUniversalToken = serde_json::from_str(token_json)
            .map_err(|e| JsValue::from_str(&format!("Failed to parse token: {}", e)))?;
        
        self.add_token_internal(token)
    }
    
    /// Update balance for an address
    #[wasm_bindgen]
    pub fn update_balance(&mut self, address: &str, token_id: &str, balance: u64) -> Result<(), JsValue> {
        if !self.tokens.contains_key(token_id) {
            return Err(JsValue::from_str("Token not found"));
        }
        
        self.balances
            .entry(address.to_string())
            .or_insert_with(HashMap::new)
            .insert(token_id.to_string(), balance as u128);
        
        // Update token's owner ledger
        if let Some(token) = self.tokens.get_mut(token_id) {
            token.owner_ledger.insert(address.to_string(), balance as u128);
            token.updated_at = js_sys::Date::now() as u64;
        }
        
        Ok(())
    }
    
    /// Get balance for an address and token
    #[wasm_bindgen]
    pub fn get_balance(&self, address: &str, token_id: &str) -> Result<u64, JsValue> {
        if !self.tokens.contains_key(token_id) {
            return Err(JsValue::from_str("Token not found"));
        }
        
        let balance = self.balances
            .get(address)
            .and_then(|token_balances| token_balances.get(token_id))
            .copied()
            .unwrap_or(0);
        
        Ok(balance as u64)
    }
    
    /// Get all tokens for a specific chain
    #[wasm_bindgen]
    pub fn get_chain_tokens(&self, chain_id: &str) -> Result<String, JsValue> {
        let chain_tokens: Vec<&WasmUniversalToken> = self.tokens
            .values()
            .filter(|token| token.chain_id == chain_id)
            .collect();
        
        serde_json::to_string(&chain_tokens)
            .map_err(|e| JsValue::from_str(&format!("Failed to serialize tokens: {}", e)))
    }
    
    /// Get token by symbol
    #[wasm_bindgen]
    pub fn get_token_by_symbol(&self, symbol: &str, chain_id: &str) -> Result<String, JsValue> {
        let token = self.tokens
            .values()
            .find(|token| token.token_symbol == symbol && token.chain_id == chain_id);
        
        match token {
            Some(token) => serde_json::to_string(token)
                .map_err(|e| JsValue::from_str(&format!("Failed to serialize token: {}", e))),
            None => Err(JsValue::from_str("Token not found")),
        }
    }
    
    /// Get all balances for an address
    #[wasm_bindgen]
    pub fn get_address_balances(&self, address: &str) -> Result<String, JsValue> {
        let balances = self.balances
            .get(address)
            .map(|token_balances| {
                token_balances.iter()
                    .map(|(token_id, balance)| {
                        serde_json::json!({
                            "token_id": token_id,
                            "balance": balance
                        })
                    })
                    .collect::<Vec<_>>()
            })
            .unwrap_or_default();
        
        serde_json::to_string(&balances)
            .map_err(|e| JsValue::from_str(&format!("Failed to serialize balances: {}", e)))
    }
    
    /// Create a snapshot of current state
    #[wasm_bindgen]
    pub fn create_snapshot(&self, chain_id: &str) -> Result<String, JsValue> {
        let chain_tokens: Vec<&WasmUniversalToken> = self.tokens
            .values()
            .filter(|token| token.chain_id == chain_id)
            .collect();
        
        let snapshot = serde_json::json!({
            "chain_id": chain_id,
            "timestamp": js_sys::Date::now() as u64,
            "tokens": chain_tokens,
            "total_tokens": chain_tokens.len()
        });
        
        serde_json::to_string(&snapshot)
            .map_err(|e| JsValue::from_str(&format!("Failed to serialize snapshot: {}", e)))
    }
    
    /// Get statistics
    #[wasm_bindgen]
    pub fn get_stats(&self) -> Result<String, JsValue> {
        let stats = serde_json::json!({
            "total_tokens": self.tokens.len(),
            "total_chains": self.chain_states.len(),
            "total_addresses": self.balances.len(),
            "timestamp": js_sys::Date::now() as u64
        });
        
        serde_json::to_string(&stats)
            .map_err(|e| JsValue::from_str(&format!("Failed to serialize stats: {}", e)))
    }
    
    /// Internal method to add token
    fn add_token_internal(&mut self, token: WasmUniversalToken) -> Result<(), JsValue> {
        let token_id = token.id.clone();
        let chain_id = token.chain_id.clone();
        
        self.tokens.insert(token_id.clone(), token);
        
        // Update chain state
        self.chain_states
            .entry(chain_id)
            .or_insert_with(Vec::new)
            .push(token_id);
        
        Ok(())
    }
}

/// WASM module initialization
#[wasm_bindgen(start)]
pub fn main() {
    // Initialize console error handling
    console_error_panic_hook::set_once();
}

/// Export functions for direct WASM usage
#[wasm_bindgen]
pub fn allocate(size: usize) -> *mut u8 {
    let mut buf = Vec::with_capacity(size);
    let ptr = buf.as_mut_ptr();
    std::mem::forget(buf);
    ptr
}

#[wasm_bindgen]
pub fn deallocate(ptr: *mut u8, size: usize) {
    unsafe {
        let _ = Vec::from_raw_parts(ptr, size, size);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    fn test_state_mirror_creation() {
        let mirror = StateMirrorWasm::new();
        assert_eq!(mirror.tokens.len(), 0);
        assert_eq!(mirror.balances.len(), 0);
    }
    
    #[test]
    fn test_add_token() {
        let mut mirror = StateMirrorWasm::new();
        let token = WasmUniversalToken {
            id: "test_token".to_string(),
            chain_id: "ethereum_goerli".to_string(),
            token_symbol: "USDC".to_string(),
            token_address: "0xtest".to_string(),
            decimals: 6,
            total_supply: 1000000,
            owner_ledger: HashMap::new(),
            contract_state: HashMap::new(),
            created_at: 0,
            updated_at: 0,
        };
        
        assert!(mirror.add_token_internal(token).is_ok());
        assert_eq!(mirror.tokens.len(), 1);
    }
}

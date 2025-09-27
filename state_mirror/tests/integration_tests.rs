//! Integration tests for state mirror WASM runtime

use state_mirror::{StateMirrorManager, UniversalToken, ChainStateSnapshot};
use std::collections::HashMap;
use std::time::{SystemTime, UNIX_EPOCH};

/// Test the complete state mirror workflow
#[tokio::test]
async fn test_complete_workflow() {
    let mut manager = StateMirrorManager::new();
    
    // Add test chains
    assert!(manager.add_chain("ethereum_goerli".to_string()).is_ok());
    assert!(manager.add_chain("solana_devnet".to_string()).is_ok());
    
    // Create test tokens
    let test_tokens = create_test_tokens();
    
    // Process tokens for each chain
    for (chain_id, tokens) in test_tokens {
        assert!(manager.process_chain_state(chain_id.clone(), tokens).is_ok());
    }
    
    // Query balances
    let test_address = "0x1234567890123456789012345678901234567890".to_string();
    let usdc_balances = manager.query_balance(test_address.clone(), "USDC".to_string()).unwrap();
    assert!(!usdc_balances.is_empty());
    
    // Create snapshots
    let snapshots = manager.create_all_snapshots().unwrap();
    assert_eq!(snapshots.len(), 2);
}

/// Test token operations
#[tokio::test]
async fn test_token_operations() {
    let mut manager = StateMirrorManager::new();
    manager.add_chain("ethereum_goerli".to_string()).unwrap();
    
    let instance = manager.get_instance("ethereum_goerli").unwrap();
    
    // Create test token
    let token = UniversalToken {
        id: "test_token_001".to_string(),
        chain_id: "ethereum_goerli".to_string(),
        token_symbol: "TEST".to_string(),
        token_address: "0xtest123".to_string(),
        decimals: 18,
        total_supply: 1000000,
        owner_ledger: HashMap::new(),
        contract_state: HashMap::new(),
        created_at: current_timestamp(),
        updated_at: current_timestamp(),
    };
    
    // Add token
    let result = instance.add_token(token.clone()).unwrap();
    assert!(result.success);
    
    // Update balance
    let balance_result = instance.update_balance(
        "0xaddress123".to_string(),
        token.id.clone(),
        1000
    ).unwrap();
    assert!(balance_result.success);
    
    // Query balance
    let query_result = instance.get_balance(
        "0xaddress123".to_string(),
        token.id.clone()
    ).unwrap();
    assert!(query_result.success);
    assert_eq!(query_result.data, Some(1000));
}

/// Test error handling
#[tokio::test]
async fn test_error_handling() {
    let mut manager = StateMirrorManager::new();
    
    // Test getting non-existent chain
    assert!(manager.get_instance("non_existent_chain").is_err());
    
    // Test querying non-existent token
    manager.add_chain("ethereum_goerli".to_string()).unwrap();
    let instance = manager.get_instance("ethereum_goerli").unwrap();
    
    let result = instance.get_balance(
        "0xaddress123".to_string(),
        "non_existent_token".to_string()
    ).unwrap();
    assert!(!result.success);
    assert!(result.error.is_some());
}

/// Test performance with large datasets
#[tokio::test]
async fn test_performance() {
    let mut manager = StateMirrorManager::new();
    manager.add_chain("ethereum_goerli".to_string()).unwrap();
    
    let instance = manager.get_instance("ethereum_goerli").unwrap();
    
    // Create many tokens
    let mut tokens = Vec::new();
    for i in 0..100 {
        let token = UniversalToken {
            id: format!("token_{}", i),
            chain_id: "ethereum_goerli".to_string(),
            token_symbol: format!("TOKEN{}", i),
            token_address: format!("0xtoken{}", i),
            decimals: 18,
            total_supply: 1000000,
            owner_ledger: HashMap::new(),
            contract_state: HashMap::new(),
            created_at: current_timestamp(),
            updated_at: current_timestamp(),
        };
        tokens.push(token);
    }
    
    // Initialize with many tokens
    assert!(instance.initialize(tokens).is_ok());
    
    // Test query performance
    let start = std::time::Instant::now();
    for i in 0..50 {
        let _ = instance.get_balance(
            format!("0xaddress{}", i),
            format!("token_{}", i)
        );
    }
    let duration = start.elapsed();
    
    // Should complete within reasonable time
    assert!(duration.as_millis() < 1000);
}

/// Test concurrent operations
#[tokio::test]
async fn test_concurrent_operations() {
    let mut manager = StateMirrorManager::new();
    manager.add_chain("ethereum_goerli".to_string()).unwrap();
    manager.add_chain("solana_devnet".to_string()).unwrap();
    
    // Test concurrent balance updates
    let handles: Vec<_> = (0..10).map(|i| {
        let mut manager = manager.clone();
        tokio::spawn(async move {
            let instance = manager.get_instance("ethereum_goerli").unwrap();
            instance.update_balance(
                format!("0xaddress{}", i),
                "token_001".to_string(),
                1000 * (i as u128)
            )
        })
    }).collect();
    
    // Wait for all operations to complete
    for handle in handles {
        let result = handle.await.unwrap();
        assert!(result.is_ok());
    }
}

/// Test snapshot consistency
#[tokio::test]
async fn test_snapshot_consistency() {
    let mut manager = StateMirrorManager::new();
    manager.add_chain("ethereum_goerli".to_string()).unwrap();
    
    let instance = manager.get_instance("ethereum_goerli").unwrap();
    
    // Create test token
    let token = UniversalToken {
        id: "snapshot_test_token".to_string(),
        chain_id: "ethereum_goerli".to_string(),
        token_symbol: "SNAPSHOT".to_string(),
        token_address: "0xsnapshot".to_string(),
        decimals: 18,
        total_supply: 1000000,
        owner_ledger: HashMap::new(),
        contract_state: HashMap::new(),
        created_at: current_timestamp(),
        updated_at: current_timestamp(),
    };
    
    instance.add_token(token).unwrap();
    
    // Create snapshot
    let snapshot_result = instance.create_snapshot("ethereum_goerli".to_string()).unwrap();
    assert!(snapshot_result.success);
    
    let snapshot = snapshot_result.data.unwrap();
    assert_eq!(snapshot.chain_id, "ethereum_goerli");
    assert!(!snapshot.tokens.is_empty());
}

/// Create test tokens for integration tests
fn create_test_tokens() -> HashMap<String, Vec<UniversalToken>> {
    let mut tokens_by_chain = HashMap::new();
    
    // Ethereum tokens
    let eth_tokens = vec![
        UniversalToken {
            id: "eth_usdc_001".to_string(),
            chain_id: "ethereum_goerli".to_string(),
            token_symbol: "USDC".to_string(),
            token_address: "0xA0b86a33E6441b8c4C8C0d4CeB0aA1C2F4F4F4F4".to_string(),
            decimals: 6,
            total_supply: 1000000000,
            owner_ledger: HashMap::from([
                ("0x1234567890123456789012345678901234567890".to_string(), 1000000),
            ]),
            contract_state: HashMap::new(),
            created_at: current_timestamp(),
            updated_at: current_timestamp(),
        },
    ];
    tokens_by_chain.insert("ethereum_goerli".to_string(), eth_tokens);
    
    // Solana tokens
    let sol_tokens = vec![
        UniversalToken {
            id: "sol_usdc_001".to_string(),
            chain_id: "solana_devnet".to_string(),
            token_symbol: "USDC".to_string(),
            token_address: "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v".to_string(),
            decimals: 6,
            total_supply: 2000000000,
            owner_ledger: HashMap::from([
                ("9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM".to_string(), 1500000),
            ]),
            contract_state: HashMap::new(),
            created_at: current_timestamp(),
            updated_at: current_timestamp(),
        },
    ];
    tokens_by_chain.insert("solana_devnet".to_string(), sol_tokens);
    
    tokens_by_chain
}

/// Get current timestamp
fn current_timestamp() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_secs()
}

//! Ledgus State Mirror - Main Entry Point
//! 
//! This is the main entry point for the state mirror WASM runtime.

use anyhow::Result;
use std::collections::HashMap;
use state_mirror::{StateMirrorManager, UniversalToken, ChainStateSnapshot};
use serde_json;
use std::time::{SystemTime, UNIX_EPOCH};

/// Main function for state mirror service
fn main() -> Result<()> {
    println!("Starting Ledgus State Mirror...");
    
    let mut manager = StateMirrorManager::new();
    
    // Initialize with test chains
    let chains = vec!["ethereum_goerli", "solana_devnet", "polygon_mumbai"];
    for chain in chains {
        manager.add_chain(chain.to_string())?;
        println!("Added chain: {}", chain);
    }
    
    // Create some test tokens
    let test_tokens = create_test_tokens();
    
    // Process tokens for each chain
    for (chain_id, tokens) in test_tokens {
        manager.process_chain_state(chain_id.clone(), tokens)?;
        println!("Processed {} tokens for chain: {}", 
                manager.get_instance(&chain_id)?.get_chain_tokens(chain_id.clone())?.data.unwrap_or_default().len(),
                chain_id);
    }
    
    // Demonstrate querying
    demonstrate_queries(&mut manager)?;
    
    // Create snapshots
    let snapshots = manager.create_all_snapshots()?;
    println!("Created snapshots for {} chains", snapshots.len());
    
    // Export state
    export_state(&snapshots)?;
    
    println!("State Mirror service completed successfully!");
    Ok(())
}

/// Create test tokens for demonstration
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
                ("0x0987654321098765432109876543210987654321".to_string(), 2000000),
            ]),
            contract_state: HashMap::new(),
            created_at: current_timestamp(),
            updated_at: current_timestamp(),
        },
        UniversalToken {
            id: "eth_dai_001".to_string(),
            chain_id: "ethereum_goerli".to_string(),
            token_symbol: "DAI".to_string(),
            token_address: "0x6B175474E89094C44Da98b954EedeAC495271d0F".to_string(),
            decimals: 18,
            total_supply: 5000000000,
            owner_ledger: HashMap::from([
                ("0x1234567890123456789012345678901234567890".to_string(), 5000000000000000000000),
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
                ("5Q544fKrFoe6tsEbDfS8UtxwZqZ3DtHdGihf6A7f4Yt1".to_string(), 3000000),
            ]),
            contract_state: HashMap::new(),
            created_at: current_timestamp(),
            updated_at: current_timestamp(),
        },
        UniversalToken {
            id: "sol_sol_001".to_string(),
            chain_id: "solana_devnet".to_string(),
            token_symbol: "SOL".to_string(),
            token_address: "So11111111111111111111111111111111111111112".to_string(),
            decimals: 9,
            total_supply: 500000000,
            owner_ledger: HashMap::from([
                ("9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM".to_string(), 1000000000),
            ]),
            contract_state: HashMap::new(),
            created_at: current_timestamp(),
            updated_at: current_timestamp(),
        },
    ];
    tokens_by_chain.insert("solana_devnet".to_string(), sol_tokens);
    
    // Polygon tokens
    let polygon_tokens = vec![
        UniversalToken {
            id: "poly_usdc_001".to_string(),
            chain_id: "polygon_mumbai".to_string(),
            token_symbol: "USDC".to_string(),
            token_address: "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174".to_string(),
            decimals: 6,
            total_supply: 500000000,
            owner_ledger: HashMap::from([
                ("0x1234567890123456789012345678901234567890".to_string(), 500000),
            ]),
            contract_state: HashMap::new(),
            created_at: current_timestamp(),
            updated_at: current_timestamp(),
        },
    ];
    tokens_by_chain.insert("polygon_mumbai".to_string(), polygon_tokens);
    
    tokens_by_chain
}

/// Demonstrate various queries
fn demonstrate_queries(manager: &mut StateMirrorManager) -> Result<()> {
    println!("\n=== Demonstrating Queries ===");
    
    // Query USDC balance across all chains
    let test_address = "0x1234567890123456789012345678901234567890".to_string();
    let usdc_balances = manager.query_balance(test_address.clone(), "USDC".to_string())?;
    
    println!("USDC balances for address {}: {}", test_address, usdc_balances.len());
    for (i, result) in usdc_balances.iter().enumerate() {
        if result.success {
            println!("  Chain {}: {} USDC", i + 1, result.data.unwrap_or(0));
        } else {
            println!("  Chain {}: Error - {}", i + 1, result.error.as_ref().unwrap_or(&"Unknown error".to_string()));
        }
    }
    
    // Query SOL balance
    let sol_balances = manager.query_balance(test_address.clone(), "SOL".to_string())?;
    println!("SOL balances for address {}: {}", test_address, sol_balances.len());
    
    // Query DAI balance
    let dai_balances = manager.query_balance(test_address.clone(), "DAI".to_string())?;
    println!("DAI balances for address {}: {}", test_address, dai_balances.len());
    
    Ok(())
}

/// Export state to JSON file
fn export_state(snapshots: &HashMap<String, ChainStateSnapshot>) -> Result<()> {
    let export_data = serde_json::to_string_pretty(snapshots)?;
    std::fs::write("state_mirror_export.json", export_data)?;
    println!("State exported to state_mirror_export.json");
    Ok(())
}

/// Get current timestamp
fn current_timestamp() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_secs()
}

#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    fn test_create_test_tokens() {
        let tokens = create_test_tokens();
        assert_eq!(tokens.len(), 3);
        assert!(tokens.contains_key("ethereum_goerli"));
        assert!(tokens.contains_key("solana_devnet"));
        assert!(tokens.contains_key("polygon_mumbai"));
    }
    
    #[test]
    fn test_current_timestamp() {
        let ts = current_timestamp();
        assert!(ts > 0);
    }
}

#!/usr/bin/env python3
"""
Ledgus Cursor Query Layer

Provides unified interface for querying cross-chain state and simulations.
This is the main interface for interacting with the Ledgus system.
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
import requests
from datetime import datetime
import time


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class UniversalToken:
    """Universal token representation across all chains"""
    id: str
    chain_id: str
    token_symbol: str
    token_address: str
    decimals: int
    total_supply: int
    owner_ledger: Dict[str, int]
    contract_state: Dict[str, Any]
    created_at: int
    updated_at: int


@dataclass
class ChainState:
    """Chain state representation"""
    chain_id: str
    block_number: int
    block_hash: str
    timestamp: int
    tokens: List[UniversalToken]
    balances: Dict[str, Dict[str, int]]


@dataclass
class SwapPath:
    """Swap path representation"""
    steps: List[Dict[str, Any]]
    total_fee: int
    output_amount: int
    slippage: float
    success_rate: float


@dataclass
class SwapSimulation:
    """Swap simulation result"""
    request: Dict[str, Any]
    best_path: SwapPath
    alternative_paths: List[SwapPath]
    feasible: bool
    estimated_time: int
    risk_score: float
    gas_estimate: int
    success_probability: float


class LedgusQuery:
    """Main query interface for Ledgus system"""
    
    def __init__(self, 
                 consensus_ingestor_url: str = "http://localhost:8000",
                 state_mirror_url: str = "http://localhost:8001", 
                 swap_simulator_url: str = "http://localhost:8080"):
        """
        Initialize Ledgus query interface
        
        Args:
            consensus_ingestor_url: URL for consensus ingestor service
            state_mirror_url: URL for state mirror service  
            swap_simulator_url: URL for swap simulator service
        """
        self.consensus_ingestor_url = consensus_ingestor_url
        self.state_mirror_url = state_mirror_url
        self.swap_simulator_url = swap_simulator_url
        self.session = requests.Session()
        
        # Set default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'Ledgus-Cursor-Query/1.0'
        })
    
    def get_balance(self, address: str, token_symbol: str, chain_id: str) -> Optional[int]:
        """
        Get token balance for an address
        
        Args:
            address: Wallet address
            token_symbol: Token symbol (e.g., 'USDC', 'ETH')
            chain_id: Chain identifier (e.g., 'ethereum_goerli')
            
        Returns:
            Token balance or None if not found
        """
        try:
            # Query state mirror for balance
            response = self.session.get(
                f"{self.state_mirror_url}/balance",
                params={
                    'address': address,
                    'token_symbol': token_symbol,
                    'chain_id': chain_id
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('balance')
            else:
                logger.warning(f"Failed to get balance: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting balance: {e}")
            return None
    
    def get_token_info(self, token_symbol: str, chain_id: str) -> Optional[UniversalToken]:
        """
        Get token information
        
        Args:
            token_symbol: Token symbol
            chain_id: Chain identifier
            
        Returns:
            UniversalToken object or None
        """
        try:
            response = self.session.get(
                f"{self.state_mirror_url}/token",
                params={
                    'symbol': token_symbol,
                    'chain_id': chain_id
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return UniversalToken(**data)
            else:
                logger.warning(f"Failed to get token info: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting token info: {e}")
            return None
    
    def get_chain_state(self, chain_id: str) -> Optional[ChainState]:
        """
        Get current chain state
        
        Args:
            chain_id: Chain identifier
            
        Returns:
            ChainState object or None
        """
        try:
            response = self.session.get(
                f"{self.state_mirror_url}/chain_state",
                params={'chain_id': chain_id},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return ChainState(**data)
            else:
                logger.warning(f"Failed to get chain state: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting chain state: {e}")
            return None
    
    def simulate_swap(self, 
                     from_token: str, 
                     from_chain: str, 
                     to_token: str, 
                     to_chain: str, 
                     amount: int,
                     slippage_tolerance: float = 0.01,
                     max_fee: Optional[int] = None,
                     user_address: str = "0x0000000000000000000000000000000000000000") -> Optional[SwapSimulation]:
        """
        Simulate a cross-chain token swap
        
        Args:
            from_token: Source token symbol
            from_chain: Source chain identifier
            to_token: Destination token symbol
            to_chain: Destination chain identifier
            amount: Amount to swap (in token's smallest unit)
            slippage_tolerance: Maximum acceptable slippage (default: 0.01 = 1%)
            max_fee: Maximum fee willing to pay
            user_address: User's wallet address
            
        Returns:
            SwapSimulation object or None
        """
        try:
            request_data = {
                'from_token': from_token,
                'from_chain': from_chain,
                'to_token': to_token,
                'to_chain': to_chain,
                'amount': str(amount),
                'slippage_tolerance': str(slippage_tolerance),
                'max_fee': str(max_fee) if max_fee else str(amount // 100),  # Default 1% of amount
                'user_address': user_address
            }
            
            response = self.session.post(
                f"{self.swap_simulator_url}/simulate",
                json=request_data,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return SwapSimulation(**data)
            else:
                logger.warning(f"Failed to simulate swap: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error simulating swap: {e}")
            return None
    
    def get_available_tokens(self, chain_id: str) -> List[UniversalToken]:
        """
        Get all available tokens for a chain
        
        Args:
            chain_id: Chain identifier
            
        Returns:
            List of UniversalToken objects
        """
        try:
            response = self.session.get(
                f"{self.state_mirror_url}/tokens",
                params={'chain_id': chain_id},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return [UniversalToken(**token) for token in data]
            else:
                logger.warning(f"Failed to get available tokens: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error getting available tokens: {e}")
            return []
    
    def get_swap_paths(self, 
                      from_token: str, 
                      from_chain: str, 
                      to_token: str, 
                      to_chain: str) -> List[SwapPath]:
        """
        Get all possible swap paths
        
        Args:
            from_token: Source token symbol
            from_chain: Source chain identifier
            to_token: Destination token symbol
            to_chain: Destination chain identifier
            
        Returns:
            List of SwapPath objects
        """
        try:
            response = self.session.get(
                f"{self.swap_simulator_url}/paths",
                params={
                    'from_token': from_token,
                    'from_chain': from_chain,
                    'to_token': to_token,
                    'to_chain': to_chain
                },
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                return [SwapPath(**path) for path in data]
            else:
                logger.warning(f"Failed to get swap paths: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error getting swap paths: {e}")
            return []
    
    def get_system_status(self) -> Dict[str, Any]:
        """
        Get overall system status
        
        Returns:
            System status information
        """
        status = {
            'timestamp': int(time.time()),
            'services': {},
            'overall_status': 'unknown'
        }
        
        # Check consensus ingestor
        try:
            response = self.session.get(f"{self.consensus_ingestor_url}/health", timeout=5)
            status['services']['consensus_ingestor'] = {
                'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                'response_time': response.elapsed.total_seconds()
            }
        except Exception as e:
            status['services']['consensus_ingestor'] = {
                'status': 'unreachable',
                'error': str(e)
            }
        
        # Check state mirror
        try:
            response = self.session.get(f"{self.state_mirror_url}/health", timeout=5)
            status['services']['state_mirror'] = {
                'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                'response_time': response.elapsed.total_seconds()
            }
        except Exception as e:
            status['services']['state_mirror'] = {
                'status': 'unreachable',
                'error': str(e)
            }
        
        # Check swap simulator
        try:
            response = self.session.get(f"{self.swap_simulator_url}/health", timeout=5)
            status['services']['swap_simulator'] = {
                'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                'response_time': response.elapsed.total_seconds()
            }
        except Exception as e:
            status['services']['swap_simulator'] = {
                'status': 'unreachable',
                'error': str(e)
            }
        
        # Determine overall status
        service_statuses = [service['status'] for service in status['services'].values()]
        if all(status == 'healthy' for status in service_statuses):
            status['overall_status'] = 'healthy'
        elif any(status == 'healthy' for status in service_statuses):
            status['overall_status'] = 'degraded'
        else:
            status['overall_status'] = 'unhealthy'
        
        return status
    
    def get_chain_statistics(self, chain_id: str) -> Dict[str, Any]:
        """
        Get statistics for a specific chain
        
        Args:
            chain_id: Chain identifier
            
        Returns:
            Chain statistics
        """
        try:
            response = self.session.get(
                f"{self.state_mirror_url}/stats",
                params={'chain_id': chain_id},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.warning(f"Failed to get chain statistics: {response.status_code}")
                return {}
                
        except Exception as e:
            logger.error(f"Error getting chain statistics: {e}")
            return {}
    
    def export_state(self, filename: Optional[str] = None) -> str:
        """
        Export current system state to file
        
        Args:
            filename: Output filename (optional)
            
        Returns:
            Path to exported file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ledgus_state_export_{timestamp}.json"
        
        try:
            # Get all chain states
            chains = ['ethereum_goerli', 'solana_devnet', 'polygon_mumbai']
            export_data = {
                'timestamp': int(time.time()),
                'chains': {}
            }
            
            for chain_id in chains:
                chain_state = self.get_chain_state(chain_id)
                if chain_state:
                    export_data['chains'][chain_id] = asdict(chain_state)
            
            # Write to file
            with open(filename, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            logger.info(f"State exported to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error exporting state: {e}")
            return ""
    
    def close(self):
        """Close the query interface and cleanup resources"""
        self.session.close()


# Example usage and testing
def main():
    """Example usage of Ledgus query interface"""
    print("Ledgus Cursor Query Layer - Example Usage")
    print("=" * 50)
    
    # Initialize query interface
    query = LedgusQuery()
    
    try:
        # Check system status
        print("Checking system status...")
        status = query.get_system_status()
        print(f"Overall Status: {status['overall_status']}")
        
        for service, info in status['services'].items():
            print(f"  {service}: {info['status']}")
        
        # Get available tokens
        print("\nGetting available tokens...")
        tokens = query.get_available_tokens("ethereum_goerli")
        print(f"Found {len(tokens)} tokens on Ethereum Goerli")
        
        for token in tokens[:3]:  # Show first 3
            print(f"  {token.token_symbol} ({token.chain_id})")
        
        # Simulate a cross-chain swap
        print("\nSimulating cross-chain swap...")
        swap_result = query.simulate_swap(
            from_token="USDC",
            from_chain="ethereum_goerli",
            to_token="SOL",
            to_chain="solana_devnet",
            amount=10000000,  # 10 USDC
            slippage_tolerance=0.01
        )
        
        if swap_result:
            print(f"Swap Feasible: {swap_result.feasible}")
            if swap_result.feasible:
                print(f"Output Amount: {swap_result.best_path.output_amount}")
                print(f"Success Rate: {swap_result.best_path.success_rate:.2%}")
                print(f"Risk Score: {swap_result.risk_score:.2f}")
                print(f"Estimated Time: {swap_result.estimated_time} seconds")
        else:
            print("Swap simulation failed")
        
        # Get chain statistics
        print("\nGetting chain statistics...")
        stats = query.get_chain_statistics("ethereum_goerli")
        if stats:
            print(f"Chain Statistics: {json.dumps(stats, indent=2)}")
        
        # Export state
        print("\nExporting system state...")
        export_file = query.export_state()
        if export_file:
            print(f"State exported to: {export_file}")
        
    except Exception as e:
        print(f"Error in example usage: {e}")
    
    finally:
        query.close()


if __name__ == "__main__":
    main()

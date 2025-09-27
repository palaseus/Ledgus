#!/usr/bin/env python3
"""
Ledgus Consensus Ingestor - Main Entry Point

This module serves as the main entry point for the consensus ingestor,
handling multi-chain block ingestion and state processing.
"""

import asyncio
import json
import logging
from typing import Dict, List
from block_parser import ConsensusIngestor, ChainType, ChainState
import argparse
import sys


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('consensus_ingestor.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class ConsensusIngestorService:
    """Service wrapper for consensus ingestor with enhanced functionality"""
    
    def __init__(self):
        self.ingestor = ConsensusIngestor()
        self.running = False
        self.ingestion_interval = 30  # seconds
    
    async def start_ingestion(self, chains: List[str] = None, block_count: int = 5):
        """Start continuous ingestion from specified chains"""
        if chains is None:
            chains = ["ethereum", "solana", "polygon"]
        
        self.running = True
        logger.info(f"Starting consensus ingestion for chains: {chains}")
        
        while self.running:
            try:
                for chain in chains:
                    chain_type = ChainType(chain)
                    await self._ingest_chain(chain_type, block_count)
                
                logger.info(f"Completed ingestion cycle. Waiting {self.ingestion_interval}s...")
                await asyncio.sleep(self.ingestion_interval)
                
            except Exception as e:
                logger.error(f"Ingestion error: {e}")
                await asyncio.sleep(5)  # Short delay before retry
    
    async def _ingest_chain(self, chain_type: ChainType, block_count: int):
        """Ingest a single chain"""
        try:
            logger.info(f"Ingesting {chain_type.value}...")
            state = await self.ingestor.ingest_chain_state(chain_type, block_count)
            
            # Validate consensus
            is_valid = self.ingestor.validate_consensus(chain_type)
            if not is_valid:
                logger.warning(f"Consensus validation failed for {chain_type.value}")
            
            # Log state summary
            logger.info(f"{chain_type.value} state: Block {state.latest_block.block_number}, "
                       f"Balances: {len(state.token_balances)} addresses")
            
        except Exception as e:
            logger.error(f"Failed to ingest {chain_type.value}: {e}")
    
    def stop_ingestion(self):
        """Stop the ingestion service"""
        self.running = False
        logger.info("Stopping consensus ingestion...")
    
    async def get_chain_states(self) -> Dict[str, ChainState]:
        """Get current chain states"""
        return self.ingestor.chain_states
    
    async def export_state(self, filename: str = "chain_states.json"):
        """Export current chain states to JSON file"""
        states = await self.get_chain_states()
        
        # Convert to serializable format
        export_data = {}
        for chain_id, state in states.items():
            export_data[chain_id] = {
                "chain_id": state.chain_id,
                "latest_block": {
                    "block_number": state.latest_block.block_number,
                    "block_hash": state.latest_block.block_hash,
                    "timestamp": state.latest_block.timestamp
                },
                "token_balances": state.token_balances,
                "contract_states": state.contract_states
            }
        
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        logger.info(f"Chain states exported to {filename}")
    
    async def run_test_scenario(self):
        """Run the test scenario: reading latest 5 blocks from Ethereum testnet"""
        logger.info("Running test scenario: Ethereum testnet block ingestion")
        
        try:
            # Ingest Ethereum testnet
            eth_state = await self.ingestor.ingest_chain_state(ChainType.ETHEREUM, 5)
            
            logger.info(f"Test scenario completed:")
            logger.info(f"  Chain: {eth_state.chain_id}")
            logger.info(f"  Latest block: {eth_state.latest_block.block_number}")
            logger.info(f"  Block hash: {eth_state.latest_block.block_hash}")
            logger.info(f"  Timestamp: {eth_state.latest_block.timestamp}")
            logger.info(f"  Token balances: {len(eth_state.token_balances)} addresses")
            
            # Show sample token balances
            sample_balances = list(eth_state.token_balances.items())[:3]
            for address, tokens in sample_balances:
                logger.info(f"  Address {address[:10]}... has {len(tokens)} token types")
            
            # Validate consensus
            is_valid = self.ingestor.validate_consensus(ChainType.ETHEREUM)
            logger.info(f"  Consensus valid: {is_valid}")
            
            return eth_state
            
        except Exception as e:
            logger.error(f"Test scenario failed: {e}")
            return None


async def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Ledgus Consensus Ingestor")
    parser.add_argument("--mode", choices=["test", "continuous", "single"], 
                       default="test", help="Ingestion mode")
    parser.add_argument("--chains", nargs="+", 
                       choices=["ethereum", "solana", "polygon"],
                       default=["ethereum"], help="Chains to ingest")
    parser.add_argument("--blocks", type=int, default=5, 
                       help="Number of blocks to ingest")
    parser.add_argument("--interval", type=int, default=30,
                       help="Ingestion interval in seconds (continuous mode)")
    parser.add_argument("--export", type=str, 
                       help="Export chain states to file")
    
    args = parser.parse_args()
    
    service = ConsensusIngestorService()
    
    try:
        if args.mode == "test":
            logger.info("Running test scenario...")
            await service.run_test_scenario()
            
        elif args.mode == "continuous":
            logger.info("Starting continuous ingestion...")
            await service.start_ingestion(args.chains, args.blocks)
            
        elif args.mode == "single":
            logger.info("Running single ingestion...")
            for chain in args.chains:
                chain_type = ChainType(chain)
                await service._ingest_chain(chain_type, args.blocks)
        
        # Export if requested
        if args.export:
            await service.export_state(args.export)
            
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
        service.stop_ingestion()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

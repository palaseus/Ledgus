"""
Block Parser for Multi-Chain Consensus Ingestion

Handles parsing of blocks, transactions, and Merkle proofs from:
- Ethereum (Goerli testnet)
- Solana (Devnet)
- Polygon (Mumbai testnet)
"""

import json
import hashlib
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import asyncio
import aiohttp
from web3 import Web3
from solana.rpc.async_api import AsyncClient
from solana.rpc.types import TxOpts
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ed25519
import base58


class ChainType(Enum):
    ETHEREUM = "ethereum"
    SOLANA = "solana"
    POLYGON = "polygon"


@dataclass
class UniversalToken:
    """Universal token representation across all chains"""
    chain_id: str
    token_symbol: str
    token_address: str
    decimals: int
    total_supply: int
    owner_ledger: Dict[str, int]  # address -> balance
    contract_state: Dict[str, Any]


@dataclass
class BlockHeader:
    """Standardized block header across chains"""
    chain_id: str
    block_number: int
    block_hash: str
    parent_hash: str
    timestamp: int
    merkle_root: str
    validator: str
    difficulty: Optional[int] = None
    nonce: Optional[str] = None


@dataclass
class Transaction:
    """Standardized transaction representation"""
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


@dataclass
class ChainState:
    """Deterministic chain state object"""
    chain_id: str
    latest_block: BlockHeader
    token_balances: Dict[str, Dict[str, int]]  # address -> token -> balance
    contract_states: Dict[str, Dict[str, Any]]
    merkle_proofs: List[Dict[str, Any]]


class EthereumParser:
    """Ethereum block and transaction parser"""
    
    def __init__(self, rpc_url: str = "https://goerli.infura.io/v3/YOUR_PROJECT_ID"):
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        self.chain_id = "ethereum_goerli"
    
    async def get_latest_blocks(self, count: int = 5) -> List[BlockHeader]:
        """Get latest N blocks from Ethereum"""
        latest_block = self.w3.eth.block_number
        blocks = []
        
        for i in range(count):
            block_num = latest_block - i
            block = self.w3.eth.get_block(block_num, full_transactions=True)
            
            header = BlockHeader(
                chain_id=self.chain_id,
                block_number=block.number,
                block_hash=block.hash.hex(),
                parent_hash=block.parentHash.hex(),
                timestamp=block.timestamp,
                merkle_root=block.transactionsRoot.hex(),
                validator=block.miner,
                difficulty=block.difficulty,
                nonce=block.nonce.hex()
            )
            blocks.append(header)
        
        return blocks
    
    async def parse_transactions(self, block_number: int) -> List[Transaction]:
        """Parse transactions from a specific block"""
        block = self.w3.eth.get_block(block_number, full_transactions=True)
        transactions = []
        
        for tx in block.transactions:
            receipt = self.w3.eth.get_transaction_receipt(tx.hash)
            
            # Parse token transfers from logs
            token_transfers = self._extract_token_transfers(receipt.logs)
            
            transaction = Transaction(
                tx_hash=tx.hash.hex(),
                from_address=tx['from'],
                to_address=tx.to or "",
                value=tx.value,
                gas_used=receipt.gasUsed,
                gas_price=tx.gasPrice,
                nonce=tx.nonce,
                block_number=block_number,
                status="success" if receipt.status == 1 else "failed",
                logs=[log for log in receipt.logs],
                token_transfers=token_transfers
            )
            transactions.append(transaction)
        
        return transactions
    
    def _extract_token_transfers(self, logs: List) -> List[Dict[str, Any]]:
        """Extract ERC-20 token transfers from transaction logs"""
        transfers = []
        
        # ERC-20 Transfer event signature
        transfer_topic = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
        
        for log in logs:
            if len(log.topics) >= 3 and log.topics[0].hex() == transfer_topic:
                from_addr = "0x" + log.topics[1].hex()[-40:]
                to_addr = "0x" + log.topics[2].hex()[-40:]
                amount = int(log.data, 16)
                
                transfers.append({
                    "from": from_addr,
                    "to": to_addr,
                    "amount": amount,
                    "token": log.address
                })
        
        return transfers
    
    def validate_merkle_proof(self, block_hash: str, merkle_proof: List[str]) -> bool:
        """Validate Merkle proof for a block"""
        # Simplified Merkle proof validation
        # In production, this would use proper Merkle tree validation
        return len(merkle_proof) > 0


class SolanaParser:
    """Solana block and transaction parser"""
    
    def __init__(self, rpc_url: str = "https://api.devnet.solana.com"):
        self.client = AsyncClient(rpc_url)
        self.chain_id = "solana_devnet"
    
    async def get_latest_blocks(self, count: int = 5) -> List[BlockHeader]:
        """Get latest N blocks from Solana"""
        latest_slot = await self.client.get_slot()
        blocks = []
        
        for i in range(count):
            slot = latest_slot - i
            block = await self.client.get_block(slot)
            
            if block.value:
                header = BlockHeader(
                    chain_id=self.chain_id,
                    block_number=slot,
                    block_hash=block.value.blockhash,
                    parent_hash=block.value.previous_blockhash,
                    timestamp=block.value.block_time or 0,
                    merkle_root=block.value.blockhash,  # Solana uses blockhash as root
                    validator=block.value.rewards[0].pubkey if block.value.rewards else ""
                )
                blocks.append(header)
        
        return blocks
    
    async def parse_transactions(self, slot: int) -> List[Transaction]:
        """Parse transactions from a specific slot"""
        block = await self.client.get_block(slot)
        transactions = []
        
        if block.value and block.value.transactions:
            for tx_data in block.value.transactions:
                if tx_data.transaction:
                    tx = tx_data.transaction
                    meta = tx_data.meta
                    
                    # Extract token transfers from pre/post token balances
                    token_transfers = self._extract_token_transfers(meta)
                    
                    transaction = Transaction(
                        tx_hash=tx.signatures[0] if tx.signatures else "",
                        from_address=tx.message.account_keys[0] if tx.message.account_keys else "",
                        to_address=tx.message.account_keys[1] if len(tx.message.account_keys) > 1 else "",
                        value=0,  # Solana uses lamports, not wei
                        gas_used=meta.fee if meta else 0,
                        gas_price=0,  # Solana doesn't use gas price
                        nonce=0,  # Solana doesn't use nonces
                        block_number=slot,
                        status="success" if meta and meta.err is None else "failed",
                        logs=[],  # Solana logs are different
                        token_transfers=token_transfers
                    )
                    transactions.append(transaction)
        
        return transactions
    
    def _extract_token_transfers(self, meta) -> List[Dict[str, Any]]:
        """Extract SPL token transfers from transaction metadata"""
        transfers = []
        
        if meta and hasattr(meta, 'pre_token_balances') and hasattr(meta, 'post_token_balances'):
            # Compare pre and post balances to find transfers
            pre_balances = {f"{b.account_index}_{b.mint}": b.ui_token_amount.amount 
                           for b in meta.pre_token_balances or []}
            post_balances = {f"{b.account_index}_{b.mint}": b.ui_token_amount.amount 
                           for b in meta.post_token_balances or []}
            
            for key, pre_amount in pre_balances.items():
                post_amount = post_balances.get(key, 0)
                if pre_amount != post_amount:
                    transfers.append({
                        "account_index": key.split('_')[0],
                        "mint": key.split('_')[1],
                        "amount_change": int(post_amount) - int(pre_amount)
                    })
        
        return transfers


class PolygonParser:
    """Polygon block and transaction parser"""
    
    def __init__(self, rpc_url: str = "https://polygon-mumbai.g.alchemy.com/v2/YOUR_API_KEY"):
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        self.chain_id = "polygon_mumbai"
    
    async def get_latest_blocks(self, count: int = 5) -> List[BlockHeader]:
        """Get latest N blocks from Polygon"""
        latest_block = self.w3.eth.block_number
        blocks = []
        
        for i in range(count):
            block_num = latest_block - i
            block = self.w3.eth.get_block(block_num, full_transactions=True)
            
            header = BlockHeader(
                chain_id=self.chain_id,
                block_number=block.number,
                block_hash=block.hash.hex(),
                parent_hash=block.parentHash.hex(),
                timestamp=block.timestamp,
                merkle_root=block.transactionsRoot.hex(),
                validator=block.miner,
                difficulty=block.difficulty,
                nonce=block.nonce.hex()
            )
            blocks.append(header)
        
        return blocks
    
    async def parse_transactions(self, block_number: int) -> List[Transaction]:
        """Parse transactions from a specific block"""
        block = self.w3.eth.get_block(block_number, full_transactions=True)
        transactions = []
        
        for tx in block.transactions:
            receipt = self.w3.eth.get_transaction_receipt(tx.hash)
            
            # Parse token transfers from logs
            token_transfers = self._extract_token_transfers(receipt.logs)
            
            transaction = Transaction(
                tx_hash=tx.hash.hex(),
                from_address=tx['from'],
                to_address=tx.to or "",
                value=tx.value,
                gas_used=receipt.gasUsed,
                gas_price=tx.gasPrice,
                nonce=tx.nonce,
                block_number=block_number,
                status="success" if receipt.status == 1 else "failed",
                logs=[log for log in receipt.logs],
                token_transfers=token_transfers
            )
            transactions.append(transaction)
        
        return transactions
    
    def _extract_token_transfers(self, logs: List) -> List[Dict[str, Any]]:
        """Extract ERC-20 token transfers from transaction logs"""
        transfers = []
        
        # ERC-20 Transfer event signature
        transfer_topic = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
        
        for log in logs:
            if len(log.topics) >= 3 and log.topics[0].hex() == transfer_topic:
                from_addr = "0x" + log.topics[1].hex()[-40:]
                to_addr = "0x" + log.topics[2].hex()[-40:]
                amount = int(log.data, 16)
                
                transfers.append({
                    "from": from_addr,
                    "to": to_addr,
                    "amount": amount,
                    "token": log.address
                })
        
        return transfers


class ConsensusIngestor:
    """Main consensus ingestion orchestrator"""
    
    def __init__(self):
        self.ethereum_parser = EthereumParser()
        self.solana_parser = SolanaParser()
        self.polygon_parser = PolygonParser()
        self.chain_states: Dict[str, ChainState] = {}
    
    async def ingest_chain_state(self, chain_type: ChainType, block_count: int = 5) -> ChainState:
        """Ingest and process chain state for a specific blockchain"""
        
        if chain_type == ChainType.ETHEREUM:
            parser = self.ethereum_parser
        elif chain_type == ChainType.SOLANA:
            parser = self.solana_parser
        elif chain_type == ChainType.POLYGON:
            parser = self.polygon_parser
        else:
            raise ValueError(f"Unsupported chain type: {chain_type}")
        
        # Get latest blocks
        blocks = await parser.get_latest_blocks(block_count)
        latest_block = blocks[0] if blocks else None
        
        if not latest_block:
            raise ValueError(f"No blocks found for {chain_type.value}")
        
        # Parse transactions from latest block
        transactions = await parser.parse_transactions(latest_block.block_number)
        
        # Calculate token balances
        token_balances = self._calculate_token_balances(transactions)
        
        # Build chain state
        chain_state = ChainState(
            chain_id=latest_block.chain_id,
            latest_block=latest_block,
            token_balances=token_balances,
            contract_states={},
            merkle_proofs=[]
        )
        
        self.chain_states[chain_type.value] = chain_state
        return chain_state
    
    def _calculate_token_balances(self, transactions: List[Transaction]) -> Dict[str, Dict[str, int]]:
        """Calculate token balances from transactions"""
        balances = {}
        
        for tx in transactions:
            for transfer in tx.token_transfers:
                from_addr = transfer.get("from", "")
                to_addr = transfer.get("to", "")
                amount = transfer.get("amount", 0)
                token = transfer.get("token", "")
                
                if from_addr:
                    if from_addr not in balances:
                        balances[from_addr] = {}
                    if token not in balances[from_addr]:
                        balances[from_addr][token] = 0
                    balances[from_addr][token] -= amount
                
                if to_addr:
                    if to_addr not in balances:
                        balances[to_addr] = {}
                    if token not in balances[to_addr]:
                        balances[to_addr][token] = 0
                    balances[to_addr][token] += amount
        
        return balances
    
    async def get_universal_tokens(self) -> List[UniversalToken]:
        """Get universal token representation across all chains"""
        universal_tokens = []
        
        for chain_id, state in self.chain_states.items():
            for address, token_balances in state.token_balances.items():
                for token_address, balance in token_balances.items():
                    if balance > 0:  # Only include tokens with positive balance
                        universal_token = UniversalToken(
                            chain_id=chain_id,
                            token_symbol=self._get_token_symbol(token_address, chain_id),
                            token_address=token_address,
                            decimals=18,  # Default, would be fetched from contract
                            total_supply=0,  # Would be fetched from contract
                            owner_ledger={address: balance},
                            contract_state={}
                        )
                        universal_tokens.append(universal_token)
        
        return universal_tokens
    
    def _get_token_symbol(self, token_address: str, chain_id: str) -> str:
        """Get token symbol from address (simplified)"""
        # In production, this would query the token contract
        symbol_map = {
            "0xA0b86a33E6441b8c4C8C0d4CeB0aA1C2F4F4F4F4": "USDC",
            "0xdAC17F958D2ee523a2206206994597C13D831ec7": "USDT",
            "0x6B175474E89094C44Da98b954EedeAC495271d0F": "DAI"
        }
        return symbol_map.get(token_address, "UNKNOWN")
    
    def validate_consensus(self, chain_type: ChainType) -> bool:
        """Validate consensus integrity for a chain"""
        if chain_type.value not in self.chain_states:
            return False
        
        state = self.chain_states[chain_type.value]
        
        # Basic validation checks
        if not state.latest_block:
            return False
        
        if not state.token_balances:
            return False
        
        # Validate block hash consistency
        if state.latest_block.block_hash == state.latest_block.parent_hash:
            return False
        
        return True


# Example usage and testing
async def main():
    """Example usage of the consensus ingestor"""
    ingestor = ConsensusIngestor()
    
    print("Starting consensus ingestion...")
    
    # Ingest from Ethereum
    try:
        eth_state = await ingestor.ingest_chain_state(ChainType.ETHEREUM, 5)
        print(f"Ethereum state ingested: {eth_state.chain_id}")
        print(f"Latest block: {eth_state.latest_block.block_number}")
        print(f"Token balances: {len(eth_state.token_balances)} addresses")
    except Exception as e:
        print(f"Ethereum ingestion failed: {e}")
    
    # Ingest from Solana
    try:
        sol_state = await ingestor.ingest_chain_state(ChainType.SOLANA, 5)
        print(f"Solana state ingested: {sol_state.chain_id}")
        print(f"Latest block: {sol_state.latest_block.block_number}")
        print(f"Token balances: {len(sol_state.token_balances)} addresses")
    except Exception as e:
        print(f"Solana ingestion failed: {e}")
    
    # Get universal tokens
    universal_tokens = await ingestor.get_universal_tokens()
    print(f"Universal tokens found: {len(universal_tokens)}")
    
    for token in universal_tokens[:3]:  # Show first 3
        print(f"Token: {token.token_symbol} on {token.chain_id}")
        print(f"  Address: {token.token_address}")
        print(f"  Owners: {len(token.owner_ledger)}")


if __name__ == "__main__":
    asyncio.run(main())

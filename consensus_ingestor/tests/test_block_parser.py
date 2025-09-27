"""
Comprehensive test suite for block parser functionality

Tests cover:
- Block parsing for all supported chains
- Transaction parsing and validation
- Token transfer extraction
- Merkle proof validation
- Edge cases and error handling
- Malformed data handling
- Consensus validation
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from typing import List, Dict, Any
import json

from block_parser import (
    EthereumParser, SolanaParser, PolygonParser, ConsensusIngestor,
    ChainType, BlockHeader, Transaction, ChainState, UniversalToken
)


class TestEthereumParser:
    """Test suite for Ethereum block parser"""
    
    @pytest.fixture
    def ethereum_parser(self):
        """Create Ethereum parser instance"""
        return EthereumParser()
    
    @pytest.fixture
    def mock_ethereum_block(self):
        """Mock Ethereum block data"""
        return {
            'number': 12345,
            'hash': '0x1234567890abcdef',
            'parentHash': '0xabcdef1234567890',
            'timestamp': 1640995200,
            'transactionsRoot': '0xmerkle123456',
            'miner': '0xminer123456789',
            'difficulty': 1000000,
            'nonce': '0x1234567890abcdef',
            'transactions': [
                {
                    'hash': '0xtx123456',
                    'from': '0xfrom123456',
                    'to': '0xto123456',
                    'value': 1000000000000000000,  # 1 ETH
                    'gasPrice': 20000000000,  # 20 gwei
                    'nonce': 42
                }
            ]
        }
    
    @pytest.fixture
    def mock_ethereum_receipt(self):
        """Mock Ethereum transaction receipt"""
        return {
            'gasUsed': 21000,
            'status': 1,
            'logs': [
                {
                    'topics': ['0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'],
                    'data': '0x0000000000000000000000000000000000000000000000000000000000000000',
                    'address': '0xusdc123456'
                }
            ]
        }
    
    @pytest.mark.asyncio
    async def test_get_latest_blocks(self, ethereum_parser, mock_ethereum_block):
        """Test getting latest blocks from Ethereum"""
        with patch.object(ethereum_parser.w3.eth, 'block_number', return_value=12345):
            with patch.object(ethereum_parser.w3.eth, 'get_block', return_value=mock_ethereum_block):
                blocks = await ethereum_parser.get_latest_blocks(5)
                
                assert len(blocks) == 5
                assert all(isinstance(block, BlockHeader) for block in blocks)
                assert blocks[0].chain_id == "ethereum_goerli"
                assert blocks[0].block_number == 12345
    
    @pytest.mark.asyncio
    async def test_parse_transactions(self, ethereum_parser, mock_ethereum_block, mock_ethereum_receipt):
        """Test parsing transactions from Ethereum block"""
        with patch.object(ethereum_parser.w3.eth, 'get_block', return_value=mock_ethereum_block):
            with patch.object(ethereum_parser.w3.eth, 'get_transaction_receipt', return_value=mock_ethereum_receipt):
                transactions = await ethereum_parser.parse_transactions(12345)
                
                assert len(transactions) == 1
                assert isinstance(transactions[0], Transaction)
                assert transactions[0].tx_hash == '0xtx123456'
                assert transactions[0].from_address == '0xfrom123456'
                assert transactions[0].to_address == '0xto123456'
    
    def test_extract_token_transfers(self, ethereum_parser):
        """Test extracting token transfers from logs"""
        mock_logs = [
            Mock(
                topics=['0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'],
                data='0x0000000000000000000000000000000000000000000000000000000000000000',
                address='0xusdc123456'
            )
        ]
        
        transfers = ethereum_parser._extract_token_transfers(mock_logs)
        
        assert len(transfers) == 1
        assert transfers[0]['token'] == '0xusdc123456'
        assert transfers[0]['amount'] == 0
    
    def test_validate_merkle_proof(self, ethereum_parser):
        """Test Merkle proof validation"""
        # Test valid proof
        valid_proof = ['0xproof1', '0xproof2']
        assert ethereum_parser.validate_merkle_proof('0xblockhash', valid_proof)
        
        # Test invalid proof
        invalid_proof = []
        assert not ethereum_parser.validate_merkle_proof('0xblockhash', invalid_proof)
    
    @pytest.mark.asyncio
    async def test_handle_malformed_blocks(self, ethereum_parser):
        """Test handling of malformed blocks"""
        with patch.object(ethereum_parser.w3.eth, 'get_block', side_effect=Exception("Block not found")):
            with pytest.raises(Exception):
                await ethereum_parser.get_latest_blocks(1)
    
    @pytest.mark.asyncio
    async def test_handle_network_errors(self, ethereum_parser):
        """Test handling of network errors"""
        with patch.object(ethereum_parser.w3.eth, 'block_number', side_effect=Exception("Network error")):
            with pytest.raises(Exception):
                await ethereum_parser.get_latest_blocks(1)


class TestSolanaParser:
    """Test suite for Solana block parser"""
    
    @pytest.fixture
    def solana_parser(self):
        """Create Solana parser instance"""
        return SolanaParser()
    
    @pytest.fixture
    def mock_solana_block(self):
        """Mock Solana block data"""
        return Mock(
            value=Mock(
                blockhash='solana123456',
                previous_blockhash='solana123455',
                block_time=1640995200,
                rewards=[Mock(pubkey='validator123')],
                transactions=[
                    Mock(
                        transaction=Mock(
                            signatures=['sig123456'],
                            message=Mock(
                                account_keys=['from123', 'to123']
                            )
                        ),
                        meta=Mock(
                            fee=5000,
                            err=None,
                            pre_token_balances=[
                                Mock(account_index=0, mint='mint123', ui_token_amount=Mock(amount='1000'))
                            ],
                            post_token_balances=[
                                Mock(account_index=0, mint='mint123', ui_token_amount=Mock(amount='900'))
                            ]
                        )
                    )
                ]
            )
        )
    
    @pytest.mark.asyncio
    async def test_get_latest_blocks(self, solana_parser, mock_solana_block):
        """Test getting latest blocks from Solana"""
        with patch.object(solana_parser.client, 'get_slot', return_value=12345):
            with patch.object(solana_parser.client, 'get_block', return_value=mock_solana_block):
                blocks = await solana_parser.get_latest_blocks(5)
                
                assert len(blocks) == 5
                assert all(isinstance(block, BlockHeader) for block in blocks)
                assert blocks[0].chain_id == "solana_devnet"
                assert blocks[0].block_number == 12345
    
    @pytest.mark.asyncio
    async def test_parse_transactions(self, solana_parser, mock_solana_block):
        """Test parsing transactions from Solana block"""
        with patch.object(solana_parser.client, 'get_block', return_value=mock_solana_block):
            transactions = await solana_parser.parse_transactions(12345)
            
            assert len(transactions) == 1
            assert isinstance(transactions[0], Transaction)
            assert transactions[0].tx_hash == 'sig123456'
            assert transactions[0].from_address == 'from123'
            assert transactions[0].to_address == 'to123'
    
    def test_extract_token_transfers(self, solana_parser):
        """Test extracting token transfers from Solana metadata"""
        mock_meta = Mock(
            pre_token_balances=[
                Mock(account_index=0, mint='mint123', ui_token_amount=Mock(amount='1000'))
            ],
            post_token_balances=[
                Mock(account_index=0, mint='mint123', ui_token_amount=Mock(amount='900'))
            ]
        )
        
        transfers = solana_parser._extract_token_transfers(mock_meta)
        
        assert len(transfers) == 1
        assert transfers[0]['account_index'] == '0'
        assert transfers[0]['mint'] == 'mint123'
        assert transfers[0]['amount_change'] == -100
    
    @pytest.mark.asyncio
    async def test_handle_empty_blocks(self, solana_parser):
        """Test handling of empty blocks"""
        empty_block = Mock(value=None)
        with patch.object(solana_parser.client, 'get_block', return_value=empty_block):
            blocks = await solana_parser.get_latest_blocks(1)
            assert len(blocks) == 0


class TestPolygonParser:
    """Test suite for Polygon block parser"""
    
    @pytest.fixture
    def polygon_parser(self):
        """Create Polygon parser instance"""
        return PolygonParser()
    
    @pytest.mark.asyncio
    async def test_get_latest_blocks(self, polygon_parser):
        """Test getting latest blocks from Polygon"""
        mock_block = {
            'number': 12345,
            'hash': '0xpolygon123',
            'parentHash': '0xpolygon122',
            'timestamp': 1640995200,
            'transactionsRoot': '0xmerkle123',
            'miner': '0xminer123',
            'difficulty': 1000000,
            'nonce': '0x123456',
            'transactions': []
        }
        
        with patch.object(polygon_parser.w3.eth, 'block_number', return_value=12345):
            with patch.object(polygon_parser.w3.eth, 'get_block', return_value=mock_block):
                blocks = await polygon_parser.get_latest_blocks(5)
                
                assert len(blocks) == 5
                assert all(isinstance(block, BlockHeader) for block in blocks)
                assert blocks[0].chain_id == "polygon_mumbai"


class TestConsensusIngestor:
    """Test suite for consensus ingestor"""
    
    @pytest.fixture
    def ingestor(self):
        """Create consensus ingestor instance"""
        return ConsensusIngestor()
    
    @pytest.fixture
    def mock_chain_state(self):
        """Mock chain state data"""
        return ChainState(
            chain_id="ethereum_goerli",
            latest_block=BlockHeader(
                chain_id="ethereum_goerli",
                block_number=12345,
                block_hash="0xblock123",
                parent_hash="0xparent123",
                timestamp=1640995200,
                merkle_root="0xmerkle123",
                validator="0xminer123"
            ),
            token_balances={
                "0xaddress1": {"0xtoken1": 1000, "0xtoken2": 2000},
                "0xaddress2": {"0xtoken1": 500}
            },
            contract_states={},
            merkle_proofs=[]
        )
    
    @pytest.mark.asyncio
    async def test_ingest_chain_state(self, ingestor):
        """Test ingesting chain state"""
        with patch.object(ingestor.ethereum_parser, 'get_latest_blocks', return_value=[]):
            with patch.object(ingestor.ethereum_parser, 'parse_transactions', return_value=[]):
                with pytest.raises(ValueError, match="No blocks found"):
                    await ingestor.ingest_chain_state(ChainType.ETHEREUM, 5)
    
    def test_calculate_token_balances(self, ingestor):
        """Test calculating token balances from transactions"""
        transactions = [
            Transaction(
                tx_hash="tx1",
                from_address="0xfrom",
                to_address="0xto",
                value=1000,
                gas_used=21000,
                gas_price=20000000000,
                nonce=1,
                block_number=12345,
                status="success",
                logs=[],
                token_transfers=[
                    {
                        "from": "0xfrom",
                        "to": "0xto",
                        "amount": 100,
                        "token": "0xtoken1"
                    }
                ]
            )
        ]
        
        balances = ingestor._calculate_token_balances(transactions)
        
        assert "0xfrom" in balances
        assert "0xto" in balances
        assert balances["0xfrom"]["0xtoken1"] == -100
        assert balances["0xto"]["0xtoken1"] == 100
    
    @pytest.mark.asyncio
    async def test_get_universal_tokens(self, ingestor, mock_chain_state):
        """Test getting universal tokens"""
        ingestor.chain_states["ethereum_goerli"] = mock_chain_state
        
        universal_tokens = await ingestor.get_universal_tokens()
        
        assert len(universal_tokens) > 0
        assert all(isinstance(token, UniversalToken) for token in universal_tokens)
        assert all(token.chain_id == "ethereum_goerli" for token in universal_tokens)
    
    def test_validate_consensus(self, ingestor, mock_chain_state):
        """Test consensus validation"""
        ingestor.chain_states["ethereum_goerli"] = mock_chain_state
        
        # Valid consensus
        assert ingestor.validate_consensus(ChainType.ETHEREUM)
        
        # Invalid consensus - no state
        assert not ingestor.validate_consensus(ChainType.SOLANA)
        
        # Invalid consensus - same block and parent hash
        invalid_state = ChainState(
            chain_id="test",
            latest_block=BlockHeader(
                chain_id="test",
                block_number=1,
                block_hash="0xsame",
                parent_hash="0xsame",  # Same as block hash
                timestamp=1640995200,
                merkle_root="0xmerkle",
                validator="0xvalidator"
            ),
            token_balances={},
            contract_states={},
            merkle_proofs=[]
        )
        ingestor.chain_states["test"] = invalid_state
        assert not ingestor.validate_consensus(ChainType.ETHEREUM)


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_malformed_transaction_data(self):
        """Test handling of malformed transaction data"""
        parser = EthereumParser()
        
        # Test with None values
        malformed_logs = [None, Mock(topics=[], data="", address="")]
        transfers = parser._extract_token_transfers(malformed_logs)
        assert len(transfers) == 0
    
    def test_empty_token_transfers(self):
        """Test handling of empty token transfers"""
        ingestor = ConsensusIngestor()
        transactions = [
            Transaction(
                tx_hash="tx1",
                from_address="0xfrom",
                to_address="0xto",
                value=1000,
                gas_used=21000,
                gas_price=20000000000,
                nonce=1,
                block_number=12345,
                status="success",
                logs=[],
                token_transfers=[]  # Empty transfers
            )
        ]
        
        balances = ingestor._calculate_token_balances(transactions)
        assert balances == {}
    
    def test_negative_balances(self):
        """Test handling of negative balances"""
        ingestor = ConsensusIngestor()
        transactions = [
            Transaction(
                tx_hash="tx1",
                from_address="0xfrom",
                to_address="0xto",
                value=1000,
                gas_used=21000,
                gas_price=20000000000,
                nonce=1,
                block_number=12345,
                status="success",
                logs=[],
                token_transfers=[
                    {
                        "from": "0xfrom",
                        "to": "0xto",
                        "amount": 1000,
                        "token": "0xtoken1"
                    }
                ]
            )
        ]
        
        balances = ingestor._calculate_token_balances(transactions)
        assert balances["0xfrom"]["0xtoken1"] == -1000
        assert balances["0xto"]["0xtoken1"] == 1000


class TestIntegration:
    """Integration tests for consensus ingestor"""
    
    @pytest.mark.asyncio
    async def test_full_ingestion_cycle(self):
        """Test complete ingestion cycle"""
        ingestor = ConsensusIngestor()
        
        # Mock all parsers
        with patch.object(ingestor.ethereum_parser, 'get_latest_blocks') as mock_blocks:
            with patch.object(ingestor.ethereum_parser, 'parse_transactions') as mock_txs:
                mock_blocks.return_value = [
                    BlockHeader(
                        chain_id="ethereum_goerli",
                        block_number=12345,
                        block_hash="0xblock123",
                        parent_hash="0xparent123",
                        timestamp=1640995200,
                        merkle_root="0xmerkle123",
                        validator="0xminer123"
                    )
                ]
                mock_txs.return_value = []
                
                state = await ingestor.ingest_chain_state(ChainType.ETHEREUM, 1)
                
                assert state.chain_id == "ethereum_goerli"
                assert state.latest_block.block_number == 12345
    
    @pytest.mark.asyncio
    async def test_multi_chain_ingestion(self):
        """Test ingesting from multiple chains"""
        ingestor = ConsensusIngestor()
        
        # Mock all parsers
        for parser_name in ['ethereum_parser', 'solana_parser', 'polygon_parser']:
            parser = getattr(ingestor, parser_name)
            with patch.object(parser, 'get_latest_blocks', return_value=[]):
                with patch.object(parser, 'parse_transactions', return_value=[]):
                    pass
        
        # This should raise ValueError for all chains due to empty blocks
        for chain_type in [ChainType.ETHEREUM, ChainType.SOLANA, ChainType.POLYGON]:
            with pytest.raises(ValueError):
                await ingestor.ingest_chain_state(chain_type, 1)


# Test configuration
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# Coverage configuration
@pytest.fixture(autouse=True)
def setup_test_environment():
    """Setup test environment for each test"""
    # Mock external dependencies
    with patch('block_parser.Web3'):
        with patch('block_parser.AsyncClient'):
            yield


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=block_parser", "--cov-report=html"])

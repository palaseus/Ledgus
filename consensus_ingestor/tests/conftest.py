"""
Pytest configuration and shared fixtures for consensus ingestor tests
"""

import pytest
import asyncio
from unittest.mock import Mock, patch
from typing import Dict, Any


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_web3():
    """Mock Web3 instance"""
    mock_w3 = Mock()
    mock_w3.eth = Mock()
    mock_w3.eth.block_number = 12345
    mock_w3.eth.get_block = Mock()
    mock_w3.eth.get_transaction_receipt = Mock()
    return mock_w3


@pytest.fixture
def mock_solana_client():
    """Mock Solana AsyncClient"""
    mock_client = Mock()
    mock_client.get_slot = Mock(return_value=12345)
    mock_client.get_block = Mock()
    return mock_client


@pytest.fixture
def mock_ethereum_block():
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
                'value': 1000000000000000000,
                'gasPrice': 20000000000,
                'nonce': 42
            }
        ]
    }


@pytest.fixture
def mock_ethereum_receipt():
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


@pytest.fixture
def mock_solana_block():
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


@pytest.fixture
def mock_chain_state():
    """Mock chain state"""
    from block_parser import ChainState, BlockHeader
    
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


@pytest.fixture
def mock_transaction():
    """Mock transaction data"""
    from block_parser import Transaction
    
    return Transaction(
        tx_hash="0xtx123456",
        from_address="0xfrom123456",
        to_address="0xto123456",
        value=1000000000000000000,
        gas_used=21000,
        gas_price=20000000000,
        nonce=42,
        block_number=12345,
        status="success",
        logs=[],
        token_transfers=[
            {
                "from": "0xfrom123456",
                "to": "0xto123456",
                "amount": 100,
                "token": "0xtoken123"
            }
        ]
    )


@pytest.fixture
def mock_universal_token():
    """Mock universal token"""
    from block_parser import UniversalToken
    
    return UniversalToken(
        chain_id="ethereum_goerli",
        token_symbol="USDC",
        token_address="0xusdc123456",
        decimals=6,
        total_supply=1000000000,
        owner_ledger={
            "0xaddress1": 1000,
            "0xaddress2": 2000
        },
        contract_state={}
    )


# Global test configuration
@pytest.fixture(autouse=True)
def setup_test_environment():
    """Setup test environment for each test"""
    # Mock external dependencies
    with patch('block_parser.Web3'):
        with patch('block_parser.AsyncClient'):
            with patch('block_parser.Web3.HTTPProvider'):
                yield


# Test data generators
@pytest.fixture
def generate_mock_blocks(count: int = 5):
    """Generate mock blocks for testing"""
    def _generate():
        blocks = []
        for i in range(count):
            blocks.append({
                'number': 12345 - i,
                'hash': f'0xblock{i}',
                'parentHash': f'0xparent{i}',
                'timestamp': 1640995200 - i * 12,
                'transactionsRoot': f'0xmerkle{i}',
                'miner': f'0xminer{i}',
                'difficulty': 1000000 - i * 1000,
                'nonce': f'0xnonce{i}',
                'transactions': []
            })
        return blocks
    return _generate


@pytest.fixture
def generate_mock_transactions(count: int = 3):
    """Generate mock transactions for testing"""
    def _generate():
        transactions = []
        for i in range(count):
            transactions.append({
                'hash': f'0xtx{i}',
                'from': f'0xfrom{i}',
                'to': f'0xto{i}',
                'value': 1000000000000000000 * (i + 1),
                'gasPrice': 20000000000,
                'nonce': i,
                'gasUsed': 21000,
                'status': 1,
                'logs': []
            })
        return transactions
    return _generate


# Test utilities
class TestUtils:
    """Utility functions for tests"""
    
    @staticmethod
    def create_mock_chain_state(chain_id: str, block_number: int = 12345) -> ChainState:
        """Create a mock chain state"""
        from block_parser import ChainState, BlockHeader
        
        return ChainState(
            chain_id=chain_id,
            latest_block=BlockHeader(
                chain_id=chain_id,
                block_number=block_number,
                block_hash=f"0xblock{block_number}",
                parent_hash=f"0xparent{block_number}",
                timestamp=1640995200,
                merkle_root=f"0xmerkle{block_number}",
                validator=f"0xvalidator{block_number}"
            ),
            token_balances={
                f"0xaddress{i}": {f"0xtoken{i}": 1000 * (i + 1)} 
                for i in range(3)
            },
            contract_states={},
            merkle_proofs=[]
        )
    
    @staticmethod
    def create_mock_transaction(tx_hash: str, from_addr: str, to_addr: str) -> Transaction:
        """Create a mock transaction"""
        from block_parser import Transaction
        
        return Transaction(
            tx_hash=tx_hash,
            from_address=from_addr,
            to_address=to_addr,
            value=1000000000000000000,
            gas_used=21000,
            gas_price=20000000000,
            nonce=1,
            block_number=12345,
            status="success",
            logs=[],
            token_transfers=[
                {
                    "from": from_addr,
                    "to": to_addr,
                    "amount": 100,
                    "token": "0xtoken123"
                }
            ]
        )


@pytest.fixture
def test_utils():
    """Provide test utilities"""
    return TestUtils()

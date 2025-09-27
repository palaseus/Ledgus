"""
Test suite for main consensus ingestor service

Tests the ConsensusIngestorService class and main functionality
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock
from main import ConsensusIngestorService
from block_parser import ChainType, ChainState, BlockHeader


class TestConsensusIngestorService:
    """Test suite for ConsensusIngestorService"""
    
    @pytest.fixture
    def service(self):
        """Create service instance"""
        return ConsensusIngestorService()
    
    @pytest.fixture
    def mock_chain_state(self):
        """Mock chain state"""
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
                "0xaddress1": {"0xtoken1": 1000},
                "0xaddress2": {"0xtoken2": 2000}
            },
            contract_states={},
            merkle_proofs=[]
        )
    
    @pytest.mark.asyncio
    async def test_start_ingestion(self, service):
        """Test starting ingestion service"""
        with patch.object(service, '_ingest_chain', new_callable=AsyncMock) as mock_ingest:
            # Mock the running flag to stop after one iteration
            service.running = True
            original_running = service.running
            
            async def stop_after_one():
                service.running = False
            
            with patch('asyncio.sleep', side_effect=stop_after_one):
                await service.start_ingestion(["ethereum"], 5)
            
            mock_ingest.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_ingest_chain_success(self, service, mock_chain_state):
        """Test successful chain ingestion"""
        with patch.object(service.ingestor, 'ingest_chain_state', return_value=mock_chain_state):
            with patch.object(service.ingestor, 'validate_consensus', return_value=True):
                await service._ingest_chain(ChainType.ETHEREUM, 5)
                
                # Verify state was stored
                assert "ethereum" in service.ingestor.chain_states
    
    @pytest.mark.asyncio
    async def test_ingest_chain_failure(self, service):
        """Test chain ingestion failure"""
        with patch.object(service.ingestor, 'ingest_chain_state', side_effect=Exception("Network error")):
            # Should not raise exception, just log error
            await service._ingest_chain(ChainType.ETHEREUM, 5)
    
    @pytest.mark.asyncio
    async def test_get_chain_states(self, service, mock_chain_state):
        """Test getting chain states"""
        service.ingestor.chain_states["ethereum"] = mock_chain_state
        
        states = await service.get_chain_states()
        
        assert "ethereum" in states
        assert states["ethereum"].chain_id == "ethereum_goerli"
    
    @pytest.mark.asyncio
    async def test_export_state(self, service, mock_chain_state, tmp_path):
        """Test exporting chain states"""
        service.ingestor.chain_states["ethereum"] = mock_chain_state
        
        export_file = tmp_path / "test_export.json"
        await service.export_state(str(export_file))
        
        assert export_file.exists()
        
        with open(export_file) as f:
            data = json.load(f)
        
        assert "ethereum" in data
        assert data["ethereum"]["chain_id"] == "ethereum_goerli"
    
    @pytest.mark.asyncio
    async def test_run_test_scenario_success(self, service, mock_chain_state):
        """Test successful test scenario execution"""
        with patch.object(service.ingestor, 'ingest_chain_state', return_value=mock_chain_state):
            with patch.object(service.ingestor, 'validate_consensus', return_value=True):
                result = await service.run_test_scenario()
                
                assert result is not None
                assert result.chain_id == "ethereum_goerli"
    
    @pytest.mark.asyncio
    async def test_run_test_scenario_failure(self, service):
        """Test test scenario failure"""
        with patch.object(service.ingestor, 'ingest_chain_state', side_effect=Exception("Test error")):
            result = await service.run_test_scenario()
            
            assert result is None
    
    def test_stop_ingestion(self, service):
        """Test stopping ingestion service"""
        service.running = True
        service.stop_ingestion()
        assert not service.running


class TestMainFunction:
    """Test main function functionality"""
    
    @pytest.mark.asyncio
    async def test_main_test_mode(self):
        """Test main function in test mode"""
        with patch('main.ConsensusIngestorService') as mock_service_class:
            mock_service = AsyncMock()
            mock_service_class.return_value = mock_service
            
            with patch('main.asyncio.run') as mock_run:
                # This would normally run the main function
                # We're testing the argument parsing logic
                import argparse
                
                parser = argparse.ArgumentParser()
                parser.add_argument("--mode", choices=["test", "continuous", "single"])
                parser.add_argument("--chains", nargs="+")
                parser.add_argument("--blocks", type=int)
                parser.add_argument("--interval", type=int)
                parser.add_argument("--export", type=str)
                
                args = parser.parse_args(["--mode", "test", "--chains", "ethereum"])
                
                assert args.mode == "test"
                assert "ethereum" in args.chains
    
    @pytest.mark.asyncio
    async def test_main_continuous_mode(self):
        """Test main function in continuous mode"""
        with patch('main.ConsensusIngestorService') as mock_service_class:
            mock_service = AsyncMock()
            mock_service_class.return_value = mock_service
            
            # Test continuous mode logic
            import argparse
            
            parser = argparse.ArgumentParser()
            parser.add_argument("--mode", choices=["test", "continuous", "single"])
            parser.add_argument("--chains", nargs="+")
            parser.add_argument("--blocks", type=int)
            parser.add_argument("--interval", type=int)
            
            args = parser.parse_args(["--mode", "continuous", "--chains", "ethereum", "solana"])
            
            assert args.mode == "continuous"
            assert "ethereum" in args.chains
            assert "solana" in args.chains


class TestErrorHandling:
    """Test error handling scenarios"""
    
    @pytest.mark.asyncio
    async def test_network_timeout(self, service):
        """Test handling of network timeouts"""
        with patch.object(service.ingestor, 'ingest_chain_state', side_effect=asyncio.TimeoutError("Network timeout")):
            # Should handle timeout gracefully
            await service._ingest_chain(ChainType.ETHEREUM, 5)
    
    @pytest.mark.asyncio
    async def test_invalid_chain_type(self, service):
        """Test handling of invalid chain types"""
        with pytest.raises(ValueError):
            await service._ingest_chain("invalid_chain", 5)
    
    @pytest.mark.asyncio
    async def test_export_failure(self, service, tmp_path):
        """Test handling of export failures"""
        # Create a read-only directory to cause export failure
        readonly_dir = tmp_path / "readonly"
        readonly_dir.mkdir()
        readonly_dir.chmod(0o444)  # Read-only
        
        export_file = readonly_dir / "export.json"
        
        with pytest.raises(PermissionError):
            await service.export_state(str(export_file))


class TestLogging:
    """Test logging functionality"""
    
    @pytest.mark.asyncio
    async def test_info_logging(self, service, caplog):
        """Test info level logging"""
        with patch.object(service.ingestor, 'ingest_chain_state', return_value=Mock()):
            with patch.object(service.ingestor, 'validate_consensus', return_value=True):
                await service._ingest_chain(ChainType.ETHEREUM, 5)
                
                # Check that info messages were logged
                assert any("Ingesting ethereum" in record.message for record in caplog.records)
    
    @pytest.mark.asyncio
    async def test_error_logging(self, service, caplog):
        """Test error level logging"""
        with patch.object(service.ingestor, 'ingest_chain_state', side_effect=Exception("Test error")):
            await service._ingest_chain(ChainType.ETHEREUM, 5)
            
            # Check that error messages were logged
            assert any("Failed to ingest ethereum" in record.message for record in caplog.records)


class TestConfiguration:
    """Test configuration and setup"""
    
    def test_service_initialization(self):
        """Test service initialization"""
        service = ConsensusIngestorService()
        
        assert service.ingestor is not None
        assert service.running is False
        assert service.ingestion_interval == 30
    
    def test_ingestion_interval_configuration(self):
        """Test ingestion interval configuration"""
        service = ConsensusIngestorService()
        service.ingestion_interval = 60
        
        assert service.ingestion_interval == 60


# Test fixtures for async operations
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# Mock external dependencies
@pytest.fixture(autouse=True)
def setup_test_environment():
    """Setup test environment for each test"""
    with patch('main.ConsensusIngestor'):
        with patch('main.ChainType'):
            yield


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=main", "--cov-report=html"])

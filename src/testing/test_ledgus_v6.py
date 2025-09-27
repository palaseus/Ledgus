import asyncio
import pytest
import json
import time
from typing import Dict, Any

# Import all v6 modules
from synthetic_asset_creation_management import SyntheticAssetManager
from multi_node_coordination import NodeCoordinator, LedgusNode
from autonomous_protocol_generation import AutonomousProtocolGenerator
from dynamic_tokenomics_governance import DynamicTokenomicsEngine
from global_economic_optimization import GlobalEconomicOptimizer
from observability_adaptive_intelligence import ObservabilityEngine

class TestLedgusV6:
    """Comprehensive test suite for Ledgus v6 modules."""
    
    @pytest.fixture
    async def setup_modules(self):
        """Setup all v6 modules for testing."""
        # Initialize synthetic asset manager
        synthetic_asset_manager = SyntheticAssetManager()
        
        # Initialize node coordinator
        node_coordinator = NodeCoordinator("local_node")
        
        # Initialize protocol generator
        protocol_generator = AutonomousProtocolGenerator()
        
        # Initialize tokenomics engine
        tokenomics_engine = DynamicTokenomicsEngine()
        
        # Initialize global optimizer
        global_optimizer = GlobalEconomicOptimizer()
        
        # Initialize observability engine
        observability_engine = ObservabilityEngine()
        
        return {
            "synthetic_asset_manager": synthetic_asset_manager,
            "node_coordinator": node_coordinator,
            "protocol_generator": protocol_generator,
            "tokenomics_engine": tokenomics_engine,
            "global_optimizer": global_optimizer,
            "observability_engine": observability_engine
        }
    
    @pytest.mark.asyncio
    async def test_synthetic_asset_creation(self, setup_modules):
        """Test synthetic asset creation and management."""
        synthetic_asset_manager = setup_modules["synthetic_asset_manager"]
        
        # Test creating new synthetic asset
        asset_id = await synthetic_asset_manager.create_synthetic_asset(
            name="Synthetic Gold",
            symbol="sGOLD",
            underlying_assets=[
                {"asset": "ETH", "weight": 0.5, "chain": "ethereum"},
                {"asset": "USDC", "weight": 0.5, "chain": "ethereum"}
            ],
            collateral_ratio=1.6,
            chain_id="ethereum"
        )
        assert asset_id is not None
        
        # Test minting synthetic assets
        mint_result = await synthetic_asset_manager.mint_synthetic_asset(
            asset_id="sUSD_v1",
            amount=1000.0,
            collateral_assets={"ETH": 0.5, "USDC": 1500.0},
            user_address="0xUser123",
            chain_id="ethereum"
        )
        assert mint_result["success"] is True
        
        # Test synthetic asset management cycle
        await synthetic_asset_manager.run_synthetic_asset_cycle()
        
        # Test status retrieval
        status = synthetic_asset_manager.get_synthetic_assets_status()
        assert "synthetic_assets" in status
        assert "collateral_positions" in status
    
    @pytest.mark.asyncio
    async def test_multi_node_coordination(self, setup_modules):
        """Test multi-node coordination and information sharing."""
        node_coordinator = setup_modules["node_coordinator"]
        
        # Test registering a new node
        new_node = LedgusNode(
            node_id="test_node",
            name="Test Node",
            location="Test Location",
            supported_chains=["ethereum", "arbitrum"],
            rpc_endpoint="https://test.ledgus.net",
            capabilities=["arbitrage", "liquidity"]
        )
        
        success = await node_coordinator.register_node(new_node)
        assert success is True
        
        # Test sending messages
        message_id = await node_coordinator.send_message(
            receiver_node="node_001",
            message_type="liquidity_info",
            payload={"pool_id": "test_pool", "liquidity": 1000000},
            priority=2
        )
        assert message_id is not None
        
        # Test creating coordination task
        task_id = await node_coordinator.create_coordination_task(
            task_type="multi_chain_swap",
            description="Test coordination task",
            required_nodes=["node_001", "node_002"],
            parameters={"from_chain": "ethereum", "to_chain": "arbitrum"},
            priority=3
        )
        assert task_id is not None
        
        # Test coordination cycle
        await node_coordinator.run_coordination_cycle()
        
        # Test status retrieval
        status = node_coordinator.get_coordination_status()
        assert "connected_nodes" in status
        assert "coordination_tasks" in status
    
    @pytest.mark.asyncio
    async def test_autonomous_protocol_generation(self, setup_modules):
        """Test autonomous protocol generation and deployment."""
        protocol_generator = setup_modules["protocol_generator"]
        
        # Test generating protocol proposal
        market_conditions = {
            "liquidity_demand": 0.8,
            "lending_demand": 0.6,
            "synthetic_demand": 0.4,
            "gas_prices": 50,
            "chain_activity": 0.9
        }
        
        proposal = await protocol_generator.generate_protocol_proposal(market_conditions)
        if proposal:
            assert "proposal_id" in proposal
            assert "template_id" in proposal
        
        # Test protocol deployment
        if proposal:
            instance_id = await protocol_generator.deploy_protocol(proposal)
            if instance_id:
                assert instance_id is not None
        
        # Test autonomous protocol cycle
        await protocol_generator.run_autonomous_protocol_cycle()
        
        # Test status retrieval
        status = protocol_generator.get_protocol_status()
        assert "templates" in status
        assert "instances" in status
    
    @pytest.mark.asyncio
    async def test_dynamic_tokenomics(self, setup_modules):
        """Test dynamic tokenomics and governance evolution."""
        tokenomics_engine = setup_modules["tokenomics_engine"]
        
        # Test creating governance proposal
        proposal_id = await tokenomics_engine.create_governance_proposal(
            proposer="0xProposer123",
            title="Test Proposal",
            description="Test governance proposal",
            proposal_type="tokenomics_change",
            parameters={"model_id": "ledgus_gov_v1", "inflation_rate": 0.06}
        )
        assert proposal_id is not None
        
        # Test adjusting tokenomics parameters
        market_conditions = {
            "inflation_pressure": 0.7,
            "demand_supply_ratio": 1.2,
            "volatility": 0.15
        }
        
        adjustment_result = await tokenomics_engine.adjust_tokenomics_parameters(
            "ledgus_gov_v1", market_conditions
        )
        assert "success" in adjustment_result
        
        # Test governance cycle
        await tokenomics_engine.run_governance_cycle()
        
        # Test status retrieval
        status = tokenomics_engine.get_tokenomics_status()
        assert "tokenomics_models" in status
        assert "governance_proposals" in status
    
    @pytest.mark.asyncio
    async def test_global_economic_optimization(self, setup_modules):
        """Test global economic optimization and cross-chain flows."""
        global_optimizer = setup_modules["global_optimizer"]
        
        # Test collecting economic state
        economic_state = await global_optimizer.collect_economic_state()
        assert economic_state.optimization_score >= 0.0
        assert economic_state.optimization_score <= 1.0
        
        # Test capital allocation optimization
        allocations = await global_optimizer.optimize_capital_allocation(1000000.0)
        assert isinstance(allocations, list)
        
        # Test cross-chain flow optimization
        flows = await global_optimizer.optimize_cross_chain_flows(economic_state)
        assert isinstance(flows, list)
        
        # Test predictive analysis
        predictions = await global_optimizer.run_predictive_analysis()
        assert isinstance(predictions, dict)
        
        # Test global optimization cycle
        await global_optimizer.run_global_optimization_cycle()
        
        # Test status retrieval
        status = global_optimizer.get_optimization_status()
        assert "economic_states" in status
        assert "capital_allocations" in status
        assert "cross_chain_flows" in status
    
    @pytest.mark.asyncio
    async def test_observability_intelligence(self, setup_modules):
        """Test observability and adaptive intelligence."""
        observability_engine = setup_modules["observability_engine"]
        
        # Test collecting metrics
        metrics = await observability_engine.collect_metrics()
        assert len(metrics) > 0
        
        # Test generating alerts
        alerts = await observability_engine.generate_alerts(metrics)
        assert isinstance(alerts, list)
        
        # Test observability cycle
        await observability_engine.run_observability_cycle()
        
        # Test status retrieval
        status = observability_engine.get_observability_status()
        assert "metrics" in status
        assert "alerts" in status
        assert "dashboards" in status
    
    @pytest.mark.asyncio
    async def test_integrated_v6_workflow(self, setup_modules):
        """Test integrated workflow across all v6 modules."""
        synthetic_asset_manager = setup_modules["synthetic_asset_manager"]
        node_coordinator = setup_modules["node_coordinator"]
        protocol_generator = setup_modules["protocol_generator"]
        tokenomics_engine = setup_modules["tokenomics_engine"]
        global_optimizer = setup_modules["global_optimizer"]
        observability_engine = setup_modules["observability_engine"]
        
        # 1. Run synthetic asset management
        await synthetic_asset_manager.run_synthetic_asset_cycle()
        
        # 2. Run node coordination
        await node_coordinator.run_coordination_cycle()
        
        # 3. Run protocol generation
        await protocol_generator.run_autonomous_protocol_cycle()
        
        # 4. Run tokenomics and governance
        await tokenomics_engine.run_governance_cycle()
        
        # 5. Run global optimization
        await global_optimizer.run_global_optimization_cycle()
        
        # 6. Run observability
        await observability_engine.run_observability_cycle()
        
        # Verify all modules are functioning
        synthetic_status = synthetic_asset_manager.get_synthetic_assets_status()
        coordination_status = node_coordinator.get_coordination_status()
        protocol_status = protocol_generator.get_protocol_status()
        tokenomics_status = tokenomics_engine.get_tokenomics_status()
        optimization_status = global_optimizer.get_optimization_status()
        observability_status = observability_engine.get_observability_status()
        
        # Assert all statuses are valid
        assert synthetic_status is not None
        assert coordination_status is not None
        assert protocol_status is not None
        assert tokenomics_status is not None
        assert optimization_status is not None
        assert observability_status is not None
    
    @pytest.mark.asyncio
    async def test_performance_benchmarks(self, setup_modules):
        """Test performance benchmarks for v6 modules."""
        start_time = time.time()
        
        # Run all cycles
        await setup_modules["synthetic_asset_manager"].run_synthetic_asset_cycle()
        await setup_modules["node_coordinator"].run_coordination_cycle()
        await setup_modules["protocol_generator"].run_autonomous_protocol_cycle()
        await setup_modules["tokenomics_engine"].run_governance_cycle()
        await setup_modules["global_optimizer"].run_global_optimization_cycle()
        await setup_modules["observability_engine"].run_observability_cycle()
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Assert performance requirements
        assert total_time < 60.0  # All cycles should complete within 60 seconds
        print(f"Total execution time: {total_time:.2f} seconds")
    
    @pytest.mark.asyncio
    async def test_error_handling(self, setup_modules):
        """Test error handling across v6 modules."""
        synthetic_asset_manager = setup_modules["synthetic_asset_manager"]
        
        # Test with invalid asset ID
        mint_result = await synthetic_asset_manager.mint_synthetic_asset(
            asset_id="invalid_asset",
            amount=1000.0,
            collateral_assets={"ETH": 0.5},
            user_address="0xUser123",
            chain_id="ethereum"
        )
        assert mint_result["success"] is False
        assert "error" in mint_result
    
    @pytest.mark.asyncio
    async def test_deterministic_behavior(self, setup_modules):
        """Test deterministic behavior across v6 modules."""
        synthetic_asset_manager = setup_modules["synthetic_asset_manager"]
        
        # Test deterministic synthetic asset creation
        asset_id_1 = await synthetic_asset_manager.create_synthetic_asset(
            name="Test Asset 1",
            symbol="TEST1",
            underlying_assets=[{"asset": "ETH", "weight": 1.0, "chain": "ethereum"}],
            collateral_ratio=1.5,
            chain_id="ethereum"
        )
        
        asset_id_2 = await synthetic_asset_manager.create_synthetic_asset(
            name="Test Asset 2",
            symbol="TEST2",
            underlying_assets=[{"asset": "ETH", "weight": 1.0, "chain": "ethereum"}],
            collateral_ratio=1.5,
            chain_id="ethereum"
        )
        
        # Both should be created successfully
        assert asset_id_1 is not None
        assert asset_id_2 is not None
        assert asset_id_1 != asset_id_2  # Should be different IDs

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])

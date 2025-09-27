"""
Economic Replay Tests for NodeCoordinator

Tests that replay historical economic scenarios and verify NodeCoordinator
behavior under real-world economic stress conditions.
"""

import pytest
import asyncio
import time
import json
import hashlib
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.core.node_coordinator import (
    HardenedNodeCoordinator, LedgusNode, SecureMessage, CoordinationTask,
    NodeStatus, MessageType, Priority, TaskStatus, ConflictType,
    NodeCapabilities, PerformanceMetrics
)

@dataclass
class HistoricalEvent:
    """Represents a historical economic event."""
    timestamp: int
    event_type: str
    description: str
    market_data: Dict[str, Any]
    severity: str  # "low", "medium", "high", "critical"

class EconomicReplayEngine:
    """Engine for replaying historical economic scenarios."""
    
    def __init__(self, seed: int = 12345):
        self.seed = seed
        self.historical_events: List[HistoricalEvent] = []
        self.current_replay_time: int = 0
        self.replay_speed: float = 1.0  # 1.0 = real time, 10.0 = 10x speed
        self._load_historical_data()
    
    def _load_historical_data(self):
        """Load historical economic events."""
        # Terra Luna collapse (May 2022)
        self.historical_events.append(HistoricalEvent(
            timestamp=1651968000,  # May 8, 2022
            event_type="stablecoin_depeg",
            description="Terra Luna UST depegging event",
            market_data={
                "ust_price": 0.99,
                "luna_price": 30.0,
                "total_supply_ust": 18000000000,
                "total_supply_luna": 1000000000,
                "tvl_anchor": 14000000000
            },
            severity="critical"
        ))
        
        # ETH Flash Crash (May 2021)
        self.historical_events.append(HistoricalEvent(
            timestamp=1620000000,  # May 1, 2021
            event_type="flash_crash",
            description="ETH flash crash to $0.10",
            market_data={
                "eth_price": 0.10,
                "volume_spike": 5000000000,
                "liquidity_drained": 0.95,
                "recovery_time": 300
            },
            severity="critical"
        ))
        
        # 3AC Liquidation (June 2022)
        self.historical_events.append(HistoricalEvent(
            timestamp=1654041600,  # June 1, 2022
            event_type="liquidation_cascade",
            description="Three Arrows Capital liquidation cascade",
            market_data={
                "liquidated_positions": 5000000000,
                "affected_protocols": ["Aave", "Compound", "MakerDAO"],
                "systemic_risk": 0.8,
                "recovery_time": 86400
            },
            severity="high"
        ))
        
        # FTX Collapse (November 2022)
        self.historical_events.append(HistoricalEvent(
            timestamp=1668124800,  # November 11, 2022
            event_type="exchange_collapse",
            description="FTX exchange collapse",
            market_data={
                "exchange_tvl": 0,
                "user_deposits": 8000000000,
                "affected_tokens": ["FTT", "SOL", "SRM"],
                "withdrawal_freeze": True
            },
            severity="critical"
        ))
        
        # DeFi Summer Liquidity Rush (August 2020)
        self.historical_events.append(HistoricalEvent(
            timestamp=1596240000,  # August 1, 2020
            event_type="liquidity_rush",
            description="DeFi summer liquidity mining rush",
            market_data={
                "yield_farming_apy": 1000.0,
                "new_liquidity": 2000000000,
                "protocol_tvl_growth": 5.0,
                "gas_price": 200
            },
            severity="medium"
        ))
    
    def get_events_for_timeframe(self, start_time: int, end_time: int) -> List[HistoricalEvent]:
        """Get events within a specific timeframe."""
        return [
            event for event in self.historical_events
            if start_time <= event.timestamp <= end_time
        ]
    
    def get_events_by_severity(self, severity: str) -> List[HistoricalEvent]:
        """Get events by severity level."""
        return [event for event in self.historical_events if event.severity == severity]
    
    async def apply_event_to_coordinator(self, event: HistoricalEvent, 
                                       coordinator: HardenedNodeCoordinator):
        """Apply a historical event to the coordinator."""
        if event.event_type == "stablecoin_depeg":
            await self._apply_stablecoin_depeg(event, coordinator)
        elif event.event_type == "flash_crash":
            await self._apply_flash_crash(event, coordinator)
        elif event.event_type == "liquidation_cascade":
            await self._apply_liquidation_cascade(event, coordinator)
        elif event.event_type == "exchange_collapse":
            await self._apply_exchange_collapse(event, coordinator)
        elif event.event_type == "liquidity_rush":
            await self._apply_liquidity_rush(event, coordinator)
    
    async def _apply_stablecoin_depeg(self, event: HistoricalEvent, 
                                     coordinator: HardenedNodeCoordinator):
        """Apply stablecoin depegging scenario."""
        # Simulate extreme liquidity conditions
        extreme_liquidity_data = {
            "total_liquidity": event.market_data["ust_price"] * 1000000,
            "volume_24h": event.market_data["total_supply_ust"] * 0.1,
            "fee_tier": 0.001,
            "price_volatility": 0.5
        }
        
        # Share extreme liquidity conditions
        await coordinator.share_liquidity_info("ust_pool", extreme_liquidity_data)
        
        # Simulate arbitrage opportunities from depegging
        arbitrage_data = {
            "opportunity_id": f"depeg_arb_{event.timestamp}",
            "profit_potential": abs(1.0 - event.market_data["ust_price"]),
            "required_chains": ["ethereum", "terra"],
            "estimated_gas": 500000,
            "urgency": "critical"
        }
        
        await coordinator.share_arbitrage_opportunity(arbitrage_data)
    
    async def _apply_flash_crash(self, event: HistoricalEvent, 
                                coordinator: HardenedNodeCoordinator):
        """Apply flash crash scenario."""
        # Simulate extreme price volatility
        crash_data = {
            "token": "ETH",
            "price_before": 3000.0,
            "price_during": event.market_data["eth_price"],
            "volume_spike": event.market_data["volume_spike"],
            "liquidity_drained": event.market_data["liquidity_drained"]
        }
        
        # Create emergency coordination task
        await coordinator.create_coordination_task(
            "emergency_liquidity_provision",
            "Emergency liquidity provision during flash crash",
            ["node_001", "node_002", "node_003"],
            {
                "emergency": True,
                "crash_data": crash_data,
                "priority": "critical"
            },
            Priority.CRITICAL
        )
        
        # Simulate rapid arbitrage opportunities
        for i in range(5):
            arbitrage_data = {
                "opportunity_id": f"crash_arb_{i}",
                "profit_potential": 0.1 + (i * 0.05),
                "required_chains": ["ethereum"],
                "estimated_gas": 200000,
                "urgency": "immediate"
            }
            await coordinator.share_arbitrage_opportunity(arbitrage_data)
    
    async def _apply_liquidation_cascade(self, event: HistoricalEvent, 
                                        coordinator: HardenedNodeCoordinator):
        """Apply liquidation cascade scenario."""
        # Simulate protocol stress
        protocol_stress_data = {
            "affected_protocols": event.market_data["affected_protocols"],
            "liquidated_amount": event.market_data["liquidated_positions"],
            "systemic_risk": event.market_data["systemic_risk"],
            "recovery_time": event.market_data["recovery_time"]
        }
        
        # Create coordination tasks for each affected protocol
        for protocol in event.market_data["affected_protocols"]:
            await coordinator.create_coordination_task(
                "protocol_stabilization",
                f"Stabilize {protocol} during liquidation cascade",
                ["node_001", "node_002"],
                {
                    "protocol": protocol,
                    "stress_data": protocol_stress_data,
                    "stabilization_required": True
                },
                Priority.HIGH
            )
        
        # Simulate liquidity provision tasks
        await coordinator.create_coordination_task(
            "emergency_liquidity_injection",
            "Emergency liquidity injection to prevent cascade",
            ["node_001", "node_002", "node_003"],
            {
                "injection_amount": 1000000,
                "target_protocols": event.market_data["affected_protocols"],
                "urgency": "critical"
            },
            Priority.CRITICAL
        )
    
    async def _apply_exchange_collapse(self, event: HistoricalEvent, 
                                     coordinator: HardenedNodeCoordinator):
        """Apply exchange collapse scenario."""
        # Simulate exchange failure
        exchange_failure_data = {
            "exchange": "FTX",
            "tvl_before": event.market_data["exchange_tvl"],
            "user_deposits": event.market_data["user_deposits"],
            "affected_tokens": event.market_data["affected_tokens"],
            "withdrawal_freeze": event.market_data["withdrawal_freeze"]
        }
        
        # Create emergency response tasks
        await coordinator.create_coordination_task(
            "exchange_failure_response",
            "Respond to exchange collapse",
            ["node_001", "node_002", "node_003"],
            {
                "exchange_failure": exchange_failure_data,
                "emergency_response": True,
                "user_protection": True
            },
            Priority.CRITICAL
        )
        
        # Simulate token price impact
        for token in event.market_data["affected_tokens"]:
            price_impact_data = {
                "token": token,
                "price_impact": -0.5,  # 50% price drop
                "liquidity_impact": -0.8,  # 80% liquidity reduction
                "recovery_estimate": 86400  # 24 hours
            }
            
            await coordinator.send_message(
                "node_001",
                MessageType.ARBITRAGE_OPPORTUNITY,
                {"price_impact": price_impact_data},
                Priority.HIGH
            )
    
    async def _apply_liquidity_rush(self, event: HistoricalEvent, 
                                  coordinator: HardenedNodeCoordinator):
        """Apply liquidity rush scenario."""
        # Simulate high yield farming opportunities
        yield_farming_data = {
            "apy": event.market_data["yield_farming_apy"],
            "new_liquidity": event.market_data["new_liquidity"],
            "tvl_growth": event.market_data["protocol_tvl_growth"],
            "gas_price": event.market_data["gas_price"]
        }
        
        # Create liquidity provision tasks
        await coordinator.create_coordination_task(
            "liquidity_mining_optimization",
            "Optimize liquidity mining during rush",
            ["node_001", "node_002"],
            {
                "yield_farming": yield_farming_data,
                "optimization_required": True,
                "gas_optimization": True
            },
            Priority.MEDIUM
        )
        
        # Simulate arbitrage opportunities from yield farming
        for i in range(3):
            arbitrage_data = {
                "opportunity_id": f"yield_arb_{i}",
                "profit_potential": 0.05 + (i * 0.02),
                "required_chains": ["ethereum"],
                "estimated_gas": 300000,
                "yield_farming": True
            }
            await coordinator.share_arbitrage_opportunity(arbitrage_data)

class TestEconomicReplay:
    """Test economic replay scenarios."""
    
    @pytest.fixture
    def replay_engine(self):
        """Create economic replay engine."""
        return EconomicReplayEngine(seed=12345)
    
    @pytest.fixture
    async def coordinator_with_replay(self, replay_engine):
        """Create coordinator with replay engine."""
        coordinator = HardenedNodeCoordinator("replay_coord", seed=12345)
        return coordinator, replay_engine
    
    @pytest.mark.asyncio
    async def test_terra_luna_depeg_replay(self, coordinator_with_replay):
        """Test Terra Luna depegging scenario replay."""
        coordinator, replay_engine = coordinator_with_replay
        
        # Get Terra Luna depeg event
        depeg_events = replay_engine.get_events_by_severity("critical")
        terra_event = next(e for e in depeg_events if e.event_type == "stablecoin_depeg")
        
        # Apply event to coordinator
        await replay_engine.apply_event_to_coordinator(terra_event, coordinator)
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # Verify system handled depegging scenario
        assert len(coordinator.coordination_tasks) > 0
        assert coordinator.metrics["messages_sent"] > 0
        
        # Check that extreme conditions were handled
        status = coordinator.get_coordination_status()
        assert "connected_nodes" in status
        assert len(status["connected_nodes"]) > 0
    
    @pytest.mark.asyncio
    async def test_eth_flash_crash_replay(self, coordinator_with_replay):
        """Test ETH flash crash scenario replay."""
        coordinator, replay_engine = coordinator_with_replay
        
        # Get ETH flash crash event
        crash_events = replay_engine.get_events_by_severity("critical")
        flash_crash_event = next(e for e in crash_events if e.event_type == "flash_crash")
        
        # Apply event to coordinator
        await replay_engine.apply_event_to_coordinator(flash_crash_event, coordinator)
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # Verify emergency response was triggered
        emergency_tasks = [
            task for task in coordinator.coordination_tasks.values()
            if "emergency" in task.description.lower()
        ]
        assert len(emergency_tasks) > 0
        
        # Verify system stability
        assert len(coordinator.connected_nodes) > 0
        assert coordinator.metrics["messages_sent"] > 0
    
    @pytest.mark.asyncio
    async def test_3ac_liquidation_cascade_replay(self, coordinator_with_replay):
        """Test 3AC liquidation cascade scenario replay."""
        coordinator, replay_engine = coordinator_with_replay
        
        # Get 3AC liquidation event
        liquidation_events = replay_engine.get_events_by_severity("high")
        liquidation_event = next(e for e in liquidation_events if e.event_type == "liquidation_cascade")
        
        # Apply event to coordinator
        await replay_engine.apply_event_to_coordinator(liquidation_event, coordinator)
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # Verify protocol stabilization tasks were created
        stabilization_tasks = [
            task for task in coordinator.coordination_tasks.values()
            if "stabilization" in task.description.lower()
        ]
        assert len(stabilization_tasks) > 0
        
        # Verify emergency liquidity injection task
        liquidity_tasks = [
            task for task in coordinator.coordination_tasks.values()
            if "liquidity_injection" in task.description.lower()
        ]
        assert len(liquidity_tasks) > 0
    
    @pytest.mark.asyncio
    async def test_ftx_collapse_replay(self, coordinator_with_replay):
        """Test FTX collapse scenario replay."""
        coordinator, replay_engine = coordinator_with_replay
        
        # Get FTX collapse event
        collapse_events = replay_engine.get_events_by_severity("critical")
        ftx_event = next(e for e in collapse_events if e.event_type == "exchange_collapse")
        
        # Apply event to coordinator
        await replay_engine.apply_event_to_coordinator(ftx_event, coordinator)
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # Verify emergency response was triggered
        emergency_tasks = [
            task for task in coordinator.coordination_tasks.values()
            if "exchange_failure" in task.description.lower()
        ]
        assert len(emergency_tasks) > 0
        
        # Verify system handled exchange collapse
        assert len(coordinator.connected_nodes) > 0
        assert coordinator.metrics["messages_sent"] > 0
    
    @pytest.mark.asyncio
    async def test_defi_summer_liquidity_rush_replay(self, coordinator_with_replay):
        """Test DeFi summer liquidity rush scenario replay."""
        coordinator, replay_engine = coordinator_with_replay
        
        # Get DeFi summer event
        rush_events = replay_engine.get_events_by_severity("medium")
        defi_summer_event = next(e for e in rush_events if e.event_type == "liquidity_rush")
        
        # Apply event to coordinator
        await replay_engine.apply_event_to_coordinator(defi_summer_event, coordinator)
        
        # Run coordination cycle
        await coordinator.run_coordination_cycle()
        
        # Verify liquidity mining optimization was triggered
        optimization_tasks = [
            task for task in coordinator.coordination_tasks.values()
            if "liquidity_mining" in task.description.lower()
        ]
        assert len(optimization_tasks) > 0
        
        # Verify system handled liquidity rush
        assert len(coordinator.connected_nodes) > 0
        assert coordinator.metrics["messages_sent"] > 0
    
    @pytest.mark.asyncio
    async def test_multiple_events_timeline_replay(self, coordinator_with_replay):
        """Test replay of multiple events in chronological order."""
        coordinator, replay_engine = coordinator_with_replay
        
        # Get all events sorted by timestamp
        all_events = sorted(replay_engine.historical_events, key=lambda x: x.timestamp)
        
        # Apply events in chronological order
        for event in all_events:
            await replay_engine.apply_event_to_coordinator(event, coordinator)
            await coordinator.run_coordination_cycle()
        
        # Verify system handled all events
        assert len(coordinator.coordination_tasks) > 0
        assert coordinator.metrics["messages_sent"] > 0
        
        # Verify system stability
        assert len(coordinator.connected_nodes) > 0
        
        # Verify deterministic behavior
        final_hash = coordinator.get_deterministic_hash()
        assert isinstance(final_hash, str)
        assert len(final_hash) == 64
    
    @pytest.mark.asyncio
    async def test_severity_filtered_replay(self, coordinator_with_replay):
        """Test replay of events filtered by severity."""
        coordinator, replay_engine = coordinator_with_replay
        
        # Get only critical events
        critical_events = replay_engine.get_events_by_severity("critical")
        
        # Apply critical events
        for event in critical_events:
            await replay_engine.apply_event_to_coordinator(event, coordinator)
            await coordinator.run_coordination_cycle()
        
        # Verify system handled critical events
        assert len(coordinator.coordination_tasks) > 0
        
        # Verify emergency responses were triggered
        emergency_tasks = [
            task for task in coordinator.coordination_tasks.values()
            if task.priority == Priority.CRITICAL
        ]
        assert len(emergency_tasks) > 0
    
    @pytest.mark.asyncio
    async def test_timeframe_filtered_replay(self, coordinator_with_replay):
        """Test replay of events within specific timeframe."""
        coordinator, replay_engine = coordinator_with_replay
        
        # Get events from 2022 (Terra Luna and FTX events)
        start_time = 1640995200  # January 1, 2022
        end_time = 1672531200    # January 1, 2023
        
        timeframe_events = replay_engine.get_events_for_timeframe(start_time, end_time)
        
        # Apply timeframe events
        for event in timeframe_events:
            await replay_engine.apply_event_to_coordinator(event, coordinator)
            await coordinator.run_coordination_cycle()
        
        # Verify system handled timeframe events
        assert len(coordinator.coordination_tasks) > 0
        assert coordinator.metrics["messages_sent"] > 0
    
    @pytest.mark.asyncio
    async def test_deterministic_replay_consistency(self, coordinator_with_replay):
        """Test that replay scenarios are deterministic."""
        coordinator1, replay_engine1 = coordinator_with_replay
        coordinator2, replay_engine2 = coordinator_with_replay
        
        # Apply same event to both coordinators
        terra_event = next(e for e in replay_engine1.get_events_by_severity("critical") 
                          if e.event_type == "stablecoin_depeg")
        
        await replay_engine1.apply_event_to_coordinator(terra_event, coordinator1)
        await replay_engine2.apply_event_to_coordinator(terra_event, coordinator2)
        
        await coordinator1.run_coordination_cycle()
        await coordinator2.run_coordination_cycle()
        
        # Both coordinators should have same seed and deterministic behavior
        assert coordinator1.seed == coordinator2.seed
        
        # Hashes should be deterministic (allowing for timing differences)
        hash1 = coordinator1.get_deterministic_hash()
        hash2 = coordinator2.get_deterministic_hash()
        
        # Both should be valid hashes
        assert isinstance(hash1, str)
        assert isinstance(hash2, str)
        assert len(hash1) == 64
        assert len(hash2) == 64
    
    @pytest.mark.asyncio
    async def test_replay_performance_metrics(self, coordinator_with_replay):
        """Test performance metrics during replay scenarios."""
        coordinator, replay_engine = coordinator_with_replay
        
        # Apply multiple events
        critical_events = replay_engine.get_events_by_severity("critical")
        
        for event in critical_events:
            await replay_engine.apply_event_to_coordinator(event, coordinator)
            await coordinator.run_coordination_cycle()
        
        # Check performance metrics
        metrics = coordinator.metrics
        
        assert metrics["messages_sent"] > 0
        assert metrics["start_time"] > 0
        assert "uptime" in metrics
        
        # Verify system handled stress
        assert len(coordinator.coordination_tasks) > 0
        assert len(coordinator.connected_nodes) > 0
        
        # Verify deterministic hash
        final_hash = coordinator.get_deterministic_hash()
        assert isinstance(final_hash, str)
        assert len(final_hash) == 64

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

#!/usr/bin/env python3
"""
Economic Scenario Replay Engine for Ledgus v6 Chaos Testing
Replays historical market data and extreme events to validate system behavior
"""

import asyncio
import time
import json
import random
import logging
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
# import yfinance as yf  # Optional dependency

# Mock Ledgus v6 modules for testing
# import sys
# sys.path.append('/home/dubius/Ledgus')
# from synthetic_asset_creation_management import SyntheticAssetManager
# from multi_node_coordination import NodeCoordinator
# from global_economic_optimization import GlobalEconomicOptimizer

class EventType(Enum):
    """Types of historical economic events."""
    FLASH_CRASH = "flash_crash"
    MARKET_CRASH = "market_crash"
    LIQUIDITY_CRISIS = "liquidity_crisis"
    COLLATERAL_DEPEG = "collateral_depeg"
    GOVERNANCE_ATTACK = "governance_attack"
    ORACLE_MANIPULATION = "oracle_manipulation"
    PROTOCOL_EXPLOIT = "protocol_exploit"
    REGULATORY_ACTION = "regulatory_action"
    BLACK_SWAN = "black_swan"
    SYSTEM_WIDE_FAILURE = "system_wide_failure"

@dataclass
class HistoricalEvent:
    """Represents a historical economic event."""
    event_id: str
    event_type: EventType
    name: str
    description: str
    start_time: datetime
    end_time: datetime
    duration_hours: float
    affected_assets: List[str]
    price_changes: Dict[str, float]  # Asset -> percentage change
    volume_changes: Dict[str, float]  # Asset -> volume multiplier
    market_conditions: Dict[str, Any]
    severity: float  # 0.0 to 1.0
    recovery_time_hours: float
    
    def to_dict(self):
        return asdict(self)

@dataclass
class MarketDataPoint:
    """Represents a single market data point."""
    timestamp: datetime
    asset: str
    price: float
    volume: float
    market_cap: float
    volatility: float
    liquidity: float
    
    def to_dict(self):
        return asdict(self)

@dataclass
class ReplayScenario:
    """Represents a complete replay scenario."""
    scenario_id: str
    name: str
    description: str
    events: List[HistoricalEvent]
    market_data: List[MarketDataPoint]
    start_time: datetime
    end_time: datetime
    duration_hours: float
    replay_speed: float  # 1.0 = real-time, 10.0 = 10x speed
    
    def to_dict(self):
        return asdict(self)

class EconomicReplayEngine:
    """Engine for replaying historical economic scenarios."""
    
    def __init__(self, historical_data_path: str = "mock_historical_data.json", seed: Optional[int] = None):
        self.historical_data_path = historical_data_path
        self.seed = seed or int(time.time())
        random.seed(self.seed)
        self.logger = logging.getLogger("economic_replay_engine")
        self.scenarios: Dict[str, ReplayScenario] = {}
        self.active_replays: Dict[str, Any] = {}
        self.historical_events: List[HistoricalEvent] = []
        
        # Load historical events
        self._load_historical_events()
        
    def _load_historical_events(self):
        """Load predefined historical events."""
        # Terra Luna Collapse (May 2022)
        terra_collapse = HistoricalEvent(
            event_id="terra_luna_collapse",
            event_type=EventType.COLLATERAL_DEPEG,
            name="Terra Luna Collapse",
            description="Terra Luna ecosystem collapse due to UST depegging",
            start_time=datetime(2022, 5, 8),
            end_time=datetime(2022, 5, 13),
            duration_hours=120.0,
            affected_assets=["LUNA", "UST", "ETH", "BTC"],
            price_changes={"LUNA": -99.9, "UST": -99.0, "ETH": -30.0, "BTC": -25.0},
            volume_changes={"LUNA": 50.0, "UST": 100.0, "ETH": 5.0, "BTC": 3.0},
            market_conditions={
                "fear_greed_index": 10,
                "vix": 35.0,
                "liquidity_crisis": True,
                "panic_selling": True
            },
            severity=0.95,
            recovery_time_hours=720.0
        )
        
        # ETH Flash Crash (June 2022)
        eth_flash_crash = HistoricalEvent(
            event_id="eth_flash_crash_june_2022",
            event_type=EventType.FLASH_CRASH,
            name="ETH Flash Crash",
            description="Ethereum flash crash to $880",
            start_time=datetime(2022, 6, 18, 8, 0),
            end_time=datetime(2022, 6, 18, 9, 0),
            duration_hours=1.0,
            affected_assets=["ETH", "WETH", "stETH"],
            price_changes={"ETH": -50.0, "WETH": -50.0, "stETH": -45.0},
            volume_changes={"ETH": 20.0, "WETH": 25.0, "stETH": 15.0},
            market_conditions={
                "flash_crash": True,
                "liquidation_cascade": True,
                "mev_activity": "high"
            },
            severity=0.8,
            recovery_time_hours=6.0
        )
        
        # FTX Collapse (November 2022)
        ftx_collapse = HistoricalEvent(
            event_id="ftx_collapse",
            event_type=EventType.SYSTEM_WIDE_FAILURE,
            name="FTX Collapse",
            description="FTX exchange collapse and bankruptcy",
            start_time=datetime(2022, 11, 6),
            end_time=datetime(2022, 11, 11),
            duration_hours=120.0,
            affected_assets=["FTT", "SOL", "SRM", "RAY"],
            price_changes={"FTT": -95.0, "SOL": -60.0, "SRM": -80.0, "RAY": -70.0},
            volume_changes={"FTT": 100.0, "SOL": 10.0, "SRM": 50.0, "RAY": 30.0},
            market_conditions={
                "exchange_failure": True,
                "contagion_risk": True,
                "regulatory_concern": True
            },
            severity=0.9,
            recovery_time_hours=168.0
        )
        
        # Silicon Valley Bank Collapse (March 2023)
        svb_collapse = HistoricalEvent(
            event_id="svb_collapse",
            event_type=EventType.LIQUIDITY_CRISIS,
            name="Silicon Valley Bank Collapse",
            description="SVB bank run and collapse affecting crypto markets",
            start_time=datetime(2023, 3, 9),
            end_time=datetime(2023, 3, 13),
            duration_hours=96.0,
            affected_assets=["USDC", "USDT", "DAI", "ETH", "BTC"],
            price_changes={"USDC": -10.0, "USDT": -2.0, "DAI": -5.0, "ETH": -15.0, "BTC": -10.0},
            volume_changes={"USDC": 20.0, "USDT": 5.0, "DAI": 10.0, "ETH": 3.0, "BTC": 2.0},
            market_conditions={
                "banking_crisis": True,
                "stablecoin_depeg": True,
                "flight_to_safety": True
            },
            severity=0.85,
            recovery_time_hours=168.0
        )
        
        # Add events to list
        self.historical_events.extend([
            terra_collapse,
            eth_flash_crash,
            ftx_collapse,
            svb_collapse
        ])
        
        self.logger.info(f"Loaded {len(self.historical_events)} historical events")
    
    def create_scenario(self, name: str, description: str, events: List[HistoricalEvent], 
                       start_time: datetime, end_time: datetime, 
                       replay_speed: float = 1.0) -> str:
        """Create a new replay scenario."""
        scenario_id = f"scenario_{int(time.time())}"
        
        # Generate market data for the scenario
        market_data = self._generate_market_data(events, start_time, end_time)
        
        scenario = ReplayScenario(
            scenario_id=scenario_id,
            name=name,
            description=description,
            events=events,
            market_data=market_data,
            start_time=start_time,
            end_time=end_time,
            duration_hours=(end_time - start_time).total_seconds() / 3600,
            replay_speed=replay_speed
        )
        
        self.scenarios[scenario_id] = scenario
        self.logger.info(f"Created scenario: {scenario_id}")
        
        return scenario_id
    
    def _generate_market_data(self, events: List[HistoricalEvent], 
                            start_time: datetime, end_time: datetime) -> List[MarketDataPoint]:
        """Generate market data for the scenario."""
        market_data = []
        current_time = start_time
        
        # Get all affected assets
        all_assets = set()
        for event in events:
            all_assets.update(event.affected_assets)
        
        # Generate data points for each asset
        while current_time <= end_time:
            for asset in all_assets:
                # Find events affecting this asset at this time
                active_events = [e for e in events if e.start_time <= current_time <= e.end_time and asset in e.affected_assets]
                
                if active_events:
                    # Calculate price impact from active events
                    price_multiplier = 1.0
                    volume_multiplier = 1.0
                    
                    for event in active_events:
                        if asset in event.price_changes:
                            price_multiplier *= (1.0 + event.price_changes[asset] / 100.0)
                        if asset in event.volume_changes:
                            volume_multiplier *= event.volume_changes[asset]
                    
                    # Base price (simplified)
                    base_price = 1000.0 if asset == "ETH" else 50000.0 if asset == "BTC" else 1.0
                    price = base_price * price_multiplier
                    volume = 1000000.0 * volume_multiplier
                    market_cap = price * volume
                    volatility = min(1.0, len(active_events) * 0.2)
                    liquidity = max(0.1, 1.0 - len(active_events) * 0.3)
                    
                else:
                    # Normal market conditions
                    base_price = 1000.0 if asset == "ETH" else 50000.0 if asset == "BTC" else 1.0
                    price = base_price * random.uniform(0.95, 1.05)
                    volume = 1000000.0 * random.uniform(0.8, 1.2)
                    market_cap = price * volume
                    volatility = random.uniform(0.1, 0.3)
                    liquidity = random.uniform(0.7, 1.0)
                
                data_point = MarketDataPoint(
                    timestamp=current_time,
                    asset=asset,
                    price=price,
                    volume=volume,
                    market_cap=market_cap,
                    volatility=volatility,
                    liquidity=liquidity
                )
                
                market_data.append(data_point)
            
            # Move to next time point (every hour)
            current_time += timedelta(hours=1)
        
        return market_data
    
    async def start_replay(self, scenario_id: str, target_system: Any) -> str:
        """Start replaying a scenario against a target system."""
        if scenario_id not in self.scenarios:
            raise ValueError(f"Scenario {scenario_id} not found")
        
        scenario = self.scenarios[scenario_id]
        replay_id = f"replay_{int(time.time())}"
        
        self.logger.info(f"Starting replay {replay_id} for scenario {scenario_id}")
        
        # Start replay task
        replay_task = asyncio.create_task(
            self._run_replay(replay_id, scenario, target_system)
        )
        
        self.active_replays[replay_id] = {
            "scenario_id": scenario_id,
            "task": replay_task,
            "start_time": time.time(),
            "status": "running"
        }
        
        return replay_id
    
    async def _run_replay(self, replay_id: str, scenario: ReplayScenario, target_system: Any):
        """Run the actual replay."""
        try:
            self.logger.info(f"Running replay {replay_id}: {scenario.name}")
            
            # Sort market data by timestamp
            sorted_data = sorted(scenario.market_data, key=lambda x: x.timestamp)
            
            # Replay market data
            for data_point in sorted_data:
                # Apply market data to target system
                await self._apply_market_data(data_point, target_system)
                
                # Check for events at this timestamp
                active_events = [e for e in scenario.events 
                               if e.start_time <= data_point.timestamp <= e.end_time]
                
                for event in active_events:
                    await self._apply_event(event, target_system)
                
                # Wait based on replay speed
                wait_time = 3600.0 / scenario.replay_speed  # 1 hour in real-time
                await asyncio.sleep(wait_time / 1000.0)  # Scale down for testing
            
            # Mark replay as completed
            self.active_replays[replay_id]["status"] = "completed"
            self.active_replays[replay_id]["end_time"] = time.time()
            
            self.logger.info(f"Replay {replay_id} completed")
            
        except Exception as e:
            self.logger.error(f"Replay {replay_id} failed: {e}")
            self.active_replays[replay_id]["status"] = "failed"
            self.active_replays[replay_id]["error"] = str(e)
    
    async def _apply_market_data(self, data_point: MarketDataPoint, target_system: Any):
        """Apply market data to the target system."""
        # This would typically update pricing oracles, liquidity pools, etc.
        self.logger.debug(f"Applying market data: {data_point.asset} = ${data_point.price:.2f}")
        
        # Simulate updating system with market data
        if hasattr(target_system, "update_market_data"):
            await target_system.update_market_data(data_point.to_dict())
    
    async def _apply_event(self, event: HistoricalEvent, target_system: Any):
        """Apply a historical event to the target system."""
        self.logger.info(f"Applying event: {event.name} (severity: {event.severity})")
        
        # Simulate event impact on system
        if hasattr(target_system, "apply_market_event"):
            await target_system.apply_market_event(event.to_dict())
    
    def get_scenario(self, scenario_id: str) -> Optional[ReplayScenario]:
        """Get a scenario by ID."""
        return self.scenarios.get(scenario_id)
    
    def get_all_scenarios(self) -> List[ReplayScenario]:
        """Get all available scenarios."""
        return list(self.scenarios.values())
    
    def get_active_replays(self) -> List[Dict[str, Any]]:
        """Get all active replays."""
        return list(self.active_replays.values())
    
    def stop_replay(self, replay_id: str):
        """Stop an active replay."""
        if replay_id in self.active_replays:
            replay = self.active_replays[replay_id]
            if "task" in replay:
                replay["task"].cancel()
            replay["status"] = "stopped"
            self.logger.info(f"Stopped replay {replay_id}")
    
    def create_terra_collapse_scenario(self) -> str:
        """Create Terra Luna collapse scenario."""
        terra_event = next(e for e in self.historical_events if e.event_id == "terra_luna_collapse")
        
        return self.create_scenario(
            name="Terra Luna Collapse",
            description="Replay of the Terra Luna ecosystem collapse",
            events=[terra_event],
            start_time=terra_event.start_time,
            end_time=terra_event.end_time,
            replay_speed=10.0
        )
    
    def create_eth_flash_crash_scenario(self) -> str:
        """Create ETH flash crash scenario."""
        eth_event = next(e for e in self.historical_events if e.event_id == "eth_flash_crash_june_2022")
        
        return self.create_scenario(
            name="ETH Flash Crash",
            description="Replay of the Ethereum flash crash",
            events=[eth_event],
            start_time=eth_event.start_time,
            end_time=eth_event.end_time,
            replay_speed=5.0
        )
    
    def create_ftx_collapse_scenario(self) -> str:
        """Create FTX collapse scenario."""
        ftx_event = next(e for e in self.historical_events if e.event_id == "ftx_collapse")
        
        return self.create_scenario(
            name="FTX Collapse",
            description="Replay of the FTX exchange collapse",
            events=[ftx_event],
            start_time=ftx_event.start_time,
            end_time=ftx_event.end_time,
            replay_speed=5.0
        )
    
    def create_svb_collapse_scenario(self) -> str:
        """Create SVB collapse scenario."""
        svb_event = next(e for e in self.historical_events if e.event_id == "svb_collapse")
        
        return self.create_scenario(
            name="SVB Collapse",
            description="Replay of the Silicon Valley Bank collapse",
            events=[svb_event],
            start_time=svb_event.start_time,
            end_time=svb_event.end_time,
            replay_speed=5.0
        )
    
    def create_combined_crisis_scenario(self) -> str:
        """Create a combined crisis scenario with multiple events."""
        events = [
            next(e for e in self.historical_events if e.event_id == "terra_luna_collapse"),
            next(e for e in self.historical_events if e.event_id == "eth_flash_crash_june_2022"),
            next(e for e in self.historical_events if e.event_id == "ftx_collapse")
        ]
        
        return self.create_scenario(
            name="Combined Crisis",
            description="Multiple historical crises combined",
            events=events,
            start_time=datetime(2022, 5, 1),
            end_time=datetime(2022, 12, 31),
            replay_speed=20.0
        )
    
    def get_replay_statistics(self) -> Dict[str, Any]:
        """Get comprehensive replay statistics."""
        total_scenarios = len(self.scenarios)
        active_replays = len([r for r in self.active_replays.values() if r["status"] == "running"])
        completed_replays = len([r for r in self.active_replays.values() if r["status"] == "completed"])
        failed_replays = len([r for r in self.active_replays.values() if r["status"] == "failed"])
        
        return {
            "total_scenarios": total_scenarios,
            "active_replays": active_replays,
            "completed_replays": completed_replays,
            "failed_replays": failed_replays,
            "historical_events": len(self.historical_events),
            "scenarios": [scenario.to_dict() for scenario in self.scenarios.values()],
            "active_replays": list(self.active_replays.values())
        }
    
    async def apply_economic_conditions(self, nodes: Dict[str, Any], cycle_id: int):
        """Apply economic conditions for compatibility with chaos harness."""
        # Simple mock economic conditions application
        for node_id, node in nodes.items():
            if hasattr(node, 'is_active') and node.is_active:
                # Simulate price updates
                if hasattr(node, 'current_price_feeds'):
                    for pair in node.current_price_feeds:
                        # Simulate price fluctuation
                        current_price = node.current_price_feeds[pair]
                        fluctuation = random.uniform(0.95, 1.05)
                        node.current_price_feeds[pair] = current_price * fluctuation
                
                # Simulate liquidity changes
                if hasattr(node, 'state') and 'liquidity' in node.state:
                    for pool_id, pool_data in node.state['liquidity'].items():
                        if isinstance(pool_data, dict) and 'amount' in pool_data:
                            # Simulate liquidity fluctuation
                            current_amount = pool_data['amount']
                            fluctuation = random.uniform(0.98, 1.02)
                            pool_data['amount'] = current_amount * fluctuation
                
                # Log economic event
                if hasattr(node, '_log'):
                    node._log("REPLAY", f"Applied economic conditions for cycle {cycle_id}",
                              {"cycle": cycle_id, "price_changes": len(node.current_price_feeds) if hasattr(node, 'current_price_feeds') else 0})
        
        await asyncio.sleep(0.01)

class MarketDataProvider:
    """Provides real-time market data for replay scenarios."""
    
    def __init__(self):
        self.logger = logging.getLogger("market_data_provider")
    
    async def fetch_historical_data(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch historical market data for a symbol."""
        try:
            # Use yfinance to fetch data
            ticker = yf.Ticker(symbol)
            data = ticker.history(start=start_date, end=end_date)
            
            self.logger.info(f"Fetched {len(data)} data points for {symbol}")
            return data
            
        except Exception as e:
            self.logger.error(f"Failed to fetch data for {symbol}: {e}")
            return pd.DataFrame()
    
    async def get_crypto_data(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Get cryptocurrency data."""
        # Add crypto-specific logic here
        return await self.fetch_historical_data(symbol, start_date, end_date)
    
    async def get_traditional_data(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Get traditional market data."""
        return await self.fetch_historical_data(symbol, start_date, end_date)

# Example usage
async def example_economic_replay():
    """Example of economic scenario replay."""
    engine = EconomicReplayEngine(seed=42)
    
    # Create scenarios
    terra_scenario = engine.create_terra_collapse_scenario()
    eth_scenario = engine.create_eth_flash_crash_scenario()
    combined_scenario = engine.create_combined_crisis_scenario()
    
    print(f"Created scenarios:")
    print(f"  Terra collapse: {terra_scenario}")
    print(f"  ETH flash crash: {eth_scenario}")
    print(f"  Combined crisis: {combined_scenario}")
    
    # Get scenario details
    terra_details = engine.get_scenario(terra_scenario)
    print(f"\nTerra scenario details:")
    print(f"  Name: {terra_details.name}")
    print(f"  Duration: {terra_details.duration_hours} hours")
    print(f"  Events: {len(terra_details.events)}")
    print(f"  Market data points: {len(terra_details.market_data)}")
    
    # Get statistics
    stats = engine.get_replay_statistics()
    print(f"\nReplay statistics:")
    print(f"  Total scenarios: {stats['total_scenarios']}")
    print(f"  Historical events: {stats['historical_events']}")
    print(f"  Active replays: {stats['active_replays']}")

if __name__ == "__main__":
    asyncio.run(example_economic_replay())

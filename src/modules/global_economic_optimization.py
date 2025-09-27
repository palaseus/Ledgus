import asyncio
import time
import uuid
from collections import defaultdict, deque
from typing import Dict, List, Any, Optional, Deque, Tuple
import random
import json
import numpy as np

class EconomicState:
    def __init__(self, state_id: str, timestamp: int, global_metrics: Dict[str, float],
                 chain_metrics: Dict[str, Dict[str, float]], node_metrics: Dict[str, Dict[str, float]]):
        self.state_id = state_id
        self.timestamp = timestamp
        self.global_metrics = global_metrics  # {"total_tvl": 1000000, "total_volume": 500000, "efficiency": 0.85}
        self.chain_metrics = chain_metrics  # {"ethereum": {"tvl": 500000, "volume": 300000}}
        self.node_metrics = node_metrics  # {"node_001": {"cpu": 0.5, "memory": 0.6, "profit": 1000}}
        self.optimization_score: float = 0.0
        self.last_updated: int = int(time.time())

    def to_dict(self):
        return {
            "state_id": self.state_id,
            "timestamp": self.timestamp,
            "global_metrics": self.global_metrics,
            "chain_metrics": self.chain_metrics,
            "node_metrics": self.node_metrics,
            "optimization_score": self.optimization_score,
            "last_updated": self.last_updated,
        }

class CapitalAllocation:
    def __init__(self, allocation_id: str, asset: str, chain_id: str, amount: float,
                 allocation_type: str, expected_return: float, risk_score: float):
        self.allocation_id = allocation_id
        self.asset = asset
        self.chain_id = chain_id
        self.amount = amount
        self.allocation_type = allocation_type  # "liquidity", "arbitrage", "lending", "synthetic"
        self.expected_return = expected_return
        self.risk_score = risk_score
        self.created_at: int = int(time.time())
        self.status: str = "active"  # active, completed, failed
        self.actual_return: float = 0.0

    def to_dict(self):
        return {
            "allocation_id": self.allocation_id,
            "asset": self.asset,
            "chain_id": self.chain_id,
            "amount": self.amount,
            "allocation_type": self.allocation_type,
            "expected_return": self.expected_return,
            "risk_score": self.risk_score,
            "created_at": self.created_at,
            "status": self.status,
            "actual_return": self.actual_return,
        }

class CrossChainFlow:
    def __init__(self, flow_id: str, from_chain: str, to_chain: str, asset: str, amount: float,
                 flow_type: str, estimated_duration: int, gas_cost: float):
        self.flow_id = flow_id
        self.from_chain = from_chain
        self.to_chain = to_chain
        self.asset = asset
        self.amount = amount
        self.flow_type = flow_type  # "arbitrage", "liquidity_rebalance", "synthetic_minting"
        self.estimated_duration = estimated_duration  # seconds
        self.gas_cost = gas_cost
        self.created_at: int = int(time.time())
        self.status: str = "pending"  # pending, in_progress, completed, failed
        self.actual_duration: Optional[int] = None
        self.actual_gas_cost: Optional[float] = None

    def to_dict(self):
        return {
            "flow_id": self.flow_id,
            "from_chain": self.from_chain,
            "to_chain": self.to_chain,
            "asset": self.asset,
            "amount": self.amount,
            "flow_type": self.flow_type,
            "estimated_duration": self.estimated_duration,
            "gas_cost": self.gas_cost,
            "created_at": self.created_at,
            "status": self.status,
            "actual_duration": self.actual_duration,
            "actual_gas_cost": self.actual_gas_cost,
        }

class PredictiveModel:
    def __init__(self, model_id: str, model_type: str):
        self.model_id = model_id
        self.model_type = model_type  # "liquidity_demand", "price_prediction", "volatility_forecast"
        self.accuracy: float = random.uniform(0.7, 0.95)
        self.last_trained: int = int(time.time())
        self.predictions: Deque[Dict[str, Any]] = deque(maxlen=1000)
        print(f"[PredictiveModel {model_id}] Initialized.")

    async def predict_liquidity_demand(self, chain_id: str, time_horizon: int = 24) -> Dict[str, Any]:
        """Predicts liquidity demand for a specific chain."""
        await asyncio.sleep(0.1)  # Simulate prediction time
        
        # Simulate prediction based on historical data and market conditions
        base_demand = random.uniform(100000, 1000000)
        volatility_factor = random.uniform(0.8, 1.2)
        trend_factor = random.uniform(0.9, 1.1)
        
        predicted_demand = base_demand * volatility_factor * trend_factor
        
        prediction = {
            "chain_id": chain_id,
            "time_horizon": time_horizon,
            "predicted_demand": predicted_demand,
            "confidence": self.accuracy,
            "factors": {
                "volatility": volatility_factor,
                "trend": trend_factor,
                "base_demand": base_demand
            },
            "timestamp": int(time.time())
        }
        
        self.predictions.append(prediction)
        return prediction

    async def predict_price_movement(self, asset: str, chain_id: str, time_horizon: int = 1) -> Dict[str, Any]:
        """Predicts price movement for a specific asset."""
        await asyncio.sleep(0.05)  # Simulate prediction time
        
        # Simulate price prediction
        current_price = random.uniform(100, 10000)
        price_change = random.uniform(-0.1, 0.1)  # -10% to +10%
        predicted_price = current_price * (1 + price_change)
        
        prediction = {
            "asset": asset,
            "chain_id": chain_id,
            "time_horizon": time_horizon,
            "current_price": current_price,
            "predicted_price": predicted_price,
            "price_change": price_change,
            "confidence": self.accuracy,
            "timestamp": int(time.time())
        }
        
        self.predictions.append(prediction)
        return prediction

    async def predict_volatility(self, asset: str, chain_id: str, time_horizon: int = 24) -> Dict[str, Any]:
        """Predicts volatility for a specific asset."""
        await asyncio.sleep(0.03)  # Simulate prediction time
        
        # Simulate volatility prediction
        base_volatility = random.uniform(0.05, 0.3)
        market_stress_factor = random.uniform(0.8, 1.5)
        predicted_volatility = base_volatility * market_stress_factor
        
        prediction = {
            "asset": asset,
            "chain_id": chain_id,
            "time_horizon": time_horizon,
            "predicted_volatility": predicted_volatility,
            "base_volatility": base_volatility,
            "market_stress_factor": market_stress_factor,
            "confidence": self.accuracy,
            "timestamp": int(time.time())
        }
        
        self.predictions.append(prediction)
        return prediction

class GlobalEconomicOptimizer:
    def __init__(self):
        self.economic_states: Deque[EconomicState] = deque(maxlen=1000)
        self.capital_allocations: Dict[str, CapitalAllocation] = {}
        self.cross_chain_flows: Dict[str, CrossChainFlow] = {}
        self.predictive_models: Dict[str, PredictiveModel] = {}
        self.optimization_logs: Deque[Dict[str, Any]] = deque(maxlen=1000)
        self.mu = asyncio.Lock()
        print("[GlobalEconomicOptimizer] Initialized.")

        self._initialize_predictive_models()

    def _initialize_predictive_models(self):
        # Initialize predictive models
        models = [
            ("liquidity_demand_model", "liquidity_demand"),
            ("price_prediction_model", "price_prediction"),
            ("volatility_forecast_model", "volatility_forecast")
        ]
        
        for model_id, model_type in models:
            self.predictive_models[model_id] = PredictiveModel(model_id, model_type)

    async def _log(self, level: str, message: str, details: Optional[Dict[str, Any]] = None):
        log_entry = {
            "log_id": str(uuid.uuid4()),
            "timestamp": int(time.time()),
            "level": level,
            "message": message,
            "details": details if details else {}
        }
        self.optimization_logs.append(log_entry)
        print(f"[GlobalEconomicOptimizer][{level}] {message} {details if details else ''}")

    async def collect_economic_state(self) -> EconomicState:
        """Collects current economic state from all sources."""
        # Simulate data collection from various sources
        global_metrics = {
            "total_tvl": random.uniform(5000000, 50000000),
            "total_volume": random.uniform(1000000, 10000000),
            "efficiency": random.uniform(0.7, 0.95),
            "cross_chain_flows": random.randint(100, 1000),
            "active_nodes": random.randint(5, 20)
        }
        
        chain_metrics = {}
        chains = ["ethereum", "arbitrum", "polygon", "solana", "avalanche"]
        for chain in chains:
            chain_metrics[chain] = {
                "tvl": random.uniform(100000, 10000000),
                "volume": random.uniform(50000, 5000000),
                "efficiency": random.uniform(0.6, 0.9),
                "gas_price": random.uniform(10, 200),
                "active_pools": random.randint(10, 100)
            }
        
        node_metrics = {}
        for i in range(1, 6):  # 5 nodes
            node_id = f"node_{i:03d}"
            node_metrics[node_id] = {
                "cpu_usage": random.uniform(0.2, 0.8),
                "memory_usage": random.uniform(0.3, 0.7),
                "profit_24h": random.uniform(100, 10000),
                "efficiency": random.uniform(0.7, 0.95),
                "active_tasks": random.randint(1, 10)
            }
        
        # Calculate optimization score
        optimization_score = self._calculate_optimization_score(global_metrics, chain_metrics, node_metrics)
        
        state = EconomicState(
            state_id=str(uuid.uuid4()),
            timestamp=int(time.time()),
            global_metrics=global_metrics,
            chain_metrics=chain_metrics,
            node_metrics=node_metrics
        )
        state.optimization_score = optimization_score
        
        self.economic_states.append(state)
        return state

    def _calculate_optimization_score(self, global_metrics: Dict[str, float], 
                                    chain_metrics: Dict[str, Dict[str, float]], 
                                    node_metrics: Dict[str, Dict[str, float]]) -> float:
        """Calculates an optimization score based on current metrics."""
        # Weighted scoring based on various factors
        efficiency_score = global_metrics.get("efficiency", 0.5)
        volume_score = min(global_metrics.get("total_volume", 0) / 1000000, 1.0)
        
        # Chain efficiency average
        chain_efficiencies = [metrics.get("efficiency", 0.5) for metrics in chain_metrics.values()]
        avg_chain_efficiency = sum(chain_efficiencies) / len(chain_efficiencies) if chain_efficiencies else 0.5
        
        # Node efficiency average
        node_efficiencies = [metrics.get("efficiency", 0.5) for metrics in node_metrics.values()]
        avg_node_efficiency = sum(node_efficiencies) / len(node_efficiencies) if node_efficiencies else 0.5
        
        # Calculate weighted optimization score
        optimization_score = (
            efficiency_score * 0.3 +
            volume_score * 0.2 +
            avg_chain_efficiency * 0.3 +
            avg_node_efficiency * 0.2
        )
        
        return optimization_score

    async def optimize_capital_allocation(self, available_capital: float) -> List[CapitalAllocation]:
        """Optimizes capital allocation across different opportunities."""
        allocations = []
        
        # Simulate optimization algorithm
        allocation_opportunities = [
            {"asset": "ETH", "chain": "ethereum", "type": "liquidity", "return": 0.12, "risk": 0.3},
            {"asset": "USDC", "chain": "arbitrum", "type": "lending", "return": 0.08, "risk": 0.2},
            {"asset": "BTC", "chain": "ethereum", "type": "synthetic", "return": 0.15, "risk": 0.4},
            {"asset": "SOL", "chain": "solana", "type": "arbitrage", "return": 0.20, "risk": 0.5},
        ]
        
        # Allocate capital based on risk-adjusted returns
        remaining_capital = available_capital
        for opportunity in allocation_opportunities:
            if remaining_capital <= 0:
                break
            
            # Calculate allocation amount based on risk-adjusted return
            risk_adjusted_return = opportunity["return"] / (1 + opportunity["risk"])
            allocation_amount = min(remaining_capital * 0.3, available_capital * risk_adjusted_return)
            
            if allocation_amount > 1000:  # Minimum allocation threshold
                allocation = CapitalAllocation(
                    allocation_id=str(uuid.uuid4()),
                    asset=opportunity["asset"],
                    chain_id=opportunity["chain"],
                    amount=allocation_amount,
                    allocation_type=opportunity["type"],
                    expected_return=opportunity["return"],
                    risk_score=opportunity["risk"]
                )
                
                self.capital_allocations[allocation.allocation_id] = allocation
                allocations.append(allocation)
                remaining_capital -= allocation_amount
        
        self._log("INFO", f"Optimized capital allocation: {len(allocations)} allocations", {
            "total_allocated": sum(a.amount for a in allocations),
            "remaining_capital": remaining_capital
        })
        
        return allocations

    async def optimize_cross_chain_flows(self, current_state: EconomicState) -> List[CrossChainFlow]:
        """Optimizes cross-chain asset flows based on current economic state."""
        flows = []
        
        # Analyze chain metrics to identify optimization opportunities
        chain_metrics = current_state.chain_metrics
        
        # Find chains with high TVL but low volume (potential for rebalancing)
        for chain_id, metrics in chain_metrics.items():
            tvl = metrics.get("tvl", 0)
            volume = metrics.get("volume", 0)
            efficiency = metrics.get("efficiency", 0.5)
            
            # If efficiency is low, create rebalancing flows
            if efficiency < 0.7 and tvl > 1000000:
                # Create flow to more efficient chain
                target_chains = [cid for cid, m in chain_metrics.items() 
                               if m.get("efficiency", 0) > efficiency and cid != chain_id]
                
                if target_chains:
                    target_chain = random.choice(target_chains)
                    flow = CrossChainFlow(
                        flow_id=str(uuid.uuid4()),
                        from_chain=chain_id,
                        to_chain=target_chain,
                        asset="USDC",  # Use stablecoin for rebalancing
                        amount=min(tvl * 0.1, 1000000),  # Move 10% of TVL, max 1M
                        flow_type="liquidity_rebalance",
                        estimated_duration=random.randint(300, 1800),  # 5-30 minutes
                        gas_cost=random.uniform(0.001, 0.01)
                    )
                    
                    self.cross_chain_flows[flow.flow_id] = flow
                    flows.append(flow)
        
        # Create arbitrage flows based on price discrepancies
        if random.random() < 0.3:  # 30% chance of arbitrage opportunity
            flow = CrossChainFlow(
                flow_id=str(uuid.uuid4()),
                from_chain=random.choice(list(chain_metrics.keys())),
                to_chain=random.choice(list(chain_metrics.keys())),
                asset="ETH",
                amount=random.uniform(1, 10),
                flow_type="arbitrage",
                estimated_duration=random.randint(60, 300),  # 1-5 minutes
                gas_cost=random.uniform(0.005, 0.05)
            )
            
            self.cross_chain_flows[flow.flow_id] = flow
            flows.append(flow)
        
        self._log("INFO", f"Optimized cross-chain flows: {len(flows)} flows", {
            "rebalancing_flows": len([f for f in flows if f.flow_type == "liquidity_rebalance"]),
            "arbitrage_flows": len([f for f in flows if f.flow_type == "arbitrage"])
        })
        
        return flows

    async def run_predictive_analysis(self) -> Dict[str, Any]:
        """Runs predictive analysis using all models."""
        predictions = {}
        
        # Get liquidity demand predictions
        liquidity_model = self.predictive_models["liquidity_demand_model"]
        for chain_id in ["ethereum", "arbitrum", "polygon"]:
            prediction = await liquidity_model.predict_liquidity_demand(chain_id)
            predictions[f"liquidity_demand_{chain_id}"] = prediction
        
        # Get price movement predictions
        price_model = self.predictive_models["price_prediction_model"]
        for asset in ["ETH", "BTC", "USDC"]:
            prediction = await price_model.predict_price_movement(asset, "ethereum")
            predictions[f"price_movement_{asset}"] = prediction
        
        # Get volatility predictions
        volatility_model = self.predictive_models["volatility_forecast_model"]
        for asset in ["ETH", "BTC", "SOL"]:
            prediction = await volatility_model.predict_volatility(asset, "ethereum")
            predictions[f"volatility_{asset}"] = prediction
        
        self._log("INFO", f"Completed predictive analysis: {len(predictions)} predictions")
        return predictions

    async def run_global_optimization_cycle(self):
        """Runs a complete global economic optimization cycle."""
        self._log("INFO", "Starting global economic optimization cycle...")
        
        # 1. Collect current economic state
        current_state = await self.collect_economic_state()
        self._log("INFO", f"Collected economic state with optimization score: {current_state.optimization_score:.3f}")
        
        # 2. Run predictive analysis
        predictions = await self.run_predictive_analysis()
        
        # 3. Optimize capital allocation
        available_capital = random.uniform(1000000, 10000000)  # 1M to 10M
        allocations = await self.optimize_capital_allocation(available_capital)
        
        # 4. Optimize cross-chain flows
        flows = await self.optimize_cross_chain_flows(current_state)
        
        # 5. Execute optimizations (simulated)
        for allocation in allocations:
            # Simulate allocation execution
            await asyncio.sleep(0.1)
            allocation.status = "completed"
            allocation.actual_return = allocation.expected_return * random.uniform(0.8, 1.2)
        
        for flow in flows:
            # Simulate flow execution
            await asyncio.sleep(0.2)
            flow.status = "completed"
            flow.actual_duration = flow.estimated_duration * random.uniform(0.9, 1.1)
            flow.actual_gas_cost = flow.gas_cost * random.uniform(0.8, 1.2)
        
        self._log("INFO", "Global economic optimization cycle completed.")

    def get_optimization_status(self) -> Dict[str, Any]:
        """Returns the current status of global economic optimization."""
        return {
            "economic_states": [state.to_dict() for state in self.economic_states],
            "capital_allocations": {aid: alloc.to_dict() for aid, alloc in self.capital_allocations.items()},
            "cross_chain_flows": {fid: flow.to_dict() for fid, flow in self.cross_chain_flows.items()},
            "predictive_models": {mid: {
                "model_id": model.model_id,
                "model_type": model.model_type,
                "accuracy": model.accuracy,
                "last_trained": model.last_trained,
                "predictions_count": len(model.predictions)
            } for mid, model in self.predictive_models.items()},
            "logs": list(self.optimization_logs),
        }

async def main():
    optimizer = GlobalEconomicOptimizer()
    
    print("\n--- Initial Optimization Status ---")
    status = optimizer.get_optimization_status()
    print(json.dumps(status, indent=2))
    
    print("\n--- Running First Global Optimization Cycle ---")
    await optimizer.run_global_optimization_cycle()
    
    print("\n--- Optimization Status After First Cycle ---")
    status = optimizer.get_optimization_status()
    print(json.dumps(status, indent=2))
    
    print("\n--- Running Second Global Optimization Cycle ---")
    await optimizer.run_global_optimization_cycle()
    
    print("\n--- Final Optimization Status ---")
    status = optimizer.get_optimization_status()
    print(json.dumps(status, indent=2))

if __name__ == "__main__":
    asyncio.run(main())

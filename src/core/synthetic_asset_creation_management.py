import asyncio
import time
import uuid
from collections import defaultdict, deque
from typing import Dict, List, Any, Optional, Deque, Tuple
import random
import json

class SyntheticAsset:
    def __init__(self, asset_id: str, name: str, symbol: str, underlying_assets: List[Dict[str, Any]],
                 collateral_ratio: float, minting_fee: float, burning_fee: float,
                 chain_id: str, contract_address: str, status: str = "active"):
        self.asset_id = asset_id
        self.name = name
        self.symbol = symbol
        self.underlying_assets = underlying_assets  # [{"asset": "ETH", "weight": 0.5, "chain": "ethereum"}]
        self.collateral_ratio = collateral_ratio  # e.g., 1.5 for 150% collateralization
        self.minting_fee = minting_fee  # e.g., 0.001 for 0.1%
        self.burning_fee = burning_fee  # e.g., 0.001 for 0.1%
        self.chain_id = chain_id
        self.contract_address = contract_address
        self.status = status  # active, paused, deprecated
        self.total_supply: float = 0.0
        self.total_collateral: float = 0.0
        self.created_at: int = int(time.time())
        self.last_rebalanced_at: int = int(time.time())

    def to_dict(self):
        return {
            "asset_id": self.asset_id,
            "name": self.name,
            "symbol": self.symbol,
            "underlying_assets": self.underlying_assets,
            "collateral_ratio": self.collateral_ratio,
            "minting_fee": self.minting_fee,
            "burning_fee": self.burning_fee,
            "chain_id": self.chain_id,
            "contract_address": self.contract_address,
            "status": self.status,
            "total_supply": self.total_supply,
            "total_collateral": self.total_collateral,
            "created_at": self.created_at,
            "last_rebalanced_at": self.last_rebalanced_at,
        }

class CollateralPosition:
    def __init__(self, position_id: str, asset_id: str, collateral_assets: Dict[str, float],
                 synthetic_amount: float, collateral_ratio: float, chain_id: str,
                 user_address: str, created_at: Optional[int] = None):
        self.position_id = position_id
        self.asset_id = asset_id
        self.collateral_assets = collateral_assets  # {"ETH": 10.0, "USDC": 30000.0}
        self.synthetic_amount = synthetic_amount
        self.collateral_ratio = collateral_ratio
        self.chain_id = chain_id
        self.user_address = user_address
        self.created_at = created_at if created_at is not None else int(time.time())
        self.status: str = "active"  # active, liquidated, closed
        self.liquidation_threshold: float = 1.2  # 120% of collateral ratio

    def to_dict(self):
        return {
            "position_id": self.position_id,
            "asset_id": self.asset_id,
            "collateral_assets": self.collateral_assets,
            "synthetic_amount": self.synthetic_amount,
            "collateral_ratio": self.collateral_ratio,
            "chain_id": self.chain_id,
            "user_address": self.user_address,
            "created_at": self.created_at,
            "status": self.status,
            "liquidation_threshold": self.liquidation_threshold,
        }

class PricingOracle:
    def __init__(self, oracle_id: str):
        self.oracle_id = oracle_id
        self.price_feeds: Dict[str, Dict[str, float]] = {}
        self.last_updated: Dict[str, int] = {}
        print(f"[PricingOracle {oracle_id}] Initialized.")

    async def get_price(self, asset: str, chain_id: str) -> float:
        """Gets the current price of an asset on a specific chain."""
        await asyncio.sleep(0.01)  # Simulate oracle call
        
        # Simulate price data
        base_prices = {
            "ETH": 3000.0,
            "BTC": 45000.0,
            "USDC": 1.0,
            "USDT": 1.0,
            "SOL": 100.0,
            "ARB": 1.2,
        }
        
        base_price = base_prices.get(asset, 100.0)
        # Add some volatility
        volatility = random.uniform(0.95, 1.05)
        price = base_price * volatility
        
        # Store price feed
        if chain_id not in self.price_feeds:
            self.price_feeds[chain_id] = {}
        self.price_feeds[chain_id][asset] = price
        self.last_updated[f"{chain_id}:{asset}"] = int(time.time())
        
        return price

    async def get_synthetic_asset_price(self, synthetic_asset: SyntheticAsset) -> float:
        """Calculates the price of a synthetic asset based on its underlying assets."""
        total_value = 0.0
        
        for underlying in synthetic_asset.underlying_assets:
            asset = underlying["asset"]
            weight = underlying["weight"]
            chain = underlying.get("chain", synthetic_asset.chain_id)
            
            price = await self.get_price(asset, chain)
            total_value += price * weight
        
        return total_value

class CollateralManager:
    def __init__(self):
        self.collateral_positions: Dict[str, CollateralPosition] = {}
        self.collateral_logs: Deque[Dict[str, Any]] = deque(maxlen=1000)
        print("[CollateralManager] Initialized.")

    async def create_collateral_position(self, asset_id: str, collateral_assets: Dict[str, float],
                                       synthetic_amount: float, user_address: str, chain_id: str) -> str:
        """Creates a new collateral position for minting synthetic assets."""
        position_id = str(uuid.uuid4())
        
        # Calculate collateral ratio
        total_collateral_value = sum(collateral_assets.values())  # Simplified calculation
        collateral_ratio = total_collateral_value / synthetic_amount if synthetic_amount > 0 else 0
        
        position = CollateralPosition(
            position_id=position_id,
            asset_id=asset_id,
            collateral_assets=collateral_assets,
            synthetic_amount=synthetic_amount,
            collateral_ratio=collateral_ratio,
            chain_id=chain_id,
            user_address=user_address
        )
        
        self.collateral_positions[position_id] = position
        
        self._log("INFO", f"Created collateral position {position_id}", position.to_dict())
        return position_id

    async def check_liquidation_risk(self, position_id: str, current_prices: Dict[str, float]) -> Dict[str, Any]:
        """Checks if a position is at risk of liquidation."""
        position = self.collateral_positions.get(position_id)
        if not position:
            return {"at_risk": False, "error": "Position not found"}
        
        # Calculate current collateral value
        current_collateral_value = 0.0
        for asset, amount in position.collateral_assets.items():
            price = current_prices.get(asset, 0.0)
            current_collateral_value += amount * price
        
        # Calculate current collateral ratio
        current_ratio = current_collateral_value / position.synthetic_amount if position.synthetic_amount > 0 else 0
        
        at_risk = current_ratio < position.liquidation_threshold
        
        return {
            "at_risk": at_risk,
            "current_ratio": current_ratio,
            "liquidation_threshold": position.liquidation_threshold,
            "current_collateral_value": current_collateral_value,
            "synthetic_amount": position.synthetic_amount
        }

    async def liquidate_position(self, position_id: str, reason: str) -> bool:
        """Liquidates a position that is below the liquidation threshold."""
        position = self.collateral_positions.get(position_id)
        if not position:
            return False
        
        position.status = "liquidated"
        self._log("WARN", f"Liquidated position {position_id}: {reason}", position.to_dict())
        return True

    def _log(self, level: str, message: str, details: Optional[Dict[str, Any]] = None):
        log_entry = {
            "log_id": str(uuid.uuid4()),
            "timestamp": int(time.time()),
            "level": level,
            "message": message,
            "details": details if details else {}
        }
        self.collateral_logs.append(log_entry)
        print(f"[CollateralManager][{level}] {message} {details if details else ''}")

class SyntheticAssetManager:
    def __init__(self):
        self.synthetic_assets: Dict[str, SyntheticAsset] = {}
        self.pricing_oracle = PricingOracle("main_oracle")
        self.collateral_manager = CollateralManager()
        self.asset_logs: Deque[Dict[str, Any]] = deque(maxlen=1000)
        self.mu = asyncio.Lock()
        print("[SyntheticAssetManager] Initialized.")

        self._seed_initial_assets()

    def _seed_initial_assets(self):
        # Create a synthetic USD asset backed by ETH and USDC
        synth_usd = SyntheticAsset(
            asset_id="sUSD_v1",
            name="Synthetic USD",
            symbol="sUSD",
            underlying_assets=[
                {"asset": "ETH", "weight": 0.3, "chain": "ethereum"},
                {"asset": "USDC", "weight": 0.7, "chain": "ethereum"}
            ],
            collateral_ratio=1.5,
            minting_fee=0.001,
            burning_fee=0.001,
            chain_id="ethereum",
            contract_address="0xSynthUSD"
        )
        self.synthetic_assets[synth_usd.asset_id] = synth_usd

        # Create a synthetic BTC asset backed by multiple assets
        synth_btc = SyntheticAsset(
            asset_id="sBTC_v1",
            name="Synthetic Bitcoin",
            symbol="sBTC",
            underlying_assets=[
                {"asset": "BTC", "weight": 0.4, "chain": "ethereum"},
                {"asset": "ETH", "weight": 0.3, "chain": "ethereum"},
                {"asset": "USDC", "weight": 0.3, "chain": "ethereum"}
            ],
            collateral_ratio=1.8,
            minting_fee=0.002,
            burning_fee=0.002,
            chain_id="ethereum",
            contract_address="0xSynthBTC"
        )
        self.synthetic_assets[synth_btc.asset_id] = synth_btc

        self._log("INFO", "Initial synthetic assets seeded.")

    def _log(self, level: str, message: str, details: Optional[Dict[str, Any]] = None):
        log_entry = {
            "log_id": str(uuid.uuid4()),
            "timestamp": int(time.time()),
            "level": level,
            "message": message,
            "details": details if details else {}
        }
        self.asset_logs.append(log_entry)
        print(f"[SyntheticAssetManager][{level}] {message} {details if details else ''}")

    async def create_synthetic_asset(self, name: str, symbol: str, underlying_assets: List[Dict[str, Any]],
                                   collateral_ratio: float, chain_id: str) -> str:
        """Creates a new synthetic asset."""
        async with self.mu:
            asset_id = f"{symbol}_v{len(self.synthetic_assets) + 1}"
            
            synthetic_asset = SyntheticAsset(
                asset_id=asset_id,
                name=name,
                symbol=symbol,
                underlying_assets=underlying_assets,
                collateral_ratio=collateral_ratio,
                minting_fee=0.001,  # Default 0.1%
                burning_fee=0.001,  # Default 0.1%
                chain_id=chain_id,
                contract_address=f"0xSynth{symbol}"
            )
            
            self.synthetic_assets[asset_id] = synthetic_asset
            
            self._log("INFO", f"Created synthetic asset: {name} ({symbol})", synthetic_asset.to_dict())
            return asset_id

    async def mint_synthetic_asset(self, asset_id: str, amount: float, collateral_assets: Dict[str, float],
                                 user_address: str, chain_id: str) -> Dict[str, Any]:
        """Mints synthetic assets by locking collateral."""
        async with self.mu:
            synthetic_asset = self.synthetic_assets.get(asset_id)
            if not synthetic_asset:
                return {"success": False, "error": "Synthetic asset not found"}
            
            if synthetic_asset.status != "active":
                return {"success": False, "error": "Synthetic asset not active"}
            
            # Create collateral position
            position_id = await self.collateral_manager.create_collateral_position(
                asset_id, collateral_assets, amount, user_address, chain_id
            )
            
            # Update synthetic asset supply
            synthetic_asset.total_supply += amount
            synthetic_asset.total_collateral += sum(collateral_assets.values())
            
            # Simulate on-chain minting
            await asyncio.sleep(0.5)  # Simulate transaction time
            
            self._log("INFO", f"Minted {amount} {synthetic_asset.symbol} for user {user_address}", {
                "asset_id": asset_id,
                "amount": amount,
                "position_id": position_id,
                "user_address": user_address
            })
            
            return {
                "success": True,
                "asset_id": asset_id,
                "amount": amount,
                "position_id": position_id,
                "transaction_hash": f"0x{random.randint(100000, 999999):06x}"
            }

    async def burn_synthetic_asset(self, asset_id: str, amount: float, user_address: str) -> Dict[str, Any]:
        """Burns synthetic assets to unlock collateral."""
        async with self.mu:
            synthetic_asset = self.synthetic_assets.get(asset_id)
            if not synthetic_asset:
                return {"success": False, "error": "Synthetic asset not found"}
            
            if synthetic_asset.total_supply < amount:
                return {"success": False, "error": "Insufficient synthetic asset supply"}
            
            # Update synthetic asset supply
            synthetic_asset.total_supply -= amount
            
            # Simulate on-chain burning
            await asyncio.sleep(0.3)  # Simulate transaction time
            
            self._log("INFO", f"Burned {amount} {synthetic_asset.symbol} for user {user_address}", {
                "asset_id": asset_id,
                "amount": amount,
                "user_address": user_address
            })
            
            return {
                "success": True,
                "asset_id": asset_id,
                "amount": amount,
                "transaction_hash": f"0x{random.randint(100000, 999999):06x}"
            }

    async def rebalance_synthetic_asset(self, asset_id: str) -> Dict[str, Any]:
        """Rebalances a synthetic asset's underlying collateral."""
        async with self.mu:
            synthetic_asset = self.synthetic_assets.get(asset_id)
            if not synthetic_asset:
                return {"success": False, "error": "Synthetic asset not found"}
            
            self._log("INFO", f"Rebalancing synthetic asset: {synthetic_asset.name}")
            
            # Get current prices
            current_prices = {}
            for underlying in synthetic_asset.underlying_assets:
                asset = underlying["asset"]
                chain = underlying.get("chain", synthetic_asset.chain_id)
                price = await self.pricing_oracle.get_price(asset, chain)
                current_prices[asset] = price
            
            # Calculate synthetic asset price
            synthetic_price = await self.pricing_oracle.get_synthetic_asset_price(synthetic_asset)
            
            # Check if rebalancing is needed (simplified logic)
            needs_rebalancing = random.random() < 0.3  # 30% chance of needing rebalancing
            
            if needs_rebalancing:
                # Simulate rebalancing transaction
                await asyncio.sleep(1.0)  # Simulate rebalancing time
                
                synthetic_asset.last_rebalanced_at = int(time.time())
                
                self._log("INFO", f"Rebalanced synthetic asset {asset_id}", {
                    "synthetic_price": synthetic_price,
                    "current_prices": current_prices
                })
                
                return {
                    "success": True,
                    "asset_id": asset_id,
                    "rebalanced": True,
                    "synthetic_price": synthetic_price,
                    "transaction_hash": f"0x{random.randint(100000, 999999):06x}"
                }
            else:
                return {
                    "success": True,
                    "asset_id": asset_id,
                    "rebalanced": False,
                    "reason": "No rebalancing needed"
                }

    async def check_liquidation_risks(self) -> List[Dict[str, Any]]:
        """Checks all collateral positions for liquidation risks."""
        liquidation_risks = []
        
        # Get current prices for all assets
        all_assets = set()
        for position in self.collateral_manager.collateral_positions.values():
            all_assets.update(position.collateral_assets.keys())
        
        current_prices = {}
        for asset in all_assets:
            current_prices[asset] = await self.pricing_oracle.get_price(asset, "ethereum")
        
        # Check each position
        for position_id, position in self.collateral_manager.collateral_positions.items():
            if position.status == "active":
                risk_check = await self.collateral_manager.check_liquidation_risk(position_id, current_prices)
                if risk_check["at_risk"]:
                    liquidation_risks.append({
                        "position_id": position_id,
                        "asset_id": position.asset_id,
                        "user_address": position.user_address,
                        "current_ratio": risk_check["current_ratio"],
                        "liquidation_threshold": risk_check["liquidation_threshold"],
                        "severity": "high" if risk_check["current_ratio"] < 1.1 else "medium"
                    })
        
        return liquidation_risks

    async def run_synthetic_asset_cycle(self):
        """Runs a complete synthetic asset management cycle."""
        self._log("INFO", "Starting synthetic asset management cycle...")
        
        # 1. Check liquidation risks
        liquidation_risks = await self.check_liquidation_risks()
        if liquidation_risks:
            self._log("WARN", f"Found {len(liquidation_risks)} positions at liquidation risk")
            for risk in liquidation_risks:
                if risk["severity"] == "high":
                    await self.collateral_manager.liquidate_position(
                        risk["position_id"], 
                        f"Liquidation threshold breached: {risk['current_ratio']:.3f}"
                    )
        
        # 2. Rebalance synthetic assets
        for asset_id in list(self.synthetic_assets.keys()):
            await self.rebalance_synthetic_asset(asset_id)
        
        self._log("INFO", "Synthetic asset management cycle completed.")

    def get_synthetic_assets_status(self) -> Dict[str, Any]:
        """Returns the current status of all synthetic assets."""
        return {
            "synthetic_assets": {aid: asset.to_dict() for aid, asset in self.synthetic_assets.items()},
            "collateral_positions": {pid: pos.to_dict() for pid, pos in self.collateral_manager.collateral_positions.items()},
            "logs": list(self.asset_logs),
        }

async def main():
    synthetic_asset_manager = SyntheticAssetManager()
    
    print("\n--- Initial Synthetic Assets Status ---")
    status = synthetic_asset_manager.get_synthetic_assets_status()
    print(json.dumps(status, indent=2))
    
    print("\n--- Creating New Synthetic Asset ---")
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
    print(f"Created synthetic asset: {asset_id}")
    
    print("\n--- Minting Synthetic Assets ---")
    mint_result = await synthetic_asset_manager.mint_synthetic_asset(
        asset_id="sUSD_v1",
        amount=1000.0,
        collateral_assets={"ETH": 0.5, "USDC": 1500.0},
        user_address="0xUser123",
        chain_id="ethereum"
    )
    print(json.dumps(mint_result, indent=2))
    
    print("\n--- Running Synthetic Asset Management Cycle ---")
    await synthetic_asset_manager.run_synthetic_asset_cycle()
    
    print("\n--- Final Synthetic Assets Status ---")
    status = synthetic_asset_manager.get_synthetic_assets_status()
    print(json.dumps(status, indent=2))

if __name__ == "__main__":
    asyncio.run(main())

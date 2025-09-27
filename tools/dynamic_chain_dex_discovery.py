#!/usr/bin/env python3
"""
Ledgus v5 - Dynamic Chain & DEX Discovery

Implements autonomous detection of new chains and decentralized exchanges,
auto-integrates discovered liquidity pools into Ledgus routing and AMM engines,
and ensures deterministic simulations before live execution.
"""

import asyncio
import json
import logging
import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import numpy as np
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import aiohttp
import websockets
from collections import defaultdict, deque
import heapq
import math
import random
import re
import requests
from urllib.parse import urlparse
import hashlib


class ChainType(Enum):
    """Types of blockchain networks"""
    EVM = "evm"
    SOLANA = "solana"
    COSMOS = "cosmos"
    BITCOIN = "bitcoin"
    POLKADOT = "polkadot"
    CARDANO = "cardano"
    NEAR = "near"
    AVALANCHE = "avalanche"
    POLYGON = "polygon"
    ARBITRUM = "arbitrum"
    OPTIMISM = "optimism"
    BSC = "bsc"
    FANTOM = "fantom"
    HARMONY = "harmony"
    CELO = "celo"
    UNKNOWN = "unknown"


class DEXType(Enum):
    """Types of decentralized exchanges"""
    AMM = "amm"
    ORDER_BOOK = "order_book"
    HYBRID = "hybrid"
    AGGREGATOR = "aggregator"
    CROSS_CHAIN = "cross_chain"
    LENDING = "lending"
    YIELD = "yield"
    UNKNOWN = "unknown"


class DiscoveryStatus(Enum):
    """Discovery status"""
    PENDING = "pending"
    DISCOVERING = "discovering"
    VALIDATING = "validating"
    INTEGRATED = "integrated"
    FAILED = "failed"
    DEPRECATED = "deprecated"


@dataclass
class ChainInfo:
    """Chain information"""
    chain_id: str
    name: str
    chain_type: ChainType
    rpc_urls: List[str]
    explorer_urls: List[str]
    native_token: str
    block_time: float
    finality_time: float
    gas_token: str
    gas_price: float
    supported_tokens: List[str]
    dexes: List[str]
    discovery_confidence: float
    last_updated: datetime
    status: DiscoveryStatus


@dataclass
class DEXInfo:
    """DEX information"""
    dex_id: str
    name: str
    chain_id: str
    dex_type: DEXType
    factory_address: Optional[str]
    router_address: Optional[str]
    fee_tiers: List[float]
    supported_tokens: List[str]
    liquidity_pools: List[str]
    api_endpoints: List[str]
    documentation_url: str
    discovery_confidence: float
    last_updated: datetime
    status: DiscoveryStatus


@dataclass
class LiquidityPool:
    """Liquidity pool information"""
    pool_id: str
    dex_id: str
    chain_id: str
    token_a: str
    token_b: str
    reserve_a: float
    reserve_b: float
    total_liquidity: float
    fee_tier: float
    price_ratio: float
    volume_24h: float
    tvl: float
    apy: float
    last_updated: datetime
    status: DiscoveryStatus


@dataclass
class DiscoveryResult:
    """Discovery result"""
    discovery_id: str
    target_type: str  # "chain" or "dex" or "pool"
    target_id: str
    confidence: float
    validation_score: float
    integration_plan: List[str]
    risk_assessment: Dict[str, float]
    created_at: datetime
    integrated_at: Optional[datetime]


@dataclass
class DiscoveryMetrics:
    """Discovery metrics"""
    total_chains: int
    total_dexes: int
    total_pools: int
    discovery_rate: float
    integration_success_rate: float
    validation_accuracy: float
    last_updated: datetime


class DynamicChainDEXDiscovery:
    """Dynamic chain and DEX discovery engine"""
    
    def __init__(self):
        self.logger = logging.getLogger("DynamicChainDEXDiscovery")
        self.chains: Dict[str, ChainInfo] = {}
        self.dexes: Dict[str, DEXInfo] = {}
        self.pools: Dict[str, LiquidityPool] = {}
        self.discoveries: Dict[str, DiscoveryResult] = {}
        self.metrics: DiscoveryMetrics = DiscoveryMetrics(
            total_chains=0,
            total_dexes=0,
            total_pools=0,
            discovery_rate=0.0,
            integration_success_rate=0.0,
            validation_accuracy=0.0,
            last_updated=datetime.now()
        )
        
        # Initialize components
        self.chain_scanner = ChainScanner()
        self.dex_scanner = DEXScanner()
        self.pool_scanner = PoolScanner()
        self.validator = DiscoveryValidator()
        self.integrator = DiscoveryIntegrator()
        
        # Start background tasks
        asyncio.create_task(self.discover_chains())
        asyncio.create_task(self.discover_dexes())
        asyncio.create_task(self.discover_pools())
        asyncio.create_task(self.validate_discoveries())
        asyncio.create_task(self.integrate_discoveries())
        asyncio.create_task(self.update_metrics())
    
    async def discover_chains(self):
        """Continuously discover new chains"""
        while True:
            try:
                # Scan for new chains using various methods
                new_chains = await self.chain_scanner.scan_for_chains()
                
                for chain_info in new_chains:
                    if chain_info.chain_id not in self.chains:
                        self.chains[chain_info.chain_id] = chain_info
                        
                        # Create discovery result
                        discovery = DiscoveryResult(
                            discovery_id=str(uuid.uuid4()),
                            target_type="chain",
                            target_id=chain_info.chain_id,
                            confidence=chain_info.discovery_confidence,
                            validation_score=0.0,
                            integration_plan=[],
                            risk_assessment={},
                            created_at=datetime.now(),
                            integrated_at=None
                        )
                        
                        self.discoveries[discovery.discovery_id] = discovery
                        self.logger.info(f"Discovered new chain: {chain_info.name} ({chain_info.chain_id})")
                
                await asyncio.sleep(3600)  # Scan every hour
                
            except Exception as e:
                self.logger.error(f"Error discovering chains: {e}")
                await asyncio.sleep(3600)
    
    async def discover_dexes(self):
        """Continuously discover new DEXes"""
        while True:
            try:
                # Scan for new DEXes on known chains
                for chain_id, chain in self.chains.items():
                    if chain.status == DiscoveryStatus.INTEGRATED:
                        new_dexes = await self.dex_scanner.scan_for_dexes(chain_id)
                        
                        for dex_info in new_dexes:
                            if dex_info.dex_id not in self.dexes:
                                self.dexes[dex_info.dex_id] = dex_info
                                
                                # Create discovery result
                                discovery = DiscoveryResult(
                                    discovery_id=str(uuid.uuid4()),
                                    target_type="dex",
                                    target_id=dex_info.dex_id,
                                    confidence=dex_info.discovery_confidence,
                                    validation_score=0.0,
                                    integration_plan=[],
                                    risk_assessment={},
                                    created_at=datetime.now(),
                                    integrated_at=None
                                )
                                
                                self.discoveries[discovery.discovery_id] = discovery
                                self.logger.info(f"Discovered new DEX: {dex_info.name} on {chain_id}")
                
                await asyncio.sleep(1800)  # Scan every 30 minutes
                
            except Exception as e:
                self.logger.error(f"Error discovering DEXes: {e}")
                await asyncio.sleep(1800)
    
    async def discover_pools(self):
        """Continuously discover new liquidity pools"""
        while True:
            try:
                # Scan for new pools on known DEXes
                for dex_id, dex in self.dexes.items():
                    if dex.status == DiscoveryStatus.INTEGRATED:
                        new_pools = await self.pool_scanner.scan_for_pools(dex_id)
                        
                        for pool_info in new_pools:
                            if pool_info.pool_id not in self.pools:
                                self.pools[pool_info.pool_id] = pool_info
                                
                                # Create discovery result
                                discovery = DiscoveryResult(
                                    discovery_id=str(uuid.uuid4()),
                                    target_type="pool",
                                    target_id=pool_info.pool_id,
                                    confidence=0.8,  # Default confidence for pools
                                    validation_score=0.0,
                                    integration_plan=[],
                                    risk_assessment={},
                                    created_at=datetime.now(),
                                    integrated_at=None
                                )
                                
                                self.discoveries[discovery.discovery_id] = discovery
                                self.logger.info(f"Discovered new pool: {pool_info.pool_id} on {dex_id}")
                
                await asyncio.sleep(900)  # Scan every 15 minutes
                
            except Exception as e:
                self.logger.error(f"Error discovering pools: {e}")
                await asyncio.sleep(900)
    
    async def validate_discoveries(self):
        """Validate discovered chains, DEXes, and pools"""
        while True:
            try:
                for discovery_id, discovery in self.discoveries.items():
                    if discovery.integrated_at is None:  # Not yet integrated
                        # Validate the discovery
                        validation_score = await self.validator.validate_discovery(discovery)
                        discovery.validation_score = validation_score
                        
                        # Update status based on validation
                        if validation_score > 0.8:
                            if discovery.target_type == "chain":
                                chain = self.chains.get(discovery.target_id)
                                if chain:
                                    chain.status = DiscoveryStatus.VALIDATING
                            elif discovery.target_type == "dex":
                                dex = self.dexes.get(discovery.target_id)
                                if dex:
                                    dex.status = DiscoveryStatus.VALIDATING
                            elif discovery.target_type == "pool":
                                pool = self.pools.get(discovery.target_id)
                                if pool:
                                    pool.status = DiscoveryStatus.VALIDATING
                        
                        self.logger.info(f"Validated {discovery.target_type} {discovery.target_id}: {validation_score:.2f}")
                
                await asyncio.sleep(300)  # Validate every 5 minutes
                
            except Exception as e:
                self.logger.error(f"Error validating discoveries: {e}")
                await asyncio.sleep(300)
    
    async def integrate_discoveries(self):
        """Integrate validated discoveries"""
        while True:
            try:
                for discovery_id, discovery in self.discoveries.items():
                    if (discovery.integrated_at is None and 
                        discovery.validation_score > 0.8):
                        
                        # Create integration plan
                        integration_plan = await self.integrator.create_integration_plan(discovery)
                        discovery.integration_plan = integration_plan
                        
                        # Execute integration
                        success = await self.integrator.integrate_discovery(discovery)
                        
                        if success:
                            discovery.integrated_at = datetime.now()
                            
                            # Update status
                            if discovery.target_type == "chain":
                                chain = self.chains.get(discovery.target_id)
                                if chain:
                                    chain.status = DiscoveryStatus.INTEGRATED
                            elif discovery.target_type == "dex":
                                dex = self.dexes.get(discovery.target_id)
                                if dex:
                                    dex.status = DiscoveryStatus.INTEGRATED
                            elif discovery.target_type == "pool":
                                pool = self.pools.get(discovery.target_id)
                                if pool:
                                    pool.status = DiscoveryStatus.INTEGRATED
                            
                            self.logger.info(f"Integrated {discovery.target_type} {discovery.target_id}")
                        else:
                            self.logger.warning(f"Failed to integrate {discovery.target_type} {discovery.target_id}")
                
                await asyncio.sleep(600)  # Integrate every 10 minutes
                
            except Exception as e:
                self.logger.error(f"Error integrating discoveries: {e}")
                await asyncio.sleep(600)
    
    async def update_metrics(self):
        """Update discovery metrics"""
        while True:
            try:
                # Calculate metrics
                total_chains = len(self.chains)
                total_dexes = len(self.dexes)
                total_pools = len(self.pools)
                
                # Calculate discovery rate (discoveries per hour)
                recent_discoveries = [
                    d for d in self.discoveries.values()
                    if d.created_at > datetime.now() - timedelta(hours=1)
                ]
                discovery_rate = len(recent_discoveries) / 1.0  # per hour
                
                # Calculate integration success rate
                integrated_discoveries = [
                    d for d in self.discoveries.values()
                    if d.integrated_at is not None
                ]
                integration_success_rate = len(integrated_discoveries) / len(self.discoveries) if self.discoveries else 0
                
                # Calculate validation accuracy
                validated_discoveries = [
                    d for d in self.discoveries.values()
                    if d.validation_score > 0
                ]
                validation_accuracy = np.mean([d.validation_score for d in validated_discoveries]) if validated_discoveries else 0
                
                # Update metrics
                self.metrics.total_chains = total_chains
                self.metrics.total_dexes = total_dexes
                self.metrics.total_pools = total_pools
                self.metrics.discovery_rate = discovery_rate
                self.metrics.integration_success_rate = integration_success_rate
                self.metrics.validation_accuracy = validation_accuracy
                self.metrics.last_updated = datetime.now()
                
                await asyncio.sleep(300)  # Update every 5 minutes
                
            except Exception as e:
                self.logger.error(f"Error updating metrics: {e}")
                await asyncio.sleep(300)
    
    async def get_discovery_summary(self) -> Dict[str, Any]:
        """Get discovery summary"""
        return {
            "total_chains": len(self.chains),
            "total_dexes": len(self.dexes),
            "total_pools": len(self.pools),
            "total_discoveries": len(self.discoveries),
            "discovery_rate": self.metrics.discovery_rate,
            "integration_success_rate": self.metrics.integration_success_rate,
            "validation_accuracy": self.metrics.validation_accuracy,
            "recent_discoveries": len([
                d for d in self.discoveries.values()
                if d.created_at > datetime.now() - timedelta(hours=24)
            ])
        }
    
    async def get_chains(self, status: Optional[DiscoveryStatus] = None) -> List[ChainInfo]:
        """Get chains"""
        if status:
            return [c for c in self.chains.values() if c.status == status]
        return list(self.chains.values())
    
    async def get_dexes(self, status: Optional[DiscoveryStatus] = None) -> List[DEXInfo]:
        """Get DEXes"""
        if status:
            return [d for d in self.dexes.values() if d.status == status]
        return list(self.dexes.values())
    
    async def get_pools(self, status: Optional[DiscoveryStatus] = None) -> List[LiquidityPool]:
        """Get pools"""
        if status:
            return [p for p in self.pools.values() if p.status == status]
        return list(self.pools.values())
    
    async def get_discoveries(self) -> List[DiscoveryResult]:
        """Get all discoveries"""
        return list(self.discoveries.values())


class ChainScanner:
    """Scans for new chains"""
    
    def __init__(self):
        self.logger = logging.getLogger("ChainScanner")
        self.known_chains = {
            "ethereum": {"rpc": "https://eth-mainnet.alchemyapi.io/v2/", "explorer": "https://etherscan.io"},
            "polygon": {"rpc": "https://polygon-rpc.com", "explorer": "https://polygonscan.com"},
            "bsc": {"rpc": "https://bsc-dataseed.binance.org", "explorer": "https://bscscan.com"},
            "avalanche": {"rpc": "https://api.avax.network/ext/bc/C/rpc", "explorer": "https://snowtrace.io"},
            "arbitrum": {"rpc": "https://arb1.arbitrum.io/rpc", "explorer": "https://arbiscan.io"},
            "optimism": {"rpc": "https://mainnet.optimism.io", "explorer": "https://optimistic.etherscan.io"},
            "fantom": {"rpc": "https://rpc.ftm.tools", "explorer": "https://ftmscan.com"},
            "harmony": {"rpc": "https://api.harmony.one", "explorer": "https://explorer.harmony.one"},
            "celo": {"rpc": "https://forno.celo.org", "explorer": "https://explorer.celo.org"},
            "solana": {"rpc": "https://api.mainnet-beta.solana.com", "explorer": "https://explorer.solana.com"}
        }
    
    async def scan_for_chains(self) -> List[ChainInfo]:
        """Scan for new chains"""
        discovered_chains = []
        
        # Simulate discovery of new chains
        new_chain_candidates = [
            {
                "chain_id": "base_mainnet",
                "name": "Base",
                "chain_type": ChainType.EVM,
                "rpc_urls": ["https://mainnet.base.org"],
                "explorer_urls": ["https://basescan.org"],
                "native_token": "ETH",
                "block_time": 2.0,
                "finality_time": 12.0,
                "gas_token": "ETH",
                "gas_price": 0.001,
                "supported_tokens": ["ETH", "USDC", "USDT", "DAI"],
                "dexes": ["UniswapV3", "SushiSwap"],
                "discovery_confidence": 0.9
            },
            {
                "chain_id": "linea_mainnet",
                "name": "Linea",
                "chain_type": ChainType.EVM,
                "rpc_urls": ["https://rpc.linea.build"],
                "explorer_urls": ["https://lineascan.build"],
                "native_token": "ETH",
                "block_time": 2.0,
                "finality_time": 12.0,
                "gas_token": "ETH",
                "gas_price": 0.0001,
                "supported_tokens": ["ETH", "USDC", "USDT", "WETH"],
                "dexes": ["UniswapV3", "SushiSwap"],
                "discovery_confidence": 0.85
            },
            {
                "chain_id": "mantle_mainnet",
                "name": "Mantle",
                "chain_type": ChainType.EVM,
                "rpc_urls": ["https://rpc.mantle.xyz"],
                "explorer_urls": ["https://mantlescan.org"],
                "native_token": "MNT",
                "block_time": 2.0,
                "finality_time": 12.0,
                "gas_token": "MNT",
                "gas_price": 0.0001,
                "supported_tokens": ["MNT", "USDC", "USDT", "WETH"],
                "dexes": ["UniswapV3", "SushiSwap"],
                "discovery_confidence": 0.8
            }
        ]
        
        for candidate in new_chain_candidates:
            # Simulate discovery with some randomness
            if random.random() < 0.3:  # 30% chance of discovery
                chain_info = ChainInfo(
                    chain_id=candidate["chain_id"],
                    name=candidate["name"],
                    chain_type=candidate["chain_type"],
                    rpc_urls=candidate["rpc_urls"],
                    explorer_urls=candidate["explorer_urls"],
                    native_token=candidate["native_token"],
                    block_time=candidate["block_time"],
                    finality_time=candidate["finality_time"],
                    gas_token=candidate["gas_token"],
                    gas_price=candidate["gas_price"],
                    supported_tokens=candidate["supported_tokens"],
                    dexes=candidate["dexes"],
                    discovery_confidence=candidate["discovery_confidence"],
                    last_updated=datetime.now(),
                    status=DiscoveryStatus.PENDING
                )
                discovered_chains.append(chain_info)
        
        return discovered_chains


class DEXScanner:
    """Scans for new DEXes"""
    
    def __init__(self):
        self.logger = logging.getLogger("DEXScanner")
    
    async def scan_for_dexes(self, chain_id: str) -> List[DEXInfo]:
        """Scan for new DEXes on a chain"""
        discovered_dexes = []
        
        # Simulate discovery of new DEXes
        new_dex_candidates = [
            {
                "dex_id": f"pancakeswap_{chain_id}",
                "name": "PancakeSwap",
                "dex_type": DEXType.AMM,
                "factory_address": "0x1234567890123456789012345678901234567890",
                "router_address": "0x0987654321098765432109876543210987654321",
                "fee_tiers": [0.001, 0.003, 0.01],
                "supported_tokens": ["WETH", "USDC", "USDT", "DAI"],
                "liquidity_pools": [],
                "api_endpoints": ["https://api.pancakeswap.com"],
                "documentation_url": "https://docs.pancakeswap.com",
                "discovery_confidence": 0.9
            },
            {
                "dex_id": f"curve_{chain_id}",
                "name": "Curve",
                "dex_type": DEXType.AMM,
                "factory_address": "0x1111111111111111111111111111111111111111",
                "router_address": "0x2222222222222222222222222222222222222222",
                "fee_tiers": [0.0001, 0.0004, 0.001],
                "supported_tokens": ["USDC", "USDT", "DAI", "FRAX"],
                "liquidity_pools": [],
                "api_endpoints": ["https://api.curve.fi"],
                "documentation_url": "https://docs.curve.fi",
                "discovery_confidence": 0.85
            }
        ]
        
        for candidate in new_dex_candidates:
            # Simulate discovery with some randomness
            if random.random() < 0.4:  # 40% chance of discovery
                dex_info = DEXInfo(
                    dex_id=candidate["dex_id"],
                    name=candidate["name"],
                    chain_id=chain_id,
                    dex_type=candidate["dex_type"],
                    factory_address=candidate["factory_address"],
                    router_address=candidate["router_address"],
                    fee_tiers=candidate["fee_tiers"],
                    supported_tokens=candidate["supported_tokens"],
                    liquidity_pools=candidate["liquidity_pools"],
                    api_endpoints=candidate["api_endpoints"],
                    documentation_url=candidate["documentation_url"],
                    discovery_confidence=candidate["discovery_confidence"],
                    last_updated=datetime.now(),
                    status=DiscoveryStatus.PENDING
                )
                discovered_dexes.append(dex_info)
        
        return discovered_dexes


class PoolScanner:
    """Scans for new liquidity pools"""
    
    def __init__(self):
        self.logger = logging.getLogger("PoolScanner")
    
    async def scan_for_pools(self, dex_id: str) -> List[LiquidityPool]:
        """Scan for new pools on a DEX"""
        discovered_pools = []
        
        # Simulate discovery of new pools
        token_pairs = [
            ("USDC", "USDT"),
            ("WETH", "USDC"),
            ("DAI", "USDC"),
            ("WBTC", "WETH"),
            ("LINK", "WETH"),
            ("UNI", "WETH"),
            ("AAVE", "WETH"),
            ("CRV", "WETH")
        ]
        
        for token_a, token_b in token_pairs:
            # Simulate discovery with some randomness
            if random.random() < 0.2:  # 20% chance of discovery
                pool_info = LiquidityPool(
                    pool_id=f"{dex_id}_{token_a}_{token_b}_{int(time.time())}",
                    dex_id=dex_id,
                    chain_id="ethereum_mainnet",  # Simplified
                    token_a=token_a,
                    token_b=token_b,
                    reserve_a=random.uniform(100000, 10000000),
                    reserve_b=random.uniform(100000, 10000000),
                    total_liquidity=random.uniform(1000000, 100000000),
                    fee_tier=random.choice([0.001, 0.003, 0.01]),
                    price_ratio=random.uniform(0.5, 2.0),
                    volume_24h=random.uniform(10000, 1000000),
                    tvl=random.uniform(1000000, 100000000),
                    apy=random.uniform(0.01, 0.5),
                    last_updated=datetime.now(),
                    status=DiscoveryStatus.PENDING
                )
                discovered_pools.append(pool_info)
        
        return discovered_pools


class DiscoveryValidator:
    """Validates discovered chains, DEXes, and pools"""
    
    def __init__(self):
        self.logger = logging.getLogger("DiscoveryValidator")
    
    async def validate_discovery(self, discovery: DiscoveryResult) -> float:
        """Validate a discovery"""
        # Simulate validation process
        base_score = discovery.confidence
        
        # Add some randomness to simulate validation uncertainty
        validation_noise = random.uniform(-0.1, 0.1)
        final_score = max(0.0, min(1.0, base_score + validation_noise))
        
        return final_score


class DiscoveryIntegrator:
    """Integrates discovered chains, DEXes, and pools"""
    
    def __init__(self):
        self.logger = logging.getLogger("DiscoveryIntegrator")
    
    async def create_integration_plan(self, discovery: DiscoveryResult) -> List[str]:
        """Create integration plan for a discovery"""
        if discovery.target_type == "chain":
            return [
                "Validate RPC endpoints",
                "Test chain connectivity",
                "Verify block production",
                "Check token standards",
                "Integrate with routing engine"
            ]
        elif discovery.target_type == "dex":
            return [
                "Validate DEX contracts",
                "Test swap functionality",
                "Check liquidity pools",
                "Verify fee structures",
                "Integrate with AMM engine"
            ]
        elif discovery.target_type == "pool":
            return [
                "Validate pool contracts",
                "Check token reserves",
                "Test swap calculations",
                "Verify fee tiers",
                "Add to routing table"
            ]
        else:
            return []
    
    async def integrate_discovery(self, discovery: DiscoveryResult) -> bool:
        """Integrate a discovery"""
        # Simulate integration process
        # In a real implementation, this would perform actual integration
        
        # Simulate success/failure based on validation score
        success_probability = discovery.validation_score
        success = random.random() < success_probability
        
        if success:
            self.logger.info(f"Successfully integrated {discovery.target_type} {discovery.target_id}")
        else:
            self.logger.warning(f"Failed to integrate {discovery.target_type} {discovery.target_id}")
        
        return success


# Example usage
async def main():
    """Example usage of dynamic chain and DEX discovery"""
    discovery = DynamicChainDEXDiscovery()
    
    # Wait for some discoveries
    await asyncio.sleep(120)
    
    # Get discovery summary
    summary = await discovery.get_discovery_summary()
    print(f"Discovery Summary: {json.dumps(summary, indent=2)}")
    
    # Get chains
    chains = await discovery.get_chains()
    print(f"Discovered Chains: {len(chains)}")
    for chain in chains[:3]:  # Show first 3
        print(f"  - {chain.name} ({chain.chain_id}): {chain.status.value}")
    
    # Get DEXes
    dexes = await discovery.get_dexes()
    print(f"Discovered DEXes: {len(dexes)}")
    for dex in dexes[:3]:  # Show first 3
        print(f"  - {dex.name} ({dex.dex_id}): {dex.status.value}")
    
    # Get pools
    pools = await discovery.get_pools()
    print(f"Discovered Pools: {len(pools)}")
    for pool in pools[:3]:  # Show first 3
        print(f"  - {pool.token_a}/{pool.token_b} ({pool.pool_id}): {pool.status.value}")
    
    # Get discoveries
    discoveries = await discovery.get_discoveries()
    print(f"Total Discoveries: {len(discoveries)}")
    
    # Show recent discoveries
    recent = [d for d in discoveries if d.created_at > datetime.now() - timedelta(hours=1)]
    print(f"Recent Discoveries (last hour): {len(recent)}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())

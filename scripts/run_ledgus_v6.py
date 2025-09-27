#!/usr/bin/env python3
"""
Ledgus v6 - Autonomous Cross-Chain Economy & Synthetic Asset Layer
Main Entry Point
"""

import asyncio
import sys
import signal
import time
from pathlib import Path
from typing import Dict, Any, Optional

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import all v6 modules
from src.core.synthetic_asset_creation_management import SyntheticAssetManager
from src.core.node_coordinator import HardenedNodeCoordinator as NodeCoordinator
from src.core.autonomous_protocol_generation import AutonomousProtocolGenerator
from src.modules.dynamic_tokenomics_governance import DynamicTokenomicsEngine
from src.modules.global_economic_optimization import GlobalEconomicOptimizer
from src.modules.observability_adaptive_intelligence import ObservabilityEngine

class LedgusV6:
    """Main Ledgus v6 system orchestrator."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize Ledgus v6 system."""
        self.config = config or self._load_default_config()
        self.running = False
        self.modules = {}
        self.start_time = None
        self.shutdown_event = asyncio.Event()
        
        # Initialize modules
        self._initialize_modules()
        
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration."""
        return {
            "synthetic_assets": {
                "enabled": True,
                "max_assets": 100,
                "collateral_ratio_min": 1.2,
                "collateral_ratio_max": 2.0
            },
            "node_coordination": {
                "enabled": True,
                "max_nodes": 50,
                "heartbeat_interval": 30,
                "timeout": 300
            },
            "protocol_generation": {
                "enabled": True,
                "auto_deploy": True,
                "max_protocols": 20
            },
            "tokenomics": {
                "enabled": True,
                "governance_enabled": True,
                "voting_threshold": 0.51
            },
            "global_optimization": {
                "enabled": True,
                "optimization_interval": 3600,
                "max_iterations": 1000
            },
            "observability": {
                "enabled": True,
                "metrics_interval": 60,
                "alert_threshold": 0.8
            }
        }
    
    def _initialize_modules(self):
        """Initialize all v6 modules."""
        print("Initializing Ledgus v6 modules...")
        
        # Initialize Synthetic Asset Manager
        if self.config["synthetic_assets"]["enabled"]:
            self.modules["synthetic_assets"] = SyntheticAssetManager()
            print("✓ Synthetic Asset Manager initialized")
        
        # Initialize Node Coordinator
        if self.config["node_coordination"]["enabled"]:
            self.modules["node_coordination"] = NodeCoordinator("local_node")
            print("✓ Node Coordinator initialized")
        
        # Initialize Protocol Generator
        if self.config["protocol_generation"]["enabled"]:
            self.modules["protocol_generation"] = AutonomousProtocolGenerator()
            print("✓ Protocol Generator initialized")
        
        # Initialize Tokenomics Engine
        if self.config["tokenomics"]["enabled"]:
            self.modules["tokenomics"] = DynamicTokenomicsEngine()
            print("✓ Tokenomics Engine initialized")
        
        # Initialize Global Optimizer
        if self.config["global_optimization"]["enabled"]:
            self.modules["global_optimization"] = GlobalEconomicOptimizer()
            print("✓ Global Optimizer initialized")
        
        # Initialize Observability Engine
        if self.config["observability"]["enabled"]:
            self.modules["observability"] = ObservabilityEngine()
            print("✓ Observability Engine initialized")
        
        print("All modules initialized successfully!")
    
    async def start(self):
        """Start the Ledgus v6 system."""
        if self.running:
            print("Ledgus v6 is already running!")
            return
        
        print("Starting Ledgus v6...")
        self.start_time = time.time()
        self.running = True
        
        # Start all modules
        for module_name, module in self.modules.items():
            if hasattr(module, 'start'):
                await module.start()
                print(f"✓ {module_name} started")
        
        print("Ledgus v6 started successfully!")
        print("=" * 60)
        print("🚀 Ledgus v6 - Autonomous Cross-Chain Economy & Synthetic Asset Layer")
        print("=" * 60)
        print("Dashboard: http://localhost:8080")
        print("API: http://localhost:8080/api")
        print("Status: http://localhost:8080/status")
        print("=" * 60)
    
    async def run(self):
        """Run the main system loop."""
        if not self.running:
            await self.start()
        
        try:
            while self.running and not self.shutdown_event.is_set():
                # Run all module cycles
                await self._run_module_cycles()
                
                # Wait for next cycle
                await asyncio.sleep(1)
                
        except KeyboardInterrupt:
            print("\nReceived shutdown signal...")
            await self.stop()
        except Exception as e:
            print(f"Error in main loop: {e}")
            await self.stop()
    
    async def _run_module_cycles(self):
        """Run cycles for all modules."""
        # Synthetic Asset Management Cycle
        if "synthetic_assets" in self.modules:
            await self.modules["synthetic_assets"].run_synthetic_asset_cycle()
        
        # Node Coordination Cycle
        if "node_coordination" in self.modules:
            await self.modules["node_coordination"].run_coordination_cycle()
        
        # Protocol Generation Cycle
        if "protocol_generation" in self.modules:
            await self.modules["protocol_generation"].run_autonomous_protocol_cycle()
        
        # Tokenomics Cycle
        if "tokenomics" in self.modules:
            await self.modules["tokenomics"].run_governance_cycle()
        
        # Global Optimization Cycle
        if "global_optimization" in self.modules:
            await self.modules["global_optimization"].run_global_optimization_cycle()
        
        # Observability Cycle
        if "observability" in self.modules:
            await self.modules["observability"].run_observability_cycle()
    
    async def stop(self):
        """Stop the Ledgus v6 system."""
        if not self.running:
            print("Ledgus v6 is not running!")
            return
        
        print("Stopping Ledgus v6...")
        self.running = False
        self.shutdown_event.set()
        
        # Stop all modules
        for module_name, module in self.modules.items():
            if hasattr(module, 'stop'):
                await module.stop()
                print(f"✓ {module_name} stopped")
        
        print("Ledgus v6 stopped successfully!")
    
    async def get_status(self) -> Dict[str, Any]:
        """Get system status."""
        status = {
            "system": {
                "running": self.running,
                "start_time": self.start_time,
                "uptime": time.time() - self.start_time if self.start_time else 0
            },
            "modules": {}
        }
        
        # Get status from all modules
        for module_name, module in self.modules.items():
            if hasattr(module, 'get_status'):
                status["modules"][module_name] = await module.get_status()
            elif hasattr(module, 'get_synthetic_assets_status'):
                status["modules"][module_name] = module.get_synthetic_assets_status()
            elif hasattr(module, 'get_coordination_status'):
                status["modules"][module_name] = module.get_coordination_status()
            elif hasattr(module, 'get_protocol_status'):
                status["modules"][module_name] = module.get_protocol_status()
            elif hasattr(module, 'get_tokenomics_status'):
                status["modules"][module_name] = module.get_tokenomics_status()
            elif hasattr(module, 'get_optimization_status'):
                status["modules"][module_name] = module.get_optimization_status()
            elif hasattr(module, 'get_observability_status'):
                status["modules"][module_name] = module.get_observability_status()
        
        return status
    
    async def monitor(self):
        """Monitor the system."""
        while self.running:
            status = await self.get_status()
            
            print(f"\n{'='*60}")
            print(f"Ledgus v6 Status - {time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'='*60}")
            print(f"System: {'Running' if status['system']['running'] else 'Stopped'}")
            print(f"Uptime: {status['system']['uptime']:.1f} seconds")
            print(f"Modules: {len(status['modules'])}")
            
            for module_name, module_status in status["modules"].items():
                print(f"  {module_name}: Active")
            
            print(f"{'='*60}")
            
            await asyncio.sleep(30)  # Update every 30 seconds

def setup_signal_handlers(ledgus: LedgusV6):
    """Setup signal handlers for graceful shutdown."""
    def signal_handler(signum, frame):
        print(f"\nReceived signal {signum}, shutting down...")
        asyncio.create_task(ledgus.stop())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

async def main():
    """Main function."""
    print("🚀 Starting Ledgus v6 - Autonomous Cross-Chain Economy & Synthetic Asset Layer")
    print("=" * 80)
    
    # Initialize Ledgus v6
    ledgus = LedgusV6()
    
    # Setup signal handlers
    setup_signal_handlers(ledgus)
    
    try:
        # Start the system
        await ledgus.start()
        
        # Run the main loop
        await ledgus.run()
        
    except Exception as e:
        print(f"Error: {e}")
        await ledgus.stop()
        sys.exit(1)

if __name__ == "__main__":
    # Check Python version
    if sys.version_info < (3, 8):
        print("Error: Python 3.8+ is required")
        sys.exit(1)
    
    # Run the main function
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutdown complete!")
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)

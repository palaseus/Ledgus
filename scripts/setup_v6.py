#!/usr/bin/env python3
"""
Ledgus v6 Setup Script
Autonomous Cross-Chain Economy & Synthetic Asset Layer
"""

import os
import sys
import subprocess
import platform
import json
import time
from pathlib import Path

class LedgusV6Setup:
    """Setup script for Ledgus v6."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.python_version = sys.version_info
        self.platform = platform.system().lower()
        self.setup_log = []
        
    def log(self, message: str, level: str = "INFO"):
        """Log setup messages."""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        self.setup_log.append(log_entry)
        print(log_entry)
        
    def check_python_version(self):
        """Check if Python version is compatible."""
        self.log("Checking Python version...")
        
        if self.python_version < (3, 8):
            self.log("Python 3.8+ is required. Current version: {}.{}.{}".format(
                self.python_version.major, self.python_version.minor, self.python_version.micro
            ), "ERROR")
            return False
            
        self.log(f"Python version {self.python_version.major}.{self.python_version.minor} is compatible.")
        return True
        
    def check_system_requirements(self):
        """Check system requirements."""
        self.log("Checking system requirements...")
        
        # Check available memory
        try:
            import psutil
            memory_gb = psutil.virtual_memory().total / (1024**3)
            if memory_gb < 4:
                self.log(f"Warning: Less than 4GB RAM available ({memory_gb:.1f}GB)", "WARNING")
            else:
                self.log(f"Available memory: {memory_gb:.1f}GB")
        except ImportError:
            self.log("psutil not available, skipping memory check", "WARNING")
            
        # Check disk space
        try:
            disk_usage = psutil.disk_usage('/')
            free_gb = disk_usage.free / (1024**3)
            if free_gb < 10:
                self.log(f"Warning: Less than 10GB disk space available ({free_gb:.1f}GB)", "WARNING")
            else:
                self.log(f"Available disk space: {free_gb:.1f}GB")
        except:
            self.log("Could not check disk space", "WARNING")
            
        return True
        
    def create_directories(self):
        """Create necessary directories."""
        self.log("Creating project directories...")
        
        directories = [
            "data",
            "logs",
            "config",
            "cache",
            "temp",
            "backups",
            "exports",
            "imports",
            "synthetic_assets",
            "protocols",
            "nodes",
            "coordination",
            "tokenomics",
            "optimization",
            "observability",
            "tests",
            "docs",
            "examples",
            "scripts",
            "deployments"
        ]
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            self.log(f"Created directory: {directory}")
            
        return True
        
    def create_config_files(self):
        """Create configuration files."""
        self.log("Creating configuration files...")
        
        # Main configuration
        config = {
            "ledgus_v6": {
                "version": "6.0.0",
                "environment": "development",
                "debug": True,
                "log_level": "INFO"
            },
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
        
        config_path = self.project_root / "config" / "ledgus_v6.json"
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        self.log(f"Created configuration file: {config_path}")
        
        # Environment configuration
        env_config = {
            "LEDGUS_V6_ENV": "development",
            "LEDGUS_V6_DEBUG": "true",
            "LEDGUS_V6_LOG_LEVEL": "INFO",
            "LEDGUS_V6_DATA_DIR": str(self.project_root / "data"),
            "LEDGUS_V6_LOG_DIR": str(self.project_root / "logs"),
            "LEDGUS_V6_CACHE_DIR": str(self.project_root / "cache"),
            "LEDGUS_V6_TEMP_DIR": str(self.project_root / "temp")
        }
        
        env_path = self.project_root / ".env"
        with open(env_path, 'w') as f:
            for key, value in env_config.items():
                f.write(f"{key}={value}\n")
        self.log(f"Created environment file: {env_path}")
        
        return True
        
    def install_dependencies(self):
        """Install Python dependencies."""
        self.log("Installing Python dependencies...")
        
        try:
            # Install requirements
            subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", "requirements_v6.txt"
            ], check=True, cwd=self.project_root)
            self.log("Successfully installed Python dependencies")
            return True
        except subprocess.CalledProcessError as e:
            self.log(f"Failed to install dependencies: {e}", "ERROR")
            return False
            
    def create_startup_scripts(self):
        """Create startup scripts."""
        self.log("Creating startup scripts...")
        
        # Python startup script
        startup_script = """#!/usr/bin/env python3
\"\"\"
Ledgus v6 Startup Script
\"\"\"

import asyncio
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from ledgus_v6 import LedgusV6

async def main():
    \"\"\"Main startup function.\"\"\"
    try:
        # Initialize Ledgus v6
        ledgus = LedgusV6()
        
        # Start the system
        await ledgus.start()
        
        # Keep running
        await ledgus.run()
        
    except KeyboardInterrupt:
        print("\\nShutting down Ledgus v6...")
        await ledgus.stop()
    except Exception as e:
        print(f"Error starting Ledgus v6: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
"""
        
        startup_path = self.project_root / "run_ledgus_v6.py"
        with open(startup_path, 'w') as f:
            f.write(startup_script)
        startup_path.chmod(0o755)
        self.log(f"Created startup script: {startup_path}")
        
        # Shell startup script
        shell_startup = """#!/bin/bash
# Ledgus v6 Startup Script

# Set environment variables
export LEDGUS_V6_ENV=development
export LEDGUS_V6_DEBUG=true
export LEDGUS_V6_LOG_LEVEL=INFO

# Change to project directory
cd "$(dirname "$0")"

# Run Ledgus v6
python run_ledgus_v6.py "$@"
"""
        
        shell_startup_path = self.project_root / "start_ledgus_v6.sh"
        with open(shell_startup_path, 'w') as f:
            f.write(shell_startup)
        shell_startup_path.chmod(0o755)
        self.log(f"Created shell startup script: {shell_startup_path}")
        
        return True
        
    def create_documentation(self):
        """Create documentation files."""
        self.log("Creating documentation...")
        
        # README
        readme_content = """# Ledgus v6 - Autonomous Cross-Chain Economy & Synthetic Asset Layer

## Quick Start

1. Run the setup script:
   ```bash
   python setup_v6.py
   ```

2. Start Ledgus v6:
   ```bash
   python run_ledgus_v6.py
   ```

3. Access the dashboard:
   Open http://localhost:8080 in your browser

## Configuration

Edit `config/ledgus_v6.json` to customize your setup.

## Documentation

See `docs/` directory for detailed documentation.

## Support

- GitHub Issues: https://github.com/ledgus/ledgus-v6/issues
- Discord: https://discord.gg/ledgus
- Email: support@ledgus.net
"""
        
        readme_path = self.project_root / "README.md"
        with open(readme_path, 'w') as f:
            f.write(readme_content)
        self.log(f"Created README: {readme_path}")
        
        return True
        
    def run_tests(self):
        """Run basic tests."""
        self.log("Running basic tests...")
        
        try:
            # Run pytest
            result = subprocess.run([
                sys.executable, "-m", "pytest", "test_ledgus_v6.py", "-v"
            ], capture_output=True, text=True, cwd=self.project_root)
            
            if result.returncode == 0:
                self.log("All tests passed!")
                return True
            else:
                self.log(f"Some tests failed: {result.stdout}", "WARNING")
                return False
        except Exception as e:
            self.log(f"Could not run tests: {e}", "WARNING")
            return False
            
    def create_log_file(self):
        """Create setup log file."""
        log_path = self.project_root / "logs" / "setup.log"
        with open(log_path, 'w') as f:
            for entry in self.setup_log:
                f.write(entry + "\n")
        self.log(f"Setup log saved to: {log_path}")
        
    def run_setup(self):
        """Run the complete setup process."""
        self.log("Starting Ledgus v6 setup...")
        
        # Check requirements
        if not self.check_python_version():
            return False
            
        if not self.check_system_requirements():
            return False
            
        # Create directories
        if not self.create_directories():
            return False
            
        # Create configuration files
        if not self.create_config_files():
            return False
            
        # Install dependencies
        if not self.install_dependencies():
            return False
            
        # Create startup scripts
        if not self.create_startup_scripts():
            return False
            
        # Create documentation
        if not self.create_documentation():
            return False
            
        # Run tests
        self.run_tests()
        
        # Create log file
        self.create_log_file()
        
        self.log("Ledgus v6 setup completed successfully!")
        self.log("You can now start Ledgus v6 with: python run_ledgus_v6.py")
        
        return True

def main():
    """Main setup function."""
    setup = LedgusV6Setup()
    success = setup.run_setup()
    
    if success:
        print("\n" + "="*60)
        print("Ledgus v6 Setup Complete!")
        print("="*60)
        print("Next steps:")
        print("1. Start Ledgus v6: python run_ledgus_v6.py")
        print("2. Access dashboard: http://localhost:8080")
        print("3. Read documentation: docs/")
        print("4. Join community: https://discord.gg/ledgus")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("Ledgus v6 Setup Failed!")
        print("="*60)
        print("Please check the setup log for details.")
        print("="*60)
        sys.exit(1)

if __name__ == "__main__":
    main()

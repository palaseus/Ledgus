"""
Test configuration and fixtures for NodeCoordinator chaos testing.
Provides deterministic state isolation and cleanup between test files.
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.core.deterministic_primitives import reset_deterministic_primitives


@pytest.fixture(scope="function", autouse=True)
def deterministic_state_isolation():
    """
    Per-test function fixture that ensures complete deterministic state isolation.
    Automatically resets all deterministic primitives before each test.
    """
    # Reset deterministic primitives before each test
    reset_deterministic_primitives()
    yield
    # Clean up after each test
    reset_deterministic_primitives()


@pytest.fixture(scope="function", autouse=True)
def async_test_cleanup():
    """
    Per-test function fixture for async test cleanup.
    Ensures proper async resource cleanup.
    """
    # Setup
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    yield
    
    # Cleanup
    try:
        # Cancel any pending tasks
        pending = asyncio.all_tasks(loop)
        for task in pending:
            task.cancel()
        
        # Wait for tasks to complete cancellation
        if pending:
            loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
    except Exception:
        pass
    finally:
        loop.close()


@pytest.fixture(scope="session", autouse=True)
def session_cleanup():
    """
    Session-level cleanup to ensure no state contamination between test files.
    """
    yield
    
    # Final cleanup at session end
    reset_deterministic_primitives()


def pytest_configure(config):
    """Configure pytest with deterministic settings."""
    # Set deterministic test discovery
    config.addinivalue_line("markers", "deterministic: marks tests as deterministic")
    config.addinivalue_line("markers", "chaos: marks tests as chaos engineering tests")
    config.addinivalue_line("markers", "mission_critical: marks tests as mission-critical")


def pytest_collection_modifyitems(config, items):
    """Modify test collection to ensure deterministic order."""
    # Sort tests by file and function name for deterministic execution order
    items.sort(key=lambda x: (x.fspath, x.function.__name__))
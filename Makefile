.PHONY: install test clean build run-all

# Install dependencies for all modules
install:
	@echo "Installing Python dependencies..."
	cd consensus_ingestor && pip install -r requirements.txt
	@echo "Installing Rust dependencies..."
	cd state_mirror && cargo build
	@echo "Installing Go dependencies..."
	cd swap_simulator && go mod tidy
	@echo "Installing test dependencies..."
	pip install -r test_requirements.txt

# Run all tests with coverage
test:
	@echo "Running consensus_ingestor tests..."
	cd consensus_ingestor && python -m pytest tests/ --cov=. --cov-report=html --cov-report=term-missing
	@echo "Running state_mirror tests..."
	cd state_mirror && cargo test
	@echo "Running swap_simulator tests..."
	cd swap_simulator && go test -v -cover ./...
	@echo "Running integration tests..."
	python -m pytest integration_tests/ --cov=. --cov-report=html --cov-report=term-missing

# Build all modules
build:
	@echo "Building consensus_ingestor..."
	cd consensus_ingestor && python -m py_compile *.py
	@echo "Building state_mirror..."
	cd state_mirror && cargo build --release
	@echo "Building swap_simulator..."
	cd swap_simulator && go build -o bin/swap_simulator .

# Run all modules in sequence
run-all:
	@echo "Starting Ledgus prototype..."
	@echo "1. Starting consensus ingestor..."
	cd consensus_ingestor && python main.py &
	@echo "2. Starting state mirror..."
	cd state_mirror && cargo run &
	@echo "3. Starting swap simulator..."
	cd swap_simulator && go run main.go &
	@echo "All modules started. Check logs for status."

# Clean build artifacts
clean:
	@echo "Cleaning build artifacts..."
	cd consensus_ingestor && rm -rf __pycache__ .pytest_cache htmlcov
	cd state_mirror && cargo clean
	cd swap_simulator && rm -rf bin/
	rm -rf htmlcov .coverage

# Generate test report
test-report:
	@echo "Generating comprehensive test report..."
	python generate_test_report.py

# Validate architecture
validate:
	@echo "Validating architecture consistency..."
	python validate_architecture.py

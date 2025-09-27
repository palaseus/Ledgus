package main

import (
	"encoding/json"
	"fmt"
	"math/big"
	"testing"
	"time"

	"github.com/shopspring/decimal"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestSwapSimulator_NewSwapSimulator(t *testing.T) {
	simulator, err := NewSwapSimulator()
	require.NoError(t, err)
	assert.NotNil(t, simulator)
	assert.NotNil(t, simulator.tokens)
	assert.NotNil(t, simulator.paths)
	assert.NotNil(t, simulator.exchanges)

	// Clean up
	simulator.db.Close()
}

func TestSwapSimulator_AddToken(t *testing.T) {
	simulator, err := NewSwapSimulator()
	require.NoError(t, err)
	defer simulator.db.Close()

	token := &UniversalToken{
		ID:            "test_token_001",
		ChainID:       "ethereum_goerli",
		TokenSymbol:   "TEST",
		TokenAddress:  "0xtest123",
		Decimals:      18,
		TotalSupply:   big.NewInt(1000000),
		OwnerLedger:   make(map[string]*big.Int),
		ContractState: make(map[string]interface{}),
		CreatedAt:     time.Now().Unix(),
		UpdatedAt:     time.Now().Unix(),
	}

	err = simulator.AddToken(token)
	require.NoError(t, err)

	// Verify token was added
	assert.Contains(t, simulator.tokens, token.ID)
	assert.Equal(t, token, simulator.tokens[token.ID])
}

func TestSwapSimulator_LoadTokensFromStateMirror(t *testing.T) {
	simulator, err := NewSwapSimulator()
	require.NoError(t, err)
	defer simulator.db.Close()

	tokens := []*UniversalToken{
		{
			ID:            "token1",
			ChainID:       "ethereum_goerli",
			TokenSymbol:   "USDC",
			TokenAddress:  "0xusdc",
			Decimals:      6,
			TotalSupply:   big.NewInt(1000000),
			OwnerLedger:   make(map[string]*big.Int),
			ContractState: make(map[string]interface{}),
			CreatedAt:     time.Now().Unix(),
			UpdatedAt:     time.Now().Unix(),
		},
		{
			ID:            "token2",
			ChainID:       "solana_devnet",
			TokenSymbol:   "SOL",
			TokenAddress:  "0xsol",
			Decimals:      9,
			TotalSupply:   big.NewInt(2000000),
			OwnerLedger:   make(map[string]*big.Int),
			ContractState: make(map[string]interface{}),
			CreatedAt:     time.Now().Unix(),
			UpdatedAt:     time.Now().Unix(),
		},
	}

	err = simulator.LoadTokensFromStateMirror(tokens)
	require.NoError(t, err)

	assert.Len(t, simulator.tokens, 2)
	assert.Contains(t, simulator.tokens, "token1")
	assert.Contains(t, simulator.tokens, "token2")
}

func TestSwapSimulator_FindSwapPaths_DirectPath(t *testing.T) {
	simulator, err := NewSwapSimulator()
	require.NoError(t, err)
	defer simulator.db.Close()

	// Add test tokens
	usdcToken := &UniversalToken{
		ID:            "eth_usdc_001",
		ChainID:       "ethereum_goerli",
		TokenSymbol:   "USDC",
		TokenAddress:  "0xusdc",
		Decimals:      6,
		TotalSupply:   big.NewInt(1000000),
		OwnerLedger:   make(map[string]*big.Int),
		ContractState: make(map[string]interface{}),
		CreatedAt:     time.Now().Unix(),
		UpdatedAt:     time.Now().Unix(),
	}

	ethToken := &UniversalToken{
		ID:            "eth_eth_001",
		ChainID:       "ethereum_goerli",
		TokenSymbol:   "ETH",
		TokenAddress:  "0xeth",
		Decimals:      18,
		TotalSupply:   big.NewInt(2000000),
		OwnerLedger:   make(map[string]*big.Int),
		ContractState: make(map[string]interface{}),
		CreatedAt:     time.Now().Unix(),
		UpdatedAt:     time.Now().Unix(),
	}

	simulator.AddToken(usdcToken)
	simulator.AddToken(ethToken)

	request := SwapRequest{
		FromToken:         "USDC",
		FromChain:         "ethereum_goerli",
		ToToken:           "ETH",
		ToChain:           "ethereum_goerli",
		Amount:            big.NewInt(1000000), // 1 USDC
		SlippageTolerance: decimal.NewFromFloat(0.01),
		MaxFee:            big.NewInt(100000),
		UserAddress:       "0xuser",
	}

	paths, err := simulator.FindSwapPaths(request)
	require.NoError(t, err)

	assert.NotEmpty(t, paths)
	assert.Len(t, paths[0].Steps, 1)
	assert.Equal(t, "USDC", paths[0].Steps[0].FromToken)
	assert.Equal(t, "ETH", paths[0].Steps[0].ToToken)
}

func TestSwapSimulator_FindSwapPaths_CrossChain(t *testing.T) {
	simulator, err := NewSwapSimulator()
	require.NoError(t, err)
	defer simulator.db.Close()

	// Add cross-chain tokens
	ethUsdc := &UniversalToken{
		ID:            "eth_usdc_001",
		ChainID:       "ethereum_goerli",
		TokenSymbol:   "USDC",
		TokenAddress:  "0xusdc",
		Decimals:      6,
		TotalSupply:   big.NewInt(1000000),
		OwnerLedger:   make(map[string]*big.Int),
		ContractState: make(map[string]interface{}),
		CreatedAt:     time.Now().Unix(),
		UpdatedAt:     time.Now().Unix(),
	}

	solUsdc := &UniversalToken{
		ID:            "sol_usdc_001",
		ChainID:       "solana_devnet",
		TokenSymbol:   "USDC",
		TokenAddress:  "0xsol_usdc",
		Decimals:      6,
		TotalSupply:   big.NewInt(2000000),
		OwnerLedger:   make(map[string]*big.Int),
		ContractState: make(map[string]interface{}),
		CreatedAt:     time.Now().Unix(),
		UpdatedAt:     time.Now().Unix(),
	}

	solSol := &UniversalToken{
		ID:            "sol_sol_001",
		ChainID:       "solana_devnet",
		TokenSymbol:   "SOL",
		TokenAddress:  "0xsol",
		Decimals:      9,
		TotalSupply:   big.NewInt(3000000),
		OwnerLedger:   make(map[string]*big.Int),
		ContractState: make(map[string]interface{}),
		CreatedAt:     time.Now().Unix(),
		UpdatedAt:     time.Now().Unix(),
	}

	simulator.AddToken(ethUsdc)
	simulator.AddToken(solUsdc)
	simulator.AddToken(solSol)

	request := SwapRequest{
		FromToken:         "USDC",
		FromChain:         "ethereum_goerli",
		ToToken:           "SOL",
		ToChain:           "solana_devnet",
		Amount:            big.NewInt(1000000), // 1 USDC
		SlippageTolerance: decimal.NewFromFloat(0.01),
		MaxFee:            big.NewInt(100000),
		UserAddress:       "0xuser",
	}

	paths, err := simulator.FindSwapPaths(request)
	require.NoError(t, err)

	assert.NotEmpty(t, paths)
	// Should have cross-chain path through USDC bridge
	assert.Len(t, paths[0].Steps, 2)
	assert.Equal(t, "USDC", paths[0].Steps[0].FromToken)
	assert.Equal(t, "USDC", paths[0].Steps[0].ToToken)
	assert.Equal(t, "USDC", paths[0].Steps[1].FromToken)
	assert.Equal(t, "SOL", paths[0].Steps[1].ToToken)
}

func TestSwapSimulator_SimulateSwap_Feasible(t *testing.T) {
	simulator, err := NewSwapSimulator()
	require.NoError(t, err)
	defer simulator.db.Close()

	// Add test tokens
	usdcToken := &UniversalToken{
		ID:            "eth_usdc_001",
		ChainID:       "ethereum_goerli",
		TokenSymbol:   "USDC",
		TokenAddress:  "0xusdc",
		Decimals:      6,
		TotalSupply:   big.NewInt(1000000),
		OwnerLedger:   make(map[string]*big.Int),
		ContractState: make(map[string]interface{}),
		CreatedAt:     time.Now().Unix(),
		UpdatedAt:     time.Now().Unix(),
	}

	ethToken := &UniversalToken{
		ID:            "eth_eth_001",
		ChainID:       "ethereum_goerli",
		TokenSymbol:   "ETH",
		TokenAddress:  "0xeth",
		Decimals:      18,
		TotalSupply:   big.NewInt(2000000),
		OwnerLedger:   make(map[string]*big.Int),
		ContractState: make(map[string]interface{}),
		CreatedAt:     time.Now().Unix(),
		UpdatedAt:     time.Now().Unix(),
	}

	simulator.AddToken(usdcToken)
	simulator.AddToken(ethToken)

	request := SwapRequest{
		FromToken:         "USDC",
		FromChain:         "ethereum_goerli",
		ToToken:           "ETH",
		ToChain:           "ethereum_goerli",
		Amount:            big.NewInt(1000000), // 1 USDC
		SlippageTolerance: decimal.NewFromFloat(0.01),
		MaxFee:            big.NewInt(100000),
		UserAddress:       "0xuser",
	}

	simulation, err := simulator.SimulateSwap(request)
	require.NoError(t, err)

	assert.True(t, simulation.Feasible)
	assert.NotNil(t, simulation.BestPath)
	assert.Greater(t, simulation.BestPath.OutputAmount.Int64(), int64(0))
	assert.Greater(t, simulation.SuccessProbability.Float64(), 0.0)
	assert.Greater(t, simulation.EstimatedTime, int64(0))
}

func TestSwapSimulator_SimulateSwap_NotFeasible(t *testing.T) {
	simulator, err := NewSwapSimulator()
	require.NoError(t, err)
	defer simulator.db.Close()

	// No tokens added, so swap should not be feasible
	request := SwapRequest{
		FromToken:         "NONEXISTENT",
		FromChain:         "ethereum_goerli",
		ToToken:           "ALSONONEXISTENT",
		ToChain:           "ethereum_goerli",
		Amount:            big.NewInt(1000000),
		SlippageTolerance: decimal.NewFromFloat(0.01),
		MaxFee:            big.NewInt(100000),
		UserAddress:       "0xuser",
	}

	simulation, err := simulator.SimulateSwap(request)
	require.NoError(t, err)

	assert.False(t, simulation.Feasible)
	assert.Nil(t, simulation.BestPath.OutputAmount)
	assert.Equal(t, simulation.EstimatedTime, int64(0))
}

func TestSwapSimulator_HelperMethods(t *testing.T) {
	simulator, err := NewSwapSimulator()
	require.NoError(t, err)
	defer simulator.db.Close()

	// Add test token
	token := &UniversalToken{
		ID:            "test_token",
		ChainID:       "ethereum_goerli",
		TokenSymbol:   "TEST",
		TokenAddress:  "0xtest",
		Decimals:      18,
		TotalSupply:   big.NewInt(1000000),
		OwnerLedger:   make(map[string]*big.Int),
		ContractState: make(map[string]interface{}),
		CreatedAt:     time.Now().Unix(),
		UpdatedAt:     time.Now().Unix(),
	}
	simulator.AddToken(token)

	// Test findTokenBySymbol
	foundToken := simulator.findTokenBySymbol("TEST", "ethereum_goerli")
	assert.NotNil(t, foundToken)
	assert.Equal(t, token, foundToken)

	notFoundToken := simulator.findTokenBySymbol("NONEXISTENT", "ethereum_goerli")
	assert.Nil(t, notFoundToken)

	// Test getExchangeForChain
	exchange := simulator.getExchangeForChain("ethereum_goerli")
	assert.NotNil(t, exchange)
	assert.Equal(t, "Uniswap V3", exchange.GetName())

	solExchange := simulator.getExchangeForChain("solana_devnet")
	assert.NotNil(t, solExchange)
	assert.Equal(t, "Raydium", solExchange.GetName())
}

func TestSwapSimulator_PathCalculation(t *testing.T) {
	simulator, err := NewSwapSimulator()
	require.NoError(t, err)
	defer simulator.db.Close()

	// Test path score calculation
	path := SwapPath{
		Steps: []SwapStep{
			{
				FromToken:    "USDC",
				ToToken:      "ETH",
				Chain:        "ethereum_goerli",
				ExchangeRate: decimal.NewFromFloat(0.0004),
				Fee:          big.NewInt(3000),
				Liquidity:    big.NewInt(1000000000000),
			},
		},
		TotalFee:     big.NewInt(3000),
		OutputAmount: big.NewInt(400),
		Slippage:     decimal.NewFromFloat(0.01),
		SuccessRate:  decimal.NewFromFloat(0.95),
	}

	score := simulator.calculatePathScore(path)
	assert.Greater(t, score.Float64(), 0.0)
	assert.LessOrEqual(t, score.Float64(), 1.0)

	// Test risk score calculation
	request := SwapRequest{
		FromToken:         "USDC",
		FromChain:         "ethereum_goerli",
		ToToken:           "ETH",
		ToChain:           "ethereum_goerli",
		Amount:            big.NewInt(1000000),
		SlippageTolerance: decimal.NewFromFloat(0.01),
		MaxFee:            big.NewInt(100000),
		UserAddress:       "0xuser",
	}

	riskScore := simulator.calculateRiskScore(path, request)
	assert.Greater(t, riskScore.Float64(), 0.0)
	assert.LessOrEqual(t, riskScore.Float64(), 1.0)
}

func TestSwapSimulator_ExchangeInterfaces(t *testing.T) {
	// Test UniswapV3Exchange
	uniswap := &UniswapV3Exchange{name: "Uniswap V3"}

	rate, err := uniswap.GetRate("USDC", "ETH", big.NewInt(1000000))
	require.NoError(t, err)
	assert.Equal(t, decimal.NewFromFloat(0.0004), rate)

	liquidity, err := uniswap.GetLiquidity("USDC")
	require.NoError(t, err)
	assert.Equal(t, big.NewInt(1000000000000), liquidity)

	fee, err := uniswap.GetFee("USDC")
	require.NoError(t, err)
	assert.Equal(t, big.NewInt(3000), fee)

	assert.Equal(t, "Uniswap V3", uniswap.GetName())

	// Test RaydiumExchange
	raydium := &RaydiumExchange{name: "Raydium"}

	rate, err = raydium.GetRate("USDC", "SOL", big.NewInt(1000000))
	require.NoError(t, err)
	assert.Equal(t, decimal.NewFromFloat(0.01), rate)

	liquidity, err = raydium.GetLiquidity("USDC")
	require.NoError(t, err)
	assert.Equal(t, big.NewInt(500000000000), liquidity)

	fee, err = raydium.GetFee("USDC")
	require.NoError(t, err)
	assert.Equal(t, big.NewInt(2500), fee)

	assert.Equal(t, "Raydium", raydium.GetName())
}

func TestSwapSimulator_EdgeCases(t *testing.T) {
	simulator, err := NewSwapSimulator()
	require.NoError(t, err)
	defer simulator.db.Close()

	// Test with zero amount
	request := SwapRequest{
		FromToken:         "USDC",
		FromChain:         "ethereum_goerli",
		ToToken:           "ETH",
		ToChain:           "ethereum_goerli",
		Amount:            big.NewInt(0),
		SlippageTolerance: decimal.NewFromFloat(0.01),
		MaxFee:            big.NewInt(100000),
		UserAddress:       "0xuser",
	}

	simulation, err := simulator.SimulateSwap(request)
	require.NoError(t, err)
	assert.False(t, simulation.Feasible)

	// Test with negative slippage tolerance
	request.SlippageTolerance = decimal.NewFromFloat(-0.01)
	simulation, err = simulator.SimulateSwap(request)
	require.NoError(t, err)
	assert.False(t, simulation.Feasible)

	// Test with very large amount
	request.Amount = big.NewInt(1000000000000000000) // Very large amount
	request.SlippageTolerance = decimal.NewFromFloat(0.01)
	simulation, err = simulator.SimulateSwap(request)
	require.NoError(t, err)
	// Should still be feasible but with higher slippage
}

func TestSwapSimulator_Performance(t *testing.T) {
	simulator, err := NewSwapSimulator()
	require.NoError(t, err)
	defer simulator.db.Close()

	// Add many tokens to test performance
	for i := 0; i < 100; i++ {
		token := &UniversalToken{
			ID:            fmt.Sprintf("token_%d", i),
			ChainID:       "ethereum_goerli",
			TokenSymbol:   fmt.Sprintf("TOKEN%d", i),
			TokenAddress:  fmt.Sprintf("0xtoken%d", i),
			Decimals:      18,
			TotalSupply:   big.NewInt(1000000),
			OwnerLedger:   make(map[string]*big.Int),
			ContractState: make(map[string]interface{}),
			CreatedAt:     time.Now().Unix(),
			UpdatedAt:     time.Now().Unix(),
		}
		simulator.AddToken(token)
	}

	request := SwapRequest{
		FromToken:         "TOKEN0",
		FromChain:         "ethereum_goerli",
		ToToken:           "TOKEN99",
		ToChain:           "ethereum_goerli",
		Amount:            big.NewInt(1000000),
		SlippageTolerance: decimal.NewFromFloat(0.01),
		MaxFee:            big.NewInt(100000),
		UserAddress:       "0xuser",
	}

	start := time.Now()
	simulation, err := simulator.SimulateSwap(request)
	duration := time.Since(start)

	require.NoError(t, err)
	assert.True(t, simulation.Feasible)
	assert.Less(t, duration, time.Second) // Should complete within 1 second
}

func TestSwapSimulator_JSONSerialization(t *testing.T) {
	// Test that all structs can be serialized to JSON
	request := SwapRequest{
		FromToken:         "USDC",
		FromChain:         "ethereum_goerli",
		ToToken:           "ETH",
		ToChain:           "ethereum_goerli",
		Amount:            big.NewInt(1000000),
		SlippageTolerance: decimal.NewFromFloat(0.01),
		MaxFee:            big.NewInt(100000),
		UserAddress:       "0xuser",
	}

	jsonData, err := json.Marshal(request)
	require.NoError(t, err)
	assert.NotEmpty(t, jsonData)

	// Test deserialization
	var deserializedRequest SwapRequest
	err = json.Unmarshal(jsonData, &deserializedRequest)
	require.NoError(t, err)
	assert.Equal(t, request.FromToken, deserializedRequest.FromToken)
	assert.Equal(t, request.Amount, deserializedRequest.Amount)
}

// Benchmark tests
func BenchmarkSwapSimulator_SimulateSwap(b *testing.B) {
	simulator, err := NewSwapSimulator()
	require.NoError(b, err)
	defer simulator.db.Close()

	// Add test tokens
	usdcToken := &UniversalToken{
		ID:            "eth_usdc_001",
		ChainID:       "ethereum_goerli",
		TokenSymbol:   "USDC",
		TokenAddress:  "0xusdc",
		Decimals:      6,
		TotalSupply:   big.NewInt(1000000),
		OwnerLedger:   make(map[string]*big.Int),
		ContractState: make(map[string]interface{}),
		CreatedAt:     time.Now().Unix(),
		UpdatedAt:     time.Now().Unix(),
	}

	ethToken := &UniversalToken{
		ID:            "eth_eth_001",
		ChainID:       "ethereum_goerli",
		TokenSymbol:   "ETH",
		TokenAddress:  "0xeth",
		Decimals:      18,
		TotalSupply:   big.NewInt(2000000),
		OwnerLedger:   make(map[string]*big.Int),
		ContractState: make(map[string]interface{}),
		CreatedAt:     time.Now().Unix(),
		UpdatedAt:     time.Now().Unix(),
	}

	simulator.AddToken(usdcToken)
	simulator.AddToken(ethToken)

	request := SwapRequest{
		FromToken:         "USDC",
		FromChain:         "ethereum_goerli",
		ToToken:           "ETH",
		ToChain:           "ethereum_goerli",
		Amount:            big.NewInt(1000000),
		SlippageTolerance: decimal.NewFromFloat(0.01),
		MaxFee:            big.NewInt(100000),
		UserAddress:       "0xuser",
	}

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_, err := simulator.SimulateSwap(request)
		require.NoError(b, err)
	}
}

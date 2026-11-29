import numpy as np
from qiskit_algorithms import NumPyMinimumEigensolver
from qiskit_optimization.algorithms import MinimumEigenOptimizer
from qiskit_finance.applications.optimization import PortfolioOptimization

def optimize_portfolio():
    print("Initiating Portfolio Optimization on QUBO formulation...")
    # 1. Define dummy covariance matrix (Risk) and expected returns (Alpha)
    num_assets = 4 # e.g. AAPL, TSLA, MSFT, SPY
    mu = np.array([0.05, 0.12, 0.08, 0.04]) # Expected Annual Returns
    sigma = np.array([
        [ 0.04,  0.02,  0.01,  0.01],
        [ 0.02,  0.15,  0.03,  0.01],
        [ 0.01,  0.03,  0.05,  0.02],
        [ 0.01,  0.01,  0.02,  0.02]
    ])
    
    q = 0.5 
    budget = int(num_assets / 2)

    print(f"Risk Appetite: {q}, Budget: {budget} assets")

    # 3. Create the Portfolio Optimization Problem (Quadratic Program formulation)
    portfolio = PortfolioOptimization(expected_returns=mu, covariances=sigma, risk_factor=q, budget=budget)
    qp = portfolio.to_quadratic_program()
    print("Optimization Problem Formulated as QUBO.")

    # 4. Solve the QUBO using Minimum Eigensolver (Exact classical solver for demonstration reliability)
    exact_mes = NumPyMinimumEigensolver()
    
    print("Executing Eigen-Optimizer solver...")
    eigen_optimizer = MinimumEigenOptimizer(exact_mes)
    result = eigen_optimizer.solve(qp)
    
    selection = result.x
    optimal_return = mu @ selection
    optimal_variance = selection.T @ sigma @ selection
    
    print("\n--- Quantum Portfolio Optimization Complete ---")
    print(f"Optimal Asset Selection (Binary String [1=Buy, 0=Ignore]): {selection}")
    print(f"Expected Return: {optimal_return:.2%}")
    print(f"Expected Variance (Risk): {optimal_variance:.4f}")
    
    return selection

if __name__ == '__main__':
    best_portfolio = optimize_portfolio()

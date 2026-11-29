# Advanced Quantitative Trading Engine 

This repository contains the foundational components for a multi-tiered, latency-critical institutional trading algorithm incorporating Python (The Brain) and C++ (The Muscle).

## Architecture 

### 1. Python Brain (`python_brain/`)
The analytical center of the algorithm that computes probability and outputs signals.
*   **Deep Reinforcement Learning (PPO)**: `rl_agent.py` uses Proximal Policy Optimization (PPO) via `stable-baselines3` to find dynamic trading rules, trained on historical tick-bar data.
*   **Custom Environments**: `rl_environment.py` simulates a brokerage account with standard Sharpe/Net-Worth rewards.
*   **Quantum Portfolio Optimization**: `quantum_optimizer.py` implements the Variational Quantum Eigensolver (VQE) with IBM Qiskit. This solves Markowitz Matrix constraints for thousands of assets using Quadratic Unconstrained Binary Optimization (QUBO).
*   **ZeroMQ Messenger**: `brain_server.py` publishes signals down a TCP pipeline into the C++ Engine.

### 2. C++ Muscle (`cpp_execution/`)
The latency-critical edge that handles real-time execution.
*   **`main.cpp`**: Houses the `InstitutionalRiskManager`, verifying that any Alpha signals coming from Python do not exceed gross capital limits. Subscribes to Python ZeroMQ socket in a real environment.

## Installation & Running

### Requirements
*   Python 3.10+
*   CMake 3.10+ & MSVC/GCC Compiler

### Setup Python Brain
1.  Open Terminal matching the `quant_engine` directory.
2.  `python -m venv venv`
3.  `venv\Scripts\activate`
4.  `pip install -r python_brain\requirements.txt`

### Running the Simulators
*   **Train RL Agent**: `python str\python_brain\rl_agent.py`
*   **Calculate Optimal Quantum Portfolio**: `python python_brain\quantum_optimizer.py`
*   **Start the Brain Engine server**: `python python_brain\brain_server.py`

### Compiling C++ Execution Engine (Windows + x64 Native Tools Command Prompt)
```bash
cd cpp_execution
mkdir build
cd build
cmake ..
cmake --build .
```

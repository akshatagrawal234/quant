import gymnasium as gym
from gymnasium import spaces
import numpy as np
import pandas as pd

class StockTradingEnv(gym.Env):
    """
    A Custom Reinforcement Learning Trading Environment.
    The agent learns when to Buy (1), Hold (0), or Sell (2) based on price action and moving averages.
    In an institutional setup, state features include order book imbalances, NLP sentiment, etc.
    """
    metadata = {'render.modes': ['human']}

    def __init__(self, df: pd.DataFrame, initial_balance=100000):
        super(StockTradingEnv, self).__init__()
        self.df = df
        self.max_steps = len(df) - 1

        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.shares_held = 0
        self.net_worth = initial_balance
        
        self.current_step = 0

        # Action Space: 0 = Hold, 1 = Buy, 2 = Sell
        self.action_space = spaces.Discrete(3)

        # Observation Space: [Price, SMA_20, SMA_50, RSI, Current Balance, Shares Held]
        # In reality, this vector would have hundreds of features per asset
        self.observation_space = spaces.Box(
            low=0, high=np.inf, shape=(6,), dtype=np.float32
        )

    def _get_observation(self):
        row = self.df.iloc[self.current_step]
        obs = np.array([
            row['Close'], 
            row.get('SMA_20', row['Close']), 
            row.get('SMA_50', row['Close']), 
            row.get('RSI', 50),
            self.balance,
            self.shares_held
        ], dtype=np.float32)
        return obs

    def reset(self, seed=None):
        super().reset(seed=seed)
        self.balance = self.initial_balance
        self.shares_held = 0
        self.net_worth = self.initial_balance
        self.current_step = 0
        return self._get_observation(), {}

    def step(self, action):
        current_price = self.df.iloc[self.current_step]['Close']

        # Determine Reward
        prev_net_worth = self.net_worth

        # Execute Action
        if action == 1: # Buy (using 10% of cash as an example heuristic)
            amount_to_invest = self.balance * 0.1
            shares_bought = amount_to_invest // current_price
            if shares_bought > 0:
                self.balance -= shares_bought * current_price
                self.shares_held += shares_bought
        elif action == 2: # Sell (sell all shares for simplicity)
            if self.shares_held > 0:
                self.balance += self.shares_held * current_price
                self.shares_held = 0
        # action == 0 is Hold

        self.net_worth = self.balance + (self.shares_held * current_price)
        
        # Reward is the change in net worth (proxy for PnL).
        # In a real system, reward is Sharpe Ratio (Risk Adjusted Return).
        reward = self.net_worth - prev_net_worth
        
        self.current_step += 1
        done = self.current_step >= self.max_steps
        
        # Penalize if bankrupted
        if self.net_worth <= 0:
            done = True
            reward = -10000 

        info = {'net_worth': self.net_worth}
        return self._get_observation(), reward, done, False, info

    def render(self, mode='human'):
        print(f"Step: {self.current_step}, Net Worth: {self.net_worth}, Shares: {self.shares_held}, Balance: {self.balance}")

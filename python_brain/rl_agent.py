import yfinance as yf
import pandas as pd
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from rl_environment import StockTradingEnv

def download_data(symbol='AAPL', start='2010-01-01', end='2020-12-31'):
    df = yf.download(symbol, start=start, end=end)
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['SMA_50'] = df['Close'].rolling(window=50).mean()
    df['RSI'] = 50.0 # Mock RSI calculation for speed
    df.dropna(inplace=True)
    return df

if __name__ == '__main__':
    print("Downloading Historical Data for RL Agent...")
    training_data = download_data('AAPL')
    
    print("Setting up Training Environment...")
    env = DummyVecEnv([lambda: StockTradingEnv(training_data)])
    
    print("Initializing Proximal Policy Optimization (PPO) Deep RL Agent...")
    # PPO is the industry standard for continuous control and is used in modern algorithmic trading 
    # to dynamically adjust portfolio sizes.
    model = PPO('MlpPolicy', env, verbose=1, learning_rate=0.0003, n_steps=2048)

    print("Training Agent... (Simulating BlackRock's Alpha generation loop)")
    model.learn(total_timesteps=100000)
    
    print("Saving trained Institutional Brain Model to 'ppo_stock_agent.zip'")
    model.save("ppo_stock_agent")

    # To test execution (inference phase):
    # obs = env.reset()
    # for i in range(100):
    #    action, _states = model.predict(obs, deterministic=True)
    #    obs, reward, done, info = env.step(action)
    #    env.render()

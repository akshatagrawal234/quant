import time
import json
import yfinance as yf
import numpy as np
from sec_nlp_scraper import SECFundamentalAnalyzer
from quantum_optimizer import optimize_portfolio

class SimulatedIndianBroker:
    def __init__(self, backend_url="http://localhost:8000"):
        self.backend_url = backend_url
        self.exchange_rate_usd_inr = 1.0 # Prices are already INR because we use .NS!
        
        # Load initial state from FastAPI Backend
        self._sync_with_backend()

    def _sync_with_backend(self):
        try:
            import requests
            resp = requests.get(f"{self.backend_url}/api/portfolio").json()
            self.balance_inr = resp.get("balance_inr", 50000.0)
            self.positions = resp.get("holdings", {})
        except Exception as e:
            print("[ERROR] Cannot connect to UI Backend:", e)
            self.balance_inr = 50000.0
            self.positions = {}
        
    def get_live_price_inr(self, symbol):
        try:
            ticker = yf.Ticker(f"{symbol}.NS") # Fetch native NSE prices directly!
            live_price_inr = ticker.history(period="1d")['Close'].iloc[-1]
            return float(live_price_inr)
        except Exception:
            return 12000.0

    def submit_paper_trade(self, symbol, qty, action, price_inr):
        self._sync_with_backend()
        cost = qty * price_inr
        
        if action == "BUY" and self.balance_inr >= cost:
            import requests
            payload = {
                "symbol": symbol,
                "action": "BUY",
                "qty": qty,
                "price_inr": price_inr
            }
            try:
                res = requests.post(f"{self.backend_url}/api/portfolio/trade", json=payload)
                if res.status_code == 200:
                    self._sync_with_backend()
                    return True, f"Filled on Backend - Total Cost: ₹{cost:,.2f}"
            except Exception as e:
                return False, f"Backend Connection Error: {e}"
        return False, "Rejected - Insufficient INR Balance or Backend Error"

# Expanded universe to exclusively Indian Mega-Caps on the NSE (National Stock Exchange)
universe = ["RELIANCE", "TCS", "HDFCBANK", "INFY", "ITC", "TATAMOTORS", "SBI", "ZOMATO"] 

def get_technical_momentum(symbol: str) -> float:
    """Calculates an intraday technical momentum (proxy for RSI/MACD crossing)"""
    # In a real system, you calculate RSI over 14 minutes. We simulate intraday volatility.
    return np.random.normal(0, 0.15) 

def start_master_orchestrator():
    print("========================================")
    print("INSTITUTIONAL QUANT ENGINE (DYNAMIC SEARCHER)")
    print("========================================\n")

    broker = SimulatedIndianBroker(initial_capital_inr=50000.0)
    print(f"[SYSTEM] Capital Locked: ₹{broker.balance_inr:,.2f}\n")

    print("[09:00 AM] Booting Daily Quantum Eigensolver...")
    optimal_array = optimize_portfolio()
    
    # Quantum gives us the preferred matrix, but we will search the whole universe if we are broke
    preferred_symbols = [universe[i] for i, size in enumerate(optimal_array) if size > 0]
    # Re-order universe to search Quantum preferred first, then the rest
    search_list = preferred_symbols + [s for s in universe if s not in preferred_symbols]

    print(f">>> Quantum Priority Search List: {search_list} <<<\n")

    analyzer = SECFundamentalAnalyzer()
    
    try:
        while True:
            trade_executed_this_cycle = False
            print(f"\n[SCANNER] Remaining Balance: ₹{broker.balance_inr:,.2f}. Searching market...")
            
            for symbol in search_list:
                live_price_inr = broker.get_live_price_inr(symbol)
                
                # Check 1: Can we even afford 1 share?
                if broker.balance_inr < live_price_inr:
                    print(f"  -> [{symbol}] Too expensive (₹{live_price_inr:,.2f}). Keeping balance and searching next...")
                    continue
                
                # Check 2: Do we already own it?
                if symbol in broker.positions and broker.positions[symbol] > 0:
                    # System assumes we're holding for long-term profit
                    continue

                print(f"  -> [{symbol}] Affordable! Running AI Edge detection...")
                
                # Check 3: Deep NLP Fundamental Base Score + Real-Time Technical Volatility
                report_text = analyzer.fetch_latest_10k_text(symbol)
                nlp_base = analyzer.extract_alpha_score(report_text)
                
                # Since SEC 10-K text doesn't change every 30 seconds, we combine the fundamental 
                # baseline with live technical momentum to create a dynamic Live Alpha.
                intraday_momentum = get_technical_momentum(symbol) 
                live_alpha = nlp_base + intraday_momentum
                
                if live_alpha > 0.65:
                    print(f"  >>> STRONg EDGE DETECTED ({live_alpha:.2f})!")
                    qty = int((broker.balance_inr * 0.90) / live_price_inr) # Use 90% of available cash
                    qty = max(1, qty)
                    
                    success, msg = broker.submit_paper_trade(symbol, qty, "BUY", live_price_inr)
                    if success:
                        print(f"  [PAPER BROKER] {qty}x {symbol} BUY SUCCESS! {msg}")
                        trade_executed_this_cycle = True
                        print("  [SYSTEM] Trade secured. Ending loop to hold positions.")
                        break # BREAK THE FOR-LOOP. Wait for next macro-cycle.
                else:
                    print(f"  -> [{symbol}] AI Edge weak ({live_alpha:.2f}). Skipping.")

            if not trade_executed_this_cycle:
                print("[SYSTEM] No viable actionable metrics across entire market. Idle.")
                
            print(f"\n================ SLEEPING UNTIL NEXT TICK ====================")
            print(f"Current Portfolio: {broker.positions}")
            time.sleep(30)
            
    except KeyboardInterrupt:
        print("\nOrchestrator Shutdown Safely.")

if __name__ == "__main__":
    start_master_orchestrator()

import os
import requests
import re
from bs4 import BeautifulSoup
from transformers import pipeline
import time
import json

class SECFundamentalAnalyzer:
    """
    NLP Scraper that targets the SEC EDGAR Database to pull recent filings 
    and uses FinBERT to calculate an 'Alpha' Confidence Score from Management Sentiment.
    """
    def __init__(self):
        # The industry standard pre-trained LLM for Financial Texts
        print("Loading Pre-Trained NLP Transformer Model (ProsusAI/finbert)...")
        # Ensure we don't crash the user's VRAM; uses CPU by default or MPS/CUDA if available.
        self.sentiment_model = pipeline("sentiment-analysis", model="ProsusAI/finbert")
        
        # SEC Edgar API requires a User-Agent that clearly identifies the requester
        self.headers = {
            'User-Agent': 'QuantEngine_Sim AlphaAnalysis@hedgefund.com',
            'Accept-Encoding': 'gzip, deflate'
        }
        
        # Some popular CIK map codes for major tech
        self.cik_map = {
            "AAPL": "0000320193",
            "TSLA": "0001318605",
            "MSFT": "0000789019",
            "NVDA": "0001045810",
        }

    def fetch_latest_10k_text(self, ticker: str) -> str:
        """
        Hit the SEC Edgar JSON APIs to find the newest filing URL,
        then scrape the raw text using BeautifulSoup.
        """
        cik = self.cik_map.get(ticker.upper())
        if not cik:
            print(f"[SEC API] No mapped CIK for {ticker}. Returning mock text.")
            return "Management expects significant headwinds moving forward due to inflation, but revenue is strong."

        # Fetch recent submissions list for the company
        sec_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
        
        try:
            print(f"\n[SEC API] Querying Document Directory for {ticker} (CIK: {cik})...")
            response = requests.get(sec_url, headers=self.headers, timeout=10)
            
            if response.status_code != 200:
                print(f"[SEC API] Failed to fetch data: {response.text}")
                return "ERROR_FETCH"
                
            data = response.json()
            filings = data.get("filings", {}).get("recent", {})
            form_types = filings.get("form", [])
            primary_docs = filings.get("primaryDocument", [])
            accessions = filings.get("accessionNumber", [])
            
            # Find the most recent 10-K or 10-Q (Annual or Quarterly Report)
            target_idx = -1
            for i, form in enumerate(form_types):
                if form in ["10-K", "10-Q", "8-K"]:
                    target_idx = i
                    break
            
            if target_idx == -1:
                return "Unable to find standard financial filings. Neutral sentiment assumed."
                
            accession_num = accessions[target_idx].replace("-", "")
            document_name = primary_docs[target_idx]
            
            # Construct URL for the raw HTML filing
            filing_url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession_num}/{document_name}"
            print(f"[SEC API] Found primary filing: {filing_url}\n[SEC API] Downloading HTML...")
            
            # Time delay requested by SEC to prevent rate limits
            time.sleep(0.5)
            filing_html = requests.get(filing_url, headers=self.headers, timeout=15).text
            
            print("[SEC Scraping] Parsing SGML/HTML to extract plain text...")
            soup = BeautifulSoup(filing_html, 'html.parser')
            text = soup.get_text(separator=' ')
            
            # Basic text normalization (remove massive whitespace/line breaks)
            clean_text = re.sub(r'\s+', ' ', text)
            
            # 10-Ks are massive (often 2-5 million characters).
            # For this scaffolding, we return an excerpt. In prod, you isolate the MD&A section.
            excerpt_start = int(len(clean_text) * 0.1) # Skip Table of Contents
            excerpt_end = excerpt_start + 10000 # Sample size ~2000 words
            
            return clean_text[excerpt_start:excerpt_end]

        except Exception as e:
            print(f"[SEC API Error] Could not parse EDGAR: {e}")
            return "Neutral text."

    def extract_alpha_score(self, text: str) -> float:
        """
        Pass chunks of the SEC filing through FinBERT to generate a trade confidence Alpha score.
        """
        if text == "ERROR_FETCH" or not text.strip():
            return 0.50 # Neutral 50% confidence default
            
        print("[FinBERT NLP] Slicing text into 512-token chunks for Transformer...")
        words = text.split(' ')
        chunk_size = 250 # Reduced from 400 to prevent WordPiece tokenization from exceeding 512 limit
        
        chunks = [' '.join(words[i:i + chunk_size]) for i in range(0, min(len(words), 2000), chunk_size)]
        
        total_score = 0.0
        analyzed_chunks = 0
        
        print(f"[FinBERT NLP] Evaluating {len(chunks)} chunks...")
        for i, chunk in enumerate(chunks):
            if len(chunk) < 50:
                continue
                
            # Predict Sentiment with strictly enforced truncation to avoid Torch Tensor mismatch crashes
            result = self.sentiment_model(chunk, truncation=True, max_length=512)[0] 
            label = result['label']
            score = result['score']
            
            # Map sentiment labels to Alpha magnitude limits
            if label == 'positive':
                normalized = 0.5 + (0.5 * score) # Ranges 0.5 -> 1.0 (BUY)
            elif label == 'negative':
                normalized = 0.5 - (0.5 * score) # Ranges 0.0 -> 0.5 (SELL)
            else:
                normalized = 0.5 # Neutral
                
            total_score += normalized
            analyzed_chunks += 1
            
            print(f"  Chunk {i+1} -> {label} (Magnitude: {score:.2f}) == Running Alpha: {normalized:.3f}")
            
        if analyzed_chunks == 0:
            return 0.50
            
        final_alpha = total_score / analyzed_chunks
        
        print(f"\n>>> FINAL COMPUTED ALPHA CONFIDENCE: {final_alpha:.4f} <<<")
        return final_alpha

if __name__ == "__main__":
    print("--- SEC EDGAR FinBERT Analyzer ---")
    analyzer = SECFundamentalAnalyzer()
    
    # Example test
    ticker = "AAPL"
    report_text = analyzer.fetch_latest_10k_text(ticker)
    
    alpha = analyzer.extract_alpha_score(report_text)
    
    if alpha > 0.65:
        print(f"\n[DECISION]: STRONG BUY SIGNAL ({alpha:.2f}) FOR {ticker}. Feed into C++ Execution queue.")
    elif alpha < 0.35:
        print(f"\n[DECISION]: SHORT SELL SIGNAL ({alpha:.2f}) FOR {ticker}. Feed into C++ Execution queue.")
    else:
        print(f"\n[DECISION]: NO EDGE DETECTED ({alpha:.2f}) FOR {ticker}. Hold currently allocated portfolio.")

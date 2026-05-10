import os
from dotenv import load_dotenv
load_dotenv()

from nautilus_trader.live.node import TradingNode
from prediction_market_extensions.venues.polymarket import PolymarketV2Venue
from vibe_trading import VibeTrading
from autohedge import AutoHedge
from polymarket.clob_client_v2 import ClobClient

# === YOUR KEYS (add to .env) ===
POLY_BUILDER_CODE = os.getenv("POLY_BUILDER_CODE")
API_KEY = os.getenv("POLY_API_KEY")
PRIVATE_KEY = os.getenv("POLY_PRIVATE_KEY")

# 1. AI Swarm Brain (your starred repos)
vibe = VibeTrading()
autohedge = AutoHedge(director_model="grok-4", risk_model="grok-4", wallet_private_key=PRIVATE_KEY)

def generate_ai_signal(market_id: str):
    prompt = f"Analyze {market_id} on Polymarket V2 right now. Output JSON: side (BUY/SELL), price, size (VERY SMALL for low capital: max 0.5-2 contracts), confidence (0-1), risk_adjusted_size."
    swarm_result = vibe.run_swarm("crypto_trading_desk", prompt)
    analysis = autohedge.run_risk_first(swarm_result)
    return analysis["trade_json"]

# 2. Polymarket V2 Venue
venue = PolymarketV2Venue(config={
    "client": ClobClient(
        host="https://clob.polymarket.com",
        chain=137,
        signer=PRIVATE_KEY,
        creds=API_KEY,
        builderConfig={"builderCode": POLY_BUILDER_CODE}
    ),
    "fee_model": {"maker_rebate_bps": 5}
})

# 3. Run the keeper
node = TradingNode()
node.add_venue(venue)
node.add_strategy(MyV2KeeperStrategy(
    signal_generator=generate_ai_signal,
    instrument="BTC-5M-PREDICTION",  # start with one high-volume market
    builder_code=POLY_BUILDER_CODE
))

if __name__ == "__main__":
    print("🚀 Mindo AI Keeper LIVE with $200 capital - small sizes only for rebates!")
    node.run()
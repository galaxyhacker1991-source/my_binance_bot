import os
import time
import threading
from flask import Flask
from binance.client import Client
from binance.exceptions import BinanceAPIException

# --- Flask Server for Render Keep-Alive ---
app = Flask(__name__)

@app.route('/')
def home():
    return "Binance Bot is Running!"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)

# --- Configuration ---
SYMBOL = 'ETHUSDT'
BUY_PERCENT = 0.005 # 0.5% drop to buy
SELL_PERCENT = 0.03 # 3% profit to sell
CHECK_INTERVAL = 60 # Check every 60 seconds
TRADE_QUANTITY_USDT = 15

# Get API Keys from Environment Variables
API_KEY = os.environ.get('BINANCE_API_KEY')
API_SECRET = os.environ.get('BINANCE_API_SECRET')

client = Client(API_KEY, API_SECRET)

def get_balance(asset):
    try:
        balance = client.get_asset_balance(asset=asset)
        return float(balance['free'])
    except Exception as e:
        print(f"Error getting balance: {e}")
        return 0.0

def trade_logic():
    print("--- Binance Auto Trading Bot Started ---")
    last_high_price = 0
    bought_price = 0
    is_holding = False

    while True:
        try:
            ticker = client.get_symbol_ticker(symbol=SYMBOL)
            current_price = float(ticker['price'])
            
            if not is_holding:
                if last_high_price == 0 or current_price > last_high_price:
                    last_high_price = current_price
                
                drop = (last_high_price - current_price) / last_high_price
                print(f"[{time.strftime('%H:%M:%S')}] Price: {current_price} | Ref: {last_high_price} | Drop: {drop:.4f} | Status: Waiting to Buy")
                
                if drop >= BUY_PERCENT:
                    print(f"!!! Buying {SYMBOL} at {current_price} !!!")
                    # In real trading, you would use: client.order_market_buy(symbol=SYMBOL, quoteOrderQty=TRADE_QUANTITY_USDT)
                    bought_price = current_price
                    is_holding = True
                    print(f"Bought at {bought_price}")
            
            else:
                profit = (current_price - bought_price) / bought_price
                print(f"[{time.strftime('%H:%M:%S')}] Price: {current_price} | Bought: {bought_price} | Profit: {profit:.4f} | Status: Holding")
                
                if profit >= SELL_PERCENT:
                    print(f"!!! Selling {SYMBOL} at {current_price} for profit !!!")
                    # In real trading, you would use: client.order_market_sell(symbol=SYMBOL, quantity=...)
                    is_holding = False
                    last_high_price = 0
                    print("Sold for profit!")
                elif profit <= -0.05: # Stop loss at 5%
                    print(f"!!! Stop Loss triggered at {current_price} !!!")
                    is_holding = False
                    last_high_price = 0
                    print("Sold for stop loss.")

        except Exception as e:
            print(f"Error in trade loop: {e}")
        
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    # Start Flask in a separate thread
    threading.Thread(target=run_flask).start()
    # Start Trading Logic
    trade_logic()

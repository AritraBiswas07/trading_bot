# Binance Futures Testnet Trading Bot
A minimalist, straightforward Python CLI application to place orders strictly on the **Binance Futures Testnet (USDT-M)**.
This uses direct REST API calls using Python's 'requests' library with manual HMAC SHA-256 signatures, avoiding bulky or finicky 3rd party wrappers.
All actions and server responses are rigorously logged for review.

## Architecture Highlights
- **Layered Architecture:** The API/Client handling is strictly segregated from user console interaction. `cli.py` handles user intent and passes sanitized data to `bot/orders.py`, which utilizes `bot/client.py`. 
- **Bonus Implementation:** STOP_MARKET orders are fully implemented as the third order type.

## Requirements
- Python 3.8+

## Setup Steps
1. Navigate to the project directory:
   ```bash
   cd c:\WORK\Programs\trading_bot
   ```
2. (Optional but recommended) Create and activate a Virtual Environment.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure your `.env` file:
   Rename `.env.example` to `.env`. Insert your actual testnet API keys provided by Binance.
   ```
   BINANCE_API_KEY="your_api_key_here"
   BINANCE_API_SECRET="your_api_secret_here"
   ```

## How to Run Examples

You can see the command help manual at any point by running:
```bash
python cli.py trade --help
```

### 1. Simple Market Order (BUY)
Instantly buys 0.01 Bitcoin at the current market price.
```bash
python cli.py trade BTCUSDT BUY MARKET 0.01
```

### 2. Limit Order (SELL)
Set a maker order to sell 0.01 Bitcoin if its price reaches 68000 USD.
```bash
python cli.py trade BTCUSDT SELL LIMIT 0.01 --price 68000
```

### 3. Stop Market Order (BUY - Bonus)
Triggers a market buy when the price crosses the specified stop parameter.
```bash
python cli.py trade BTCUSDT BUY STOP_MARKET 0.01 --stop-price 69000
```

## Logs & Audit
All requests and server responses, including exact headers, endpoints, parameters, and exceptions are dumped into the `bot.log` rotating file within this directory for verification and forensics.

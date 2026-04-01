import os
from flask import Flask, render_template, request, jsonify
from bot.client import BinanceFuturesClient
from bot.orders import place_order
from bot.exceptions import BinanceBotError
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/trade", methods=["POST"])
def trade():
    data = request.json
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        return jsonify({"success": False, "error": "API keys missing in .env"}), 400
        
    client = BinanceFuturesClient(api_key, api_secret)
    
    try:
        response = place_order(
            client=client,
            symbol=data.get("symbol"),
            side=data.get("side"),
            order_type=data.get("order_type"),
            quantity=float(data.get("quantity")),
            price=float(data.get("price")) if data.get("price") else None,
            stop_price=float(data.get("stop_price")) if data.get("stop_price") else None
        )
        return jsonify({"success": True, "data": response})
    except BinanceBotError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except ValueError as e:
        return jsonify({"success": False, "error": f"Invalid number format: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)

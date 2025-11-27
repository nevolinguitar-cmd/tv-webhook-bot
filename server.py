from flask import Flask, request, jsonify
import time
import hmac
import hashlib
import requests
import os

app = Flask(__name__)

BYBIT_KEY    = os.getenv("BYBIT_KEY")
BYBIT_SECRET = os.getenv("BYBIT_SECRET").encode()
ALERT_TOKEN  = os.getenv("ALERT_TOKEN")  # секретный токен для TradingView

BYBIT_URL = "https://api.bybit.com"   # реальная торговля
# BYBIT_URL = "https://api-testnet.bybit.com" # тестовая торговля

# Функция подписи
def sign(params):
    return hmac.new(BYBIT_SECRET, params.encode('utf-8'), hashlib.sha256).hexdigest()

# Функция отправки ордера
def send_order(symbol, side, qty):
    ts = str(int(time.time() * 1000))

    body = {
        "category": "linear",
        "symbol": symbol,
        "side": side,
        "orderType": "Market",
        "qty": str(qty),
        "timeInForce": "GoodTillCancel"
    }

    query = f"api_key={BYBIT_KEY}&recvWindow=5000&timestamp={ts}"
    signature = sign(query)

    params = {
        "api_key": BYBIT_KEY,
        "recvWindow": "5000",
        "timestamp": ts,
        "sign": signature
    }

    r = requests.post(BYBIT_URL + "/v5/order/create", params=params, json=body)
    print("Bybit:", r.text)
    return r.text


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()

    if data.get("token") != ALERT_TOKEN:
        return jsonify({"status": "error", "msg": "bad token"}), 403

    symbol = data["symbol"]
    side   = data["side"]
    qty    = data.get("qty", 5)

    result = send_order(symbol, side, qty)
    return jsonify({"status": "ok", "result": result})


@app.route("/")
def home():
    return "Webhook работает!"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)

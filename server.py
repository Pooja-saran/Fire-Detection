from flask import Flask, request, jsonify
import requests
from datetime import datetime

app = Flask(__name__)

# 🔴 Replace with your API details
API_KEY = "YOUR_API_KEY"
PHONE_NUMBER = "YOUR_PHONE_NUMBER"

def send_sms(message):
    url = "https://www.fast2sms.com/dev/bulkV2"

    payload = {
        "sender_id": "TXTIND",
        "message": message,
        "language": "english",
        "route": "q",
        "numbers": PHONE_NUMBER
    }

    headers = {
        'authorization': API_KEY,
        'Content-Type': "application/x-www-form-urlencoded"
    }

    try:
        requests.post(url, data=payload, headers=headers)
        print("SMS SENT:", message)
    except Exception as e:
        print("SMS ERROR:", e)


@app.route("/fire", methods=["POST"])
def fire_alert():
    data = request.json
    confidence = data.get("confidence", 0)

    message = f"🔥 FIRE ALERT!\nConfidence: {confidence:.2f}\nTime: {datetime.now()}"

    send_sms(message)

    return jsonify({"status": "alert sent"})


@app.route("/")
def home():
    return "<h1>🔥 Fire Detection System Running...</h1>"
    print("🚨URGENT FIRE ALERT 🚨\n Possible fire detected!\nConfidence: 0.88\nPlease check immediately!")


if __name__ == "__main__":
    app.run(debug=True)
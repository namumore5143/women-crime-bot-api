from flask import Flask, request, jsonify
import pandas as pd

app = Flask(__name__)

df = pd.read_csv("CrimesOnWomenData.csv")

@app.route("/")
def home():
    return "Women Crime API is running"

@app.route("/webhook", methods=["POST"])
def webhook():

    req = request.get_json()

    year = int(req["queryResult"]["parameters"]["number"])

    data = df[df["Year"] == year]

    total_cases = data.sum().sum()

    response = f"In {year}, the total number of crimes against women reported in India was {total_cases}."

    return jsonify({
        "fulfillmentText": response
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
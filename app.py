from flask import Flask, request, jsonify
import pandas as pd

app = Flask(__name__)

df = pd.read_csv("CrimesOnWomenData.csv")

crime_cols = [
    "Rape",
    "Kidnapping and Abduction",
    "Dowry Deaths",
    "Assault on Women",
    "Insult to Modesty",
    "Cruelty by Husband or Relatives",
    "Importation of Girls"
]

@app.route("/")
def home():
    return "Women Crime API is running"

@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        req = request.get_json()

        year = int(req["queryResult"]["parameters"]["number"])

        data = df[df["Year"] == year]

        if data.empty:
            return jsonify({
                "fulfillmentText": f"No data found for year {year}"
            })

        total_cases = data[crime_cols].sum().sum()

        response = f"In {year}, the total number of crimes against women reported in India was {int(total_cases)}."

        return jsonify({
            "fulfillmentText": response
        })

    except Exception as e:
        return jsonify({
            "fulfillmentText": f"Error: {str(e)}"
        })
from flask import Flask, request, jsonify
import pandas as pd

app = Flask(__name__)

# Load dataset
df = pd.read_csv("CrimesOnWomenData.csv")

@app.route("/")
def home():
    return "Women Crime API is running"

@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        req = request.get_json()

        # Extract year from Dialogflow
        year = int(req["queryResult"]["parameters"]["number"])

        # Filter data for that year
        data = df[df["Year"] == year]

        if data.empty:
            return jsonify({
                "fulfillmentText": f"No data found for year {year}."
            })

        # Automatically select all crime columns
        # (skip Unnamed, State, Year)
        crime_cols = df.columns[3:]

        # Calculate total crimes
        total_cases = data[crime_cols].sum().sum()

        response = f"In {year}, the total number of crimes against women reported in India was {int(total_cases)}."

        return jsonify({
            "fulfillmentText": response
        })

    except Exception as e:
        return jsonify({
            "fulfillmentText": f"Error: {str(e)}"
        })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
from flask import Flask, request, jsonify
import pandas as pd

app = Flask(__name__)

df = pd.read_csv("CrimesOnWomenData.csv")

# Correct column names from your dataset
crime_cols = ["Rape", "K&A", "DD", "AoW", "AoM", "DV", "WT"]

@app.route("/")
def home():
    return "Women Crime API is running"

@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        req = request.get_json()

        params = req["queryResult"]["parameters"]

        year = int(params.get("number"))
        state = params.get("geo-state")  # Dialogflow state param

        # Filter by year
        data = df[df["Year"] == year]

        # If state is provided → filter more
        if state:
            data = data[data["State"].str.lower() == state.lower()]

        if data.empty:
            return jsonify({
                "fulfillmentText": f"No data found for {state or 'India'} in {year}"
            })

        total_cases = int(data[crime_cols].sum().sum())

        if state:
            response = f"In {state} in {year}, total crimes against women were {total_cases}."
        else:
            response = f"In India in {year}, total crimes against women were {total_cases}."

        return jsonify({
            "fulfillmentText": response
        })

    except Exception as e:
        return jsonify({
            "fulfillmentText": f"Error: {str(e)}"
        })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
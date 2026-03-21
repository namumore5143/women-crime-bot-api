from flask import Flask, request, jsonify
import pandas as pd

app = Flask(__name__)

# Load dataset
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

        # Get parameters from Dialogflow
        params = req.get("queryResult", {}).get("parameters", {})
        year = params.get("number")
        state = params.get("state")

        # Validate year
        if not year:
            return jsonify({
                "fulfillmentText": "Please provide a valid year."
            })

        year = int(year)

        # Filter by year
        data = df[df["Year"] == year]

        # Filter by state (if provided)
        if state:
            data = data[data["State"].str.contains(state, case=False, na=False)]

        # If no data found
        if data.empty:
            return jsonify({
                "fulfillmentText": f"No data found for {state or 'India'} in {year}"
            })

        # Calculate total crimes
        total_cases = int(data[crime_cols].sum().sum())

        # Response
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
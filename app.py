from flask import Flask, request, jsonify
import pandas as pd

app = Flask(__name__)

# Load dataset
df = pd.read_csv("CrimesOnWomenData.csv")

# Crime column mapping (IMPORTANT 🔥)
crime_map = {
    "rape": "Rape",
    "kidnapping": "K&A",
    "abduction": "K&A",
    "dowry": "DD",
    "assault": "AoW",
    "modesty": "AoM",
    "domestic": "DV",
    "violence": "DV",
    "trafficking": "WT"
}

crime_cols = list(crime_map.values())


@app.route("/")
def home():
    return "Women Crime Smart API Running 🚀"


@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        req = request.get_json()
        query = req.get("queryResult", {}).get("queryText", "").lower()
        params = req.get("queryResult", {}).get("parameters", {})

        year = params.get("number")
        state = params.get("state")

        # -------------------------------
        # 🔹 1. Highest crime state
        # -------------------------------
        if "highest state" in query or "dangerous state" in query:
            state_data = df.groupby("State")[crime_cols].sum().sum(axis=1)
            top_state = state_data.idxmax()
            value = int(state_data.max())

            return jsonify({
                "fulfillmentText": f"The state with highest crimes is {top_state} with {value} cases."
            })

        # -------------------------------
        # 🔹 2. Highest crime year
        # -------------------------------
        if "highest year" in query:
            year_data = df.groupby("Year")[crime_cols].sum().sum(axis=1)
            top_year = int(year_data.idxmax())
            value = int(year_data.max())

            return jsonify({
                "fulfillmentText": f"The year with highest crimes is {top_year} with {value} cases."
            })

        # -------------------------------
        # 🔹 3. Most common crime type
        # -------------------------------
        if "most crime" in query or "most committed crime" in query:
            crime_totals = df[crime_cols].sum()
            top_crime = crime_totals.idxmax()
            value = int(crime_totals.max())

            return jsonify({
                "fulfillmentText": f"The most common crime is {top_crime} with {value} cases."
            })

        # -------------------------------
        # 🔹 4. Detect crime type from query
        # -------------------------------
        selected_crime = None
        for key in crime_map:
            if key in query:
                selected_crime = crime_map[key]
                break

        data = df.copy()

        # Apply filters
        if year:
            year = int(year)
            data = data[data["Year"] == year]

        if state:
            data = data[data["State"].str.lower() == state.lower()]

        # -------------------------------
        # 🔹 5. Specific crime query
        # -------------------------------
        if selected_crime:
            total = int(data[selected_crime].sum())

            return jsonify({
                "fulfillmentText": f"{selected_crime} cases in {state or 'India'} in {year or 'all years'} were {total}."
            })

        # -------------------------------
        # 🔹 6. General total crime
        # -------------------------------
        if not data.empty:
            total_cases = int(data[crime_cols].values.sum())

            return jsonify({
                "fulfillmentText": f"Total crimes in {state or 'India'} in {year or 'all years'} were {total_cases}."
            })

        # -------------------------------
        # 🔹 7. No data case
        # -------------------------------
        return jsonify({
            "fulfillmentText": "No data found for your query."
        })

    except Exception as e:
        return jsonify({
            "fulfillmentText": f"Error: {str(e)}"
        })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
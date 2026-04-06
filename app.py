from flask import Flask, request, jsonify
import pandas as pd

app = Flask(__name__)

df = pd.read_csv("CrimesOnWomenData.csv")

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

crime_cols = list(set(crime_map.values()))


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

        data = df.copy()

        # ✅ Apply YEAR filter safely
        if year:
            try:
                year = int(year)
                data = data[data["Year"] == year]
            except:
                year = None

        # ✅ Apply STATE filter (flexible match)
        if state:
            data = data[data["State"].str.lower().str.contains(state.lower())]

        # -------------------------------
        # 🔥 1. Highest crime state
        # -------------------------------
        if any(x in query for x in ["highest state", "dangerous state", "most dangerous state"]):
            state_data = df.groupby("State")[crime_cols].sum().sum(axis=1)
            top_state = state_data.idxmax()
            value = int(state_data.max())

            return jsonify({
                "fulfillmentText": f"The state with highest crimes is {top_state} with {value} cases."
            })

        # -------------------------------
        # 🔥 2. Highest crime year
        # -------------------------------
        if any(x in query for x in ["highest year", "which year has highest crime", "most crime year"]):
            year_data = df.groupby("Year")[crime_cols].sum().sum(axis=1)
            top_year = int(year_data.idxmax())
            value = int(year_data.max())

            return jsonify({
                "fulfillmentText": f"The year with highest crimes is {top_year} with {value} cases."
            })

        # -------------------------------
        # 🔥 3. Most committed crime
        # -------------------------------
        if any(x in query for x in ["most crime", "most committed crime", "which crime is highest"]):
            crime_totals = df[crime_cols].sum()
            top_crime = crime_totals.idxmax()
            value = int(crime_totals.max())

            return jsonify({
                "fulfillmentText": f"The most common crime is {top_crime} with {value} cases."
            })

        # -------------------------------
        # 🔥 4. Detect crime type
        # -------------------------------
        selected_crime = None
        for key in crime_map:
            if key in query:
                selected_crime = crime_map[key]
                break

        # -------------------------------
        # 🔥 5. Specific crime query
        # -------------------------------
        if selected_crime:
            if data.empty:
                return jsonify({
                    "fulfillmentText": "No data found for your query."
                })

            total = int(data[selected_crime].sum())

            return jsonify({
                "fulfillmentText":
                f"{selected_crime} cases in {state or 'India'} in {year or 'all years'} were {total}."
            })

        # -------------------------------
        # 🔥 6. General total
        # -------------------------------
        if not data.empty:
            total_cases = int(data[crime_cols].sum().sum())

            return jsonify({
                "fulfillmentText":
                f"Total crimes in {state or 'India'} in {year or 'all years'} were {total_cases}."
            })

        return jsonify({
            "fulfillmentText": "No data found for your query."
        })

    except Exception as e:
        return jsonify({
            "fulfillmentText": f"Error: {str(e)}"
        })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
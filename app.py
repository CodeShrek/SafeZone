from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import os

app = Flask(__name__)
CORS(app)

DATA_FILE = "crime_data.csv"

# -----------------------------
# 1. INITIALIZE DATASET
# -----------------------------
def initialize_dataset():
    if not os.path.exists(DATA_FILE):
        print("⚠️ No dataset found. Creating initial seed data...")
        data = {
            'lat': [28.6290, 28.6350, 28.6100, 28.6400],
            'lng': [77.2090, 77.2200, 77.2300, 77.2100],
            'category': ['Theft', 'Harassment', 'Low Lighting', 'Theft'],
            'severity': ['High', 'High', 'Medium', 'High'],
            'description': [
                'Phone snatching reported near metro exit.',
                'Group of men loitering, poorly lit area.',
                'Street lights broken for 3 weeks.',
                'Bag snatching incident reported.'
            ],
            'date': ['2023-10-25', '2023-10-26', '2023-10-27', '2023-10-28']
        }

        df = pd.DataFrame(data)
        df.to_csv(DATA_FILE, index=False)
        print("✅ Dataset created!")

initialize_dataset()


# -----------------------------
# 2. GET SAFETY DATA
# -----------------------------
@app.route('/get-safety-data', methods=['GET'])
def get_safety_data():
    try:
        if not os.path.exists(DATA_FILE):
            return jsonify({"status": "error", "message": "Data file missing!"})

        df = pd.read_csv(DATA_FILE)
        return jsonify({"status": "success", "data": df.to_dict(orient='records')})

    except Exception as e:
        print("❌ Error in /get-safety-data:", e)
        return jsonify({"status": "error", "message": str(e)})


# -----------------------------
# 3. SUBMIT REVIEW
# -----------------------------
@app.route('/submit-review', methods=['POST'])
def submit_review():
    try:
        data = request.json

        # Validate required fields
        required = ['target_location', 'review_text', 'visit_date']
        for field in required:
            if field not in data:
                return jsonify({"status": "error", "message": f"Missing field: {field}"})

        new_record = {
            'lat': float(data['target_location']['lat']),
            'lng': float(data['target_location']['lng']),
            'category': 'User Report',
            'severity': 'Medium',   # default severity
            'description': data['review_text'],
            'date': data['visit_date']
        }

        # Append safely to CSV
        df_new = pd.DataFrame([new_record])

        if os.path.exists(DATA_FILE):
            df_new.to_csv(DATA_FILE, mode='a', index=False, header=False)
        else:
            df_new.to_csv(DATA_FILE, index=False)

        return jsonify({"status": "success", "message": "Review added!"})

    except Exception as e:
        print("❌ Error in /submit-review:", e)
        return jsonify({"status": "error", "message": str(e)})


if __name__ == "__main__":
    app.run(debug=True, port=5000)

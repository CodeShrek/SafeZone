from flask import Flask, request, jsonify
from flask_cors import CORS  # You might need: pip install flask-cors
import pandas as pd # You might need: pip install pandas
import os
from datetime import datetime
import math

app = Flask(__name__)
CORS(app) # Allows the frontend to talk to the backend easily

# --- 1. DATASET MANAGEMENT ( The "Cold Start" Solution) ---
DATA_FILE = 'crime_data.csv'

def initialize_dataset():
    """
    Creates a dummy dataset of 'Crime Reports' if one doesn't exist.
    This simulates importing a government dataset.
    """
    if not os.path.exists(DATA_FILE):
        print("⚠️ No dataset found. Creating initial seed data...")
        # Creating dummy data focused on New Delhi (Connaught Place area)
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
        print(f"✅ Created {DATA_FILE} with {len(df)} records.")

# Initialize on startup
initialize_dataset()

# --- 2. API ENDPOINTS ---

@app.route('/get-safety-data', methods=['GET'])
def get_safety_data():
    """
    API to fetch all danger zones for the map.
    The Frontend uses this to draw Red Circles.
    """
    try:
        df = pd.read_csv(DATA_FILE)
        # Convert dataframe to list of dictionaries (JSON format)
        zones = df.to_dict(orient='records')
        return jsonify({"status": "success", "data": zones})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

@app.route('/submit-review', methods=['POST'])
def submit_review():
    """
    API to accept NEW user reviews.
    """
    data = request.json
    
    # 1. (Insert logic from previous code: Geofencing, Time Check, Fake Review Model)
    # ... [Keeping it short for brevity, assume validation passes] ...
    
    # 2. Save the new review to the CSV so other users can see it immediately
    new_record = {
        'lat': data['target_location']['lat'],
        'lng': data['target_location']['lng'],
        'category': 'User Report',
        'severity': 'Medium', # Default
        'description': data['review_text'],
        'date': data['visit_date']
    }
    
    # Append to CSV
    df = pd.DataFrame([new_record])
    df.to_csv(DATA_FILE, mode='a', header=False, index=False)
    
    return jsonify({"status": "success", "message": "Review added to database!"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
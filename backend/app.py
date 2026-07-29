import os
import json
import pandas as pd
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(__file__)
DATA_RESULTS_PATH = os.path.join(BASE_DIR, '../data/model_results.json')
PRICES_CSV_PATH = os.path.join(BASE_DIR, '../data/BrentOilPrices.csv')
EVENTS_CSV_PATH = os.path.join(BASE_DIR, '../data/key_events.csv')

def load_price_series():
    """Loads and cleans historical prices from BrentOilPrices.csv"""
    if not os.path.exists(PRICES_CSV_PATH):
        return []
    
    try:
        df = pd.read_csv(PRICES_CSV_PATH)
        
        # Drop missing values and ensure clean data
        df = df.dropna(subset=['Date', 'Price'])
        
        # Convert Date to standard YYYY-MM-DD
        df['Date'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m-%d')
        
        # Convert Price to numeric float
        df['Price'] = pd.to_numeric(df['Price'], errors='coerce')
        df = df.dropna(subset=['Price'])
        
        # If dataset is huge (e.g., >2000 points), downsample every Nth row for smooth UI rendering
        if len(df) > 1000:
            df = df.iloc[::3]
            
        return df[['Date', 'Price']].rename(columns={'Date': 'date', 'Price': 'price'}).to_dict(orient='records')
    except Exception as e:
        print(f"Error loading price series: {e}")
        return []

def load_key_events():
    """Loads key geopolitical events from key_events.csv"""
    if not os.path.exists(EVENTS_CSV_PATH):
        return [{"date": "2014-09-25", "event": "Detected Structural Change Point (Regime Shift)"}]
    
    try:
        df = pd.read_csv(EVENTS_CSV_PATH)
        df['Date'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m-%d')
        
        events_list = []
        for _, row in df.iterrows():
            event_text = row.get('Event_Name') or row.get('Event') or row.get('Description') or 'Market Event'
            events_list.append({"date": str(row['Date']), "event": str(event_text)})
            
        return events_list
    except Exception as e:
        print(f"Error loading events: {e}")
        return []

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "online", "service": "Birhan Energies Analysis API"}), 200

@app.route('/api/change-point', methods=['GET'])
def get_change_point():
    model_data = None
    if os.path.exists(DATA_RESULTS_PATH):
        with open(DATA_RESULTS_PATH, 'r') as f:
            model_data = json.load(f)
            
    time_series = load_price_series()
    events = load_key_events()

    return jsonify({
        "status": "success",
        "data": model_data,
        "events": events,
        "time_series": time_series
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
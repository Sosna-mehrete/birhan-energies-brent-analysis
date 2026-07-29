import os
import json
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Path to the exported JSON model results
DATA_PATH = os.path.join(os.path.dirname(__file__), '../data/model_results.json')

def load_results():
    if not os.path.exists(DATA_PATH):
        return None
    with open(DATA_PATH, 'r') as f:
        return json.load(f)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint to verify backend status."""
    return jsonify({
        "status": "online",
        "service": "Birhan Energies Brent Analysis API"
    }), 200

@app.route('/api/change-point', methods=['GET'])
def get_change_point():
    """Returns the PyMC change-point model execution summary."""
    data = load_results()
    if not data:
        return jsonify({
            "error": "Model results not found at data/model_results.json"
        }), 404
    
    return jsonify({
        "status": "success",
        "data": data
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

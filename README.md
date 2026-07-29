# birhan-energies-brent-analysis
Data-driven analysis and Bayesian change point modeling (PyMC) evaluating the impact of geopolitical events on Brent crude oil prices, featuring a Flask API and interactive React dashboard.
# Birhan Energies — Brent Crude Oil Change-Point Analysis

An end-to-end Bayesian time-series analysis platform built with PyMC, Flask, and React to detect regime shifts in historical Brent crude oil prices.

## Project Structure

```text
birhan-energies-brent-analysis/
├── notebooks/          # PyMC Bayesian modeling & MCMC sampling
├── data/               # Input data & exported model summary metrics
├── backend/            # Flask REST API server
└── frontend/           # React dashboard UI (Vite)
Quickstart
1. Backend Setup
Bash
# Activate Python environment
source venv/Scripts/activate

# Install requirements and launch API
pip install -r backend/requirements.txt
python backend/app.py
API running at http://127.0.0.1:5000/api/change-point

2. Frontend Setup
Bash
cd frontend
npm install
npm run dev
Dashboard running at http://localhost:5173

Key Findings
Detected Shift Date: September 25, 2014 (tau = 687)

Price Shift: $109.15 → $62.03 (-43.17%)

MCMC Convergence: R̂ = 1.0 across all sampling chains
EOF

cat << 'EOF' > .gitignore

Python / Virtual Environment
venv/
pycache/
*.pyc

Node / React
frontend/node_modules/
frontend/dist/

Jupyter
.ipynb_checkpoints/

System / OS
.DS_Store
Thumbs.db
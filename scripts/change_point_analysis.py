import os
# Suppress PyTensor compiler warnings on Windows if g++ is missing
os.environ["PYTENSOR_FLAGS"] = "cxx="

import pymc as pm
import arviz as az
import pandas as pd
import numpy as np
import json

def run_change_point_analysis():
    # File paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data', 'BrentOilPrices.csv')
    output_path = os.path.join(base_dir, 'data', 'model_results.json')
    
    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)
    
    # 1. Flexible Date Cleaning & Parsing
    df['Date'] = pd.to_datetime(df['Date'], format='mixed', errors='coerce')
    df = df.dropna(subset=['Date', 'Price']).sort_values('Date').reset_index(drop=True)
    df['Price'] = pd.to_numeric(df['Price'], errors='coerce')
    df = df.dropna().reset_index(drop=True)
    
    # Calculate daily log returns
    df['Log_Return'] = np.log(df['Price'] / df['Price'].shift(1))
    
    # Select a target 10-year window (2012-01-01 to 2022-09-30) for change point detection
    df_sub = df[(df['Date'] >= '2012-01-01') & (df['Date'] <= '2022-09-30')].reset_index(drop=True)
    
    prices = df_sub['Price'].values
    n_obs = len(prices)
    idx = np.arange(n_obs)
    
    print(f"Dataset subset contains {n_obs} daily observations.")
    print("Building PyMC Bayesian Change Point Model...")
    
    # 2. Define PyMC Model
    with pm.Model() as model:
        # Discrete uniform prior for switch point tau
        tau = pm.DiscreteUniform('tau', lower=0, upper=n_obs - 1)
        
        # Priors for average price before (mu_1) and after (mu_2) tau
        mu_1 = pm.Normal('mu_1', mu=float(prices.mean()), sigma=float(prices.std()))
        mu_2 = pm.Normal('mu_2', mu=float(prices.mean()), sigma=float(prices.std()))
        
        # Priors for standard deviations
        sigma_1 = pm.Exponential('sigma_1', 1.0 / float(prices.std()))
        sigma_2 = pm.Exponential('sigma_2', 1.0 / float(prices.std()))
        
        # Switch functions
        mu = pm.math.switch(tau >= idx, mu_1, mu_2)
        sigma = pm.math.switch(tau >= idx, sigma_1, sigma_2)
        
        # Likelihood
        obs = pm.Normal('obs', mu=mu, sigma=sigma, observed=prices)
        
        print("Sampling posterior distribution using MCMC...")
        trace = pm.sample(draws=1500, tune=1000, chains=2, return_inferencedata=True, random_seed=42)
    
    # 3. Interpret & Quantify Results
    summary = az.summary(trace, var_names=['mu_1', 'mu_2', 'sigma_1', 'sigma_2', 'tau'])
    print("\nModel Execution Summary:")
    print(summary)
    
    # Convert parameters safely to float numbers
    tau_val = float(summary.loc['tau', 'mean'])
    tau_index = int(round(tau_val))
    
    break_date = df_sub.loc[tau_index, 'Date'].strftime('%Y-%m-%d')
    
    val_mu1 = float(summary.loc['mu_1', 'mean'])
    val_mu2 = float(summary.loc['mu_2', 'mean'])
    pct_change = float(((val_mu2 - val_mu1) / val_mu1) * 100)
    
    results = {
        "tau_index": tau_index,
        "change_date": break_date,
        "mu_1": round(val_mu1, 2),
        "mu_2": round(val_mu2, 2),
        "pct_change": round(pct_change, 2),
        "r_hat_tau": float(summary.loc['tau', 'r_hat'])
    }
    
    # Save model outputs for Flask API
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
        
    print(f"\nAnalysis Complete. Results saved to {output_path}")
    print(f"Detected Change Point Date: {break_date}")
    print(f"Mean Price Shift: ${val_mu1:.2f} -> ${val_mu2:.2f} ({pct_change:+.2f}%)")

if __name__ == '__main__':
    run_change_point_analysis()

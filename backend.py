import pandas as pd
import numpy as np
import requests
import os
import streamlit as st

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
MINERAL_CSV = os.path.join(DATA_DIR, 'mineral_data.csv')

# --- DATA FETCHING FUNCTIONS ---

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_world_bank_indicator(indicator_code, date_range="2021:2023"):
    """
    Fetch raw World Bank indicator data for countries.
    Uses free public World Bank API without requiring an API key.
    """
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator_code}?format=json&per_page=400&date={date_range}"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            json_data = response.json()
            if len(json_data) > 1 and json_data[1]:
                # Extract valid records (non-null value and 3-letter ISO code)
                data_dict = {}
                for record in json_data[1]:
                    iso3 = record.get('countryiso3code')
                    val = record.get('value')
                    if iso3 and len(iso3) == 3 and val is not None:
                        # Keep the latest available value per country
                        if iso3 not in data_dict:
                            data_dict[iso3] = val
                return data_dict
    except Exception as e:
        st.warning(f"Note: Unable to reach World Bank API ({indicator_code}). Using cached fallback indicators.")
    return {}

@st.cache_data(ttl=3600, show_spinner=False)
def get_world_bank_data():
    """
    Consolidates World Bank Indicators:
    - Political Stability & Absence of Violence (PV.EST)
    - Inflation Rate % (FP.CPI.TOTL.ZG)
    - Rule of Law (RL.EST)
    - Trade % of GDP (NE.TRD.GNFS.ZS)
    """
    pv_dict = fetch_world_bank_indicator("PV.EST")          # Pol Stability (-2.5 to 2.5)
    cpi_dict = fetch_world_bank_indicator("FP.CPI.TOTL.ZG")   # Inflation %
    rl_dict = fetch_world_bank_indicator("RL.EST")          # Rule of Law (-2.5 to 2.5)
    trd_dict = fetch_world_bank_indicator("NE.TRD.GNFS.ZS")   # Trade openness %

    # Default baseline scores for countries if API response is missing specific records
    all_iso = set(list(pv_dict.keys()) + list(cpi_dict.keys()) + list(rl_dict.keys()) + list(trd_dict.keys()))
    
    wb_records = []
    for iso in all_iso:
        wb_records.append({
            'iso3': iso,
            'pol_stability_raw': pv_dict.get(iso, 0.0),
            'inflation_raw': cpi_dict.get(iso, 4.0),
            'rule_of_law_raw': rl_dict.get(iso, 0.0),
            'trade_openness_raw': trd_dict.get(iso, 50.0)
        })
    
    if not wb_records:
        return pd.DataFrame(columns=['iso3', 'pol_stability_raw', 'inflation_raw', 'rule_of_law_raw', 'trade_openness_raw'])
        
    return pd.DataFrame(wb_records)

def load_mineral_data():
    """Load USGS Mineral Commodity Summaries dataset."""
    if os.path.exists(MINERAL_CSV):
        return pd.read_csv(MINERAL_CSV)
    else:
        st.error("Error: mineral_data.csv file missing.")
        return pd.DataFrame()

# --- RISK CALCULATION ENGINE ---

def calculate_supply_risk(material_name):
    """
    Calculates 0-100 Supply Risk Score for each country producing the specified material.
    0 = Lowest Risk (Safest), 100 = Highest Risk.
    
    Risk Factors & Weights:
    - Supply Availability Risk : 25%
    - Political Risk           : 20%
    - Economic Risk            : 15%
    - Trade Risk               : 15%
    - Logistics Risk           : 15%
    - Cost Risk                : 10%
    """
    df_minerals = load_mineral_data()
    if df_minerals.empty:
        return pd.DataFrame()

    # Filter for selected material
    df_mat = df_minerals[df_minerals['material'].str.lower() == material_name.lower()].copy()
    if df_mat.empty:
        return pd.DataFrame()

    # Fetch World Bank macroeconomic indicators
    df_wb = get_world_bank_data()
    
    # Merge mineral data with World Bank data
    df = pd.merge(df_mat, df_wb, on='iso3', how='left')

    # Fill missing WB indicators with safe default medians if needed
    df['pol_stability_raw'] = df['pol_stability_raw'].fillna(0.0)
    df['inflation_raw'] = df['inflation_raw'].fillna(4.0)
    df['rule_of_law_raw'] = df['rule_of_law_raw'].fillna(0.0)
    df['trade_openness_raw'] = df['trade_openness_raw'].fillna(50.0)

    # --- FACTOR 1: SUPPLY AVAILABILITY RISK (25%) ---
    # Higher production & reserves = Lower Supply Risk
    max_prod = df['production_mt'].max() if df['production_mt'].max() > 0 else 1
    max_res = df['reserves_mt'].max() if df['reserves_mt'].max() > 0 else 1
    
    # Supply capacity index (combined production + reserve share)
    supply_share = (df['production_mt'] / max_prod) * 0.7 + (df['reserves_mt'] / max_res) * 0.3
    df['supply_risk'] = (1.0 - supply_share) * 100.0

    # --- FACTOR 2: POLITICAL RISK (20%) ---
    # World Bank PV.EST ranges -2.5 (unstable) to +2.5 (stable)
    # Convert to 0-100 risk score (higher stability = lower risk)
    df['political_risk'] = np.clip((2.5 - df['pol_stability_raw']) / 5.0 * 100.0, 0, 100)

    # --- FACTOR 3: ECONOMIC RISK (15%) ---
    # Based on inflation stability (deviation from benchmark 2.5% inflation)
    inflation_dev = np.abs(df['inflation_raw'] - 2.5)
    df['economic_risk'] = np.clip(inflation_dev * 5.0 + 10.0, 10, 100)

    # --- FACTOR 4: TRADE RISK (15%) ---
    # Based on World Bank Rule of Law (RL.EST -2.5 to +2.5) & Trade Openness
    rule_of_law_risk = (2.5 - df['rule_of_law_raw']) / 5.0 * 100.0
    trade_barrier_risk = np.clip(100.0 - df['trade_openness_raw'], 10, 90)
    df['trade_risk'] = np.clip(rule_of_law_risk * 0.7 + trade_barrier_risk * 0.3, 0, 100)

    # --- FACTOR 5: LOGISTICS RISK (15%) ---
    # Regional baseline logistics accessibility score derived from governance and trade openess
    df['logistics_risk'] = np.clip(df['trade_risk'] * 0.5 + df['political_risk'] * 0.5, 5, 95)

    # --- FACTOR 6: COST RISK (10%) ---
    # Based on estimated production cost index
    df['cost_risk'] = np.clip(df['est_cost_index'], 0, 100)

    # --- OVERALL WEIGHTED SUPPLY RISK SCORE ---
    df['overall_risk_score'] = (
        df['supply_risk'] * 0.25 +
        df['political_risk'] * 0.20 +
        df['economic_risk'] * 0.15 +
        df['trade_risk'] * 0.15 +
        df['logistics_risk'] * 0.15 +
        df['cost_risk'] * 0.10
    )

    # Round scores cleanly
    for col in ['supply_risk', 'political_risk', 'economic_risk', 'trade_risk', 'logistics_risk', 'cost_risk', 'overall_risk_score']:
        df[col] = df[col].round(1)

    # Map Risk Levels
    def get_risk_level(score):
        if score <= 25:
            return "Very Low"
        elif score <= 40:
            return "Low"
        elif score <= 60:
            return "Medium"
        elif score <= 75:
            return "High"
        else:
            return "Very High"

    df['risk_level'] = df['overall_risk_score'].apply(get_risk_level)

    # Sort ascending by overall risk score (safest first)
    df = df.sort_values(by='overall_risk_score', ascending=True).reset_index(drop=True)
    df['rank'] = df.index + 1

    return df

def generate_country_recommendation(row):
    """
    Generates a concise, data-grounded rationale for ABC Electronics.
    Does NOT invent fake facts — uses actual calculated score metrics.
    """
    country = row['country_name']
    mat = row['material']
    score = row['overall_risk_score']
    level = row['risk_level']

    # Identify strongest features (lowest risk factors) and key risk drivers (highest risk factors)
    factors = {
        'Supply Availability': row['supply_risk'],
        'Political Stability': row['political_risk'],
        'Economic Stability': row['economic_risk'],
        'Trade Framework': row['trade_risk'],
        'Logistics Access': row['logistics_risk'],
        'Cost Efficiency': row['cost_risk']
    }

    sorted_factors = sorted(factors.items(), key=lambda x: x[1])
    strengths = [f"{k} (Risk Score: {v:.0f})" for k, v in sorted_factors[:2]]
    risks = [f"{k} (Risk Score: {v:.0f})" for k, v in sorted_factors[-2:] if v > 35]

    summary = f"**{country}** is evaluated as a **{level} Risk** ({score}/100) sourcing option for **{mat}** based on live World Bank macroeconomic data and USGS mineral reserves."
    
    return {
        'summary': summary,
        'strengths': strengths,
        'risks': risks if risks else ["No major high-risk indicators identified."]
    }

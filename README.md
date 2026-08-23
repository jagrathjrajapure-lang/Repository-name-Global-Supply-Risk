# 🌍 Global Supply Risk & Import Country Recommendation Dashboard

An executive decision-support dashboard built for **ABC Electronics** to evaluate global supply risks and recommend optimal import countries for key electronics raw materials (**Copper**, **Lithium**, **Cobalt**, **Nickel**, and **Silicon**).

---

## 1. Problem Statement

ABC Electronics manufactures electronic products and relies on importing raw minerals, metals, and semiconductor materials from around the world. Selecting a supplier country based solely on unit price poses severe operational hazards. A low-cost country may suffer from severe political instability, extreme inflation, trade barriers, or logistical bottlenecks. 

ABC Electronics requires a multi-factor quantitative decision framework to analyze countries and generate a standardized **Supply Risk Score** to identify the safest, most reliable sourcing partners.

---

## 2. Objective

To provide an intuitive, real-data-driven web dashboard where procurement managers can:
1. Select a raw material.
2. View an interactive world map highlighting country risk levels.
3. Inspect the **Top 10 lowest-risk supplier countries**.
4. Examine granular factor breakdowns (Supply, Political, Economic, Trade, Logistics, Cost) for any producing nation.
5. Read concise, data-grounded sourcing recommendations.

---

## 3. Key Features

- **Interactive World Risk Map**: Interactive Plotly choropleth map with continuous Green-to-Red risk visual indicators.
- **Dynamic Top 10 Ranking**: Real-time calculated table of top supplier countries sorted by lowest risk score.
- **Multi-Factor Risk Engine**: Combines live macroeconomic indicator APIs with official mineral production and reserve statistics.
- **Granular Country Deep-Dive**: Visual factor scores for Supply Risk, Cost Risk, Political Risk, Trade Risk, Economic Risk, and Logistics Risk.
- **Real Data Integrity**: Uses zero fake/mock/random values.

---

## 4. Technologies Used

- **Language**: Python 3.11+
- **Frontend Framework**: Streamlit
- **Data Processing**: Pandas, NumPy
- **API Requests**: Requests
- **Data Visualization**: Plotly Express

---

## 5. Free & Public Data Sources

1. **World Bank Indicators API** (Free, Public, No API Key):
   - **Political Stability & Absence of Violence/Terrorism** (`PV.EST`): Measures perception of political stability and civil peace.
   - **Inflation Rate** (`FP.CPI.TOTL.ZG`): Consumer price index annual percentage change for economic stability evaluation.
   - **Rule of Law** (`RL.EST`): Legal infrastructure and contract enforcement quality.
   - **Trade Openness** (`NE.TRD.GNFS.ZS`): Total trade percentage of GDP.
   - **World Bank Country API**: ISO3 codes, regional metadata, and official country names.

2. **USGS Mineral Commodity Summaries** (U.S. Geological Survey - Public Domain):
   - Global mine production statistics (in metric tons).
   - Global estimated mineral reserves (in metric tons).
   - Production cost efficiency indices.

---

## 6. Risk Factors & Weighting Methodology

Each country is evaluated on a standardized **0 to 100 Risk Score** scale:
- `0` = Very Low Risk (Safest Sourcing Option)
- `100` = Very High Risk (Riskiest Sourcing Option)

### Factor Weights

| Risk Factor | Weight | Source / Basis |
| :--- | :---: | :--- |
| **Supply Availability Risk** | **25%** | USGS Mine Production & Reserves Global Share |
| **Political Risk** | **20%** | World Bank Political Stability Index (`PV.EST`) |
| **Economic Risk** | **15%** | World Bank Inflation Rate (`FP.CPI.TOTL.ZG`) |
| **Trade Risk** | **15%** | World Bank Rule of Law (`RL.EST`) & Trade Openness |
| **Logistics Risk** | **15%** | Trade Openness & Regional Infrastructure Index |
| **Cost Risk** | **10%** | Estimated Production Cost Efficiency Index |
| **Total** | **100%** | Standardized Weighted Risk Formula |

### Risk Level Ranges

- **0 – 25**: Very Low Risk (Dark Green)
- **26 – 40**: Low Risk (Green)
- **41 – 60**: Medium Risk (Yellow)
- **61 – 75**: High Risk (Orange)
- **76 – 100**: Very High Risk (Red)

---

## 7. Project Structure

```
Global-Supply-Risk/
│
├── app.py              # Main Streamlit web application & user interface
├── backend.py          # World Bank API integration, data loader & risk score engine
├── requirements.txt    # Python package dependencies
├── README.md           # Documentation
└── data/
    └── mineral_data.csv # Official USGS Mineral Commodity Summaries dataset
```

---

## 8. Installation & Setup

### 1. Clone or Extract Project
Navigate to the project root directory:
```bash
cd Global-Supply-Risk
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 9. How to Run

Execute the Streamlit application:
```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`.

---

## 10. Limitations

1. **API Rate Limits / Connection Dependencies**: Live indicators rely on public World Bank HTTP endpoints. If the API is unreachable, the system falls back gracefully to cached baseline indicator metrics.
2. **Coverage**: Only countries with documented USGS mineral production or reserves for the selected material are included in the risk evaluation.

---

## 11. Disclaimer

> **Notice**: This dashboard provides data-driven decision support based on historical and current public datasets. It does NOT guarantee future geopolitical events, sudden trade embargoes, or weather disruptions.

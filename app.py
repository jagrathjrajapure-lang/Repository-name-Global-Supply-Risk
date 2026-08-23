import streamlit as st
import pandas as pd
import plotly.express as px
import backend

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Global Supply Risk Dashboard | ABC Electronics",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CUSTOM CSS FOR HIGH CONTRAST & VISIBILITY ---
st.markdown("""
    <style>
    /* Force App Light Background & Core Dark Text */
    html, body, [data-testid="stAppViewContainer"], .stApp {
        background-color: #ffffff !important;
        color: #1f2937 !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    
    /* Global Typography Reset to Dark Text */
    p, span, label, li, div, h1, h2, h3, h4, h5, h6, .stMarkdown {
        color: #1f2937 !important;
    }

    /* Main Header Card */
    .header-card {
        background-color: #f8fafc;
        padding: 24px 32px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        margin-bottom: 24px;
        border-left: 6px solid #1d4ed8;
        border-top: 1px solid #e2e8f0;
        border-right: 1px solid #e2e8f0;
        border-bottom: 1px solid #e2e8f0;
    }
    .header-title {
        font-size: 28px;
        font-weight: 800;
        color: #1f2937 !important;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .header-subtitle {
        font-size: 16px;
        color: #1d4ed8 !important;
        margin-top: 4px;
        font-weight: 600;
    }
    .company-badge {
        display: inline-block;
        background-color: #e0e7ff;
        color: #1e40af !important;
        font-weight: 700;
        font-size: 13px;
        padding: 6px 14px;
        border-radius: 20px;
        margin-top: 10px;
    }

    /* Section Headings Override */
    .section-title {
        font-size: 20px;
        font-weight: 800;
        color: #111827 !important;
        margin-top: 16px;
        margin-bottom: 12px;
    }

    /* Form Labels & Dropdowns */
    [data-testid="stWidgetLabel"] label, [data-testid="stWidgetLabel"] p {
        color: #374151 !important;
        font-weight: 700 !important;
        font-size: 15px !important;
    }

    div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #111827 !important;
        border: 1px solid #d1d5db !important;
        border-radius: 8px !important;
    }

    div[data-baseweb="select"] * {
        color: #111827 !important;
    }

    /* Metric Cards */
    .metric-box {
        background-color: #f3f4f6;
        padding: 14px;
        border-radius: 8px;
        text-align: center;
        border: 1px solid #e5e7eb;
    }
    .metric-val {
        font-size: 22px;
        font-weight: 800;
        color: #111827 !important;
    }
    .metric-lbl {
        font-size: 12px;
        color: #374151 !important;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Table & Dataframe High Contrast */
    [data-testid="stDataFrame"] {
        background-color: #ffffff !important;
        border: 1px solid #e5e7eb !important;
        border-radius: 8px !important;
    }

    [data-testid="stDataFrame"] * {
        color: #111827 !important;
    }

    /* Custom Recommendation Card */
    .recommendation-card {
        background-color: #f8fafc;
        padding: 20px 24px;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
        border-left: 5px solid #1d4ed8;
        margin-top: 12px;
    }
    .recommendation-card p, .recommendation-card li {
        color: #1f2937 !important;
        font-size: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# --- HEADER SECTION ---
st.markdown("""
    <div class="header-card">
        <h1 class="header-title">🌍 GLOBAL SUPPLY RISK</h1>
        <div class="header-subtitle">Import Country Recommendation Dashboard</div>
        <div class="company-badge">ABC Electronics Sourcing Decision Support System</div>
    </div>
""", unsafe_allow_html=True)

# --- MATERIAL SELECTOR ---
materials = ["Copper", "Lithium", "Cobalt", "Nickel", "Silicon"]
col_sel, _ = st.columns([1, 2])
with col_sel:
    selected_material = st.selectbox(
        "Select Material:",
        materials,
        index=0,
        help="Select a raw material to re-calculate risk scores across all producing countries."
    )

# --- FETCH DATA & CALCULATE SCORES ---
df_risk = backend.calculate_supply_risk(selected_material)

if df_risk.empty:
    st.error("Unable to retrieve or process data for the selected material. Please try again.")
else:
    # --- 1. WORLD MAP SECTION ---
    st.markdown('<div class="section-title">🌍 GLOBAL SUPPLIER RISK MAP</div>', unsafe_allow_html=True)
    
    # Red-to-Green Color Scale: Dark Green -> Green -> Yellow -> Orange -> Red -> Dark Red
    color_scale = [
        [0.0, "#1b5e20"],   # Dark Green (Very Low Risk)
        [0.25, "#4caf50"],  # Green (Low Risk)
        [0.50, "#ffeb3b"],  # Yellow (Medium Risk)
        [0.75, "#ff9800"],  # Orange (High Risk)
        [1.0, "#b71c1c"]    # Dark Red (Very High Risk)
    ]

    fig_map = px.choropleth(
        df_risk,
        locations="iso3",
        color="overall_risk_score",
        hover_name="country_name",
        hover_data={
            "iso3": False,
            "overall_risk_score": ":.1f",
            "risk_level": True,
            "supply_risk": ":.1f",
            "political_risk": ":.1f",
            "economic_risk": ":.1f",
            "trade_risk": ":.1f"
        },
        labels={
            "overall_risk_score": "Supply Risk Score",
            "risk_level": "Risk Level",
            "supply_risk": "Supply Risk",
            "political_risk": "Political Risk",
            "economic_risk": "Economic Risk",
            "trade_risk": "Trade Risk"
        },
        color_continuous_scale=color_scale,
        range_color=(0, 100)
    )

    fig_map.update_geos(
        showframe=False,
        showcoastlines=True,
        coastlinecolor="#94a3b8",
        projection_type="natural earth",
        bgcolor="#ffffff"
    )

    fig_map.update_layout(
        title=dict(
            text=f"Country Risk Scores for {selected_material} (0 = Safest, 100 = Riskiest)",
            font=dict(color="#111827", size=16, family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif")
        ),
        margin={"r":0, "t":40, "l":0, "b":0},
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        height=480,
        font=dict(color="#111827", family="-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif"),
        coloraxis_colorbar=dict(
            title=dict(text="Risk Score", font=dict(color="#111827", size=13, family="sans-serif")),
            ticks="outside",
            tickfont=dict(color="#111827", size=12),
            tickvals=[10, 30, 50, 70, 90],
            ticktext=["Very Low (0-20)", "Low (21-40)", "Medium (41-60)", "High (61-80)", "Very High (81-100)"]
        )
    )

    st.plotly_chart(fig_map, use_container_width=True)

    st.markdown("---")

    # --- 2. TOP 10 LOWEST-RISK COUNTRIES ---
    st.markdown(f'<div class="section-title">🏆 TOP 10 LOWEST-RISK COUNTRIES FOR {selected_material.upper()}</div>', unsafe_allow_html=True)
    
    top_10 = df_risk.head(10)[['rank', 'country_name', 'overall_risk_score', 'risk_level']].copy()
    top_10.columns = ['Rank', 'Country', 'Risk Score', 'Risk Level']

    # Custom High Contrast Table Display
    st.dataframe(
        top_10,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Rank": st.column_config.NumberColumn("Rank", format="%d"),
            "Country": st.column_config.TextColumn("Country"),
            "Risk Score": st.column_config.NumberColumn("Risk Score (0-100)", format="%.1f"),
            "Risk Level": st.column_config.TextColumn("Risk Level")
        }
    )

    st.markdown("---")

    # --- 3. COUNTRY DETAILS & RECOMMENDATION ---
    st.markdown('<div class="section-title">🔎 COUNTRY DETAILS</div>', unsafe_allow_html=True)
    
    country_list = df_risk['country_name'].tolist()
    col_c_sel, _ = st.columns([1, 2])
    with col_c_sel:
        selected_country = st.selectbox("Select Country:", country_list, index=0)

    # Retrieve selected country data row
    country_row = df_risk[df_risk['country_name'] == selected_country].iloc[0]

    st.markdown(f"<h3 style='color:#111827 !important; font-weight:800;'>{country_row['country_name'].upper()}</h3>", unsafe_allow_html=True)
    
    # Overview Score & Metrics
    c_score = country_row['overall_risk_score']
    c_level = country_row['risk_level']
    
    col1, col2, col3, col4, col5, col6, col7 = st.columns(7)
    with col1:
        st.markdown(f"<div class='metric-box'><div class='metric-val'>{c_score:.1f}</div><div class='metric-lbl'>Overall Risk</div></div>", unsafe_allow_html=True)
    with col2:
        st.markdown(f"<div class='metric-box'><div class='metric-val'>{country_row['supply_risk']:.1f}</div><div class='metric-lbl'>Supply Risk</div></div>", unsafe_allow_html=True)
    with col3:
        st.markdown(f"<div class='metric-box'><div class='metric-val'>{country_row['cost_risk']:.1f}</div><div class='metric-lbl'>Cost Risk</div></div>", unsafe_allow_html=True)
    with col4:
        st.markdown(f"<div class='metric-box'><div class='metric-val'>{country_row['political_risk']:.1f}</div><div class='metric-lbl'>Political Risk</div></div>", unsafe_allow_html=True)
    with col5:
        st.markdown(f"<div class='metric-box'><div class='metric-val'>{country_row['trade_risk']:.1f}</div><div class='metric-lbl'>Trade Risk</div></div>", unsafe_allow_html=True)
    with col6:
        st.markdown(f"<div class='metric-box'><div class='metric-val'>{country_row['economic_risk']:.1f}</div><div class='metric-lbl'>Economic Risk</div></div>", unsafe_allow_html=True)
    with col7:
        st.markdown(f"<div class='metric-box'><div class='metric-val'>{country_row['logistics_risk']:.1f}</div><div class='metric-lbl'>Logistics Risk</div></div>", unsafe_allow_html=True)

    st.write("")
    st.markdown(f"<p style='color:#111827 !important; font-size:16px; font-weight:700;'>Overall Risk Level: <span style='color:#1d4ed8;'>{c_level.upper()}</span></p>", unsafe_allow_html=True)

    # Recommendation Box
    st.markdown('<div class="section-title">💡 SOURCING RECOMMENDATION</div>', unsafe_allow_html=True)
    rec = backend.generate_country_recommendation(country_row)
    
    st.markdown(f"<div class='recommendation-card'><p>{rec['summary']}</p></div>", unsafe_allow_html=True)
    
    st.write("")
    rec_col1, rec_col2 = st.columns(2)
    with rec_col1:
        st.markdown("<p style='color:#111827 !important; font-weight:800; font-size:15px;'>Strengths:</p>", unsafe_allow_html=True)
        for s in rec['strengths']:
            st.markdown(f"<p style='color:#1f2937 !important;'>- ✅ {s}</p>", unsafe_allow_html=True)
            
    with rec_col2:
        st.markdown("<p style='color:#111827 !important; font-weight:800; font-size:15px;'>Risks / Factors to Monitor:</p>", unsafe_allow_html=True)
        for r in rec['risks']:
            st.markdown(f"<p style='color:#1f2937 !important;'>- ⚠️ {r}</p>", unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("<div style='text-align: center; color: #475569 !important; font-size: 13px; font-weight: 500;'>© ABC Electronics Global Supply Risk Management System | Powered by World Bank API & USGS Mineral Commodity Summaries</div>", unsafe_allow_html=True)

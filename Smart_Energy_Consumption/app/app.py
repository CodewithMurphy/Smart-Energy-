import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ------------------------
# 1. Page Config
# ------------------------
st.set_page_config(
    page_title="Energy Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

plt.style.use("seaborn-v0_8-whitegrid")
  # beautiful, clean charts
# =========================
# GLOBAL STYLES
# =========================
st.markdown("""
<style>
.block-container {
    padding-top: 1.2rem;
}

.title {
    text-align: center;
    font-size: 38px;
    font-weight: 700;
    color: #6D41CE;
}

.risk-badge {
    text-align: center;
    font-size: 18px;
    font-weight: 600;
    padding: 10px;
    border-radius: 8px;
    margin-bottom: 20px;
}

.stat-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 16px;
    margin-bottom: 25px;
}

.stat-card {
    background: white;
    border-radius: 14px;
    padding: 18px 20px;
    text-align: center;
    box-shadow: 0 6px 18px rgba(0,0,0,0.08);
    height:150px;
}

 h4 {
    font-size: 14px;
    color: #333;
}
 
h2 {
    font-size: 22px;
    margin: 0;
}

.custom-table table {
    width: 100%;
    border-collapse: collapse;
}

.custom-table th {
    background-color: #6D41CE;
    color: white;
    padding: 8px;
}

.custom-table td {
    padding: 6px;
    text-align: center;
    border-bottom: 1px solid #ddd;
}

.sidebar-box {
    background: #f4f2fb;
    padding: 15px;
    border-radius: 12px;
    margin-bottom: 15px;
}
</style>
""", unsafe_allow_html=True)


# ------------------------
# 2. Load Data
# ------------------------
clean_data = pd.read_csv("../data/clean_energy_hourly.csv")
forecast_data = pd.read_csv("../data/forecast_energy.csv")
risk_table = pd.read_csv("../data/forecast_risk_table.csv")

# ------------------------
# 3. Sidebar
# ------------------------
st.sidebar.title("Energy Dashboard")
st.sidebar.markdown("Select the options below to explore your energy usage.")
hour_start, hour_end = st.sidebar.slider(
    "Select hour range (zoom charts):",
    min_value=int(clean_data["Hours"].min()),
    max_value=int(clean_data["Hours"].max()),
    value=(0, 168),
    step=1
)

show_histogram = st.sidebar.checkbox("Show Forecast Histogram", value=True)
show_daily_avg = st.sidebar.checkbox("Show Daily Average", value=True)

# ------------------------
# 4. Household-Friendly Terms
# ------------------------
high_risk_hours = risk_table[risk_table["high_risk"] == True]
overall_risk = "HIGH BILL RISK" if not high_risk_hours.empty else "NORMAL"
risk_color = "red" if overall_risk == "HIGH BILL RISK" else "lightgreen"

# ------------------------
# 5. Top Section: Risk + Key Cards
# ------------------------
st.markdown(
    f"<h1 style='text-align:left; font-size:44px; color:{risk_color}'>{overall_risk}</h1>",
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"<div style='text-align:center; font-size:24px;' class='stat-card'>Total Energy (Past Year)<br><h2>{np.sum(clean_data['Energy(kwh)']):.2f} kWh</h2></b></div>", unsafe_allow_html=True)
with col2:
    st.markdown(f"<div style='text-align:center; font-size:24px;' class='stat-card'>Forecast (Next 30 Days)<h2>{np.sum(forecast_data['energy(kwh)']):.2f} kWh</h2></div>", unsafe_allow_html=True)
with col3:
    st.markdown(f"<div style='text-align:center; font-size:24px;' class='stat-card'>Average Hourly Usage<h2>{np.mean(clean_data['Energy(kwh)']):.3f} kWh/hr</h2></div>", unsafe_allow_html=True)

st.markdown("---")

# ------------------------
# 6. Past Energy Usage Chart
# ------------------------
st.subheader("Past Hourly Energy Usage")
fig1, ax1 = plt.subplots(figsize=(12,4))
ax1.plot(clean_data["Hours"], clean_data["Energy(kwh)"], color='blue', linewidth=2, label="Past Usage")
ax1.set_xlim(hour_start, hour_end)
ax1.set_xlabel("Hour")
ax1.set_ylabel("Energy (kWh)")
ax1.legend()
st.pyplot(fig1)

# ------------------------
# 7. Forecast + High Consumption Hours
# ------------------------
st.subheader("Forecasted Energy (Next 30 Days) & High Usage Hours")
fig2, ax2 = plt.subplots(figsize=(12,4))
ax2.plot(forecast_data["hour"], forecast_data["energy(kwh)"], color='orange', linewidth=2, label="Forecast")
if not high_risk_hours.empty:
    ax2.fill_between(
        forecast_data["hour"], 
        forecast_data["energy_kWh"], 
        where=risk_table["high_risk"].values, 
        color='red', alpha=0.3, label="High Usage"
    )
ax2.set_xlim(hour_start, hour_end)
ax2.set_xlabel("Hour")
ax2.set_ylabel("Energy (kWh)")
ax2.legend()
st.pyplot(fig2)

# ------------------------
# 8. Daily Average Bar Chart
# ------------------------
if show_daily_avg:
    st.subheader("Average Daily Forecasted Energy")
    forecast_data["day"] = forecast_data["hour"] // 24 + 1
    daily_avg = forecast_data.groupby("day")["energy(kwh)"].mean()
    fig3, ax3 = plt.subplots(figsize=(12,4))
    ax3.bar(daily_avg.index, daily_avg.values, color='purple', alpha=0.7)
    ax3.set_xlabel("Day")
    ax3.set_ylabel("Average Energy (kWh/hr)")
    st.pyplot(fig3)

# ------------------------
# 9. Forecast Histogram
# ------------------------
if show_histogram:
    st.subheader("Forecasted Energy Distribution")
    fig4, ax4 = plt.subplots(figsize=(12,4))
    ax4.hist(forecast_data["energy(kwh)"], bins=20, color='crimson', edgecolor='black', alpha=0.7)
    ax4.set_xlabel("Energy (kWh/hr)")
    ax4.set_ylabel("Frequency")
    st.pyplot(fig4)

# ------------------------
# 10. High Usage Table
# ------------------------
st.subheader("Hours with High Energy Usage (Next 30 Days)")
if high_risk_hours.empty:
    st.markdown("<div style='color:green; font-size:22px;'>No high usage hours predicted. All safe!</div>", unsafe_allow_html=True)
else:
    table_html = "<table class='table table-striped table-bordered table-hover'><thead><tr><th>Hour</th><th>Forecast (kWh)</th></tr></thead><tbody>"
    for _, row in high_risk_hours.iterrows():
        table_html += f"<tr><td>{int(row['hour'])}</td><td style='color:red'>{row['forecast(kwh)']:.3f}</td></tr>"
    table_html += "</tbody></table>"
    st.markdown(table_html, unsafe_allow_html=True)
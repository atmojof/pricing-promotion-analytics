import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
import sys

sys.path.append(os.path.dirname(__file__))

from utils.analytics_engine import (
    generate_transaction_data,
    estimate_price_elasticity,
    evaluate_promotion_uplift,
    simulate_pricing_scenario
)
from utils.styles import apply_styles

# Page setup
st.set_page_config(
    page_title="OptiPrice | Pricing & Promotion Analytics",
    page_icon="🏷️",
    layout="wide"
)

# Apply styling system
apply_styles()

# Load and cache transaction data
@st.cache_data
def load_data():
    return generate_transaction_data(n_days=180)

df = load_data()

# Pre-calculate elasticity and uplift metrics
elasticity_info = estimate_price_elasticity(df)
uplifts = evaluate_promotion_uplift(df)

# Header UI
st.markdown("""
<div style="display: flex; align-items: center; gap: 16px; margin-bottom: 24px;">
    <div style="background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%); width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 24px;">🏷️</div>
    <div>
        <h1 style="margin: 0; font-size: 1.875rem;">OptiPrice</h1>
        <p style="margin: 0; color: #9CA3AF; font-size: 0.875rem;">Retail Pricing Elasticity & Promotion Uplift Optimizer</p>
    </div>
</div>
""", unsafe_allow_html=True)

# Top Summary KPI Cards
kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Price Elasticity (PED)</div>
        <div class="metric-value">{elasticity_info['elasticity']:.2f}</div>
        <div class="metric-subtitle" style="color: #EF4444;">Highly Elastic</div>
    </div>
    """, unsafe_allow_html=True)

with kpi2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Cross Elasticity</div>
        <div class="metric-value">+{elasticity_info['cross_elasticity']:.2f}</div>
        <div class="metric-subtitle" style="color: #10B981;">Competitor Sensitive</div>
    </div>
    """, unsafe_allow_html=True)

with kpi3:
    bogo_lift = uplifts['BOGO']['lift_percent']
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">BOGO Volume Uplift</div>
        <div class="metric-value">+{bogo_lift:.1f}%</div>
        <div class="metric-subtitle" style="color: #10B981;">Significant Lift</div>
    </div>
    """, unsafe_allow_html=True)

with kpi4:
    pct15_lift = uplifts['15% Off']['lift_percent']
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">15% Off Volume Uplift</div>
        <div class="metric-value">+{pct15_lift:.1f}%</div>
        <div class="metric-subtitle" style="color: #10B981;">Moderate Lift</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Dashboard Sections using Tabs
tab1, tab2, tab3 = st.tabs(["📈 Sales & Pricing History", "🔬 Elasticity & Promo Uplift", "💰 Pricing Scenario Simulator"])

with tab1:
    st.subheader("Historical Sales Volume, Price, and Competitor Trends")
    
    # Dual-axis chart with Plotly
    fig_sales = go.Figure()
    
    fig_sales.add_trace(go.Scatter(
        x=df['date'], y=df['quantity'],
        name="Units Sold", mode="lines",
        line=dict(color="#6366F1", width=2)
    ))
    
    fig_sales.add_trace(go.Scatter(
        x=df['date'], y=df['price'],
        name="Our Base Price ($)", mode="lines",
        line=dict(color="#10B981", width=2, dash="dash"),
        yaxis="y2"
    ))
    
    fig_sales.add_trace(go.Scatter(
        x=df['date'], y=df['competitor_price'],
        name="Competitor Price ($)", mode="lines",
        line=dict(color="#F59E0B", width=1.5, dash="dot"),
        yaxis="y2"
    ))
    
    # Configure axes
    fig_sales.update_layout(
        template="plotly_dark",
        paper_bgcolor="#090D16",
        plot_bgcolor="#090D16",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        yaxis=dict(title="Units Sold"),
        yaxis2=dict(title="Price ($)", overlaying="y", side="right"),
        margin=dict(l=40, r=40, t=40, b=40)
    )
    
    st.plotly_chart(fig_sales, use_container_width=True)

with tab2:
    col_left, col_right = st.columns([1, 1])
    
    with col_left:
        st.subheader("Demystifying Price Elasticity of Demand (PED)")
        st.markdown("""
        Price Elasticity of Demand measures how sensitive customer demand is to changes in unit pricing.
        - **Inelastic (>-1)**: Price changes have minimal impact on demand.
        - **Elastic (<-1)**: Price increases lead to substantial drops in demand (and vice-versa).
        
        Our log-log regression model estimates **Eco Organic Coffee** has an elasticity value of **`{:.2f}`**. 
        This means a **10% increase in price** is expected to result in a **{:.1f}% drop in sales volume**.
        """.format(elasticity_info['elasticity'], abs(elasticity_info['elasticity'] * 10)))
        
        # Plot Demand Curve
        prices_sim = np.linspace(5.0, 15.0, 50)
        baseline_qty = df[df['promo_type'] == 'None']['quantity'].mean()
        baseline_price = df[df['promo_type'] == 'None']['price'].mean()
        
        qtys_sim = baseline_qty * ((prices_sim / baseline_price) ** elasticity_info['elasticity'])
        
        fig_demand = px.line(
            x=prices_sim, y=qtys_sim,
            labels={'x': 'Price ($)', 'y': 'Expected Sales (Units)'},
            title="Estimated Demand Curve (Base Scenario)",
            color_discrete_sequence=["#10B981"]
        )
        fig_demand.update_traces(line=dict(width=3))
        fig_demand.update_layout(template="plotly_dark", paper_bgcolor="#090D16", plot_bgcolor="#090D16")
        st.plotly_chart(fig_demand, use_container_width=True)

    with col_right:
        st.subheader("Promotion Uplift Performance")
        st.markdown("Comparison of average daily metrics during promotional periods against the baseline (no promotions).")
        
        # Build comparison dataframe
        uplift_rows = []
        for p_type, m in uplifts.items():
            uplift_rows.append({
                'Promo Type': p_type,
                'Avg Qty (Units)': f"{m['avg_qty_promo']:.1f}",
                'Volume Uplift': f"+{m['lift_percent']:.1f}%",
                'Avg Profit/Day': f"${m['avg_profit']:.2f}",
                'Daily Profit Lift': f"${m['profit_uplift']:.2f}",
                'Significant': '✅ Yes' if m['is_significant'] else '❌ No'
            })
            
        st.table(pd.DataFrame(uplift_rows))
        
        # Bar chart comparing daily profit
        fig_profit_bar = px.bar(
            x=['Baseline (None)', '15% Off', 'BOGO'],
            y=[df[df['promo_type'] == 'None']['profit'].mean(), uplifts['15% Off']['avg_profit'], uplifts['BOGO']['avg_profit']],
            labels={'x': 'Promotion Campaign', 'y': 'Average Profit per Day ($)'},
            title="Profitability Impact by Campaign Type",
            color_discrete_sequence=["#4F46E5"]
        )
        fig_profit_bar.update_layout(template="plotly_dark", paper_bgcolor="#090D16", plot_bgcolor="#090D16")
        st.plotly_chart(fig_profit_bar, use_container_width=True)

with tab3:
    st.subheader("Price & Profit Simulator")
    
    col_sim_left, col_sim_right = st.columns([1, 2])
    
    with col_sim_left:
        st.markdown("### 🎛️ Simulation Parameters")
        
        base_cost = st.slider("Product Unit Cost (COGS) ($)", 2.0, 8.0, 4.0, step=0.5)
        proposed_price = st.slider("Proposed Retail Price ($)", 5.0, 20.0, 10.0, step=0.1)
        sim_promo = st.selectbox("Simulated Promotion", ["None", "15% Off", "BOGO"])
        
        # Run simulator
        sim_res = simulate_pricing_scenario(proposed_price, sim_promo, base_cost, df, elasticity_info)
        
        st.write("---")
        st.markdown("### 📊 Simulation Results")
        
        st.metric("Simulated Sales Volume", f"{sim_res['simulated_quantity']:,} units")
        st.metric("Simulated Revenue", f"${sim_res['simulated_revenue']:,.2f}")
        st.metric("Simulated Margin", f"{sim_res['margin_percent']:.1f}%")
        
        # Optimal Price
        st.markdown(f"""
        <div style="background-color: #1E293B; border-left: 6px solid #10B981; border-radius: 8px; padding: 16px; margin-top: 16px;">
            <h4 style="margin: 0 0 4px 0; color: #9CA3AF; text-transform: uppercase; font-size: 0.7rem; font-weight: 600;">Optimal Price (No Promo)</h4>
            <div style="font-size: 1.5rem; font-weight: 700; color: #10B981;">${sim_res['optimal_price_no_promo']:.2f}</div>
            <p style="margin: 0; color: #9CA3AF; font-size: 0.75rem;">Derived from elasticity & marginal cost</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col_sim_right:
        st.subheader("Expected Profit Optimization Curve")
        st.caption("The curve below shows simulated gross profit at different price points under the selected parameters. The vertical dashed line shows your proposed price.")
        
        # Calculate profit curve
        prices_curve = np.linspace(base_cost + 0.5, 20.0, 50)
        profits_curve = []
        for p in prices_curve:
            res = simulate_pricing_scenario(p, sim_promo, base_cost, df, elasticity_info)
            profits_curve.append(res['simulated_profit'])
            
        fig_curve = go.Figure()
        
        # Profit curve
        fig_curve.add_trace(go.Scatter(
            x=prices_curve, y=profits_curve,
            name="Simulated Profit", mode="lines",
            line=dict(color="#6366F1", width=3)
        ))
        
        # Marker for proposed price
        fig_curve.add_trace(go.Scatter(
            x=[proposed_price], y=[sim_res['simulated_profit']],
            name="Proposed Price", mode="markers",
            marker=dict(color="#EF4444", size=12, symbol="circle")
        ))
        
        # Marker for optimal price
        opt_price = sim_res['optimal_price_no_promo']
        if opt_price <= 20.0:
            opt_res = simulate_pricing_scenario(opt_price, sim_promo, base_cost, df, elasticity_info)
            fig_curve.add_trace(go.Scatter(
                x=[opt_price], y=[opt_res['simulated_profit']],
                name="Theoretical Optimal Price", mode="markers",
                marker=dict(color="#10B981", size=12, symbol="star")
            ))
            
        fig_curve.update_layout(
            template="plotly_dark",
            paper_bgcolor="#090D16",
            plot_bgcolor="#090D16",
            xaxis=dict(title="Proposed Price ($)"),
            yaxis=dict(title="Simulated Gross Profit ($)"),
            margin=dict(l=40, r=40, t=40, b=40)
        )
        
        st.plotly_chart(fig_curve, use_container_width=True)

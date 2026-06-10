# OptiPrice: Pricing & Promotion Analytics

OptiPrice is an interactive Streamlit application designed to model retail price sensitivity, calculate promotion lift, and run real-time profit optimization simulations.

## 🌟 Key Features

1. **Price Elasticity of Demand (PED) Modeling**: Estimates how change in price alters unit demand using log-log linear OLS regression:
   $$\ln(\text{Quantity}) = \beta_0 + \beta_1 \ln(\text{Price}) + \text{controls}$$
   The calculated elasticity coefficient $\beta_1$ indicates the exact percentage change in quantity for a 1% price increase.
2. **Cross-Price Elasticity**: Models competitor pricing effects to evaluate how price changes by competitors affect product demand.
3. **Promotion Uplift Evaluator**: Automatically evaluates incremental volume uplift, daily revenue, and net profit improvements from historical promotion campaigns (e.g., BOGO, 15% Off) compared to base non-promotional days, validating them with statistical T-tests.
4. **Interactive Profit Simulator**: Dynamic sliders to adjust product unit cost (COGS), proposed price, and promotions. Plotly visualizations map the profit curve, identifying the theoretical optimal price:
   $$P^* = \text{Marginal Cost} \times \left( \frac{\epsilon}{\epsilon + 1} \right)$$

## 🛠️ Technology Stack
- **Dashboard Interface**: Streamlit
- **Causal Analytics & Modeling**: Statsmodels, SciPy, Pandas, NumPy
- **Visualizations**: Plotly Express, Plotly Graph Objects

## 📁 Repository Structure
```
pricing-promotion-analytics/
│
├── utils/
│   ├── analytics_engine.py # Synthetic data gen, OLS regression, & ROI
│   └── styles.py           # Premium indigo grow CSS layout stylesheet
│
├── app.py                  # Streamlit dashboard application
├── Dockerfile              # Containerization deployment configuration
├── requirements.txt        # Python package requirements
└── README.md               # Documentation (this file)
```

## 🚀 Setup and Launch

### Local Deployment
1. Install Python packages:
   ```bash
   pip install -r requirements.txt
   ```
2. Launch the Streamlit dashboard:
   ```bash
   streamlit run app.py
   ```

### Docker Deployment
1. Build the container image:
   ```bash
   docker build -t pricing-promotion-analytics .
   ```
2. Start the container:
   ```bash
   docker run -p 8501:8501 pricing-promotion-analytics
   ```
3. Open `http://localhost:8501` in your browser.

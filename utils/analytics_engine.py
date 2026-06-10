import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

def generate_transaction_data(n_days=180):
    """Generate realistic daily sales and pricing data for a retail product."""
    np.random.seed(42)
    
    # Generate dates
    dates = pd.date_range(start='2025-01-01', periods=n_days)
    
    # Baseline variables
    base_price = 10.0
    cost = 4.0
    
    # Generate daily price fluctuations (pricing trials/adjustments)
    price = base_price + np.random.choice([-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5], size=n_days, p=[0.1, 0.15, 0.15, 0.2, 0.15, 0.15, 0.1])
    
    # Competitor price (slightly correlated but independent)
    competitor_price = base_price + np.random.normal(0, 0.8, size=n_days)
    competitor_price = np.clip(competitor_price, 7.0, 13.0)
    
    # Promotions: 0 = None, 1 = 15% Off, 2 = Buy One Get One (BOGO)
    promo_type = np.random.choice(['None', '15% Off', 'BOGO'], size=n_days, p=[0.7, 0.2, 0.1])
    
    # Adjust price for promo (effective price paid by customer)
    effective_price = price.copy()
    effective_price[promo_type == '15% Off'] *= 0.85
    # BOGO means customer pays full price but gets 2 units.
    # From an analytical perspective, BOGO effective price per unit is 50% off, but is modeled as a volume shifter.
    
    # Seasonal factors
    day_of_week = dates.dayofweek
    weekend_boost = np.where(day_of_week >= 5, 0.3, 0.0) # 30% boost on weekends
    
    # Churn / Demand Model (Log-log elastic demand)
    # log(Q) = base_log_Q + elasticity * log(price) + cross_elasticity * log(comp_price) + promo_boost + seasonality + noise
    # True elasticity = -1.8 (elastic)
    # True cross-elasticity = 0.6 (positive cross-elasticity means competitor price increase drives our demand)
    
    base_log_Q = 5.2
    elasticity_true = -1.8
    cross_elasticity_true = 0.6
    
    # Promo coefficients
    promo_effect = np.zeros(n_days)
    promo_effect[promo_type == '15% Off'] = 0.25 # Log volume boost
    promo_effect[promo_type == 'BOGO'] = 0.70 # Heavy volume boost
    
    noise = np.random.normal(0, 0.15, size=n_days)
    
    log_Q = (
        base_log_Q + 
        elasticity_true * np.log(effective_price) + 
        cross_elasticity_true * np.log(competitor_price) + 
        promo_effect + 
        weekend_boost + 
        noise
    )
    
    quantity = np.exp(log_Q).astype(int)
    quantity = np.clip(quantity, 10, 1000) # prevent negatives or extreme spikes
    
    # Revenue calculations
    # For BOGO: quantity sold = total units moved. Half of these were free.
    # Therefore, revenue = (quantity / 2) * price (assuming quantity is even)
    revenue = np.zeros(n_days)
    for i in range(n_days):
        if promo_type[i] == 'BOGO':
            # Paid units
            paid_units = int(np.ceil(quantity[i] / 2))
            revenue[i] = paid_units * price[i]
        elif promo_type[i] == '15% Off':
            revenue[i] = quantity[i] * price[i] * 0.85
        else:
            revenue[i] = quantity[i] * price[i]
            
    # Total variable cost
    total_cost = quantity * cost
    profit = revenue - total_cost
    
    df = pd.DataFrame({
        'date': dates,
        'price': price,
        'effective_price': effective_price,
        'competitor_price': competitor_price,
        'promo_type': promo_type,
        'quantity': quantity,
        'revenue': revenue,
        'cost': total_cost,
        'profit': profit,
        'day_of_week': day_of_week
    })
    return df

def estimate_price_elasticity(df):
    """Estimate price elasticity of demand using OLS regression on log-transformed variables."""
    # Filter out BOGO from basic log-log price regression to avoid confounding effective prices,
    # or control for it. We control for it using dummy variables.
    
    df_reg = df.copy()
    df_reg['log_quantity'] = np.log(df_reg['quantity'])
    df_reg['log_price'] = np.log(df_reg['effective_price'])
    df_reg['log_comp_price'] = np.log(df_reg['competitor_price'])
    
    # Create dummies for promos
    df_reg = pd.get_dummies(df_reg, columns=['promo_type'], drop_first=True)
    
    # Rename columns to ensure clean formula mapping
    df_reg.columns = [c.replace('%', 'pct').replace(' ', '_') for c in df_reg.columns]
    
    # Define regression formula
    # log_quantity ~ log_price + log_comp_price + promo_type_15pct_Off + promo_type_BOGO
    formula = 'log_quantity ~ log_price + log_comp_price'
    if 'promo_type_15pct_Off' in df_reg.columns:
        formula += ' + promo_type_15pct_Off'
    if 'promo_type_BOGO' in df_reg.columns:
        formula += ' + promo_type_BOGO'
        
    model = smf.ols(formula=formula, data=df_reg).fit()
    
    elasticity = model.params['log_price']
    p_value = model.pvalues['log_price']
    r_squared = model.rsquared
    conf_int = model.conf_int().loc['log_price']
    
    # Cross elasticity
    cross_elasticity = model.params['log_comp_price']
    cross_p_value = model.pvalues['log_comp_price']
    
    return {
        'elasticity': elasticity,
        'p_value': p_value,
        'r_squared': r_squared,
        'confidence_interval': (conf_int[0], conf_int[1]),
        'cross_elasticity': cross_elasticity,
        'cross_p_value': cross_p_value,
        'summary': model.summary().as_text()
    }

def evaluate_promotion_uplift(df):
    """Evaluate performance of promotions against the baseline (no promo) days."""
    baseline = df[df['promo_type'] == 'None']
    promos = df[df['promo_type'] != 'None']
    
    results = {}
    
    for p_type in df['promo_type'].unique():
        if p_type == 'None':
            continue
            
        promo_df = df[df['promo_type'] == p_type]
        
        # Means
        mean_base_qty = baseline['quantity'].mean()
        mean_promo_qty = promo_df['quantity'].mean()
        
        # Lift
        incremental_qty = mean_promo_qty - mean_base_qty
        lift_percent = (incremental_qty / mean_base_qty) * 100
        
        # T-test for significance
        t_stat, p_val = stats.ttest_ind(promo_df['quantity'], baseline['quantity'], equal_var=False)
        
        # Financial impacts
        avg_revenue = promo_df['revenue'].mean()
        avg_cost = promo_df['cost'].mean()
        avg_profit = promo_df['profit'].mean()
        
        baseline_avg_profit = baseline['profit'].mean()
        profit_uplift = avg_profit - baseline_avg_profit
        
        results[p_type] = {
            'avg_qty_baseline': mean_base_qty,
            'avg_qty_promo': mean_promo_qty,
            'lift_units': incremental_qty,
            'lift_percent': lift_percent,
            'p_value': p_val,
            'avg_revenue': avg_revenue,
            'avg_profit': avg_profit,
            'profit_uplift': profit_uplift,
            'is_significant': p_val < 0.05
        }
        
    return results

def simulate_pricing_scenario(proposed_price, promo_type, base_cost, df_historical, elasticity_info):
    """Simulate revenue, units, and margins under a proposed price & promo configuration."""
    # Extract calculated values from regression
    elasticity = elasticity_info['elasticity']
    cross_elasticity = elasticity_info['cross_elasticity']
    
    # Calculate baseline quantity and average competitor price from historical data
    avg_comp_price = df_historical['competitor_price'].mean()
    baseline_price = df_historical['price'].mean()
    baseline_qty = df_historical['quantity'].mean()
    
    # Adjust price based on promotion discount
    effective_price = proposed_price
    promo_multiplier = 1.0
    
    if promo_type == '15% Off':
        effective_price = proposed_price * 0.85
        promo_multiplier = np.exp(0.25) # derived from training
    elif promo_type == 'BOGO':
        # BOGO doubles units, but effective average unit price decreases.
        # We can model BOGO as a direct volume shifter
        promo_multiplier = np.exp(0.70)
        
    # Elasticity demand formula: Q_new = Q_baseline * (P_new / P_baseline)^elasticity
    # We also model competitor price effect: (Comp_new / Comp_baseline)^cross_elasticity
    price_ratio = effective_price / baseline_price
    
    # Apply elasticity formula
    simulated_qty = baseline_qty * (price_ratio ** elasticity) * promo_multiplier
    simulated_qty = int(np.clip(simulated_qty, 1, 100000))
    
    # Revenue & profit calculation
    if promo_type == 'BOGO':
        # Under BOGO, revenue = (quantity / 2) * price
        paid_units = int(np.ceil(simulated_qty / 2))
        simulated_revenue = paid_units * proposed_price
    else:
        simulated_revenue = simulated_qty * effective_price
        
    simulated_cost = simulated_qty * base_cost
    simulated_profit = simulated_revenue - simulated_cost
    
    # Optimal Price calculation based on microeconomics:
    # P_opt = MC * (e / (e + 1))
    # Note: elasticity (e) is negative. For this formula to work, e must be < -1.
    if elasticity < -1:
        optimal_price = base_cost * (elasticity / (elasticity + 1))
    else:
        optimal_price = base_cost * 2.0 # fallback markup if inelastic
        
    return {
        'simulated_quantity': simulated_qty,
        'simulated_revenue': simulated_revenue,
        'simulated_profit': simulated_profit,
        'margin_percent': (simulated_profit / simulated_revenue * 100) if simulated_revenue > 0 else 0,
        'optimal_price_no_promo': optimal_price
    }

if __name__ == '__main__':
    # Test execution
    df = generate_transaction_data()
    print("Dataset dimensions:", df.shape)
    elasticity = estimate_price_elasticity(df)
    print("Elasticity:", elasticity['elasticity'])
    uplifts = evaluate_promotion_uplift(df)
    print("BOGO lift (%):", uplifts['BOGO']['lift_percent'])

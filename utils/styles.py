import streamlit as st

def apply_styles():
    """Apply premium indigo-themed growth styles to the Streamlit app."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
        
        /* General App Styles */
        html, body, [data-testid="stAppViewContainer"] {
            background-color: #090D16;
            color: #E2E8F0;
            font-family: 'Outfit', sans-serif;
        }
        
        /* Title and Headers */
        h1, h2, h3 {
            font-weight: 700;
            color: #F8FAFC !important;
            letter-spacing: -0.025em;
        }
        
        /* Metric card container */
        .metric-card {
            background: linear-gradient(135deg, #111827 0%, #030712 100%);
            border: 1px solid #1F2937;
            border-radius: 12px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            transition: all 0.3s ease;
        }
        
        .metric-card:hover {
            transform: translateY(-2px);
            border-color: #4F46E5; /* Indigo */
            box-shadow: 0 10px 15px -3px rgba(79, 70, 229, 0.1);
        }
        
        .metric-title {
            font-size: 0.8rem;
            color: #9CA3AF;
            text-transform: uppercase;
            font-weight: 600;
            letter-spacing: 0.05em;
            margin-bottom: 8px;
        }
        
        .metric-value {
            font-size: 2rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 4px;
        }
        
        .metric-subtitle {
            font-size: 0.8rem;
            font-weight: 500;
            color: #4F46E5;
        }

        /* Sidebar Styling */
        [data-testid="stSidebar"] {
            background-color: #030712;
            border-right: 1px solid #1F2937;
        }

        /* Form button */
        .stButton>button {
            background: linear-gradient(90deg, #4F46E5 0%, #4338CA 100%);
            color: white;
            font-weight: 600;
            border: none;
            border-radius: 8px;
            padding: 12px 24px;
            width: 100%;
            transition: all 0.3s ease;
        }
        
        .stButton>button:hover {
            background: linear-gradient(90deg, #6366F1 0%, #4F46E5 100%);
            box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3);
        }
        </style>
        """,
        unsafe_allow_html=True
    )

import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from groq import Groq
import os


# --- PAGE SETUP ---
st.set_page_config(
    page_title="AI Network Security - NIDS",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "AI-Based Network Intrusion Detection System - Student Project"
    }
)


# --- CUSTOM STYLING ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700;800&family=JetBrains+Mono:wght@300;400;500;600&display=swap');
    
    * {
        font-family: 'JetBrains Mono', monospace;
    }
    
    .main {
        background: linear-gradient(135deg, #0f1419 0%, #1a1f2e 100%);
    }
    
    /* MAIN HEADER */
    .main-header {
        background: linear-gradient(135deg, #0f1419 0%, #1a1f2e 100%);
        padding: 60px 40px;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 20px 60px rgba(26, 188, 156, 0.2);
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(26, 188, 156, 0.3);
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -10%;
        width: 400px;
        height: 400px;
        background: rgba(26, 188, 156, 0.08);
        border-radius: 50%;
        animation: float 6s ease-in-out infinite;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(20px); }
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 3em;
        font-weight: 800;
        letter-spacing: -1px;
        position: relative;
        z-index: 1;
        text-shadow: 0 2px 10px rgba(26, 188, 156, 0.3);
        color: #1abc9c !important;
    }
    
    .main-header p {
        margin: 15px 0 0 0;
        font-size: 1.2em;
        opacity: 0.95;
        font-weight: 500;
        position: relative;
        z-index: 1;
        color: #ffffff !important;
    }
    
    /* STATUS CARDS */
    .status-benign {
        background: linear-gradient(135deg, #0f1419 0%, #1a1f2e 100%);
        border-left: 5px solid #1abc9c;
        padding: 25px;
        border-radius: 12px;
        margin: 15px 0;
        box-shadow: 0 10px 30px rgba(26, 188, 156, 0.15);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(26, 188, 156, 0.2);
    }
    
    .status-benign h3 {
        color: #1abc9c !important;
        margin: 0;
        font-size: 1.4em;
        font-weight: 700;
    }
    
    .status-benign p {
        color: #ffffff !important;
        margin: 10px 0 0 0;
        font-size: 1em;
        font-weight: 500;
    }
    
    .status-attack {
        background: linear-gradient(135deg, #0f1419 0%, #1a1f2e 100%);
        border-left: 5px solid #e74c3c;
        padding: 25px;
        border-radius: 12px;
        margin: 15px 0;
        box-shadow: 0 10px 30px rgba(231, 76, 60, 0.15);
        animation: pulse-red 2s ease-in-out infinite;
        border: 1px solid rgba(231, 76, 60, 0.2);
    }
    
    @keyframes pulse-red {
        0%, 100% { box-shadow: 0 10px 30px rgba(231, 76, 60, 0.15); }
        50% { box-shadow: 0 10px 40px rgba(231, 76, 60, 0.25); }
    }
    
    .status-attack h3 {
        color: #e74c3c !important;
        margin: 0;
        font-size: 1.4em;
        font-weight: 700;
    }
    
    .status-attack p {
        color: #ffffff !important;
        margin: 10px 0 0 0;
        font-size: 1em;
        font-weight: 500;
    }
    
    /* INFO CARDS */
    .info-card {
        background: linear-gradient(135deg, #151a28 0%, #1a1f2e 100%);
        padding: 30px;
        border-radius: 12px;
        border: 1px solid rgba(26, 188, 156, 0.2);
        margin: 15px 0;
        box-shadow: 0 8px 24px rgba(26, 188, 156, 0.08);
        transition: all 0.3s ease;
    }
    
    .info-card:hover {
        box-shadow: 0 12px 36px rgba(26, 188, 156, 0.15);
        border-color: #1abc9c;
        transform: translateY(-2px);
    }
    
    .info-card h3 {
        color: #1abc9c !important;
        margin-top: 0;
        font-weight: 700;
        font-size: 1.3em;
    }
    
    .info-card p {
        color: #ffffff !important;
        font-weight: 500;
        line-height: 1.6;
    }
    
    .info-card ul {
        list-style: none;
        padding: 0;
    }
    
    .info-card li {
        padding: 8px 0;
        color: #ffffff !important;
        font-weight: 500;
    }
    
    .info-card ol {
        padding-left: 20px;
    }
    
    .info-card ol li {
        color: #ffffff !important;
        font-weight: 500;
        margin: 8px 0;
    }
    
    /* SECTION HEADER */
    .section-header {
        color: #1abc9c !important;
        border-bottom: 4px solid #1abc9c;
        padding-bottom: 15px;
        margin-top: 30px;
        margin-bottom: 25px;
        font-size: 1.8em;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    
    /* SIDEBAR STYLING */
    .sidebar {
        background: linear-gradient(180deg, #0f1419 0%, #1a1f2e 100%);
    }
    
    /* BUTTON STYLING */
    .stButton > button {
        background: linear-gradient(135deg, #1abc9c 0%, #16a085 100%);
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 12px 24px !important;
        font-weight: 600 !important;
        font-size: 1em !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 8px 20px rgba(26, 188, 156, 0.3) !important;
    }
    
    .stButton > button:hover {
        box-shadow: 0 12px 30px rgba(26, 188, 156, 0.5) !important;
        transform: translateY(-2px) !important;
    }
    
    .stButton > button:active {
        transform: translateY(0px) !important;
    }
    
    /* TABS STYLING */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background-color: #151a28;
        padding: 5px;
        border-radius: 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        font-weight: 600;
        padding: 12px 24px;
        background-color: transparent;
        color: #bdc3c7 !important;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #1abc9c 0%, #16a085 100%) !important;
        color: white !important;
        box-shadow: 0 4px 12px rgba(26, 188, 156, 0.3);
    }
    
    /* INPUT STYLING */
    .stTextInput > div > div > input {
        border: 2px solid rgba(26, 188, 156, 0.3) !important;
        border-radius: 8px !important;
        padding: 12px 16px !important;
        font-size: 1em !important;
        transition: all 0.3s ease !important;
        color: #ffffff !important;
        font-weight: 500 !important;
        background-color: #151a28 !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #1abc9c !important;
        box-shadow: 0 0 0 3px rgba(26, 188, 156, 0.1) !important;
    }
    
    .stTextInput > div > label {
        color: #1abc9c !important;
        font-weight: 600 !important;
    }
    
    /* EXPANDER STYLING */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #1a1f2e 0%, #151a28 100%) !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        color: #1abc9c !important;
        border: 1px solid rgba(26, 188, 156, 0.2) !important;
    }
    
    .streamlit-expanderHeader:hover {
        background: linear-gradient(135deg, #151a28 0%, #0f1419 100%) !important;
        border-color: #1abc9c !important;
    }
    
    /* METRIC STYLING */
    .metric-card {
        background: linear-gradient(135deg, #1abc9c 0%, #16a085 100%);
        color: white;
        padding: 20px;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 8px 20px rgba(26, 188, 156, 0.3);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 30px rgba(26, 188, 156, 0.4);
    }
    
    .metric-card p {
        color: rgba(255, 255, 255, 0.9) !important;
        font-weight: 500 !important;
    }
    
    .metric-card h3 {
        color: #ffffff !important;
        font-weight: 700 !important;
    }
    
    /* DATAFRAME STYLING */
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 4px 12px rgba(26, 188, 156, 0.08);
    }
    
    /* ALERT STYLING */
    .stAlert {
        border-radius: 10px !important;
        box-shadow: 0 4px 12px rgba(26, 188, 156, 0.08) !important;
    }
    
    .stSuccess {
        background-color: rgba(26, 188, 156, 0.1) !important;
        border-left: 4px solid #1abc9c !important;
        border-radius: 8px !important;
        color: #1abc9c !important;
    }
    
    .stError {
        background-color: rgba(231, 76, 60, 0.1) !important;
        border-left: 4px solid #e74c3c !important;
        border-radius: 8px !important;
        color: #e74c3c !important;
    }
    
    .stWarning {
        background-color: rgba(241, 196, 15, 0.1) !important;
        border-left: 4px solid #f1c40f !important;
        border-radius: 8px !important;
        color: #f1c40f !important;
    }
    
    .stInfo {
        background-color: rgba(26, 188, 156, 0.1) !important;
        border-left: 4px solid #1abc9c !important;
        border-radius: 8px !important;
        color: #1abc9c !important;
    }
    
    /* STEP CARDS */
    .step-card {
        background: linear-gradient(135deg, #151a28 0%, #1a1f2e 100%);
        padding: 30px;
        border-radius: 12px;
        border: 1px solid rgba(26, 188, 156, 0.2);
        text-align: center;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(26, 188, 156, 0.06);
    }
    
    .step-card:hover {
        box-shadow: 0 12px 30px rgba(26, 188, 156, 0.2);
        border-color: #1abc9c;
        transform: translateY(-5px);
    }
    
    .step-card h3 {
        color: #1abc9c !important;
        font-size: 1.4em;
        margin: 15px 0;
        font-weight: 700;
    }
    
    .step-card p {
        color: #ffffff !important;
        font-size: 1em;
        line-height: 1.6;
        font-weight: 500;
    }
    
    /* TEXT STYLING */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Poppins', sans-serif;
        font-weight: 700;
        color: #1abc9c !important;
    }
    
    p {
        color: #ffffff !important;
        line-height: 1.7;
    }
    
    label {
        color: #1abc9c !important;
        font-weight: 600 !important;
    }
    
    /* Markdown text */
    .markdown-text-container {
        color: #ffffff !important;
    }
    
    /* Getting Started Guide, System Requirements headings */
    [data-testid="stVerticalBlock"] .section-header {
        color: #1abc9c !important;
    }
    
    /* Sidebar headings and labels - FORCE CYAN */
    .sidebar .stMarkdown h2 {
        color: #1abc9c !important;
    }
    
    .sidebar .stMarkdown h3 {
        color: #1abc9c !important;
    }
    
    .sidebar .stMarkdown p {
        color: #ffffff !important;
    }
    
    .sidebar .stMarkdown strong {
        color: #1abc9c !important;
    }
    
    /* Configuration and related texts in sidebar */
    .sidebar .stExpander .streamlit-expanderHeader {
        color: #1abc9c !important;
        background: linear-gradient(135deg, #1abc9c 0%, #16a085 100%) !important;
    }
    
    .sidebar .stExpander .streamlit-expanderHeader p {
        color: #ffffff !important;
    }
    
    .sidebar .stExpander [role="button"] {
        color: #ffffff !important;
    }
    
    /* Ready to Start section */
    .ready-start {
        color: #ffffff !important;
    }
    
    .ready-start h2 {
        color: #ffffff !important;
    }
    
    .ready-start p {
        color: #ffffff !important;
    }
    
    /* Metric labels and values in sidebar */
    .sidebar .stMetric {
        color: #ffffff !important;
    }
    
    .sidebar .stMetric label {
        color: #1abc9c !important;
    }
    
    .sidebar .stMetric [data-testid="stMetricValue"] {
        color: #1abc9c !important;
    }
    
    /* Sidebar status messages */
    .sidebar .stSuccess,
    .sidebar .stWarning {
        color: #bdc3c7 !important;
    }
    
    .sidebar .stSuccess p,
    .sidebar .stWarning p {
        color: #ffffff !important;
    }
    
    /* Override all sidebar text to light gray/cyan */
    .sidebar {
        --text-color: #bdc3c7 !important;
    }
    
    .sidebar * {
        color: inherit !important;
    }

    /* Specific link color override for the Groq key link */
    a[href="https://console.groq.com/keys"] {
        color: #ffffff !important;
    }

</style>
""", unsafe_allow_html=True)


# --- HEADER ---
st.markdown("""
<div class="main-header">
    <h1>🛡️ AI Network Intrusion Detection System</h1>
    <p>Advanced Threat Detection using Machine Learning & AI Analysis</p>
</div>
""", unsafe_allow_html=True)


# --- CONFIGURATION ---
DATA_FILE = "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"


# --- SIDEBAR: CONFIGURATION ---
with st.sidebar:
    st.markdown("""
    <h2 style="color: #ffffff !important; font-size: 1.3em;">⚙️ Configuration</h2>
    """, unsafe_allow_html=True)
    
    # API Key Section
    with st.expander("🔑 Groq API Setup", expanded=False):
        st.markdown("""
        <p style="color: #ffffff !important; font-weight: bold;">Enter your Groq API Key</p>
        """, unsafe_allow_html=True)
        groq_api_key = st.text_input(
            "Enter your Groq API Key",
            type="password",
            help="Your API key starts with 'gsk_'"
        )
        st.markdown("""
        <p style="color: #ffffff !important; font-weight: bold;">Don't have an API key?</p>
        <a href="https://console.groq.com/keys" target="_blank"
           style="color: #ffffff !important; font-weight: bold; text-decoration: none; background-color: #1abc9c; padding: 8px 12px; border-radius: 5px; display: inline-block; cursor: pointer;">
           Get a free Groq API key here
        </a>
        """, unsafe_allow_html=True)
    
    # Model Training Section
    st.markdown("---")
    st.markdown("""
    <h2 style="color: #ffffff !important; font-size: 1.3em;">🤖 Model Management</h2>
    """, unsafe_allow_html=True)


@st.cache_data
def load_data(filepath):
    try:
        df = pd.read_csv(filepath, nrows=15000)
        df.columns = df.columns.str.strip()
        df.replace([np.inf, -np.inf], np.nan, inplace=True)
        df.dropna(inplace=True)
        return df
    except FileNotFoundError:
        return None


def train_model(df):
    features = ['Flow Duration', 'Total Fwd Packets', 'Total Backward Packets', 
                'Total Length of Fwd Packets', 'Fwd Packet Length Max', 
                'Flow IAT Mean', 'Flow IAT Std', 'Flow Packets/s']
    target = 'Label'
    
    missing_cols = [c for c in features if c not in df.columns]
    if missing_cols:
        st.error(f"Missing columns in CSV: {missing_cols}")
        return None, 0, [], None, None

    X = df[features]
    y = df[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    
    clf = RandomForestClassifier(n_estimators=10, max_depth=10, random_state=42)
    clf.fit(X_train, y_train)
    
    score = accuracy_score(y_test, clf.predict(X_test))
    return clf, score, features, X_test, y_test


# --- APP LOGIC ---
df = load_data(DATA_FILE)


if df is None:
    st.error(f"❌ Error: File '{DATA_FILE}' not found. Please upload it to the project folder.")
    st.stop()


# Sidebar - Show data status
with st.sidebar:
    st.markdown("""
    <h3 style="color: #ffffff; text-align: center;">📊 Dataset Size</h3>
    <p style="color: #ffffff; text-align: center; font-size: 1.2em; font-weight: bold;">{:,}</p>
    """.format(len(df)), unsafe_allow_html=True)
    
    st.markdown("""
    <h3 style="color: #ffffff; text-align: center;">📋 Features</h3>
    <p style="color: #ffffff; text-align: center; font-size: 1.2em; font-weight: bold;">{}</p>
    """.format(len(df.columns)), unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Training Button
    if st.button("🚀 Train Model Now", use_container_width=True, type="primary"):
        with st.spinner("⏳ Training model (this may take a moment)..."):
            clf, accuracy, feature_names, X_test, y_test = train_model(df)
            if clf:
                st.session_state['model'] = clf
                st.session_state['features'] = feature_names
                st.session_state['X_test'] = X_test 
                st.session_state['y_test'] = y_test
                st.session_state['accuracy'] = accuracy
                st.success(f"✅ Training Complete!")
                st.markdown(f"""
                <h3 style="color: #ffffff; text-align: center;">Model Accuracy</h3>
                <p style="color: #ffffff; text-align: center; font-size: 1.4em; font-weight: bold;">{accuracy:.1%}</p>
                """, unsafe_allow_html=True)
    
    # Show model status
    st.markdown("---")
    if 'model' in st.session_state:
        st.markdown("""
        <div style="background-color: #28a745; padding: 15px; border-radius: 8px; text-align: center;">
            <p style="color: #ffffff; margin: 0; font-weight: bold;">✅ Model is ready for detection</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background-color: #ffc107; padding: 15px; border-radius: 8px; text-align: center;">
            <p style="color: #FFFFFF; margin: 0; font-weight: bold;">⏳ Model not yet trained. Click 'Train Model Now' to start.</p>
        </div>
        """, unsafe_allow_html=True)


# --- MAIN CONTENT ---
if 'model' in st.session_state:
    # Create tabs for different sections
    tab1, tab2 = st.tabs(["🎯 Live Threat Detection", "📚 About This System"])
    
    with tab1:
        st.markdown('<div class="section-header">Live Network Threat Detection</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([1, 1], gap="large")
        
        # LEFT COLUMN - Packet Capture
        with col1:
            st.markdown("### 📨 Network Packet Capture")
            st.markdown("""
            <div class="info-card">
                <p><strong>How the Detection Works:</strong></p>
                <ol style="list-style-position: inside;">
                    <li>Click the button below to simulate capturing a network packet</li>
                    <li>The trained Random Forest model analyzes the packet</li>
                    <li>Classification: BENIGN (safe) or ATTACK (threat detected)</li>
                    <li>Groq AI provides detailed technical explanations</li>
                </ol>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("🎲 Capture & Analyze Random Packet", use_container_width=True, type="primary"):
                random_idx = np.random.randint(0, len(st.session_state['X_test']))
                packet_data = st.session_state['X_test'].iloc[random_idx]
                actual_label = st.session_state['y_test'].iloc[random_idx]
                
                st.session_state['current_packet'] = packet_data
                st.session_state['actual_label'] = actual_label
                
            if 'current_packet' in st.session_state:
                st.markdown("### 📊 Captured Packet Data")
                st.markdown("""
                <div class="info-card">
                    <p><em>Network flow features extracted from the captured packet:</em></p>
                </div>
                """, unsafe_allow_html=True)
                
                packet = st.session_state['current_packet']
                
                # Display packet info in a formatted way
                packet_df = pd.DataFrame({
                    'Network Feature': packet.index,
                    'Value': packet.values
                })
                
                st.dataframe(
                    packet_df,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Network Feature": st.column_config.TextColumn(width="large"),
                        "Value": st.column_config.NumberColumn(width="medium", format="%.2f")
                    }
                )
        
        # RIGHT COLUMN - Detection Result
        with col2:
            if 'current_packet' in st.session_state:
                packet = st.session_state['current_packet']
                prediction = st.session_state['model'].predict([packet])[0]
                actual = st.session_state['actual_label']
                
                st.markdown("### 🔍 AI Detection Result")
                
                # Prediction Status
                if prediction == "BENIGN":
                    st.markdown("""
                    <div class="status-benign">
                        <h3>✅ STATUS: SAFE (BENIGN)</h3>
                        <p>This packet appears to be normal network traffic with no signs of attack or suspicious activity.</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="status-attack">
                        <h3>🚨 ALERT: ATTACK DETECTED</h3>
                        <p><strong>Threat Classification:</strong> {prediction}</p>
                        <p>This packet exhibits characteristics of a potential network attack and requires immediate attention.</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Ground Truth & Accuracy Metrics
                st.markdown("---")
                st.markdown("### 📈 Detection Metrics")
                
                col_m1, col_m2, col_m3 = st.columns(3)
                with col_m1:
                    st.markdown(f"""
                    <div class="metric-card">
                        <p style="margin: 0; opacity: 0.9;">Model Prediction</p>
                        <h3 style="margin: 10px 0 0 0; font-size: 1.5em;">{prediction}</h3>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col_m2:
                    st.markdown(f"""
                    <div class="metric-card">
                        <p style="margin: 0; opacity: 0.9;">Ground Truth</p>
                        <h3 style="margin: 10px 0 0 0; font-size: 1.5em;">{actual}</h3>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col_m3:
                    accuracy_pct = f"{st.session_state.get('accuracy', 0):.1%}"
                    st.markdown(f"""
                    <div class="metric-card">
                        <p style="margin: 0; opacity: 0.9;">Model Accuracy</p>
                        <h3 style="margin: 10px 0 0 0; font-size: 1.5em;">{accuracy_pct}</h3>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Correctness indicator
                if prediction == actual:
                    st.success("✅ Prediction matches ground truth label - Model performing correctly!")
                else:
                    st.warning("⚠️ Prediction differs from ground truth - This helps improve the model")
                
                # AI Explanation Section
                st.markdown("---")
                st.markdown("### 🤖 AI Expert Analysis (Powered by Groq)")
                
                st.markdown("""
                <div class="info-card">
                    <p><em>Click the button below to get a detailed cybersecurity expert analysis of this packet using Groq's advanced LLaMA model.</em></p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button("📝 Generate AI Explanation", use_container_width=True):
                    if not groq_api_key:
                        st.error("❌ API Key Missing: Please enter your Groq API Key in the Configuration section first.")
                    else:
                        try:
                            client = Groq(api_key=groq_api_key)
                            
                            prompt = f"""
                            You are a professional cybersecurity analyst specializing in network intrusion detection systems.
                            
                            A network packet has been analyzed and classified as: **{prediction}**
                            
                            **Packet Technical Details:**
                            {packet.to_string()}
                            
                            Please provide a professional security analysis with the following structure:
                            
                            1. **Key Indicators**: Which specific network flow values are most significant for this classification? Explain the technical implications.
                            
                            2. **Security Assessment**: {f"Why does this packet indicate a {prediction} attack? What attack patterns are present?" if prediction != "BENIGN" else "Why is this packet safe? What normal traffic characteristics does it exhibit?"}
                            
                            3. **Recommendation**: What specific action should a network administrator or security team take in response?
                            
                            4. **Educational Insight**: Explain this in a way that helps someone learning about network security understand the detection logic.
                            
                            Please be thorough but concise, using bullet points where appropriate. Format your response with clear markdown headers.
                            """

                            with st.spinner("🔄 Groq AI is analyzing the packet..."):
                                completion = client.chat.completions.create(
                                    model="llama-3.3-70b-versatile",
                                    messages=[
                                        {"role": "user", "content": prompt}
                                    ],
                                    temperature=0.6,
                                )
                                
                                explanation = completion.choices[0].message.content
                                st.markdown(f"""
                                <div class="info-card">
                                    {explanation}
                                </div>
                                """, unsafe_allow_html=True)
                                
                        except Exception as e:
                            st.error(f"❌ API Error: {str(e)}")
                            st.info("💡 Make sure your Groq API key is valid. Get a free key at https://console.groq.com/keys")
            else:
                st.markdown("""
                <div class="info-card" style="text-align: center; padding: 40px;">
                    <p style="font-size: 1.1em; color: #1abc9c;">👆 Click the button on the left to capture a packet and start analysis</p>
                </div>
                """, unsafe_allow_html=True)
    
    with tab2:
        st.markdown('<div class="section-header">📚 About This System</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2, gap="large")
        
        with col1:
            st.markdown("""
            <div class="info-card">
                <h3>🎓 Educational Project</h3>
                <p>This AI-Based Network Intrusion Detection System (NIDS) demonstrates cutting-edge techniques in cybersecurity and machine learning:</p>
                <ul style="list-style: none; padding: 0;">
                    <li>✨ <strong>Machine Learning</strong> for intelligent threat detection</li>
                    <li>🔐 <strong>Network Security</strong> concepts and best practices</li>
                    <li>🤖 <strong>AI Integration</strong> for explaining predictions</li>
                    <li>📊 <strong>Data Analysis</strong> for pattern recognition</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="info-card">
                <h3>🔧 Technology Stack</h3>
                <ul style="list-style: none; padding: 0;">
                    <li>🎨 <strong>Streamlit</strong> - Beautiful web interface</li>
                    <li>🌳 <strong>Random Forest</strong> - ML classification</li>
                    <li>🧠 <strong>Groq LLaMA</strong> - AI explanations</li>
                    <li>📈 <strong>Pandas & NumPy</strong> - Data processing</li>
                    <li>📊 <strong>Dataset</strong> - ISCX IDS 2012</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        col_how1, col_how2 = st.columns(2, gap="large")
        
        with col_how1:
            st.markdown("""
            <div class="info-card">
                <h3>🔄 How It Works</h3>
                <ol style="list-style-position: inside;">
                    <li><strong>Data Loading</strong> - Loads network traffic data</li>
                    <li><strong>Model Training</strong> - Trains Random Forest on features</li>
                    <li><strong>Packet Simulation</strong> - Captures random test packets</li>
                    <li><strong>Detection</strong> - Classifies as BENIGN or ATTACK</li>
                    <li><strong>Explanation</strong> - Uses Groq AI to explain decisions</li>
                </ol>
            </div>
            """, unsafe_allow_html=True)
        
        with col_how2:
            st.markdown("""
            <div class="info-card">
                <h3>🎯 Key Features</h3>
                <ul style="list-style: none; padding: 0;">
                    <li>⚡ <strong>Real-time Analysis</strong> - Instant packet evaluation</li>
                    <li>🤖 <strong>AI Explanations</strong> - Understand why threats detected</li>
                    <li>📊 <strong>Live Metrics</strong> - See model accuracy in action</li>
                    <li>🎨 <strong>User-Friendly</strong> - Easy-to-use interface</li>
                    <li>📱 <strong>Responsive Design</strong> - Works on all devices</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")

else:
    # Initial welcome screen
    st.markdown("""
    <div style="border-bottom: 4px solid #1abc9c; padding-bottom: 15px; margin-top: 30px; margin-bottom: 25px;">
        <h2 style="color: #1abc9c; font-size: 1.8em; font-weight: 700; margin: 0;">🚀 Getting Started Guide</h2>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3, gap="large")
    
    with col1:
        st.markdown("""
        <div class="step-card">
            <div style="font-size: 2.5em;">📖</div>
            <h3>Step 1: Learn</h3>
            <p>Understand network intrusion detection and how AI helps identify threats automatically.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="step-card">
            <div style="font-size: 2.5em;">🚀</div>
            <h3>Step 2: Train</h3>
            <p>Click <strong>'Train Model Now'</strong> in the sidebar to train the Random Forest classifier on network data.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="step-card">
            <div style="font-size: 2.5em;">🎯</div>
            <h3>Step 3: Detect</h3>
            <p>Analyze live network packets and get AI-powered explanations for each detection.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("""
    <div class="ready-start" style="background: linear-gradient(135deg, #1abc9c 0%, #16a085 100%); padding: 30px; border-radius: 12px; color: white; text-align: center; box-shadow: 0 10px 30px rgba(26, 188, 156, 0.3);">
        <h2 style="margin: 0; font-size: 1.8em; color: #ffffff !important;">👈 Ready to Start?</h2>
        <p style="margin: 10px 0 0 0; font-size: 1.1em; opacity: 0.95; color: #ffffff;">Go to the sidebar and click <strong>'🚀 Train Model Now'</strong> to begin!</p>
    </div>
    """, unsafe_allow_html=True)

import streamlit as st
import pandas as pd
import altair as alt
import os

# 1. Setup Page Configuration
st.set_page_config(page_title="Supply Chain AI Portfolio", layout="wide")

# --- DATA PERSISTENCE LOGIC ---
DATA_FILE = "portfolio_data_master.csv"

def initialize_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    else:
        # Full initial dataset based on provided project list
        data = [
            ["Order Entry", "Customer Service", "Automation", "Live", "FY25", "$1.2M", "Automated processing of incoming customer orders using OCR and RPA.", "95% Accuracy, 12k Hrs Saved"],
            ["Quotations & Returns", "Customer Service", "Automation", "In Progress", "FY26", "$800K", "Streamlining return authorizations and quote generation.", "40% faster turnaround"],
            ["Delivery Note Creation", "Customer Service", "Automation", "In Progress", "FY26", "$500K", "Auto-generation of legal and shipping delivery documentation.", "Reduced manual entry by 80%"],
            ["Price Verification & Critical Files Check", "Customer Service", "Advanced Analytics", "Pipeline", "FY27", "$600K", "Real-time auditing of pricing consistency and file integrity.", "Risk mitigation: High"],
            ["Obsolete PN & Liability Tool", "Customer Service", "Advanced Analytics", "Pipeline", "FY27", "$400K", "Predictive tool for managing end-of-life part numbers.", "Inventory waste reduction"],
            ["Order Block Removal", "Customer Service", "Automation", "In Progress", "FY26", "$350K", "Logic-based clearing of standard credit or shipping blocks.", "Cycle time -15%"],
            ["Agent Assist & Conversational AI (MTS/MTO)", "Customer Service", "GenAI", "In Progress", "FY26", "$1.5M", "LLM-powered assistant for CS agents to handle complex queries.", "CSAT +20%"],
            ["Phase 3 Order Intake – AMER & JP", "Customer Service", "Automation", "Pipeline", "FY27", "$700K", "Global expansion of the core automated intake engine.", "Global standardization"],
            ["Quality Assist Agent for Order Intake", "Customer Service", "GenAI", "Pipeline", "FY28", "$450K", "AI validation of order data against historical patterns.", "Error reduction 30%"],
            ["Scheduling Attainment", "Planning", "Advanced Analytics", "Live", "FY25", "$2.5M", "Monitoring and optimizing manufacturing schedule compliance.", "SLA Attainment 98%"],
            ["LA Confirmation", "Planning", "Automation", "In Progress", "FY26", "$1.2M", "Automated confirmation of logistics arrangements.", "Touchless confirmation"],
            ["Lot Size Optimization", "Planning", "Advanced Analytics", "In Progress", "FY26", "$3.0M", "AI-driven balancing of setup costs vs carrying costs.", "Working Capital -5%"],
            ["Polaris: E2E Planning", "Planning", "GenAI", "Pipeline", "FY27", "$5.0M", "Generative supply chain visibility and decision platform.", "E2E Visibility: 100%"],
            ["PR to PO", "Planning", "Automation", "In Progress", "FY26", "$1.5M", "Robotic automation of Purchase Requisition to Order conversion.", "PO Cycle time -50%"],
            ["Exception Messages", "Planning", "Advanced Analytics", "Pipeline", "FY27", "$800K", "Intelligent filtering of ERP planning alerts.", "Planner noise -70%"],
            ["Statistical Modelling", "Planning", "Advanced Analytics", "Pipeline", "FY28", "$1.0M", "Deep learning for demand forecasting accuracy.", "MAPE improvement 12%"],
            ["Inventory Optimization", "Logistics", "Advanced Analytics", "Live", "FY25", "$6.0M", "Multi-echelon inventory positioning strategy.", "Inventory Turn +0.8x"],
            ["Embedded Agents to Optimize Planning & Inventory", "Logistics", "GenAI", "In Progress", "FY26", "$4.0M", "Agents that dynamically re-order based on lead time shifts.", "Stockout reduction 25%"],
            ["Duty Model & Prescription", "Logistics", "Advanced Analytics", "In Progress", "FY26", "$2.5M", "Tax and tariff optimization for global shipping routes.", "Duty savings $2M/yr"],
            ["Pallet & Box Standardization", "Logistics", "Automation", "Pipeline", "FY27", "$1.5M", "Physical automation of packaging specifications.", "Freight cube utilization +12%"],
            ["RCA & Proactive Management", "Logistics", "Advanced Analytics", "Pipeline", "FY27", "$2.0M", "Root Cause Analysis engine for delays.", "On-time Delivery +5%"],
            ["Real-time Inventory Tracking & Anomaly Detection", "Logistics", "GenAI", "Pipeline", "FY28", "$3.0M", "Vision and sensor fusion for 24/7 inventory audits.", "Shrinkage reduction"],
            ["Computer Vision for DC – Unsafe Behavior Detection", "Logistics", "Advanced Analytics", "Pipeline", "FY28", "$1.0M", "Safety monitoring using existing CCTV feeds.", "Accident reduction target 40%"],
            ["Computer Vision for Safety Monitoring", "Safety", "Advanced Analytics", "In Progress", "FY26", "$1.5M", "Automated alert system for PPE and zone compliance.", "Real-time safety alerts"],
            ["Master Data Governance", "IDEA", "GenAI", "Pipeline", "FY29", "$1.5M", "AI-driven cleansing of material and vendor masters.", "Data accuracy 99%"],
            ["Distribution Channel Prescription", "IDEA", "GenAI", "Pipeline", "FY29", "$3.0M", "Prescribing the best route for cost vs speed.", "Logistics cost -8%"],
            ["Customer Sentiment (Salesforce)", "IDEA", "GenAI", "Pipeline", "FY30", "$1.8M", "Sentiment analysis of CRM notes to predict churn.", "Retention +10%"],
            ["Drop Shipment Enablement", "IDEA", "Automation", "Pipeline", "FY29", "$2.2M", "Automation of third-party direct-to-customer flows.", "Lead time -4 days"],
            ["CoPQ", "IDEA", "Advanced Analytics", "Pipeline", "FY30", "$1.7M", "Cost of Poor Quality tracking and minimization.", "Quality savings $1.7M"]
        ]
        df = pd.DataFrame(data, columns=["title", "function", "ai_type", "status", "year", "value", "desc", "metrics"])
        df.to_csv(DATA_FILE, index=False)
        return df

if "df" not in st.session_state:
    st.session_state.df = initialize_data()

# --- UTILITY: Robust Value Parsing ---
def parse_value_to_float(val_str):
    try:
        clean_val = str(val_str).replace('$', '').replace(',', '').strip().upper()
        if 'M' in clean_val:
            return float(clean_val.replace('M', ''))
        elif 'K' in clean_val:
            return float(clean_val.replace('K', '')) / 1000
        return float(clean_val)
    except (ValueError, TypeError):
        return 0.0

# 2. Reference Brand Colors
primary_glow = "#0EA5E9" 

# Theme and Navigation state management
if "theme" not in st.session_state:
    st.session_state.theme = "Light"
if "view" not in st.session_state:
    st.session_state.view = "Dashboard"

header_col, setting_col = st.columns([0.98, 0.02])
with setting_col:
    with st.popover("⋮"):
        st.session_state.theme = st.radio("Theme", ["Light", "Dark"], index=0 if st.session_state.theme == "Light" else 1)
        st.divider()
        st.markdown("**Navigation**")
        if st.button("📊 Dashboard", use_container_width=True):
            st.session_state.view = "Dashboard"
            st.rerun()
        if st.button("📂 Data Management", use_container_width=True):
            st.session_state.view = "Management"
            st.rerun()

if st.session_state.theme == "Light":
    bg_color, card_bg, text_main, text_sub, border_val = "#F8FAFC", "#FFFFFF", "#0F172A", "#64748B", "#E2E8F0"
    glow_shadow = "rgba(14, 165, 233, 0.3)" 
    popup_bg = "#FFFFFF"
else:
    bg_color, card_bg, text_main, text_sub, border_val = "#0F172A", "#1E293B", "#FFFFFF", "#CBD5E1", "#334155"
    glow_shadow = "rgba(14, 165, 233, 0.6)"
    popup_bg = "#1E293B"

# 3. CSS Injection
st.markdown(f"""
    <style>
    [data-testid="stAppViewContainer"] {{ background-color: {bg_color}; color: {text_main}; }}
    header, footer, [data-testid="stSidebar"] {{ visibility: hidden; }}

    .stTabs [data-baseweb="tab-list"] {{ gap: 50px; justify-content: center; background-color: transparent; }}
    .stTabs [data-baseweb="tab"] {{ height: 50px; font-weight: 700; font-size: 18px; color: {text_sub}; }}
    .stTabs [aria-selected="true"] {{ color: {primary_glow} !important; border-bottom: 3px solid {primary_glow} !important; }}

    .filter-label {{ font-weight: 700 !important; color: {text_main}; margin-bottom: -5px; padding-top: 10px; }}

    [data-testid="stPills"] button[aria-pressed="true"] {{
        background-color: #000000 !important;
        color: white !important;
        border: none !important;
    }}

    div[data-testid="stPills-item"]:nth-child(2) button[aria-pressed="true"] {{ background-color: #DB2777 !important; }}
    div[data-testid="stPills-item"]:nth-child(3) button[aria-pressed="true"] {{ background-color: #D97706 !important; }}
    div[data-testid="stPills-item"]:nth-child(4) button[aria-pressed="true"] {{ background-color: #0284C7 !important; }}

    .metric-card, .value-card, .roadmap-project-card, .hero-card, .portfolio-card, .phase-card {{
        background-color: {card_bg};
        border: 1px solid {border_val};
        border-radius: 20px;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        color: {text_main};
    }}
    .metric-card:hover, .value-card:hover, .roadmap-project-card:hover, .hero-card:hover, .portfolio-card:hover, .phase-card:hover {{
        transform: scale(1.05);
        border-color: {primary_glow};
        box-shadow: 0 15px 30px {glow_shadow};
        z-index: 10;
    }}

    /* Management Specific Styling */
    .management-header {{
        background: linear-gradient(135deg, {primary_glow} 0%, #06B6D4 100%);
        padding: 40px;
        border-radius: 24px;
        color: white;
        margin-bottom: 30px;
        box-shadow: 0 20px 40px rgba(14, 165, 233, 0.2);
    }}
    
    .glass-card {{
        background: {card_bg};
        border: 1px solid {border_val};
        border-radius: 24px;
        padding: 25px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    }}

    .portfolio-card .info-popup {{
        visibility: hidden;
        width: 260px;
        background-color: {popup_bg};
        color: {text_main};
        text-align: left;
        border-radius: 15px;
        padding: 20px;
        position: absolute;
        z-index: 100;
        bottom: 110%;
        left: 50%;
        margin-left: -130px;
        opacity: 0;
        transition: opacity 0.3s;
        border: 1px solid {primary_glow};
        box-shadow: 0 10px 25px rgba(0,0,0,0.4);
        pointer-events: none;
    }}
    .portfolio-card:hover .info-popup {{
        visibility: visible;
        opacity: 1;
    }}

    .legend-bullet {{ display: inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 8px; vertical-align: middle; }}
    .hero-card {{ padding: 40px; border-radius: 30px; text-align: center; margin-bottom: 40px; display: inline-block; }}
    .timeline-header, .timeline-row {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 10px; margin-top: 30px; }}
    .year-box {{ padding: 15px; border-radius: 12px; color: white; font-weight: 800; font-size: 18px; text-align: center; }}
    .timeline-track {{ display: flex; align-items: center; height: 4px; background: #CBD5E1; margin: 20px 0 40px 0; }}
    .track-seg {{ height: 100%; flex: 1; position: relative; }}
    .dot {{ position: absolute; right: 0; top: 50%; transform: translate(50%, -50%); width: 12px; height: 12px; background: white; border: 3px solid #64748B; border-radius: 50%; z-index: 5; }}
    .roadmap-grid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 15px; }}
    .roadmap-column {{ display: flex; flex-direction: column; gap: 12px; }}
    
    .tag {{ display: inline-block; padding: 2px 8px; border-radius: 12px; font-size: 10px; margin-top: 8px; font-weight: 700; }}
    .tag-automation {{ background: #FCE7F3; color: #DB2777; }}
    .tag-analytics {{ background: #FEF3C7; color: #D97706; }}
    .tag-genai {{ background: #E0F2FE; color: #0284C7; }}

    .prog-bg {{ background: {border_val}; height: 8px; border-radius: 10px; margin-top: 15px; overflow: hidden; }}
    .prog-fill {{ height: 100%; background: linear-gradient(90deg, #2563EB, #06B6D4); border-radius: 10px; }}
    .status-pill {{ display: inline-flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; color: {text_sub}; }}
    .dot-live {{ width: 8px; height: 8px; background: #22C55E; border-radius: 50%; }}
    .dot-progress {{ width: 8px; height: 8px; background: #F59E0B; border-radius: 50%; }}
    .dot-pipeline {{ width: 8px; height: 8px; background: #94A3B8; border-radius: 50%; }}
    </style>
""", unsafe_allow_html=True)

# 4. Helper Render Functions
def render_metric_card(val, label, sub_label, icon_svg, icon_color):
    return f"""<div class="metric-card" style="padding:25px; min-height:220px;"><div style="color:{icon_color}; margin-bottom:15px;">{icon_svg}</div><div style="font-size:48px; font-weight:800; color:{text_main}; line-height:1;">{val}</div><div style="font-size:20px; font-weight:700; color:{text_main}; margin-top:5px;">{label}</div><div style="font-size:14px; color:{text_sub};">{sub_label}</div></div>"""

def render_value_card(icon, title, subtitle, amount, progress):
    return f"""<div class="value-card" style="padding:24px;"><div style="display:flex; justify-content:space-between;"><div style="display:flex; gap:12px;"><div style="background:rgba(30, 64, 175, 0.1); padding:10px; border-radius:10px; font-size:24px;">{icon}</div><div><div style="font-weight:700; color:{text_main};">{title}</div><div style="font-size:12px; color:{text_sub};">{subtitle}</div></div></div><div style="font-size:20px; font-weight:800; color:{primary_glow};">{amount}</div></div><div class="prog-bg"><div class="prog-fill" style="width:{progress}%;"></div></div></div>"""

def render_portfolio_project(title, ai_type, status, year, value, desc="Project details...", metrics="N/A"):
    tag_class = f"tag-{'automation' if ai_type=='Automation' else 'analytics' if ai_type=='Advanced Analytics' else 'genai'}"
    dot_class = f"dot-{'live' if status=='Live' else 'progress' if status=='In Progress' else 'pipeline'}"
    return f"""
    <div class="portfolio-card" style="padding:20px; margin-bottom:10px; min-height:160px;">
        <div class="info-popup">
            <div style="font-weight:800; color:{primary_glow}; margin-bottom:8px;">{title}</div>
            <div style="font-size:12px; color:{text_sub}; margin-bottom:12px; line-height:1.4;">{desc}</div>
            <div style="background:rgba(0,0,0,0.2); padding:10px; border-radius:8px;">
                <div style="font-size:10px; font-weight:700; text-transform:uppercase; color:{text_sub};">Impact Metrics</div>
                <div style="font-size:13px; font-weight:700; color:{text_main};">{metrics}</div>
            </div>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:flex-start;">
            <div style="font-weight:700; color:{text_main}; font-size:15px; line-height:1.2;">{title}</div>
            <div style="color:#CBD5E1;">⌄</div>
        </div>
        <div style="display:flex; gap:10px; align-items:center; margin-top:10px;">
            <span class="tag {tag_class}">{ai_type}</span>
            <div class="status-pill"><div class="{dot_class}"></div> {status}</div>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:20px;">
            <div style="font-size:14px; color:{text_sub}; font-weight:500;">{year}</div>
            <div style="font-size:18px; font-weight:800; color:{primary_glow};">{value}</div>
        </div>
    </div>"""

# --- VIEW LOGIC ---
if st.session_state.view == "Management":
    # Enhanced Animated Header
    st.markdown(f"""
        <div class="management-header">
            <div style="display:flex; align-items:center; gap:20px;">
                <div style="font-size:50px;">📂</div>
                <div>
                    <h1 style="margin:0; font-weight:900; color:white;">Data Management</h1>
                    <p style="margin:0; opacity:0.9; font-weight:500;">Portfolio Master Control & AI Logic Editor</p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    col_left, col_right = st.columns([0.35, 0.65])
    
    with col_left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown(f'<h3 style="color:{text_main}; margin-top:0;">✨ Add New Project</h3>', unsafe_allow_html=True)
        with st.form("add_form", clear_on_submit=True):
            t = st.text_input("Project Title", placeholder="e.g. Demand Forecaster AI")
            f = st.selectbox("Function", ["Customer Service", "Planning", "Logistics", "Safety", "IDEA"])
            a = st.selectbox("AI Type", ["Automation", "Advanced Analytics", "GenAI"])
            s = st.selectbox("Status", ["Live", "In Progress", "Pipeline"])
            y = st.selectbox("Year", ["FY25", "FY26", "FY27", "FY28", "FY29", "FY30"])
            v = st.text_input("Value", placeholder="e.g. $2.5M")
            d = st.text_area("Description", placeholder="Describe the AI impact...")
            m = st.text_input("Metrics", placeholder="e.g. 20% ROI")
            
            submit = st.form_submit_button("🚀 Save to Portfolio", use_container_width=True)
            if submit:
                if t:
                    new_row = pd.DataFrame([[t, f, a, s, y, v, d, m]], columns=st.session_state.df.columns)
                    st.session_state.df = pd.concat([st.session_state.df, new_row], ignore_index=True)
                    st.session_state.df.to_csv(DATA_FILE, index=False)
                    st.toast(f"Success! {t} added.", icon="✅")
                    st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div style="margin-top:20px;"></div>', unsafe_allow_html=True)

        st.markdown('<div class="glass-card" style="border-left: 5px solid #EF4444;">', unsafe_allow_html=True)
        st.markdown(f'<h3 style="color:{text_main}; margin-top:0;">🗑️ Delete Entry</h3>', unsafe_allow_html=True)
        project_list = st.session_state.df['title'].tolist()
        to_delete = st.selectbox("Select Project to Remove", ["-- Select --"] + project_list, label_visibility="collapsed")
        
        if st.button("Delete Permanentally", use_container_width=True, type="secondary"):
            if to_delete != "-- Select --":
                st.session_state.df = st.session_state.df[st.session_state.df['title'] != to_delete].reset_index(drop=True)
                st.session_state.df.to_csv(DATA_FILE, index=False)
                st.toast(f"Removed {to_delete}", icon="🗑️")
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="glass-card" style="height:100%;">', unsafe_allow_html=True)
        st.markdown(f'<h3 style="color:{text_main}; margin-top:0;">📊 Live Portfolio Preview</h3>', unsafe_allow_html=True)
        st.data_editor(
            st.session_state.df, 
            use_container_width=True, 
            height=660,
            num_rows="dynamic",
            column_config={
                "value": st.column_config.TextColumn("Value 💰"),
                "status": st.column_config.SelectboxColumn("Status", options=["Live", "In Progress", "Pipeline"]),
                "ai_type": st.column_config.SelectboxColumn("AI Type", options=["Automation", "Advanced Analytics", "GenAI"])
            }
        )
        st.markdown('</div>', unsafe_allow_html=True)

else:
    # --- DASHBOARD TABS ---
    tab_overview, tab_roadmap, tab_strategic, tab_projects = st.tabs(["📊 Overview", "🗺️ Roadmap", "🧬 Strategic View", "🗂️ Project Portfolio"])

    # --- OVERVIEW TAB ---
    with tab_overview:
        st.markdown(f"""<div style="text-align:center; padding: 40px 0;"><h1 style="font-size:65px; font-weight:900; color:{text_main}; margin-bottom:0;">Supply Chain AI</h1><h1 style="font-size:65px; font-weight:900; background: linear-gradient(90deg, #2563EB, #06B6D4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-top:-15px;">Productivity Portfolio</h1><p style="font-size:20px; color:{text_sub}; font-weight:500;">FY25–FY30 Roadmap & Value Unlock</p></div>""", unsafe_allow_html=True)
        col1, col2, col3, col4, col5 = st.columns(5)
        icon_projects = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><line x1="3" y1="9" x2="21" y2="9"></line><line x1="3" y1="15" x2="21" y2="15"></line><line x1="9" y1="3" x2="9" y2="21"></line><line x1="15" y1="3" x2="15" y2="21"></line></svg>'
        icon_value = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="1" x2="12" y2="23"></line><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path></svg>'
        with col1: st.markdown(render_metric_card("55", "Total Projects", "Across Portfolio", icon_projects, "#64748B"), unsafe_allow_html=True)
        with col2: st.markdown(render_metric_card("$100.0M", "Value Unlocked", "Projected Impact", icon_value, "#64748B"), unsafe_allow_html=True)
        with col3: st.markdown(render_metric_card("9", "projects", "Automation", icon_projects, "#DB2777"), unsafe_allow_html=True)
        with col4: st.markdown(render_metric_card("14", "projects", "Analytics", icon_projects, "#D97706"), unsafe_allow_html=True)
        with col5: st.markdown(render_metric_card("8", "projects", "GenAI", icon_projects, "#0284C7"), unsafe_allow_html=True)
        st.markdown(f"""<div style="display: flex; justify-content: center; gap: 30px; margin-top: 40px;"><div><span class="legend-bullet" style="background: #DB2777;"></span><span style="color:{text_sub}; font-weight:600;">Automation</span></div><div><span class="legend-bullet" style="background: #D97706;"></span><span style="color:{text_sub}; font-weight:600;">Advanced Analytics</span></div><div><span class="legend-bullet" style="background: #0284C7;"></span><span style="color:{text_sub}; font-weight:600;">GenAI</span></div></div>""", unsafe_allow_html=True)

    # --- ROADMAP TAB ---
    with tab_roadmap:
        st.markdown(f"""<div style="text-align:center; margin-top:30px;"><h1 style="font-size:42px; font-weight:800; color:{text_main};">Value Unlocked</h1><p style="color:{text_sub}; margin-bottom:30px;">Projected value creation across supply chain functions through FY30</p><div style="display: flex; justify-content: center;"><div class="hero-card" style="width: 400px;"><div style="font-size: 72px; font-weight: 900; color: #1D4ED8;">$100.0M</div><div style="font-size: 20px; font-weight: 700; color: {text_sub}; text-transform: uppercase; letter-spacing: 1px;">Total Portfolio Value</div></div></div></div>""", unsafe_allow_html=True)
        vcol1, vcol2, vcol3 = st.columns(3)
        with vcol1: st.markdown(render_value_card("👥", "Customer Service", "Order automation & agent assist", "$11.0M", 45), unsafe_allow_html=True)
        with vcol2: st.markdown(render_value_card("📈", "Planning", "Cash opportunity through optimization", "$26.0M", 65), unsafe_allow_html=True)
        with vcol3: st.markdown(render_value_card("📦", "Logistics", "Inventory & distribution optimization", "$35.0M", 85), unsafe_allow_html=True)
        st.markdown('<div style="margin-top:20px;"></div>', unsafe_allow_html=True)
        scol1, scol2, scol3 = st.columns([0.5, 1, 0.5])
        with scol2:
            inner_col1, inner_col2 = st.columns(2)
            with inner_col1: st.markdown(render_value_card("🛡️", "Safety", "Computer vision monitoring", "$3.0M", 20), unsafe_allow_html=True)
            with inner_col2: st.markdown(render_value_card("💡", "IDEA", "Future innovation pipeline", "$25.0M", 60), unsafe_allow_html=True)
        st.markdown(f'<h1 style="text-align:center; margin-top:80px; font-size:52px; font-weight:800; color:{text_main};">Implementation Roadmap</h1>', unsafe_allow_html=True)
        st.markdown(f"""<div class="timeline-header"><div class="year-box" style="background: #22C55E;">FY25<div style="font-size:10px; font-weight:400;">Deployed</div></div><div class="year-box" style="background: #F59E0B;">FY26<div style="font-size:10px; font-weight:400;">In Progress</div></div><div class="year-box" style="background: #F59E0B;">FY27<div style="font-size:10px; font-weight:400;">In Progress</div></div><div class="year-box" style="background: #64748B;">FY28<div style="font-size:10px; font-weight:400;">Pipeline</div></div><div class="year-box" style="background: #64748B;">FY29<div style="font-size:10px; font-weight:400;">Pipeline</div></div><div class="year-box" style="background: #64748B;">FY30<div style="font-size:10px; font-weight:400;">Pipeline</div></div></div><div class="timeline-track"><div class="track-seg" style="background:#22C55E;"><div class="dot" style="border-color:#22C55E"></div></div><div class="track-seg" style="background:linear-gradient(90deg, #22C55E, #F59E0B);"><div class="dot" style="border-color:#F59E0B"></div></div><div class="track-seg" style="background:#F59E0B;"><div class="dot" style="border-color:#F59E0B"></div></div><div class="track-seg"><div class="dot"></div></div><div class="track-seg"><div class="dot"></div></div><div class="track-seg"><div class="dot"></div></div></div>""", unsafe_allow_html=True)
        st.markdown(f"""<div class="roadmap-grid"><div class="roadmap-column"><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Order Entry</div><div class="tag tag-automation">Automation</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Scheduling Attainment</div><div class="tag tag-analytics">Advanced Analytics</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Inventory Optimization</div><div class="tag tag-analytics">Advanced Analytics</div></div></div><div class="roadmap-column"><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Quotations & Returns</div><div class="tag tag-automation">Automation</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Delivery Note Creation</div><div class="tag tag-automation">Automation</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Order Block Removal</div><div class="tag tag-automation">Automation</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Agent Assist (MTS/MTO)</div><div class="tag tag-genai">GenAI</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">LA Confirmation</div><div class="tag tag-automation">Automation</div></div></div><div class="roadmap-column"><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Price Verification</div><div class="tag tag-analytics">Advanced Analytics</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Obsolete PN Tool</div><div class="tag tag-analytics">Advanced Analytics</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Phase 3 Order Intake</div><div class="tag tag-automation">Automation</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Polaris: E2E Planning</div><div class="tag tag-genai">GenAI</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Exception Messages</div><div class="tag tag-analytics">Advanced Analytics</div></div></div><div class="roadmap-column"><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Quality Assist Agent</div><div class="tag tag-genai">GenAI</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Statistical Modelling</div><div class="tag tag-analytics">Advanced Analytics</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Real-time Tracking</div><div class="tag tag-genai">GenAI</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Computer Vision DC</div><div class="tag tag-analytics">Advanced Analytics</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Lot Size Optimization</div><div class="tag tag-analytics">Advanced Analytics</div></div></div><div class="roadmap-column"><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Master Data Governance</div><div class="tag tag-genai">GenAI</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Channel Prescription</div><div class="tag tag-genai">GenAI</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Drop Shipment</div><div class="tag tag-automation">Automation</div></div></div><div class="roadmap-column"><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">Customer Sentiment</div><div class="tag tag-genai">GenAI</div></div><div class="roadmap-project-card" style="padding:15px;"><div style="font-weight:600;">CoPQ</div><div class="tag tag-analytics">Advanced Analytics</div></div></div></div>""", unsafe_allow_html=True)

    # --- STRATEGIC VIEW TAB ---
    with tab_strategic: 
        st.markdown(f'<h1 style="text-align:center; margin-top:20px; color:{text_main};">Strategic Roadmap</h1><p style="text-align:center; color:{text_sub}; margin-bottom:40px;">Tracking our transformation from legacy infrastructure to autonomous AI</p>', unsafe_allow_html=True)

        capability_data = pd.DataFrame([
            {"Date": "2025-07", "Index": 10, "Task": "Finalize IT Assets", "Status": "Completed"},
            {"Date": "2025-08", "Index": 25, "Task": "Supplier Data Stabilization", "Status": "Completed"},
            {"Date": "2025-10", "Index": 40, "Task": "AWS Cloud Integration", "Status": "In-Progress"},
            {"Date": "2025-12", "Index": 55, "Task": "Schedule Attainment Go-Live", "Status": "In-Progress"},
            {"Date": "2026-03", "Index": 70, "Task": "Freight & Tracking Dashboards", "Status": "Future"},
            {"Date": "2026-06", "Index": 85, "Task": "Predictive Action Engines", "Status": "Future"},
            {"Date": "2027-01", "Index": 100, "Task": "Digital Twin Simulations", "Status": "Future"},
        ])
        capability_data['Date'] = pd.to_datetime(capability_data['Date'])

        s1, s2, s3 = st.columns(3)
        with s1: st.markdown(f'<div style="text-align:center; border-bottom: 4px solid #10B981; padding-bottom:10px;"><span style="color:#10B981; font-weight:bold;">● COMPLETED</span><br><small style="color:{text_sub}">Infrastructure Ready</small></div>', unsafe_allow_html=True)
        with s2: st.markdown(f'<div style="text-align:center; border-bottom: 4px solid #0EA5E9; padding-bottom:10px;"><span style="color:#0EA5E9; font-weight:bold;">▶ IN-PROGRESS</span><br><small style="color:{text_sub}">Integration Active</small></div>', unsafe_allow_html=True)
        with s3: st.markdown(f'<div style="text-align:center; border-bottom: 4px solid #94A3B8; padding-bottom:10px;"><span style="color:#94A3B8; font-weight:bold;">○ FUTURE</span><br><small style="color:{text_sub}">AI Scaling</small></div>', unsafe_allow_html=True)

        area = alt.Chart(capability_data).mark_area(
            line={'color':'#0EA5E9', 'width':3},
            color=alt.Gradient(gradient='linear', stops=[alt.GradientStop(color='#0EA5E9', offset=0), alt.GradientStop(color=card_bg, offset=1)], x1=1, x2=1, y1=1, y2=0),
            opacity=0.3, interpolate='monotone'
        ).encode(
            x=alt.X('Date:T', axis=alt.Axis(title=None, format="%b %Y", grid=True, labelColor=text_sub, tickColor='#CBD5E1')),
            y=alt.Y('Index:Q', axis=alt.Axis(title="Capability Index %", values=[0, 25, 50, 75, 100], grid=True, labelColor=text_sub, titleColor=text_sub))
        )

        points = alt.Chart(capability_data).mark_circle(size=250, opacity=1, stroke=text_main, strokeWidth=1).encode(
            x='Date:T', y='Index:Q',
            color=alt.Color('Status:N', scale=alt.Scale(domain=['Completed', 'In-Progress', 'Future'], range=['#10B981', '#0EA5E9', '#94A3B8']), legend=None),
            tooltip=['Task', 'Status', 'Date']
        )

        text_labels = points.mark_text(align='left', baseline='middle', dx=15, dy=-10, fontSize=12, fontWeight="bold").encode(text='Task:N', color=alt.value(text_main))
        today_line = alt.Chart(pd.DataFrame([{'Date': '2026-01-30'}])).mark_rule(color='#EF4444', strokeDash=[5,5], size=2).encode(x='Date:T')
        final_wave_chart = (area + points + text_labels + today_line).properties(height=500, background='transparent').configure_view(strokeOpacity=0)

        st.markdown(f'<div class="value-card" style="padding:40px; margin-top:20px;">', unsafe_allow_html=True)
        st.altair_chart(final_wave_chart, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # --- Transformation Phases Cards ---
        st.markdown(f"<h3 style='margin-top:40px; color:{text_main};'>Transformation Phases</h3>", unsafe_allow_html=True)
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            st.markdown(f"""
                <div class="phase-card" style="padding:25px; min-height:180px; border-top: 5px solid #10B981;">
                    <div style="display:flex; align-items:center; gap:10px; margin-bottom:15px;">
                        <div style="width:15px; height:15px; background:#10B981; border-radius:50%;"></div>
                        <span style="font-size:22px; font-weight:800;">Foundation</span>
                    </div>
                    <p style="font-size:14px; color:{text_sub}; line-height:1.5;">
                        Eliminating manual data silos. Supplier data and master IT assets are now fully digitized.
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
        with col_b:
            st.markdown(f"""
                <div class="phase-card" style="padding:25px; min-height:180px; border-top: 5px solid #0EA5E9;">
                    <div style="display:flex; align-items:center; gap:10px; margin-bottom:15px;">
                        <div style="width:15px; height:15px; background:#0EA5E9; border-radius:50%;"></div>
                        <span style="font-size:22px; font-weight:800;">Acceleration</span>
                    </div>
                    <p style="font-size:14px; color:{text_sub}; line-height:1.5;">
                        Currently connecting production schedules to AWS Cloud for real-time visibility.
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
        with col_c:
            st.markdown(f"""
                <div class="phase-card" style="padding:25px; min-height:180px; border-top: 5px solid #94A3B8;">
                    <div style="display:flex; align-items:center; gap:10px; margin-bottom:15px;">
                        <div style="width:15px; height:15px; background:#94A3B8; border-radius:50%;"></div>
                        <span style="font-size:22px; font-weight:800;">Optimization</span>
                    </div>
                    <p style="font-size:14px; color:{text_sub}; line-height:1.5;">
                        The final frontier: Generative AI twins predicting supply chain disruptions before they occur.
                    </p>
                </div>
            """, unsafe_allow_html=True)

    # --- PROJECT PORTFOLIO TAB ---
    with tab_projects:
        st.markdown(f'<h1 style="text-align:center; font-size:42px; font-weight:800; margin-bottom:5px; color:{text_main};">Project Portfolio</h1>', unsafe_allow_html=True)
        st.markdown(f'<p style="text-align:center; color:{text_sub}; margin-bottom:40px;">{len(st.session_state.df)} projects across 5 supply chain functions</p>', unsafe_allow_html=True)
        
        f1, f2 = st.columns(2)
        with f1:
            st.markdown('<p class="filter-label">Function:</p>', unsafe_allow_html=True)
            sel_func = st.pills("", ["All", "Customer Service", "Planning", "Logistics", "Safety", "IDEA"], key="filt_func", label_visibility="collapsed")
        with f2:
            st.markdown('<p class="filter-label">AI Type:</p>', unsafe_allow_html=True)
            sel_ai = st.pills("", ["All", "Automation", "Advanced Analytics", "GenAI"], key="filt_ai", label_visibility="collapsed")
        
        f3, f4 = st.columns(2)
        with f3:
            st.markdown('<p class="filter-label">Status:</p>', unsafe_allow_html=True)
            sel_stat = st.pills("", ["All", "Live", "In Progress", "Pipeline"], key="filt_stat", label_visibility="collapsed")
        with f4:
            st.markdown('<p class="filter-label">Year:</p>', unsafe_allow_html=True)
            sel_year = st.pills("", ["All", "FY25", "FY26", "FY27", "FY28", "FY29", "FY30"], key="filt_year", label_visibility="collapsed")
        
        st.markdown(f"<hr style='border-color:{border_val};'>", unsafe_allow_html=True)

        for func in ["Customer Service", "Planning", "Logistics", "Safety", "IDEA"]:
            func_projects = st.session_state.df[st.session_state.df['function'] == func]
            visible_items = [row for _, row in func_projects.iterrows() if 
                             (sel_func in ["All", None] or row['function'] == sel_func) and 
                             (sel_ai in ["All", None] or row['ai_type'] == sel_ai) and 
                             (sel_stat in ["All", None] or row['status'] == sel_stat) and 
                             (sel_year in ["All", None] or row['year'] == sel_year)]

            if visible_items:
                st.markdown(f'<div style="margin-top:40px; color:{text_main}; font-size:20px; font-weight:700;">{func} <span style="background:{border_val}; padding:2px 8px; border-radius:10px; font-size:14px; color:{text_sub};">{len(visible_items)}</span></div>', unsafe_allow_html=True)
                for idx in range(0, len(visible_items), 4):
                    cols = st.columns(4)
                    for j, item in enumerate(visible_items[idx:idx+4]):
                        with cols[j]: 
                            st.markdown(render_portfolio_project(item['title'], item['ai_type'], item['status'], item['year'], item['value'], item['desc'], item['metrics']), unsafe_allow_html=True)
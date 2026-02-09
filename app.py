import streamlit as st
import pandas as pd
import altair as alt
import os
import re
import math
from datetime import datetime

# 1. Setup Page Configuration
st.set_page_config(page_title="Global Automative - Productivity Portfolio", layout="wide")

# --- DATA PERSISTENCE ---
DATA_FILE = "portfolio_data_master.csv"
MASTER_COLS = ["title", "function", "ai_type", "status", "year", "value", "desc", "metrics", "Region", "Start Date", "End Date"]

def initialize_data():
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE, encoding='latin1')
        df = df[MASTER_COLS]
    else:
        data = [
            ["Finalize IT Assets", "Customer Service", "Automation", "Live", "2025-07-01", "$122,500", "Infrastructure baseline.", "100%", "EMIA", "2025-07-01", "2025-10-31"],
            ["Supplier Data Stabilization", "Logistics", "Automation", "Live", "2025-08-15", "$50,000", "Clean data flow.", "90%", "Global", "2025-08-15", "2025-12-31"],
            ["AWS Cloud Integration", "Planning", "Advanced Analytics", "Live", "2025-10-10", "$80,000", "Cloud migration.", "Done", "Global", "2025-10-10", "2026-03-01"],
            ["Schedule Attainment Go-Live", "Customer Service", "AI", "In Progress", "2025-12-05", "$45,000", "Real-time scheduling.", "CSAT +20%", "EMIA", "2025-12-05", "2026-06-30"],
            ["Freight & Tracking Dashboards", "Logistics", "Advanced Analytics", "In Progress", "2026-03-01", "$0", "Tracking.", "40% faster", "EMIA", "2026-03-01", "2026-09-01"],
            ["Predictive Action Engines", "Planning", "AI", "Prioritized", "2026-06-15", "$30,000", "ML engines.", "Value $2M", "Global", "2026-06-15", "2027-02-15"],
            ["Digital Twin Simulations", "Global", "AI", "Pipeline", "2027-01-20", "$200,000", "Full twin.", "Scaling", "Global", "2027-01-20", "2027-12-31"]
        ]
        df = pd.DataFrame(data, columns=MASTER_COLS)
        df.to_csv(DATA_FILE, index=False)
    
    df['Start Date'] = pd.to_datetime(df['Start Date'], errors='coerce')
    df['End Date'] = pd.to_datetime(df['End Date'], errors='coerce')
    return df

if "df" not in st.session_state:
    st.session_state.df = initialize_data()

if "expanded_groups" not in st.session_state:
    st.session_state.expanded_groups = set()

if "edit_index" not in st.session_state:
    st.session_state.edit_index = None

# 2. Theme Reference
primary_glow = "#0EA5E9" 
bg_color, card_bg, text_main, text_sub, border_val = "#F8FAFC", "#FFFFFF", "#0F172A", "#64748B", "#E2E8F0"
glow_color = "rgba(14, 165, 233, 0.2)"

if "view" not in st.session_state: st.session_state.view = "Dashboard"

# --- GLOBAL HELPER FUNCTIONS ---
def parse_currency(value_str):
    try:
        clean = re.sub(r'[^\d.MK]', '', str(value_str).upper())
        if 'M' in clean: return float(clean.replace('M', '')) * 1_000_000
        if 'K' in clean: return float(clean.replace('K', '')) * 1_000
        return float(clean.replace(',', ''))
    except: return 0.0

def format_currency_short(val):
    if val >= 1_000_000: return f"${val/1_000_000:.1f}M"
    if val >= 1_000: return f"${val/1_000:.0f}K"
    return f"${val:.0f}"

def render_portfolio_card_header(row):
    reg_val = str(row['Region']).upper()
    reg_class = "reg-emia" if "EMIA" in reg_val else "reg-amer" if "AMER" in reg_val else "reg-apac" if "APAC" in reg_val else "reg-global"
    stat_raw = str(row['status']).lower().replace(" ", "")
    stat_class = "stat-live" if "live" in stat_raw else "stat-inprogress" if "inprogress" in stat_raw else "stat-prioritized" if "prioritized" in stat_raw else "stat-pipeline"
    ai_type = str(row['ai_type'])
    if "Automation" in ai_type: ai_color = "#EC4899"
    elif "Analytics" in ai_type: ai_color = "#B45309"
    elif "AI" == ai_type: ai_color = "#0EA5E9"
    else: ai_color = "#A855F7"
    beat_effect = "status-heartbeat" if "prioritized" in stat_raw else ""
    return f"""
    <div class="portfolio-card-top portfolio-zoom-glow">
        <div class="card-title">{row["title"]}</div>
        <div style="margin-bottom: 15px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
            <span class="reg-badge {reg_class}">{row["Region"]}</span>
            <span class="stat-text {stat_class} {beat_effect}">● {row["status"]}</span>
            <span style="background: {ai_color}15; color: {ai_color}; padding: 4px 10px; border-radius: 10px; font-size: 11px; font-weight: 800; border: 1px solid {ai_color}30;">{ai_type}</span>
        </div>
        <div style="display: flex; justify-content: space-between; align-items: baseline;">
            <div style="font-size: 14px; color: {text_sub}; font-weight: 700;">{row["year"]}</div>
            <div class="card-val-text">{row["value"]}</div>
        </div>
    </div>
    """

def render_compact_overview_card(df_subset, label, color):
    icons = {
        "Automation": '<path d="M12 2v4m0 12v4M4.93 4.93l2.83 2.83m8.48 8.48l2.83 2.83M2 12h4m12 0h4M4.93 19.07l2.83-2.83m8.48-8.48l2.83-2.83M12 7a5 5 0 100 10 5 5 0 000-10z"/>',
        "Analytics": '<line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line>',
        "AI": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>',
        "Analytics / AI": '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>',
        "Total Projects": '<rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><line x1="3" y1="9" x2="21" y2="9"></line><line x1="3" y1="15" x2="21" y2="15"></line><line x1="9" y1="3" x2="9" y2="21"></line><line x1="15" y1="3" x2="15" y2="21"></line>',
        "Value Unlocked": '<circle cx="12" cy="12" r="10"></circle><path d="M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8"></path><path d="M12 6v2m0 8v2"></path>'
    }
    icon_inner = icons.get(label.replace(" Projects", ""), icons["Total Projects"])
    icon_svg = f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">{icon_inner}</svg>'
    total_val = df_subset['value'].apply(parse_currency).sum()
    main_display = format_currency_short(total_val) if "Value" in label else str(len(df_subset))
    regions = ["EMIA", "APAC", "AMER", "Global"]
    reg_html = f'<div style="margin-top:auto; border-top: 1px solid {border_val}; padding-top: 10px;">'
    for i in range(0, len(regions), 2):
        reg_html += '<div style="display: flex; justify-content: space-between; margin-bottom: 2px;">'
        for name in regions[i:i+2]:
            r_df = df_subset[df_subset['Region'].str.contains(name, case=False, na=False)]
            val_display = format_currency_short(r_df['value'].apply(parse_currency).sum()) if "Value" in label else f"{len(r_df)}"
            reg_html += f'<div class="ov-region-item"><span style="color:#000000; font-weight:700;">{name}: </span><span class="reg-count-clean">{val_display}</span></div>'
        reg_html += '</div>'
    reg_html += '</div>'
    html = f"""
    <div class="metric-card ov-card-mini">
        <div style="display:flex; justify-content:flex-end;">
            <div style="padding:4px; background:{color}15; border-radius:6px;">{icon_svg}</div>
        </div>
        <div style="flex-grow: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; margin-top: -15px;">
            <div style="font-size:38px; font-weight:900; color:{text_main}; line-height:1;">{main_display}</div>
            <div style="font-size:15px; font-weight:800; color:{color}; margin-top: 5px;">{label}</div>
        </div>
        {reg_html}
    </div>
    """
    return html

# 3. Enhanced CSS Injection
st.markdown(f"""
    <style>
    [data-testid="stAppViewContainer"] {{ background-color: {bg_color}; color: {text_main}; }}
    header, footer {{ visibility: hidden; }}
    [data-testid="stHeader"] {{ height: 0px; }}
    .block-container {{ padding-top: 0.5rem; }}
    
    /* --- ATTRACTIVE TAB STYLING --- */
    .stTabs [data-baseweb="tab-list"] {{ 
        gap: 20px; 
        justify-content: center; 
        background-color: transparent; 
        padding: 10px 20px;
        border-radius: 50px;
    }}
    .stTabs [data-baseweb="tab"] {{ 
        height: 50px;
        white-space: pre;
        background-color: #FFFFFF;
        border-radius: 25px;
        padding: 0px 25px;
        font-weight: 700; 
        font-size: 16px; 
        color: #64748B;
        border: 1px solid #E2E8F0;
        transition: all 0.3s ease;
        margin: 0 5px;
    }}
    .stTabs [data-baseweb="tab"]:hover {{
        color: {primary_glow};
        border-color: {primary_glow};
        transform: translateY(-2px);
    }}
    .stTabs [aria-selected="true"] {{
        background-color: {primary_glow} !important;
        color: white !important;
        border: none !important;
        box-shadow: 0 10px 20px {glow_color};
    }}

    /* --- ATTRACTIVE NAV BUTTONS --- */
    .stButton > button {{
        border-radius: 12px;
        font-weight: 700;
        transition: all 0.3s ease;
    }}
    div[data-testid="column"] > div > div > div > div.stButton > button {{
        background: white;
        color: {primary_glow};
        border: 2px solid {primary_glow};
        padding: 10px 20px;
        text-align: center !important;
    }}
    div[data-testid="column"] > div > div > div > div.stButton > button:hover {{
        background: {primary_glow};
        color: white;
        box-shadow: 0 8px 15px {glow_color};
        transform: scale(1.05);
    }}

    /* --- PORTFOLIO SPECIFIC STYLES --- */
    .portfolio-function-header {{
        background: linear-gradient(90deg, #0F172A, #1E293B);
        color: white;
        padding: 12px 30px;
        border-radius: 50px;
        font-size: 22px;
        font-weight: 800;
        display: inline-block;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        margin-bottom: 25px;
        border: 1px solid rgba(255,255,255,0.1);
    }}

    .portfolio-zoom-glow {{
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
    }}

    [data-testid="column"]:hover .portfolio-zoom-glow,
    [data-testid="column"]:hover .stExpander {{
        transform: scale(1.03) !important;
        border-color: {primary_glow} !important;
        box-shadow: 0 0 20px {glow_color}, 0 10px 25px rgba(0,0,0,0.1) !important;
        z-index: 10;
    }}

    .metric-card, .roadmap-project-card, .mgmt-card {{ 
        background-color: {card_bg}; border: 1px solid {border_val}; border-radius: 24px; padding: 25px; 
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275); color: {text_main}; box-shadow: 0 4px 15px rgba(0,0,0,0.05); margin-bottom: 20px; 
    }}
    .metric-card:hover, .roadmap-project-card:hover {{ 
        transform: translateY(-8px) scale(1.02); border-color: {primary_glow}; box-shadow: 0 20px 40px {glow_color}; z-index: 10; 
    }}

    @keyframes heartbeat {{
        0% {{ transform: scale(1); box-shadow: 0 0 0 0 rgba(255, 255, 255, 0.7); }}
        50% {{ transform: scale(1.15); box-shadow: 0 0 15px 10px rgba(255, 255, 255, 0); }}
        100% {{ transform: scale(1); box-shadow: 0 0 0 0 rgba(255, 255, 255, 0); }}
    }}
    .status-heartbeat {{
        animation: heartbeat 1.5s infinite;
        background-color: #ca8a04 !important;
        color: white !important;
        border: 2px solid white;
    }}
    
    .ov-card-mini {{ height: 200px; padding: 15px !important; display: flex; flex-direction: column; }}
    .ov-region-item {{ display: flex; align-items: center; gap: 5px; font-size: 11px; flex: 1; }}
    .reg-count-clean {{ font-weight: 800; color: {text_main}; }}
    
    .reg-badge {{ padding: 6px 14px; border-radius: 12px; font-size: 12px; font-weight: 800; display: inline-block; margin-right: 12px; }}
    .reg-emia {{ background: rgba(34, 197, 94, 0.15); color: #16a34a; }}
    .reg-amer {{ background: rgba(168, 85, 247, 0.15); color: #9333ea; }}
    .reg-apac {{ background: rgba(14, 165, 233, 0.15); color: #0284c7; }}
    .reg-global {{ background: rgba(234, 179, 8, 0.15); color: #ca8a04; }}
    
    .stat-text {{ font-size: 14px; font-weight: 700; padding: 2px 8px; border-radius: 8px; }}
    .stat-live {{ color: #16a34a; background: rgba(34, 197, 94, 0.1); }}
    .stat-inprogress {{ color: #0284c7; background: rgba(14, 165, 233, 0.1); }}
    .stat-prioritized {{ color: #ca8a04; background: rgba(234, 179, 8, 0.1); }}
    .stat-pipeline {{ color: #64748b; background: rgba(100, 116, 139, 0.1); }}

    .card-title {{ font-size: 19px; font-weight: 800; margin-bottom: 18px; color: {text_main}; min-height: 48px; line-height: 1.3; overflow: visible; }}
    .card-val-text {{ font-size: 24px; font-weight: 900; color: {primary_glow}; }}
    
    .legend-container {{ display: flex; justify-content: center; gap: 40px; margin-top: 15px; padding: 10px; }}
    .legend-item {{ display: flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 700; color: {text_main}; }}
    .legend-dot {{ height: 10px; width: 10px; border-radius: 50%; }}

    .roadmap-icon-box {{ width: 45px; height: 45px; border-radius: 12px; background: #EEF2FF; display: flex; align-items: center; justify-content: center; color: #3b82f6; }}
    .roadmap-icon-box.circle {{ border-radius: 50%; }}
    .roadmap-progress-bg {{ height: 8px; width: 100%; background: #F1F5F9; border-radius: 4px; margin-top: 15px; overflow: hidden; }}
    .roadmap-progress-fill {{ height: 100%; border-radius: 4px; background: linear-gradient(90deg, #3b82f6, #2dd4bf); }}
    
    .year-header {{ padding: 20px; border-radius: 15px; text-align: center; color: white; margin-bottom: 20px; }}
    
    .roadmap-project-card {{ 
        background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 16px; padding: 18px; margin-bottom: 12px; height: auto; min-height: 140px;
        display: flex; flex-direction: column; justify-content: space-between;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275); 
    }}
    .roadmap-badge {{ padding: 5px 12px; border-radius: 20px; font-size: 11px; font-weight: 800; text-transform: uppercase; width: fit-content; }}

    .status-pill {{ padding: 2px 8px; border-radius: 10px; font-size: 11px; font-weight: 600; }}
    .column-header {{ font-weight: bold; color: #64748B; font-size: 11px; text-transform: uppercase; padding-bottom: 10px; }}

    .total-value-card {{
        background: {card_bg}; border: 2px solid {border_val}; border-radius: 24px; padding: 25px;
        text-align: center; box-shadow: 0 10px 30px rgba(14, 165, 233, 0.1);
        transition: all 0.4s ease;
    }}
    .total-value-card:hover {{ transform: scale(1.02); border-color: {primary_glow}; }}
    .value-main-text {{ font-size: 42px; font-weight: 900; color: {primary_glow}; line-height: 1; }}

    .portfolio-card-top {{
        background-color: white; 
        border: 1px solid {border_val}; 
        border-top-left-radius: 24px; 
        border-top-right-radius: 24px;
        padding: 25px; 
        height: auto;
        min-height: 190px;
        display: flex; 
        flex-direction: column; 
        justify-content: space-between; 
        border-bottom: none;
    }}
    
    .stExpander {{
        background-color: white !important; 
        border: 1px solid {border_val} !important;
        border-top: 1px solid #F1F5F9 !important; 
        border-bottom-left-radius: 24px !important;
        border-bottom-right-radius: 24px !important; 
        margin-top: 0px !important; 
        margin-bottom: 20px !important;
    }}
    
    .stExpander [data-testid="stExpanderDetails"] {{ 
        min-height: auto !important;
        display: flex !important; 
        flex-direction: column !important; 
    }}
    
    .impact-metrics-box {{ 
        background: #F8FAFC; 
        border-radius: 16px; 
        padding: 15px; 
        border: 1px solid #E2E8F0; 
        margin-top: 10px !important;
    }}
    .mgmt-glass {{ background: white; border-radius: 30px; padding: 30px; border: 1px solid #E2E8F0; box-shadow: 0 20px 25px -5px rgba(0,0,0,0.05); }}
    </style>
""", unsafe_allow_html=True)

# 4. GLOBAL HEADER
if st.session_state.view != "Management":
    st.markdown('<div style="text-align:center; padding: 20px 0;"><h1 style="font-size:48px; font-weight:900; margin-bottom: 0px; background: linear-gradient(90deg, #0F172A, #0EA5E9); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Global Automative - Productivity Portfolio</h1></div>', unsafe_allow_html=True)
    
    btn_c1, btn_c2, _ = st.columns([0.15, 0.15, 0.7])
    with btn_c1:
        if st.button("🏠 Home", key="global_home", use_container_width=True): st.session_state.view = "Dashboard"
    with btn_c2:
        if st.button("📂 Data", key="global_data", use_container_width=True): 
            st.session_state.view = "Management"
            st.rerun()

# 5. VIEW ROUTER
if st.session_state.view == "Management":
    col_back, col_title = st.columns([0.15, 0.85])
    if col_back.button("🏠 Back to Home"):
        st.session_state.view = "Dashboard"
        st.rerun()
    col_title.markdown(f'<h1 style="color:white; background:{primary_glow}; padding:15px; border-radius:15px; font-size:24px;">📂 Data Management Hub</h1>', unsafe_allow_html=True)
    
    st.markdown("### ⚙️ Action Console")
    sel_p = st.selectbox("Select Project to Modify", ["-- Select Project to Edit or Delete --"] + st.session_state.df['title'].tolist())
    ac1, ac2, _ = st.columns([0.15, 0.15, 0.7])
    
    if sel_p != "-- Select Project to Edit or Delete --":
        if ac1.button("📝 Edit Project", use_container_width=True): 
            st.session_state.edit_index = st.session_state.df[st.session_state.df['title'] == sel_p].index[0]
        if ac2.button("🗑️ Delete", use_container_width=True):
            idx = st.session_state.df[st.session_state.df['title'] == sel_p].index[0]
            st.session_state.df = st.session_state.df.drop(idx).reset_index(drop=True)
            st.session_state.df[MASTER_COLS].to_csv(DATA_FILE, index=False)
            st.session_state.df = initialize_data()
            st.rerun()

    st.divider()
    col_form, col_table = st.columns([0.45, 0.55])
    
    with col_form:
        defaults = {"title": "", "func": "Planning", "ai": "AI", "stat": "Pipeline", "yr": "FY26", "val": "", "desc": "", "met": "", "reg": "Global", "start": datetime.now(), "end": datetime.now()}
        if st.session_state.edit_index is not None:
            r = st.session_state.df.iloc[st.session_state.edit_index]
            defaults.update({"title": r['title'], "func": r['function'], "ai": r['ai_type'], "stat": r['status'], "yr": r['year'], "val": r['value'], "desc": r['desc'], "met": r['metrics'], "reg": r['Region'], "start": r['Start Date'], "end": r['End Date']})
        
        st.markdown("<div class='mgmt-glass'>", unsafe_allow_html=True)
        st.markdown(f"### {'📝 Edit Project' if st.session_state.edit_index is not None else '✨ Add New Project'}")
        
        f_title = st.text_input("Project Title", value=defaults["title"])
        
        func_opts = ["Customer Service", "Planning", "Logistics", "Global"]
        f_func_sel = st.selectbox("Function", func_opts + ["Other..."], index=func_opts.index(defaults["func"]) if defaults["func"] in func_opts else len(func_opts))
        f_func = st.text_input("Type Custom Function", value=defaults["func"] if defaults["func"] not in func_opts else "") if f_func_sel == "Other..." else f_func_sel
        
        ai_opts = ["Automation", "Advanced Analytics", "AI", "GenAI"]
        f_ai_sel = st.selectbox("AI Type", ai_opts + ["Other..."], index=ai_opts.index(defaults["ai"]) if defaults["ai"] in ai_opts else len(ai_opts))
        f_ai = st.text_input("Type Custom AI Type", value=defaults["ai"] if defaults["ai"] not in ai_opts else "") if f_ai_sel == "Other..." else f_ai_sel
        
        c3, c4 = st.columns(2)
        stat_opts = ["Live", "In Progress", "Prioritized", "Pipeline"]
        clean_stat = str(defaults["stat"]).strip().replace(" ", "")
        stat_idx_map = {"Live": 0, "InProgress": 1, "Prioritized": 2, "Pipeline": 3}
        f_stat = c3.selectbox("Status", stat_opts, index=stat_idx_map.get(clean_stat, 3))
        f_year = c4.text_input("Year", value=defaults["yr"])
        
        f_val = st.text_input("Value Impact ($)", value=defaults["val"])
        f_reg = st.selectbox("Region Scope", ["EMIA", "APAC", "AMER", "Global"], index=["EMIA", "APAC", "AMER", "Global"].index(defaults["reg"]))
        f_desc = st.text_area("Strategic Description", value=defaults["desc"])
        f_met = st.text_input("Impact Metrics", value=defaults["met"])
        
        c5, c6 = st.columns(2)
        f_start = c5.date_input("Start Date", value=defaults["start"] if not pd.isnull(defaults["start"]) else datetime.now())
        f_end = c6.date_input("End Date", value=defaults["end"] if not pd.isnull(defaults["end"]) else datetime.now())
        
        if st.button("🚀 Save Changes", use_container_width=True):
            row_data = [f_title, f_func, f_ai, f_stat, f_year, f_val, f_desc, f_met, f_reg, str(f_start), str(f_end)]
            temp_db = pd.read_csv(DATA_FILE, encoding='latin1')[MASTER_COLS]
            if st.session_state.edit_index is not None: temp_db.iloc[st.session_state.edit_index] = row_data
            else: temp_db = pd.concat([temp_db, pd.DataFrame([row_data], columns=MASTER_COLS)], ignore_index=True)
            temp_db.to_csv(DATA_FILE, index=False)
            st.session_state.df = initialize_data()
            st.success("Synchronized successfully!")
            st.session_state.edit_index = None
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with col_table:
        st.markdown("### 📊 Active Portfolio Table")
        st.dataframe(st.session_state.df[MASTER_COLS], use_container_width=True, height=750)

else:
    tab_overview, tab_roadmap, tab_strategic, tab_charts, tab_projects = st.tabs(["📊 Overview", "🗺️ Roadmap", "🧬 Strategic View", "📈 Gantt Chart", "🗂️ Project Portfolio"])

    # --- TAB: OVERVIEW ---
    with tab_overview:
        df = st.session_state.df
        _, r1c1, r1c2, _ = st.columns([0.5, 1, 1, 0.5])
        with r1c1: st.markdown(render_compact_overview_card(df, "Total Projects", "#64748b"), unsafe_allow_html=True)
        with r1c2: st.markdown(render_compact_overview_card(df, "Value Unlocked", "#1e293b"), unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        with col1: st.markdown(render_compact_overview_card(df[df['ai_type']=="Automation"], "Automation Projects", "#ec4899"), unsafe_allow_html=True)
        with col2: st.markdown(render_compact_overview_card(df[df['ai_type'].str.contains("Analytics", na=False)], "Analytics Projects", "#f59e0b"), unsafe_allow_html=True)
        with col3: st.markdown(render_compact_overview_card(df[df['ai_type']=="AI"], "AI Projects", "#0ea5e9"), unsafe_allow_html=True)
        with col4: st.markdown(render_compact_overview_card(df[df['ai_type'].str.contains("/", na=False)], "Analytics / AI Projects", "#a855f7"), unsafe_allow_html=True)
        st.markdown(f"""<div class="legend-container">
            <div class="legend-item"><span class="legend-dot" style="background: #ec4899;"></span> Automation</div>
            <div class="legend-item"><span class="legend-dot" style="background: #f59e0b;"></span> Analytics</div>
            <div class="legend-item"><span class="legend-dot" style="background: #0ea5e9;"></span> AI</div>
            <div class="legend-item"><span class="legend-dot" style="background: #a855f7;"></span> Analytics / AI</div>
        </div>""", unsafe_allow_html=True)

    # --- TAB: ROADMAP ---
    with tab_roadmap:
        df = st.session_state.df
        total_portfolio_val = df['value'].apply(parse_currency).sum()
        st.markdown('<div style="text-align:center; padding: 20px 0;"><h1 style="font-size:40px; font-weight:900;">Value Unlocked</h1></div>', unsafe_allow_html=True)
        
        def render_roadmap_value_card(label, subtitle, value_str, progress, icon_svg, is_circle=True):
            circle_style = "circle" if is_circle else ""
            return f"""
            <div class="metric-card" style="padding:22px; border-radius: 20px;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                    <div style="display:flex; gap:12px; align-items:center;">
                        <div class="roadmap-icon-box {circle_style}">{icon_svg}</div>
                        <div>
                            <div style="font-size:18px; font-weight:800; color:#0F172A; line-height:1.2;">{label}</div>
                            <div style="font-size:12px; color:#64748B;">{subtitle}</div>
                        </div>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:24px; font-weight:900; color:#2563eb;">{value_str}</div>
                        <div style="font-size:10px; color:#94a3b8; text-transform:uppercase; font-weight:800;">Opportunity</div>
                    </div>
                </div>
                <div class="roadmap-progress-bg"><div class="roadmap-progress-fill" style="width:{progress}%;"></div></div>
            </div>
            """

        reg_icons = {
            "EMIA": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path></svg>',
            "APAC": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path></svg>',
            "AMER": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>',
            "Global": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path></svg>'
        }
        r0c1, r0c2, r0c3, r0c4 = st.columns(4)
        for idx, reg in enumerate(["EMIA", "APAC", "AMER", "Global"]):
            reg_df = df[df['Region'].str.contains(reg, case=False, na=False)]
            reg_val = reg_df['value'].apply(parse_currency).sum()
            prog = int((reg_val / total_portfolio_val * 100)) if total_portfolio_val > 0 else 0
            with [r0c1, r0c2, r0c3, r0c4][idx]: 
                st.markdown(render_roadmap_value_card(reg, f"{reg} Strategy", format_currency_short(reg_val), prog, reg_icons[reg]), unsafe_allow_html=True)

        func_icons = {
            "Customer Service": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>',
            "Planning": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>',
            "Logistics": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><polyline points="12 8 8 12 12 16"></polyline></svg>'
        }
        func_subs = {"Customer Service": "Order automation", "Planning": "Cash opportunity", "Logistics": "Inventory optimization"}
        _, r1c1, r1c2, r1c3, _ = st.columns([0.1, 1, 1, 1, 0.1])
        for idx, func in enumerate(["Customer Service", "Planning", "Logistics"]):
            f_df = df[df['function'] == func]
            fv = f_df['value'].apply(parse_currency).sum()
            prog = int((fv / total_portfolio_val * 100)) if total_portfolio_val > 0 else 0
            with [r1c1, r1c2, r1c3][idx]:
                st.markdown(render_roadmap_value_card(func, func_subs[func], format_currency_short(fv), prog, func_icons[func], is_circle=False), unsafe_allow_html=True)

        st.markdown('<div style="text-align:center; padding: 20px 0;"><h1 style="font-size:40px; font-weight:900;">Implementation Roadmap</h1></div>', unsafe_allow_html=True)
        all_yrs = sorted(df['year'].unique().tolist()); col_ratios = []; year_col_counts = {}
        for yr in all_yrs:
            yr_count = len(df[df['year'] == yr]); cols_needed = 3 if yr in ["FY26", "FY27"] else max(1, math.ceil(yr_count / 3)); year_col_counts[yr] = cols_needed; col_ratios.extend([1] * cols_needed)
        master_cols = st.columns(col_ratios); current_col_idx = 0
        for year in all_yrs:
            year_items = df[df['year'] == year]; num_cols = year_col_counts[year]; yr_status = year_items['status'].iloc[0] if not year_items.empty else "Pipeline"
            color = "#22C55E" if "Live" in yr_status else "#EF4444" if "Prioritized" in yr_status else "#F59E0B" if "Progress" in yr_status else "#64748B"
            split_items = [year_items.iloc[j::num_cols] for j in range(num_cols)]
            for k in range(num_cols):
                with master_cols[current_col_idx]:
                    st.markdown(f'<div class="year-header" style="background:{color};"><div style="font-size:20px; font-weight:900;">{year}</div></div>', unsafe_allow_html=True)
                    for _, row in split_items[k].iterrows():
                        ai_c = {"Automation": "#C2185B", "Advanced Analytics": "#E65100", "AI": "#01579B", "Analytics / AI": "#4A148C"}.get(row['ai_type'], "#37474F")
                        st.markdown(f'<div class="roadmap-project-card"><div style="font-size:13px; font-weight:800; margin-bottom:10px; line-height:1.2;">{row["title"]}</div><div><span class="roadmap-badge" style="background:{ai_c}15; color:{ai_c};">{row["ai_type"]}</span><div style="display:flex; justify-content:flex-end; margin-top:10px; font-size:12px; font-weight:900; color:{primary_glow};">{row["value"]}</div></div></div>', unsafe_allow_html=True)
                current_col_idx += 1

    # --- TAB: STRATEGIC VIEW ---
    with tab_strategic:
        df_strat = st.session_state.df.copy(); df_strat['numeric_value'] = df_strat['value'].apply(parse_currency)
        st.markdown("<p style='font-weight:bold; margin-bottom:5px;'>Strategic Filters:</p>", unsafe_allow_html=True)
        f_c1, f_c2 = st.columns(2)
        with f_c1: sel_ai_strat = st.pills("AI Type", ["All"] + sorted(df_strat['ai_type'].unique().tolist()), key="strat_ai", label_visibility="collapsed")
        with f_c2: sel_reg_strat = st.pills("Region", ["All"] + sorted(df_strat['Region'].unique().tolist()), key="strat_reg", label_visibility="collapsed")
        if sel_ai_strat and sel_ai_strat != "All": df_strat = df_strat[df_strat['ai_type'] == sel_ai_strat]
        if sel_reg_strat and sel_reg_strat != "All": df_strat = df_strat[df_strat['Region'] == sel_reg_strat]
        df_rank = df_strat[df_strat['numeric_value'] > 0].copy().sort_values('numeric_value', ascending=False)
        c_top1, c_top2 = st.columns(2)
        with c_top1:
            st.subheader("Value by Region")
            region_agg = df_strat.groupby('Region')['numeric_value'].sum().reset_index()
            total_val = region_agg['numeric_value'].sum()
            region_agg['percentage'] = (region_agg['numeric_value'] / total_val * 100).round(1).astype(str) + '%'
            donut_chart = alt.Chart(region_agg).encode(theta=alt.Theta("numeric_value:Q", stack=True), color=alt.Color("Region:N", scale=alt.Scale(range=['#16a34a', '#9333ea', '#0284c7', '#ca8a04'])))
            st.altair_chart((donut_chart.mark_arc(innerRadius=80, stroke='#fff') + donut_chart.mark_text(radius=105, fontWeight='bold', fontSize=14, color='black').encode(text="percentage:N")).properties(height=350), use_container_width=True)
        with c_top2:
            st.subheader("Value by AI Type")
            ai_agg = df_strat.groupby('ai_type')['numeric_value'].sum().reset_index(); 
            base_ai = alt.Chart(ai_agg).encode(x=alt.X('ai_type:N', sort='-y', title=None), y=alt.Y('numeric_value:Q', title=None, scale=alt.Scale(domainMin=0)))
            st.altair_chart((base_ai.mark_bar(color='#A855F7', cornerRadiusEnd=8) + base_ai.mark_text(baseline='bottom', dy=-15, fontWeight='bold', fontSize=15, color='black').encode(text=alt.Text("numeric_value:Q", format="$.2s"))).properties(height=350), use_container_width=True)
        st.markdown("---"); l_col, m_col, r_col = st.columns([1, 0.4, 1]); c_step = alt.Step(40)
        with l_col:
            st.markdown("<div style='text-align:left; font-weight:bold; margin-bottom:10px;'>AI Type Context</div>", unsafe_allow_html=True); l_chart = alt.Chart(df_rank).transform_calculate(lbl="format(datum.numeric_value/1000, '.0f') + 'K'").mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4).encode(y=alt.Y('title:N', axis=None, sort=alt.EncodingSortField(field="numeric_value", order='descending')), x=alt.X('numeric_value:Q', title=None, axis=None), color=alt.Color('ai_type:N', legend=alt.Legend(orient='left')), tooltip=['title', 'value'])
            st.altair_chart((l_chart + l_chart.mark_text(align='left', dx=5, fontWeight='bold', color='black').encode(text='lbl:N')).properties(height=c_step), use_container_width=True)
        with m_col:
            st.markdown("<div style='text-align:center; font-weight:bold; margin-bottom:10px;'>Project Title</div>", unsafe_allow_html=True); st.altair_chart(alt.Chart(df_rank).mark_text(fontWeight='bold').encode(y=alt.Y('title:N', axis=None, sort=alt.EncodingSortField(field="numeric_value", order='descending')), text='title:N').properties(height=c_step), use_container_width=True)
        with r_col:
            st.markdown("<div style='text-align:right; font-weight:bold; margin-bottom:10px;'>Region Context</div>", unsafe_allow_html=True); r_chart = alt.Chart(df_rank).transform_calculate(mirr="-datum.numeric_value", lbl="format(datum.numeric_value/1000, '.0f') + 'K'").mark_bar(cornerRadiusTopLeft=4, cornerRadiusBottomLeft=4).encode(y=alt.Y('title:N', axis=None, sort=alt.EncodingSortField(field="numeric_value", order='descending')), x=alt.X('mirr:Q', title=None, axis=None), color=alt.Color('Region:N', legend=alt.Legend(orient='right')), tooltip=['title', 'value'])
            st.altair_chart((r_chart + r_chart.mark_text(align='right', dx=-5, fontWeight='bold', color='black').encode(text='lbl:N')).properties(height=c_step), use_container_width=True)

    # --- TAB: CHARTS ---
    with tab_charts:
        st.markdown('<div style="margin-top:20px;"></div>', unsafe_allow_html=True)
        col_table, col_viz = st.columns([0.55, 0.45], gap="large")
        
        with col_table:
            st.subheader("📋 Data Details")
            h1, h2, h3, h4, h5 = st.columns([0.35, 0.2, 0.15, 0.15, 0.15])
            h1.markdown("<div class='column-header'>Project Detail</div>", unsafe_allow_html=True)
            h2.markdown("<div class='column-header'>Area/Geog</div>", unsafe_allow_html=True)
            h3.markdown("<div class='column-header'>Phase</div>", unsafe_allow_html=True)
            h4.markdown("<div class='column-header'>Window</div>", unsafe_allow_html=True)
            h5.markdown("<div class='column-header'>Value</div>", unsafe_allow_html=True)
            
            df_sorted = st.session_state.df.sort_values(['function', 'title'])
            
            for func in df_sorted['function'].unique():
                is_expanded = func in st.session_state.expanded_groups
                label = f"− {func.upper()}" if is_expanded else f"+ {func.upper()}"
                
                if st.button(label, key=f"btn_chart_{func}"):
                    if is_expanded: st.session_state.expanded_groups.remove(func)
                    else: st.session_state.expanded_groups.add(func)
                    st.rerun()
                
                if is_expanded:
                    for _, row in df_sorted[df_sorted['function'] == func].iterrows():
                        stat_raw = str(row['status']).lower()
                        c = "#64748B"
                        if "progress" in stat_raw: c = "#0EA5E9"
                        elif "prioritized" in stat_raw: c = "#F59E0B"
                        elif "live" in stat_raw: c = "#22C55E"
                        
                        ai_type = str(row['ai_type'])
                        ai_color = "#37474F"
                        if "Automation" in ai_type: ai_color = "#EC4899"
                        elif "Analytics" in ai_type: ai_color = "#B45309"
                        elif "AI" == ai_type: ai_color = "#0EA5E9"
                        elif "GenAI" in ai_type: ai_color = "#A855F7"

                        reg = str(row['Region']).upper()
                        reg_bg, reg_fg = "rgba(100, 116, 139, 0.1)", "#64748b"
                        if "EMIA" in reg: reg_bg, reg_fg = "rgba(34, 197, 94, 0.15)", "#16a34a"
                        elif "AMER" in reg: reg_bg, reg_fg = "rgba(168, 85, 247, 0.15)", "#9333ea"
                        elif "APAC" in reg: reg_bg, reg_fg = "rgba(14, 165, 233, 0.15)", "#0284c7"
                        elif "GLOBAL" in reg: reg_bg, reg_fg = "rgba(234, 179, 8, 0.15)", "#ca8a04"

                        r1, r2, r3, r4, r5 = st.columns([0.35, 0.2, 0.15, 0.15, 0.15])
                        with r1: 
                            st.markdown(f"<div style='padding-left: 15px; border-left: 4px solid {c}; margin-bottom: 5px;'><div style='font-weight: 800; font-size: 14px;'>{row['title']}</div><div style='display: inline-block; background: {ai_color}15; color: {ai_color}; padding: 1px 6px; border-radius: 4px; font-size: 10px; font-weight: 900; border: 1px solid {ai_color}30; margin-top: 2px;'>{ai_type}</div></div>", unsafe_allow_html=True)
                        with r2: 
                            st.markdown(f"<div style='font-size: 12px;'><b>{row['function']}</b><br><span style='background: {reg_bg}; color: {reg_fg}; padding: 1px 6px; border-radius: 4px; font-size: 10px; font-weight: 800;'>{row['Region']}</span></div>", unsafe_allow_html=True)
                        with r3: 
                            st.markdown(f"<span class='status-pill' style='background:{c}22; color:{c};'>{row['status']}</span>", unsafe_allow_html=True)
                        with r4: 
                            s_dt = row['Start Date'].strftime('%b %y') if not pd.isnull(row['Start Date']) else "N/A"
                            e_dt = row['End Date'].strftime('%b %y') if not pd.isnull(row['End Date']) else "N/A"
                            st.markdown(f"<small style='color: #64748B;'>{s_dt} - {e_dt}</small>", unsafe_allow_html=True)
                        with r5: 
                            st.markdown(f"<b style='color: {primary_glow};'>{row['value']}</b>", unsafe_allow_html=True)

        with col_viz:
            st.subheader("🗓️ Gantt Chart")
            # UPDATED LOGIC: Build the chart data list immediately based on st.session_state
            chart_data_list = []
            for func_name in df_sorted['function'].unique():
                subset = df_sorted[df_sorted['function'] == func_name]
                if func_name in st.session_state.expanded_groups:
                    # Expand immediately to individual projects with title names
                    chart_data_list.append(subset.copy())
                else:
                    # Summarized view when collapsed
                    summary = pd.DataFrame([{
                        "title": f"{func_name} (Summary)", 
                        "function": func_name, 
                        "Start Date": subset['Start Date'].min(), 
                        "End Date": subset['End Date'].max(), 
                        "status": "Aggregated", 
                        "value": format_currency_short(subset['value'].apply(parse_currency).sum())
                    }])
                    chart_data_list.append(summary)
            
            if chart_data_list:
                plot_df = pd.concat(chart_data_list).dropna(subset=['Start Date', 'End Date'])
                # Fixed Axis at top with Title Names on Y-Axis
                gantt = alt.Chart(plot_df).mark_bar(cornerRadius=12, height=22).encode(
                    x=alt.X('Start Date:T', title=None, axis=alt.Axis(format='%b %y', orient='top', grid=True, tickCount={'interval': 'month', 'step': 1}, labelAngle=-45)), 
                    x2='End Date:T', 
                    y=alt.Y('title:N', sort=None, title=None, axis=alt.Axis(labelLimit=300)), 
                    color=alt.Color('function:N', scale=alt.Scale(domain=['Customer Service', 'Logistics', 'Planning'], range=['#3182bd', '#e6550d', '#2ca02c']), legend=None), 
                    tooltip=['title', 'function', 'status', 'value']
                ).properties(height=max(400, len(plot_df) * 45))
                
                now_line = alt.Chart(pd.DataFrame({'date': [pd.Timestamp.now()]})).mark_rule(color='red', strokeDash=[4,4], size=2).encode(x='date:T')
                st.altair_chart(gantt + now_line, use_container_width=True)

    # --- TAB: PROJECT PORTFOLIO ---
    with tab_projects:
        st.markdown(f'<h1 style="text-align:center; font-size:42px; font-weight:800; margin-bottom:10px;">Project Portfolio</h1>', unsafe_allow_html=True)
        col_filters, col_value_summary = st.columns([0.65, 0.35])
        with col_filters:
            def compact_filter_ui(label, col_key):
                row_l, row_p = st.columns([0.22, 0.78])
                with row_l: st.markdown(f'<p style="font-weight:800; margin-top:8px;">{label} :</p>', unsafe_allow_html=True)
                with row_p: return st.pills("", ["All"] + sorted(st.session_state.df[col_key].unique().tolist()), key=f"p_{col_key}", label_visibility="collapsed")
            sel_func = compact_filter_ui("Function", "function"); sel_ai = compact_filter_ui("AI Type", "ai_type"); sel_stat = compact_filter_ui("Status", "status"); sel_year = compact_filter_ui("Year", "year"); sel_reg = compact_filter_ui("Region", "Region")
        
        df_p = st.session_state.df.copy()
        if sel_func and sel_func != "All": df_p = df_p[df_p['function'] == sel_func]
        if sel_ai and sel_ai != "All": df_p = df_p[df_p['ai_type'] == sel_ai]
        if sel_stat and sel_stat != "All": df_p = df_p[df_p['status'] == sel_stat]
        if sel_year and sel_year != "All": df_p = df_p[df_p['year'] == sel_year]
        if sel_reg and sel_reg != "All": df_p = df_p[df_p['Region'] == sel_reg]
        
        total_p_val = df_p['value'].apply(parse_currency).sum()
        with col_value_summary: st.markdown(f"""<div class="total-value-card"><div style="font-size: 22px; font-weight: 800; color: {text_main}; margin-bottom: 5px;">Total Portfolio Value</div><div style="font-size: 14px; color: #64748B; margin-bottom: 12px;">Selected Initiatives: {len(df_p)}</div><div class="value-main-text">{format_currency_short(total_p_val)}</div></div>""", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        for func in ["Customer Service", "Planning", "Logistics", "Global"]:
            items = df_p[df_p['function'] == func]
            if not items.empty:
                st.markdown(f'<div class="portfolio-function-header">{func} ({len(items)})</div>', unsafe_allow_html=True)
                
                for i in range(0, len(items), 4):
                    grid_cols = st.columns(4)
                    row_items = items.iloc[i:i+4]
                    for j, (_, row) in enumerate(row_items.iterrows()):
                        with grid_cols[j]:
                            st.markdown(render_portfolio_card_header(row), unsafe_allow_html=True)
                            with st.expander("Details", expanded=False):
                                m_val = str(row['metrics']) if pd.notnull(row['metrics']) and str(row['metrics']).lower() not in ['nan', 'none', ''] else ""
                                st.markdown(f"""
                                <div style="display: flex; flex-direction: column; height: auto;">
                                    <div style="font-size:13px; color:#475569; margin-bottom:15px; padding-top:10px;">
                                        <strong>DESCRIPTION:</strong><br>{row['desc']}
                                    </div>
                                    <div class='impact-metrics-box'>
                                        <span style='font-size:11px; font-weight:800; color:#0369a1; text-transform:uppercase;'>Impact Metrics</span><br>
                                        <span style='font-size:16px; font-weight:900; color:#0c4a6e;'>{m_val}</span>
                                    </div>
                                </div>""", unsafe_allow_html=True)
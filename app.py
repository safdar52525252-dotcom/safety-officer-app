import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import os
import base64
from PIL import Image

# --- CUSTOM WHITE SAFETY HELMET SVG ICON ---
WHITE_HELMET_SVG = """
<svg xmlns="http://w3.org" viewBox="0 0 120 120" width="90" height="90">
  <circle cx="60" cy="60" r="56" fill="#1E293B"/>
  <path d="M25 68 C25 42, 95 42, 95 68 Z" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="2"/>
  <path d="M52 43 L68 43 L66 68 L54 68 Z" fill="#F1F5F9"/>
  <rect x="18" y="67" width="84" height="7" rx="3.5" fill="#E2E8F0"/>
  <path d="M35 74 L42 86 L78 86 L85 74" fill="none" stroke="#94A3B8" stroke-width="2.5"/>
</svg>
"""
HELMET_ICON_URI = "data:image/svg+xml;base64," + base64.b64encode(WHITE_HELMET_SVG.encode("utf-8")).decode("utf-8")

# --- COMPANY & TEAM CONFIGURATION ---
COMPANY_NAME = "S3 Specialized Security Services"
DEFAULT_PM = "Ahmad Ramzan"
DEFAULT_SM = "Abdul Rahaman Hafifi"
DEFAULT_SO = "Waqar Ahmad"

# --- PAGE CONFIGURATION WITH WHITE HELMET ICON ---
st.set_page_config(page_title=f"{COMPANY_NAME} | HSE Portal", page_icon=HELMET_ICON_URI, layout="wide")

# --- USER ACCOUNTS ---
USERS = {
    "admin": {"password": "1234", "role": "Safety Manager", "name": DEFAULT_SM},
    "officer1": {"password": "safety2026", "role": "Safety Officer", "name": DEFAULT_SO}
}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.user_info = {}

# --- LOGIN SCREEN ---
if not st.session_state.logged_in:
    st.markdown(f'<img src="{HELMET_ICON_URI}" width="80">', unsafe_allow_html=True)
    st.title(COMPANY_NAME)
    st.subheader("HSE Safety Officer Portal — Login")
    st.markdown(f"**Project Manager:** {DEFAULT_PM} | **Safety Manager:** {DEFAULT_SM} | **Safety Officer:** {DEFAULT_SO}")
    
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit_login = st.form_submit_button("Sign In")
        
        if submit_login:
            if username in USERS and USERS[username]["password"] == password:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.user_info = USERS[username]
                st.rerun()
            else:
                st.error("❌ Invalid username or password.")
    st.stop()

UPLOAD_DIR = "incident_photos"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- DATABASE SETUP (v3 with Department, Activity & Equipment) ---
def init_db():
    conn = sqlite3.connect("safety_data_v3.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS inspections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    company TEXT,
                    project_manager TEXT,
                    safety_manager TEXT,
                    safety_officer TEXT,
                    department TEXT,
                    activity_type TEXT,
                    equipment_used TEXT,
                    site_location TEXT,
                    ppe_compliance TEXT,
                    housekeeping TEXT,
                    electrical_safety TEXT,
                    fire_extinguishers TEXT,
                    remarks TEXT
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS incidents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    company TEXT,
                    project_manager TEXT,
                    safety_manager TEXT,
                    safety_officer TEXT,
                    department TEXT,
                    activity_type TEXT,
                    equipment_used TEXT,
                    site_location TEXT,
                    incident_type TEXT,
                    severity TEXT,
                    description TEXT,
                    action_taken TEXT,
                    photo_path TEXT
                )''')
    conn.commit()
    conn.close()

init_db()

def save_inspection(data):
    conn = sqlite3.connect("safety_data_v3.db")
    c = conn.cursor()
    c.execute('''INSERT INTO inspections 
                 (date, company, project_manager, safety_manager, safety_officer, department, activity_type, equipment_used, site_location, ppe_compliance, housekeeping, electrical_safety, fire_extinguishers, remarks)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data)
    conn.commit()
    conn.close()

def save_incident(data):
    conn = sqlite3.connect("safety_data_v3.db")
    c = conn.cursor()
    c.execute('''INSERT INTO incidents 
                 (date, company, project_manager, safety_manager, safety_officer, department, activity_type, equipment_used, site_location, incident_type, severity, description, action_taken, photo_path)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data)
    conn.commit()
    conn.close()

def load_data(table_name):
    conn = sqlite3.connect("safety_data_v3.db")
    df = pd.read_sql_query(f"SELECT * FROM {table_name} ORDER BY id DESC", conn)
    conn.close()
    return df

# --- SIDEBAR WITH COMPANY, HELMET & TEAM NAMES ---
st.sidebar.markdown(f'<img src="{HELMET_ICON_URI}" width="65">', unsafe_allow_html=True)
st.sidebar.title(COMPANY_NAME)
st.sidebar.caption("HSE Field Safety Management")
st.sidebar.info(
    f"**Project Manager:** {DEFAULT_PM}\n\n"
    f"**Safety Manager:** {DEFAULT_SM}\n\n"
    f"**Safety Officer:** {DEFAULT_SO}"
)

menu = st.sidebar.radio(
    "Select Module:",
    ["📊 Safety Dashboard", "✅ Daily Site Inspection", "⚠️ Report Incident / Hazard", "📁 Records & Export"]
)

st.sidebar.divider()
if st.sidebar.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.user_info = {}
    st.rerun()

# ==========================================
# 1. SAFETY DASHBOARD
# ==========================================
if menu == "📊 Safety Dashboard":
    st.title(f"{COMPANY_NAME}")
    st.subheader("📊 Live HSE Safety Overview")
    st.caption(f"Project Manager: {DEFAULT_PM} | Safety Manager: {DEFAULT_SM} | Safety Officer: {DEFAULT_SO}")
    
    df_insp = load_data("inspections")
    df_inc = load_data("incidents")

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Site Inspections", len(df_insp))
    col2.metric("Total Incidents / Near-Misses", len(df_inc))
    high_sev = len(df_inc[df_inc["severity"] == "High"]) if not df_inc.empty else 0
    col3.metric("High Severity Alerts", high_sev)

    st.divider()
    st.subheader("Recent Incident Reports")
    if not df_inc.empty:
        st.dataframe(
            df_inc[["date", "department", "activity_type", "equipment_used", "site_location", "incident_type", "severity"]],
            use_container_width=True
        )
    else:
        st.info("No incidents reported yet. Keep up the safe work!")

# ==========================================
# 2. DAILY SITE INSPECTION CHECKLIST
# ==========================================
elif menu == "✅ Daily Site Inspection":
    st.title("✅ Daily Site Safety Inspection")
    st.caption(f"Company: **{COMPANY_NAME}**")
    
    with st.form("inspection_form", clear_on_submit=True):
        st.subheader("1. Project & Management Details")
        col1, col2, col3 = st.columns(3)
        project_manager = col1.text_input("Project Manager Name*", value=DEFAULT_PM)
        safety_manager = col2.text_input("Safety Manager Name*", value=DEFAULT_SM)
        safety_officer = col3.text_input("Safety Officer Name*", value=DEFAULT_SO)
        
        st.subheader("2. Department, Activity & Equipment")
        col4, col5 = st.columns(2)
        department = col4.selectbox(
            "Department*",
            [
                "Security Systems & CCTV",
                "Network & Fiber Optics",
                "Access Control & Barriers",
                "Electrical & Power",
                "Civil & Trenching",
                "Operations & Maintenance",
                "General HSE / Management"
            ]
        )
        site_location = col5.text_input("Site / Area Location*", placeholder="e.g., Gate 2 - Perimeter Wall")
        
        col6, col7 = st.columns(2)
        activity_type = col6.text_input("Type of Activity*", placeholder="e.g., CCTV Pole Installation, Fiber Splicing, Working at Height")
        equipment_used = col7.text_input("Equipment / Tools Used*", placeholder="e.g., Boom Lift, Ladder, Power Drill, Fusion Splicer")

        st.subheader("3. Safety Checklist")
        ppe = st.selectbox("1. Workers wearing required PPE (Helmet, Vest, Boots, Harness)?", ["Pass", "Fail", "N/A"])
        housekeeping = st.selectbox("2. Work area barricaded, walkways clear & housekeeping maintained?", ["Pass", "Fail", "N/A"])
        electrical = st.selectbox("3. Power tools, cables, DB panels & grounding safe?", ["Pass", "Fail", "N/A"])
        fire = st.selectbox("4. Fire extinguishers inspected & accessible?", ["Pass", "Fail", "N/A"])
        remarks = st.text_area("Corrective Actions / Remarks", placeholder="Note any unsafe conditions or permit numbers...")
        
        submitted = st.form_submit_button("Submit Inspection Report")
        if submitted:
            if not project_manager or not safety_manager or not safety_officer or not site_location or not activity_type or not equipment_used:
                st.error("Please fill in all required (*) fields including Department, Activity Type, Equipment Used, and Location.")
            else:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                save_inspection((timestamp, COMPANY_NAME, project_manager, safety_manager, safety_officer, department, activity_type, equipment_used, site_location, ppe, housekeeping, electrical, fire, remarks))
                st.success("✅ Inspection saved successfully!")

# ==========================================

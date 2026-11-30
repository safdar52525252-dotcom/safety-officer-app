import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import os
from PIL import Image

st.set_page_config(page_title="HSE Safety Officer Portal", page_icon="🦺", layout="wide")

UPLOAD_DIR = "incident_photos"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def init_db():
    conn = sqlite3.connect("safety_data.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS inspections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    officer_name TEXT,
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
                    officer_name TEXT,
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
    conn = sqlite3.connect("safety_data.db")
    c = conn.cursor()
    c.execute('''INSERT INTO inspections 
                 (date, officer_name, site_location, ppe_compliance, housekeeping, electrical_safety, fire_extinguishers, remarks)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', data)
    conn.commit()
    conn.close()

def save_incident(data):
    conn = sqlite3.connect("safety_data.db")
    c = conn.cursor()
    c.execute('''INSERT INTO incidents 
                 (date, officer_name, site_location, incident_type, severity, description, action_taken, photo_path)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', data)
    conn.commit()
    conn.close()

def load_data(table_name):
    conn = sqlite3.connect("safety_data.db")
    df = pd.read_sql_query(f"SELECT * FROM {table_name} ORDER BY id DESC", conn)
    conn.close()
    return df

st.sidebar.title("🦺 HSE Safety App")
st.sidebar.markdown("Field Safety Management System")
menu = st.sidebar.radio(
    "Select Module:",
    ["📊 Safety Dashboard", "✅ Daily Site Inspection", "⚠️ Report Incident / Hazard", "📁 Records & Export"]
)

if menu == "📊 Safety Dashboard":
    st.title("📊 Live Safety Overview")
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
        st.dataframe(df_inc[["date", "site_location", "incident_type", "severity", "description"]], use_container_width=True)
    else:
        st.info("No incidents reported yet. Keep up the safe work!")

elif menu == "✅ Daily Site Inspection":
    st.title("✅ Daily Site Safety Inspection")
    with st.form("inspection_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        officer_name = col1.text_input("Safety Officer Name*", placeholder="e.g., Safdar")
        site_location = col2.text_input("Site / Area Location*", placeholder="e.g., Zone B - Main Gate")

        st.subheader("Safety Checklist")
        ppe = st.selectbox("1. Workers wearing required PPE (Helmet, Vest, Boots)?", ["Pass", "Fail", "N/A"])
        housekeeping = st.selectbox("2. Walkways clear & housekeeping maintained?", ["Pass", "Fail", "N/A"])
        electrical = st.selectbox("3. Cables, DB panels & grounding safe?", ["Pass", "Fail", "N/A"])
        fire = st.selectbox("4. Fire extinguishers inspected & accessible?", ["Pass", "Fail", "N/A"])
        remarks = st.text_area("Corrective Actions / Remarks", placeholder="Note any unsafe conditions...")
        
        submitted = st.form_submit_button("Submit Inspection Report")
        if submitted:
            if not officer_name or not site_location:
                st.error("Please fill in Officer Name and Site Location.")
            else:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                save_inspection((timestamp, officer_name, site_location, ppe, housekeeping, electrical, fire, remarks))
                st.success("✅ Inspection saved successfully!")

elif menu == "⚠️ Report Incident / Hazard":
    st.title("⚠️ Incident & Hazard Report")
    with st.form("incident_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        officer_name = col1.text_input("Reported By (Officer Name)*")
        site_location = col2.text_input("Exact Location*")
        
        col3, col4 = st.columns(2)
        incident_type = col3.selectbox("Report Type", ["Near-Miss", "Unsafe Act", "Unsafe Condition", "First Aid Injury", "Property Damage"])
        severity = col4.selectbox("Severity Level", ["Low", "Medium", "High"])
        
        description = st.text_area("What happened? (Detailed Description)*")
        action_taken = st.text_area("Immediate Action Taken")
        uploaded_photo = st.file_uploader("Upload Site Photo (Optional)", type=["jpg", "jpeg", "png"])
        
        submitted = st.form_submit_button("Submit Incident Report")
        if submitted:
            if not officer_name or not site_location or not description:
                st.error("Please complete all required (*) fields.")
            else:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                photo_path = ""
                if uploaded_photo is not None:
                    file_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uploaded_photo.name}"
                    photo_path = os.path.join(UPLOAD_DIR, file_name)
                    with open(photo_path, "wb") as f:
                        f.write(uploaded_photo.getbuffer())
                
                save_incident((timestamp, officer_name, site_location, incident_type, severity, description, action_taken, photo_path))
                st.success("⚠️ Incident report logged!")

elif menu == "📁 Records & Export":
    st.title("📁 Saved Safety Records")
    tab1, tab2 = st.tabs(["Inspection Logs", "Incident Logs"])
    
    with tab1:
        df_insp = load_data("inspections")
        st.dataframe(df_insp, use_container_width=True)
        if not df_insp.empty:
            csv_insp = df_insp.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Download Inspections (CSV)", csv_insp, "inspections_report.csv", "text/csv")
            
    with tab2:
        df_inc = load_data("incidents")
        st.dataframe(df_inc, use_container_width=True)
        if not df_inc.empty:
            csv_inc = df_inc.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Download Incidents (CSV)", csv_inc, "incidents_report.csv", "text/csv")
            
            st.subheader("Attached Site Photos")
            for _, row in df_inc.iterrows():
                if row["photo_path"] and os.path.exists(row["photo_path"]):
                    st.markdown(f"**ID #{row['id']} - {row['site_location']} ({row['date']})**")
                    st.image(Image.open(row["photo_path"]), width=300)
import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import os
from PIL import Image

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="HSE Safety Officer Portal", page_icon="🦺", layout="wide")

# --- USER ACCOUNTS (Edit usernames & passwords here) ---
USERS = {
    "admin": {"password": "1234", "role": "Safety Manager", "name": "Safety Manager"},
    "officer1": {"password": "safety2026", "role": "Safety Officer", "name": "Safdar"}
}

# --- LOGIN SESSION STATE ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.user_info = {}

# --- LOGIN SCREEN ---
if not st.session_state.logged_in:
    st.title("🦺 HSE Safety Portal — Login")
    st.markdown("Please sign in with your authorized credentials to access site safety forms and records.")
    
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

# --- FOLDER FOR UPLOADED PHOTOS ---
UPLOAD_DIR = "incident_photos"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- DATABASE SETUP (SQLite) ---
def init_db():
    conn = sqlite3.connect("safety_data_v2.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS inspections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    project_manager TEXT,
                    safety_manager TEXT,
                    safety_officer TEXT,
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
                    project_manager TEXT,
                    safety_manager TEXT,
                    safety_officer TEXT,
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

# --- HELPER FUNCTIONS ---
def save_inspection(data):
    conn = sqlite3.connect("safety_data_v2.db")
    c = conn.cursor()
    c.execute('''INSERT INTO inspections 
                 (date, project_manager, safety_manager, safety_officer, site_location, ppe_compliance, housekeeping, electrical_safety, fire_extinguishers, remarks)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data)
    conn.commit()
    conn.close()

def save_incident(data):
    conn = sqlite3.connect("safety_data_v2.db")
    c = conn.cursor()
    c.execute('''INSERT INTO incidents 
                 (date, project_manager, safety_manager, safety_officer, site_location, incident_type, severity, description, action_taken, photo_path)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data)
    conn.commit()
    conn.close()

def load_data(table_name):
    conn = sqlite3.connect("safety_data_v2.db")
    df = pd.read_sql_query(f"SELECT * FROM {table_name} ORDER BY id DESC", conn)
    conn.close()
    return df

# --- SIDEBAR NAVIGATION & LOGOUT ---
st.sidebar.title("🦺 HSE Safety App")
st.sidebar.success(f"Logged in as: **{st.session_state.user_info['name']}** ({st.session_state.user_info['role']})")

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
    st.title("📊 Live Safety Overview")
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
            df_inc[["date", "site_location", "project_manager", "safety_manager", "safety_officer", "incident_type", "severity"]],
            use_container_width=True
        )
    else:
        st.info("No incidents reported yet. Keep up the safe work!")

# ==========================================
# 2. DAILY SITE INSPECTION CHECKLIST
# ==========================================
elif menu == "✅ Daily Site Inspection":
    st.title("✅ Daily Site Safety Inspection")
    with st.form("inspection_form", clear_on_submit=True):
        st.subheader("Project & Management Details")
        col1, col2 = st.columns(2)
        project_manager = col1.text_input("Project Manager Name*", placeholder="e.g., Eng. Tariq")
        safety_manager = col2.text_input("Safety Manager Name*", placeholder="e.g., Mr. Khalid")
        
        col3, col4 = st.columns(2)
        safety_officer = col3.text_input("Safety Officer Name*", value=st.session_state.user_info["name"])
        site_location = col4.text_input("Site / Area Location*", placeholder="e.g., Zone B - Main Gate")

        st.subheader("Safety Checklist")
        ppe = st.selectbox("1. Workers wearing required PPE (Helmet, Vest, Boots)?", ["Pass", "Fail", "N/A"])
        housekeeping = st.selectbox("2. Walkways clear & housekeeping maintained?", ["Pass", "Fail", "N/A"])
        electrical = st.selectbox("3. Cables, DB panels & grounding safe?", ["Pass", "Fail", "N/A"])
        fire = st.selectbox("4. Fire extinguishers inspected & accessible?", ["Pass", "Fail", "N/A"])
        remarks = st.text_area("Corrective Actions / Remarks", placeholder="Note any unsafe conditions...")
        
        submitted = st.form_submit_button("Submit Inspection Report")
        if submitted:
            if not project_manager or not safety_manager or not safety_officer or not site_location:
                st.error("Please fill in Project Manager, Safety Manager, Safety Officer, and Site Location.")
            else:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                save_inspection((timestamp, project_manager, safety_manager, safety_officer, site_location, ppe, housekeeping, electrical, fire, remarks))
                st.success("✅ Inspection saved successfully!")

# ==========================================
# 3. INCIDENT & HAZARD REPORTING
# ==========================================
elif menu == "⚠️ Report Incident / Hazard":
    st.title("⚠️ Incident & Hazard Report")
    with st.form("incident_form", clear_on_submit=True):
        st.subheader("Project & Management Details")
        col1, col2 = st.columns(2)
        project_manager = col1.text_input("Project Manager Name*", placeholder="e.g., Eng. Tariq")
        safety_manager = col2.text_input("Safety Manager Name*", placeholder="e.g., Mr. Khalid")
        
        col3, col4 = st.columns(2)
        safety_officer = col3.text_input("Safety Officer Name*", value=st.session_state.user_info["name"])
        site_location = col4.text_input("Exact Location*", placeholder="e.g., Substation Area")
        
        st.subheader("Incident Details")
        col5, col6 = st.columns(2)
        incident_type = col5.selectbox("Report Type", ["Near-Miss", "Unsafe Act", "Unsafe Condition", "First Aid Injury", "Property Damage"])
        severity = col6.selectbox("Severity Level", ["Low", "Medium", "High"])
        
        description = st.text_area("What happened? (Detailed Description)*")
        action_taken = st.text_area("Immediate Action Taken")
        uploaded_photo = st.file_uploader("Upload Site Photo (Optional)", type=["jpg", "jpeg", "png"])
        
        submitted = st.form_submit_button("Submit Incident Report")
        if submitted:
            if not project_manager or not safety_manager or not safety_officer or not site_location or not description:
                st.error("Please complete all required (*) fields.")
            else:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                photo_path = ""
                if uploaded_photo is not None:
                    file_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uploaded_photo.name}"
                    photo_path = os.path.join(UPLOAD_DIR, file_name)
                    with open(photo_path, "wb") as f:
                        f.write(uploaded_photo.getbuffer())
                
                save_incident((timestamp, project_manager, safety_manager, safety_officer, site_location, incident_type, severity, description, action_taken, photo_path))
                st.success("⚠️ Incident report logged!")

# ==========================================
# 4. RECORDS & EXPORT
# ==========================================
elif menu == "📁 Records & Export":
    st.title("📁 Saved Safety Records")
    tab1, tab2 = st.tabs(["Inspection Logs", "Incident Logs"])
    import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import os
from PIL import Image

st.set_page_config(page_title="HSE Safety Officer Portal", page_icon="🦺", layout="wide")

USERS = {
    "admin": {"password": "1234", "role": "Safety Manager", "name": "Safety Manager"},
    "officer1": {"password": "safety2026", "role": "Safety Officer", "name": "Safdar"}
}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.user_info = {}

if not st.session_state.logged_in:
    st.title("🦺 HSE Safety Portal — Login")
    st.markdown("Please sign in with your authorized credentials to access site safety forms and records.")
    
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

def init_db():
    conn = sqlite3.connect("safety_data_v2.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS inspections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    project_manager TEXT,
                    safety_manager TEXT,
                    safety_officer TEXT,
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
                    project_manager TEXT,
                    safety_manager TEXT,
                    safety_officer TEXT,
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
    conn = sqlite3.connect("safety_data_v2.db")
    c = conn.cursor()
    c.execute('''INSERT INTO inspections 
                 (date, project_manager, safety_manager, safety_officer, site_location, ppe_compliance, housekeeping, electrical_safety, fire_extinguishers, remarks)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data)
    conn.commit()
    conn.close()

def save_incident(data):
    conn = sqlite3.connect("safety_data_v2.db")
    c = conn.cursor()
    c.execute('''INSERT INTO incidents 
                 (date, project_manager, safety_manager, safety_officer, site_location, incident_type, severity, description, action_taken, photo_path)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data)
    conn.commit()
    conn.close()

def load_data(table_name):
    conn = sqlite3.connect("safety_data_v2.db")
    df = pd.read_sql_query(f"SELECT * FROM {table_name} ORDER BY id DESC", conn)
    conn.close()
    return df

st.sidebar.title("🦺 HSE Safety App")
st.sidebar.success(f"Logged in as: **{st.session_state.user_info['name']}** ({st.session_state.user_info['role']})")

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

if menu == "📊 Safety Dashboard":
    st.title("📊 Live Safety Overview")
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
            df_inc[["date", "site_location", "project_manager", "safety_manager", "safety_officer", "incident_type", "severity"]],
            use_container_width=True
        )
    else:
        st.info("No incidents reported yet. Keep up the safe work!")

elif menu == "✅ Daily Site Inspection":
    st.title("✅ Daily Site Safety Inspection")
    with st.form("inspection_form", clear_on_submit=True):
        st.subheader("Project & Management Details")
        col1, col2 = st.columns(2)
        project_manager = col1.text_input("Project Manager Name*", placeholder="e.g., Eng. Tariq")
        safety_manager = col2.text_input("Safety Manager Name*", placeholder="e.g., Mr. Khalid")
        
        col3, col4 = st.columns(2)
        safety_officer = col3.text_input("Safety Officer Name*", value=st.session_state.user_info["name"])
        site_location = col4.text_input("Site / Area Location*", placeholder="e.g., Zone B - Main Gate")

        st.subheader("Safety Checklist")
        ppe = st.selectbox("1. Workers wearing required PPE (Helmet, Vest, Boots)?", ["Pass", "Fail", "N/A"])
        housekeeping = st.selectbox("2. Walkways clear & housekeeping maintained?", ["Pass", "Fail", "N/A"])
        electrical = st.selectbox("3. Cables, DB panels & grounding safe?", ["Pass", "Fail", "N/A"])
        fire = st.selectbox("4. Fire extinguishers inspected & accessible?", ["Pass", "Fail", "N/A"])
        remarks = st.text_area("Corrective Actions / Remarks", placeholder="Note any unsafe conditions...")
        
        submitted = st.form_submit_button("Submit Inspection Report")
        if submitted:
            if not project_manager or not safety_manager or not safety_officer or not site_location:
                st.error("Please fill in Project Manager, Safety Manager, Safety Officer, and Site Location.")
            else:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                save_inspection((timestamp, project_manager, safety_manager, safety_officer, site_location, ppe, housekeeping, electrical, fire, remarks))
                st.success("✅ Inspection saved successfully!")

elif menu == "⚠️ Report Incident / Hazard":
    st.title("⚠️ Incident & Hazard Report")
    with st.form("incident_form", clear_on_submit=True):
        st.subheader("Project & Management Details")
        col1, col2 = st.columns(2)
        project_manager = col1.text_input("Project Manager Name*", placeholder="e.g., Eng. Tariq")
        safety_manager = col2.text_input("Safety Manager Name*", placeholder="e.g., Mr. Khalid")
        
        col3, col4 = st.columns(2)
        safety_officer = col3.text_input("Safety Officer Name*", value=st.session_state.user_info["name"])
        site_location = col4.text_input("Exact Location*", placeholder="e.g., Substation Area")
        
        st.subheader("Incident Details")
        col5, col6 = st.columns(2)
        incident_type = col5.selectbox("Report Type", ["Near-Miss", "Unsafe Act", "Unsafe Condition", "First Aid Injury", "Property Damage"])
        severity = col6.selectbox("Severity Level", ["Low", "Medium", "High"])
        
        description = st.text_area("What happened? (Detailed Description)*")
        action_taken = st.text_area("Immediate Action Taken")
        uploaded_photo = st.file_uploader("Upload Site Photo (Optional)", type=["jpg", "jpeg", "png"])
        
        submitted = st.form_submit_button("Submit Incident Report")
        if submitted:
            if not project_manager or not safety_manager or not safety_officer or not site_location or not description:
                st.error("Please complete all required (*) fields.")
            else:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                photo_path = ""
                if uploaded_photo is not None:
                    file_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uploaded_photo.name}"
                    photo_path = os.path.join(UPLOAD_DIR, file_name)
                    with open(photo_path, "wb") as f:
                        f.write(uploaded_photo.getbuffer())
                
                save_incident((timestamp, project_manager, safety_manager, safety_officer, site_location, incident_type, severity, description, action_taken, photo_path))
                st.success("⚠️ Incident report logged!")

elif menu == "📁 Records & Export":
    st.title("📁 Saved Safety Records")
    tab1, tab2 = st.tabs(["Inspection Logs", "Incident Logs"])
    
    with tab1:
        df_insp = load_data("inspections")
        st.dataframe(df_insp, use_container_width=True)
        if not df_insp.empty:
            csv_insp = df_insp.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Download Inspections (CSV)", csv_insp, "inspections_report.csv", "text/csv")
            
    with tab2:
        df_inc = load_data("incidents")
        st.dataframe(df_inc, use_container_width=True)
        if not df_inc.empty:
            csv_inc = df_inc.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Download Incidents (CSV)", csv_inc, "incidents_report.csv", "text/csv")
            
            st.subheader("Attached Site Photos")
            for _, row in df_inc.iterrows():
                if row["photo_path"] and os.path.exists(row["photo_path"]):

    
    with tab1:
        df_insp = load_data("inspections")
        st.dataframe(df_insp, use_container_width=True)

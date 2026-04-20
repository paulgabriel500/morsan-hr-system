import streamlit as st
import mysql.connector
from mysql.connector import Error
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from io import BytesIO
import hashlib
import re
from datetime import datetime, date, timedelta
import logging
import os
import base64
import html
import csv
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from decimal import Decimal
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="Morsan HR Management System",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=DM+Serif+Display&display=swap');

    :root {
        --navy: #0d1f3c;
        --navy-mid: #1a3560;
        --blue: #1e5fa8;
        --blue-light: #2e7ad4;
        --sky: #4fa3e0;
        --accent: #f0a500;
        --accent-soft: #fdf3dd;
        --success: #0b8c5a;
        --success-bg: #d4f5e9;
        --danger: #c0392b;
        --danger-bg: #fdecea;
        --warning: #d68910;
        --warning-bg: #fef9e7;
        --text-primary: #0d1f3c;
        --text-secondary: #4a5568;
        --text-muted: #8090a6;
        --border: #dde6f0;
        --surface: #ffffff;
        --surface-alt: #f4f7fb;
        --surface-hover: #eef3fb;
        --teal: #0e7490;
        --teal-bg: #e0f7fa;
    }

    .stApp { background: var(--surface-alt); font-family: 'Plus Jakarta Sans', sans-serif; }
    .block-container { padding-top: 1.5rem !important; padding-bottom: 5rem !important; max-width: 1400px; }

    [data-testid="stSidebar"] {
        background: linear-gradient(165deg, var(--navy) 0%, var(--navy-mid) 60%, #204080 100%) !important;
        border-right: none !important;
    }
    [data-testid="stSidebar"] * { color: rgba(255,255,255,0.88) !important; }
    [data-testid="stSidebar"] .stRadio label {
        display: flex; align-items: center; padding: 10px 14px; border-radius: 10px;
        margin-bottom: 4px; font-weight: 500; font-size: 14px; cursor: pointer; transition: all 0.2s; background: transparent;
    }
    [data-testid="stSidebar"] .stRadio label:hover { background: rgba(255,255,255,0.12) !important; }
    [data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.15) !important; }
    [data-testid="stSidebar"] .stButton button {
        background: rgba(255,255,255,0.12) !important; color: white !important;
        border: 1px solid rgba(255,255,255,0.2) !important; border-radius: 10px; font-weight: 600;
    }
    [data-testid="stSidebar"] .stButton button:hover { background: rgba(255,255,255,0.22) !important; }

    .role-badge {
        display: inline-block; padding: 3px 10px; border-radius: 20px; font-size: 11px;
        font-weight: 600; letter-spacing: 0.5px; text-transform: uppercase;
        background: rgba(240,165,0,0.25); color: #f0c050 !important;
        border: 1px solid rgba(240,165,0,0.3); margin-top: 4px;
    }

    .page-header {
        background: linear-gradient(135deg, var(--navy) 0%, var(--blue) 100%);
        border-radius: 16px; padding: 28px 32px; margin-bottom: 28px; color: white;
        position: relative; overflow: hidden;
    }
    .page-header::before {
        content: ''; position: absolute; top: -40px; right: -40px; width: 200px; height: 200px;
        background: rgba(255,255,255,0.05); border-radius: 50%;
    }
    .page-header h1 { margin: 0; font-size: 26px; font-weight: 800; font-family: 'DM Serif Display', serif; color: white !important; }
    .page-header p { margin: 6px 0 0; font-size: 13.5px; opacity: 0.75; color: white !important; }

    .kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
    .kpi-card {
        background: var(--surface); border-radius: 14px; padding: 22px 20px;
        box-shadow: 0 2px 12px rgba(13,31,60,0.07); border: 1px solid var(--border);
        position: relative; overflow: hidden; transition: transform 0.2s, box-shadow 0.2s;
    }
    .kpi-card:hover { transform: translateY(-3px); box-shadow: 0 8px 24px rgba(13,31,60,0.13); }
    .kpi-card::before { content: ''; position: absolute; top: 0; left: 0; width: 4px; height: 100%; border-radius: 4px 0 0 4px; }
    .kpi-card.blue::before { background: var(--blue); }
    .kpi-card.green::before { background: var(--success); }
    .kpi-card.amber::before { background: var(--warning); }
    .kpi-card.red::before { background: var(--danger); }
    .kpi-icon { width: 42px; height: 42px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-bottom: 14px; }
    .kpi-card.blue .kpi-icon { background: #deeeff; }
    .kpi-card.green .kpi-icon { background: var(--success-bg); }
    .kpi-card.amber .kpi-icon { background: var(--accent-soft); }
    .kpi-card.red .kpi-icon { background: var(--danger-bg); }
    .kpi-label { font-size: 12px; font-weight: 600; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.7px; margin-bottom: 6px; }
    .kpi-value { font-size: 34px; font-weight: 800; color: var(--text-primary); line-height: 1; font-family: 'DM Serif Display', serif; margin-bottom: 6px; }
    .kpi-sub { font-size: 12px; color: var(--text-secondary); font-weight: 500; }

    .card { background: var(--surface); border-radius: 14px; padding: 24px; border: 1px solid var(--border); box-shadow: 0 2px 10px rgba(13,31,60,0.06); margin-bottom: 20px; }
    .card-header { font-size: 15px; font-weight: 700; color: var(--text-primary); margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid var(--border); display: flex; align-items: center; gap: 8px; }

    .stTextInput input, .stNumberInput input, .stDateInput input, .stTextArea textarea {
        border: 1.5px solid var(--border) !important; border-radius: 10px !important; background: white !important;
        color: var(--text-primary) !important; padding: 10px 14px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important; font-size: 14px !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }
    .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {
        border-color: var(--blue) !important; box-shadow: 0 0 0 3px rgba(30,95,168,0.1) !important; outline: none !important;
    }

    div[data-baseweb="select"] > div { background: white !important; border: 1.5px solid var(--border) !important; border-radius: 10px !important; min-height: 46px !important; }
    div[data-baseweb="select"] span, div[data-baseweb="select"] input { color: var(--text-primary) !important; -webkit-text-fill-color: var(--text-primary) !important; font-family: 'Plus Jakarta Sans', sans-serif !important; }
    ul[role="listbox"] { background: white !important; border-radius: 12px !important; border: 1px solid var(--border) !important; box-shadow: 0 10px 30px rgba(13,31,60,0.12) !important; padding: 6px !important; }
    ul[role="listbox"] li { color: var(--text-primary) !important; background: white !important; border-radius: 8px !important; padding: 10px 12px !important; margin-bottom: 2px !important; font-family: 'Plus Jakarta Sans', sans-serif !important; font-size: 14px !important; }
    ul[role="listbox"] li:hover { background: var(--surface-hover) !important; }
    ul[role="listbox"] li[aria-selected="true"] { background: var(--blue) !important; color: white !important; }

    .stButton > button {
        background: linear-gradient(135deg, var(--blue) 0%, var(--navy-mid) 100%) !important;
        color: white !important; border: none !important; border-radius: 10px !important;
        padding: 10px 20px !important; font-weight: 600 !important; font-size: 14px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important; letter-spacing: 0.3px !important;
        transition: all 0.2s !important; box-shadow: 0 2px 8px rgba(30,95,168,0.25) !important;
    }
    .stButton > button:hover { transform: translateY(-2px) !important; box-shadow: 0 6px 18px rgba(30,95,168,0.35) !important; }

    .stTabs [data-baseweb="tab-list"] { gap: 6px; background: var(--surface); padding: 6px; border-radius: 12px; border: 1px solid var(--border); margin-bottom: 20px; }
    .stTabs [data-baseweb="tab"] { border-radius: 8px; padding: 8px 18px; font-size: 13.5px; font-weight: 600; font-family: 'Plus Jakarta Sans', sans-serif; color: var(--text-secondary); border: none; background: transparent; }
    .stTabs [aria-selected="true"] { background: linear-gradient(135deg, var(--blue) 0%, var(--navy-mid) 100%) !important; color: white !important; box-shadow: 0 2px 8px rgba(30,95,168,0.25); }

    [data-testid="stDataFrame"] { border-radius: 12px !important; overflow: hidden; border: 1px solid var(--border) !important; }
    [data-testid="stAlert"] { border-radius: 10px !important; border: none !important; font-family: 'Plus Jakarta Sans', sans-serif !important; font-size: 14px !important; }
    [data-testid="metric-container"] { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px 20px; }
    [data-testid="stMetricValue"] { font-family: 'DM Serif Display', serif !important; color: var(--text-primary) !important; }

    details { background: var(--surface) !important; border: 1px solid var(--border) !important; border-radius: 12px !important; overflow: hidden !important; margin-bottom: 10px !important; }
    details summary { padding: 14px 18px !important; font-weight: 600 !important; font-size: 14px !important; font-family: 'Plus Jakarta Sans', sans-serif !important; color: var(--text-primary) !important; background: var(--surface) !important; }
    details[open] summary { background: var(--surface-alt) !important; border-bottom: 1px solid var(--border) !important; }

    hr { border-color: var(--border) !important; }

    .payslip-wrapper {
        max-width: 720px; margin: 0 auto; background: white; border-radius: 16px;
        border: 1.5px solid #c8d8ee; overflow: hidden; box-shadow: 0 6px 32px rgba(13,31,60,0.12);
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .payslip-header {
        background: linear-gradient(135deg, #0d1f3c 0%, #1e5fa8 100%);
        padding: 30px 36px; color: white; text-align: center;
    }
    .payslip-header h2 { margin: 0 0 4px; font-family: 'DM Serif Display', serif; font-size: 24px; font-weight: 400; color: white; }
    .payslip-header p { margin: 0; opacity: 0.7; font-size: 12px; text-transform: uppercase; letter-spacing: 1.2px; color: white; }
    .payslip-period { background: rgba(255,255,255,0.18); display: inline-block; padding: 6px 20px; border-radius: 20px; font-size: 13px; font-weight: 700; margin-top: 14px; color: white; letter-spacing: 0.5px; }
    .payslip-body { padding: 28px 36px; }
    .payslip-section-title { font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: 1.5px; color: #1e5fa8; margin: 22px 0 10px; padding-bottom: 6px; border-bottom: 2px solid #e8f0fb; }
    .payslip-info-grid { display: grid; grid-template-columns: 1fr 1fr; border: 1px solid #dde6f0; border-radius: 10px; overflow: hidden; margin-bottom: 8px; }
    .payslip-info-cell { padding: 10px 14px; border-right: 1px solid #dde6f0; border-bottom: 1px solid #dde6f0; }
    .payslip-info-cell:nth-child(even) { border-right: none; }
    .payslip-info-cell:nth-last-child(-n+2) { border-bottom: none; }
    .payslip-info-label { font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.8px; color: #8090a6; margin-bottom: 3px; }
    .payslip-info-value { font-size: 13px; font-weight: 600; color: #0d1f3c; }
    .payslip-table { width: 100%; border-collapse: collapse; border: 1px solid #dde6f0; border-radius: 10px; overflow: hidden; margin-bottom: 4px; }
    .payslip-table th { background: #f4f7fb; padding: 10px 14px; font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.8px; color: #4a5568; text-align: left; border-bottom: 1.5px solid #dde6f0; }
    .payslip-table th:last-child { text-align: right; }
    .payslip-table td { padding: 10px 14px; font-size: 13px; border-bottom: 1px solid #eef3fb; color: #0d1f3c; }
    .payslip-table td:last-child { text-align: right; font-weight: 600; }
    .payslip-table tr:last-child td { border-bottom: none; }
    .payslip-table .deduction-row td { color: #c0392b; }
    .payslip-table .deduction-row td:last-child { color: #c0392b; font-weight: 700; }
    .payslip-table .total-row { background: #f8f9fb; }
    .payslip-table .total-row td { font-weight: 700; font-size: 13.5px; border-top: 2px solid #dde6f0; }
    .payslip-net {
        background: linear-gradient(135deg, #1e5fa8 0%, #0e7490 100%);
        margin: 20px 0 0; padding: 20px 28px; border-radius: 12px;
        display: flex; justify-content: space-between; align-items: center; color: white;
    }
    .payslip-net-label { font-size: 11px; text-transform: uppercase; letter-spacing: 1.2px; opacity: 0.8; margin-bottom: 4px; }
    .payslip-net-amount { font-family: 'DM Serif Display', serif; font-size: 30px; color: white; }
    .payslip-net-note { font-size: 11px; opacity: 0.65; margin-top: 4px; }
    .payslip-footer { padding: 14px 36px; background: #f4f7fb; text-align: center; font-size: 10.5px; color: #8090a6; border-top: 1px solid #dde6f0; }

    .badge { display: inline-block; padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: 600; }
    .badge-success { background: var(--success-bg); color: var(--success); }
    .badge-warning { background: var(--warning-bg); color: var(--warning); }
    .badge-danger { background: var(--danger-bg); color: var(--danger); }
    .badge-info { background: #deeeff; color: var(--blue); }

    .info-box { background: #deeeff; border: 1px solid #b8d8f8; border-radius: 10px; padding: 12px 16px; font-size: 13.5px; color: var(--blue); font-weight: 500; margin-bottom: 16px; }
    .warn-box { background: var(--accent-soft); border: 1px solid #f8e0a0; border-radius: 10px; padding: 12px 16px; font-size: 13.5px; color: var(--warning); font-weight: 500; margin-bottom: 16px; }
    .section-sep { height: 1px; background: var(--border); margin: 24px 0; }
    .export-toolbar { display: flex; gap: 8px; align-items: center; margin-bottom: 12px; flex-wrap: wrap; }
    .footer { position: fixed; bottom: 0; left: 0; width: 100%; background: var(--navy); color: rgba(255,255,255,0.55); text-align: center; padding: 9px; font-size: 11px; z-index: 999; letter-spacing: 0.3px; }
    #MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# =========================
# DATABASE CONNECTION
# =========================
def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="@pAULWEKESA1996#",
            database="Morsanhr_workforce_db",
            autocommit=False
        )
        return conn
    except Error as e:
        st.error(f"❌ Database connection failed: {e}")
        return None

# =========================
# SECURITY
# =========================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def validate_email(email):
    return re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email) is not None

# =========================
# CONSTANTS
# =========================
COUNTIES = ["Bungoma", "Uasin Gishu", "Mombasa", "Homabay", "Nairobi","Kisumu"]
DEFAULT_COUNTY = "Nairobi"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_EMAIL = "noreply@morsanhr.com"
SMTP_PASSWORD = "your_smtp_password"

RIDER_ROLES = ['rider', 'delivery']
DAILY_ROLES = ['server', 'tapper', 'waiter', 'bartender']

def is_rider_role(role):
    return (role or '').lower().strip() in RIDER_ROLES

def is_daily_role(role):
    return (role or '').lower().strip() in DAILY_ROLES

# =========================
# EMAIL / OTP
# =========================
def generate_otp():
    return str(random.randint(100000, 999999))

def send_otp_email(to_email, otp, username):
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = "Morsan HR - Password Reset OTP"
        msg['From'] = SMTP_EMAIL
        msg['To'] = to_email
        html_body = f"""
        <div style="font-family:Arial,sans-serif;max-width:500px;margin:0 auto;padding:20px;">
            <div style="background:linear-gradient(135deg,#0d1f3c,#1e5fa8);padding:24px;border-radius:12px 12px 0 0;text-align:center;">
                <h2 style="color:white;margin:0;">Morsan HR Management System</h2>
                <p style="color:rgba(255,255,255,0.7);margin:6px 0 0;font-size:12px;">Password Reset Request</p>
            </div>
            <div style="background:white;padding:28px;border:1px solid #dde6f0;border-top:none;border-radius:0 0 12px 12px;">
                <p style="color:#0d1f3c;">Hello <strong>{username}</strong>,</p>
                <p style="color:#4a5568;font-size:13px;">Your password reset OTP is:</p>
                <div style="background:#f4f7fb;border:2px dashed #1e5fa8;border-radius:10px;padding:20px;text-align:center;margin:20px 0;">
                    <span style="font-size:36px;font-weight:800;color:#1e5fa8;letter-spacing:8px;">{otp}</span>
                </div>
                <p style="color:#8090a6;font-size:12px;">Expires in <strong>10 minutes</strong>. Do not share.</p>
            </div>
        </div>"""
        msg.attach(MIMEText(html_body, 'html'))
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_EMAIL, SMTP_PASSWORD)
        server.sendmail(SMTP_EMAIL, to_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        logger.error(f"Email error: {e}")
        return False

def get_user_by_username_or_email(identifier):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE (username=%s OR email=%s) AND is_active=1", (identifier, identifier))
        result = cursor.fetchone()
        cursor.close(); conn.close()
        return result
    return None

# =========================
# CALCULATIONS
# =========================
def calculate_nssf(gross_salary):
    return float(gross_salary) * 0.06

def calculate_sha(role, gross_salary):
    gross_salary = float(gross_salary)
    return 300 if is_daily_role(role) else gross_salary * 0.0275

def calculate_efficiency(attendance_count, total_possible_days):
    if total_possible_days == 0:
        return 0
    return (attendance_count / total_possible_days) * 100

def get_daily_rate_safe(employee_id, year, month):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT CASE
                    WHEN e.role IN ('Server','Tapper','Waiter','Bartender') THEN 450
                    WHEN e.role IN ('Rider','Delivery') THEN 45
                    ELSE COALESCE(e.salary,0)/NULLIF(COALESCE(mwd.max_working_days,22),0)
                END AS daily_rate
                FROM employees e
                LEFT JOIN monthly_working_days mwd ON mwd.year=%s AND mwd.month=%s
                WHERE e.employee_id=%s
            """, (int(year), int(month), int(employee_id)))
            result = cursor.fetchone()
            cursor.close(); conn.close()
            return float(result['daily_rate']) if result and result['daily_rate'] else 0
        except Exception:
            return 0
    return 0

def calculate_monthly_max_days(year, month):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT e.employee_id, e.full_name, COUNT(*) as days_count
                FROM attendance a JOIN employees e ON a.employee_id=e.employee_id
                WHERE MONTH(a.attendance_date)=%s AND YEAR(a.attendance_date)=%s AND a.status='Present'
                GROUP BY a.employee_id, e.full_name ORDER BY COUNT(*) DESC LIMIT 1
            """, (int(month), int(year)))
            result = cursor.fetchone()
            max_days = int(result[2]) if result and result[2] else 22
            employee_name = result[1] if result else 'Default'
            cursor.execute("""
                INSERT INTO monthly_working_days (year, month, max_working_days, calculated_date, notes)
                VALUES (%s,%s,%s,CURDATE(),%s)
                ON DUPLICATE KEY UPDATE max_working_days=VALUES(max_working_days), calculated_date=CURDATE(), notes=VALUES(notes)
            """, (int(year), int(month), max_days, f'Based on: {employee_name}'))
            conn.commit(); cursor.close(); conn.close()
            return max_days
        except Exception:
            return 22
    return 22

# =========================
# EXPORT FUNCTIONS
# =========================
def df_to_excel_bytes(df, sheet_name="Data"):
    output = BytesIO()
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name
    header_fill = PatternFill(start_color="0d1f3c", end_color="0d1f3c", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=11)
    alt_fill = PatternFill(start_color="f4f7fb", end_color="f4f7fb", fill_type="solid")
    border = Border(
        left=Side(style='thin', color='dde6f0'), right=Side(style='thin', color='dde6f0'),
        top=Side(style='thin', color='dde6f0'), bottom=Side(style='thin', color='dde6f0')
    )
    for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
        for c_idx, value in enumerate(row, 1):
            cell = ws.cell(row=r_idx, column=c_idx, value=value)
            cell.border = border
            cell.alignment = Alignment(vertical='center')
            if r_idx == 1:
                cell.fill = header_fill; cell.font = header_font
                cell.alignment = Alignment(horizontal='center', vertical='center')
            elif r_idx % 2 == 0:
                cell.fill = alt_fill
            ws.row_dimensions[r_idx].height = 22
    for col in ws.columns:
        max_len = max((len(str(cell.value)) if cell.value else 0) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 4, 12), 40)
    wb.save(output); output.seek(0)
    return output.getvalue()

def show_export_toolbar(df, filename_prefix, sheet_name="Data"):
    col_search, col_csv, col_excel = st.columns([3, 1, 1])
    with col_search:
        search_val = st.text_input("🔍 Filter", placeholder="Type to filter...", key=f"search_{filename_prefix}_{id(df)}", label_visibility="collapsed")
    filtered_df = df.copy()
    if search_val:
        mask = filtered_df.astype(str).apply(lambda x: x.str.contains(search_val, case=False)).any(axis=1)
        filtered_df = filtered_df[mask]
        st.caption(f"Showing {len(filtered_df)} of {len(df)} records")
    with col_csv:
        st.download_button("⬇️ CSV", filtered_df.to_csv(index=False).encode(), f"{filename_prefix}_{date.today()}.csv", "text/csv", use_container_width=True, key=f"csv_{filename_prefix}_{id(df)}")
    with col_excel:
        st.download_button("📊 Excel", df_to_excel_bytes(filtered_df, sheet_name), f"{filename_prefix}_{date.today()}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True, key=f"xlsx_{filename_prefix}_{id(df)}")
    return filtered_df

# =========================
# LOGO
# =========================
def get_logo_base64():
    if os.path.exists("logo.png"):
        with open("logo.png", "rb") as f:
            return base64.b64encode(f.read()).decode()
    return None

def display_login_logo():
    logo_b64 = get_logo_base64()
    if logo_b64:
        st.markdown(f'<div style="text-align:center;margin-bottom:10px;"><img src="data:image/png;base64,{logo_b64}" style="max-width:120px;border-radius:10px;"></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="text-align:center;margin-bottom:10px;"><div style="width:70px;height:70px;background:linear-gradient(135deg,#1e5fa8,#0d1f3c);border-radius:16px;display:flex;align-items:center;justify-content:center;margin:0 auto;font-size:30px;">🏢</div></div>', unsafe_allow_html=True)

def display_sidebar_logo():
    logo_b64 = get_logo_base64()
    if logo_b64:
        st.markdown(f'<div style="text-align:center;padding:10px 0 6px;"><img src="data:image/png;base64,{logo_b64}" style="max-width:100px;border-radius:8px;"></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="text-align:center;padding:16px 0 10px;"><div style="font-size:28px;margin-bottom:6px;">🏢</div><div style="font-size:15px;font-weight:800;letter-spacing:1px;color:white;">MORSAN HR</div><div style="font-size:11px;opacity:0.55;color:white;letter-spacing:1.5px;">CONSULTING LTD</div></div>', unsafe_allow_html=True)

def page_header(title, subtitle="", icon=""):
    st.markdown(f'<div class="page-header"><h1>{icon} {title}</h1>{f"<p>{subtitle}</p>" if subtitle else ""}</div>', unsafe_allow_html=True)

# =========================
# PAYSLIP PDF
# =========================
def generate_payslip_pdf(employee_data, month, year, days_present, gross_salary, nssf, sha, housing_levy, net_salary, user_county, total_km, unpaid_deduction, daily_rate, helb_deduction):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    employee_county = employee_data.get('county', user_county or DEFAULT_COUNTY)
    c.setFillColorRGB(0.05, 0.12, 0.24); c.rect(0, height-80, width, 80, fill=1)
    try:
        if os.path.exists("logo.png"):
            c.drawImage(ImageReader("logo.png"), 36, height-68, width=70, height=35, preserveAspectRatio=True, mask='auto')
    except: pass
    c.setFillColorRGB(1,1,1); c.setFont("Helvetica-Bold",16); c.drawString(120, height-40, "MORSAN HR CONSULTING LTD")
    c.setFont("Helvetica",9); c.setFillColorRGB(0.75,0.85,1); c.drawString(120, height-58, "Professional HR Management System")
    c.setFillColorRGB(0.12,0.37,0.66); c.rect(0, height-110, width, 30, fill=1)
    c.setFillColorRGB(1,1,1); c.setFont("Helvetica-Bold",11); c.drawCentredString(width/2, height-100, f"PAYSLIP — {month.upper()} {year}")
    c.setFillColorRGB(0.95,0.97,1); c.roundRect(36, height-260, width-72, 140, 6, fill=1)
    c.setFillColorRGB(0.05,0.12,0.24); c.setFont("Helvetica-Bold",10); c.drawString(50, height-135, "EMPLOYEE DETAILS")
    y_pos = height-158
    left_col = [("Employee Name",employee_data.get('full_name','N/A')),("Employee ID",str(employee_data.get('employee_id','N/A'))),("Role",employee_data.get('role','N/A')),("County",employee_county)]
    right_col = [("Workstation",employee_data.get('workstation','N/A')),("ID Number",employee_data.get('id_number','N/A')),("KRA PIN",employee_data.get('kra_pin','N/A')),("Bank",employee_data.get('bank_name','N/A'))]
    for i,((lbl,val),(rlbl,rval)) in enumerate(zip(left_col,right_col)):
        yy = y_pos - i*22
        c.setFont("Helvetica-Bold",9); c.setFillColorRGB(0.5,0.55,0.65); c.drawString(50,yy,lbl)
        c.setFont("Helvetica",10); c.setFillColorRGB(0.05,0.12,0.24); c.drawString(160,yy,str(val))
        c.setFont("Helvetica-Bold",9); c.setFillColorRGB(0.5,0.55,0.65); c.drawString(310,yy,rlbl)
        c.setFont("Helvetica",10); c.setFillColorRGB(0.05,0.12,0.24); c.drawString(400,yy,str(rval))
    y_pos = height-280
    c.setFillColorRGB(0.05,0.12,0.24); c.setFont("Helvetica-Bold",10); c.drawString(50,y_pos,"EARNINGS")
    y_pos -= 20; c.setFont("Helvetica",10)
    role = employee_data.get('role','')
    if is_rider_role(role):
        c.drawString(50,y_pos,f"Kilometers ({total_km:.1f} km @ KES 45/km)"); c.drawString(450,y_pos,f"KES {float(gross_salary):,.2f}")
    elif is_daily_role(role):
        c.drawString(50,y_pos,f"Days Worked ({days_present} days @ KES 450/day)"); c.drawString(450,y_pos,f"KES {float(gross_salary):,.2f}")
    else:
        c.drawString(50,y_pos,"Basic Monthly Salary"); c.drawString(450,y_pos,f"KES {float(employee_data.get('salary',0)):,.2f}")
        if unpaid_deduction > 0:
            y_pos -= 18; c.setFillColorRGB(0.75,0.1,0.1)
            c.drawString(50,y_pos,"Less: Unpaid Leave Deduction"); c.drawString(450,y_pos,f"(KES {float(unpaid_deduction):,.2f})")
            c.setFillColorRGB(0.05,0.12,0.24)
    y_pos -= 18; c.line(50,y_pos,width-50,y_pos); y_pos -= 18
    c.setFont("Helvetica-Bold",10); c.drawString(50,y_pos,"Gross Salary"); c.drawString(450,y_pos,f"KES {float(gross_salary):,.2f}")
    y_pos -= 30; c.setFont("Helvetica-Bold",10); c.drawString(50,y_pos,"DEDUCTIONS")
    y_pos -= 20; c.setFont("Helvetica",10)
    deductions = [("NSSF (6%)",nssf),("SHA",sha),("Housing Levy (1.5%)",housing_levy)]
    if helb_deduction > 0: deductions.append(("HELB Loan",helb_deduction))
    for label,amount in deductions:
        c.drawString(50,y_pos,label); c.setFillColorRGB(0.75,0.1,0.1); c.drawString(450,y_pos,f"KES {float(amount):,.2f}")
        c.setFillColorRGB(0.05,0.12,0.24); y_pos -= 18
    total_deductions = nssf+sha+housing_levy+helb_deduction
    c.line(50,y_pos,width-50,y_pos); y_pos -= 18
    c.setFont("Helvetica-Bold",10); c.drawString(50,y_pos,"Total Deductions")
    c.setFillColorRGB(0.75,0.1,0.1); c.drawString(450,y_pos,f"KES {float(total_deductions):,.2f}")
    final_net = net_salary - helb_deduction; y_pos -= 35
    c.setFillColorRGB(0.12,0.37,0.66); c.roundRect(36,y_pos-20,width-72,50,6,fill=1)
    c.setFillColorRGB(1,1,1); c.setFont("Helvetica-Bold",12); c.drawString(60,y_pos+12,"NET PAY")
    c.setFont("Helvetica-Bold",16); c.drawString(420,y_pos+10,f"KES {float(final_net):,.2f}")
    c.setFillColorRGB(0.9,0.93,0.97); c.rect(0,0,width,50,fill=1)
    c.setFillColorRGB(0.5,0.55,0.65); c.setFont("Helvetica",8)
    c.drawCentredString(width/2,30,"This is a system-generated document. No signature required.")
    c.drawCentredString(width/2,18,f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Morsan HR Consulting LTD")
    c.save(); buffer.seek(0)
    return buffer

def display_payslip_preview(emp_data, month, year, days_present, gross_salary, nssf, sha, housing_levy, net_salary, user_county, salary_note, unpaid_deduction, daily_rate, helb_deduction, total_km=0):
    workstation = emp_data.get('workstation','N/A')
    employee_county = emp_data.get('county', user_county)
    gross_salary = float(gross_salary); nssf = float(nssf); sha = float(sha)
    housing_levy = float(housing_levy); helb_deduction = float(helb_deduction)
    total_deductions = nssf+sha+housing_levy+helb_deduction
    final_net = gross_salary - total_deductions
    unpaid_deduction = float(unpaid_deduction) if unpaid_deduction > 0 else 0

    helb_row = f'<tr class="deduction-row"><td>🏦 HELB Loan</td><td>- KES {helb_deduction:,.2f}</td></tr>' if helb_deduction > 0 else ""
    role = emp_data.get('role','').lower()
    if is_rider_role(role):
        earnings_row = f'<tr><td>🏍 Rider: {total_km:.1f} km × KES 45/km</td><td>KES {gross_salary:,.2f}</td></tr>'
    elif is_daily_role(role):
        earnings_row = f'<tr><td>👷 {days_present} Days × KES 450/day</td><td>KES {gross_salary:,.2f}</td></tr>'
    else:
        earnings_row = f'<tr><td>💼 Monthly Salary</td><td>KES {float(emp_data.get("salary",0)):,.2f}</td></tr>'
        if unpaid_deduction > 0:
            earnings_row += f'<tr class="deduction-row"><td>📉 Unpaid Leave</td><td>- KES {unpaid_deduction:,.2f}</td></tr>'

    html_content = f'''
    <div class="payslip-wrapper">
        <div class="payslip-header">
            <h2>Morsan HR Consulting Ltd</h2>
            <p>Official Employee Payslip</p>
            <div class="payslip-period">{month.upper()} {year}</div>
        </div>
        <div class="payslip-body">
            <div class="payslip-section-title">Employee Information</div>
            <div class="payslip-info-grid">
                <div class="payslip-info-cell"><div class="payslip-info-label">Full Name</div><div class="payslip-info-value">{emp_data.get("full_name","N/A")}</div></div>
                <div class="payslip-info-cell"><div class="payslip-info-label">Employee ID</div><div class="payslip-info-value">#{emp_data.get("employee_id","N/A")}</div></div>
                <div class="payslip-info-cell"><div class="payslip-info-label">Role</div><div class="payslip-info-value">{emp_data.get("role","N/A")}</div></div>
                <div class="payslip-info-cell"><div class="payslip-info-label">Workstation</div><div class="payslip-info-value">{workstation}</div></div>
                <div class="payslip-info-cell"><div class="payslip-info-label">County</div><div class="payslip-info-value">{employee_county}</div></div>
                <div class="payslip-info-cell"><div class="payslip-info-label">Bank</div><div class="payslip-info-value">{emp_data.get("bank_name","N/A")}</div></div>
                <div class="payslip-info-cell"><div class="payslip-info-label">KRA PIN</div><div class="payslip-info-value">{emp_data.get("kra_pin","N/A")}</div></div>
                <div class="payslip-info-cell"><div class="payslip-info-label">Days Worked</div><div class="payslip-info-value">{days_present} days</div></div>
            </div>
            <div class="payslip-section-title">Earnings</div>
            <table class="payslip-table">
                <thead><tr><th>Description</th><th>Amount</th></tr></thead>
                <tbody>
                    {earnings_row}
                    <tr class="total-row"><td><strong>Gross Salary</strong></td><td><strong>KES {gross_salary:,.2f}</strong></td></tr>
                </tbody>
            </table>
            <div class="payslip-section-title">Statutory Deductions</div>
            <table class="payslip-table">
                <thead><tr><th>Deduction</th><th>Amount</th></tr></thead>
                <tbody>
                    <tr class="deduction-row"><td>NSSF (6%)</td><td>- KES {nssf:,.2f}</td></tr>
                    <tr class="deduction-row"><td>SHA</td><td>- KES {sha:,.2f}</td></tr>
                    <tr class="deduction-row"><td>Housing Levy (1.5%)</td><td>- KES {housing_levy:,.2f}</td></tr>
                    {helb_row}
                    <tr class="total-row deduction-row"><td><strong>Total Deductions</strong></td><td><strong>- KES {total_deductions:,.2f}</strong></td></tr>
                </tbody>
            </table>
            <div class="payslip-net">
                <div>
                    <div class="payslip-net-label">Net Pay</div>
                    <div class="payslip-net-note">{month} {year} · After all deductions</div>
                </div>
                <div class="payslip-net-amount">KES {final_net:,.2f}</div>
            </div>
        </div>
        <div class="payslip-footer">
            System Generated · No Signature Required · Morsan HR Consulting LTD · {datetime.now().strftime("%d %b %Y %H:%M")}
        </div>
    </div>'''
    if hasattr(st, 'html'):
        st.html(html_content)
    else:
        st.markdown(html_content, unsafe_allow_html=True)

# =========================
# LOGIN
# =========================
def login(username, password):
    conn = get_db_connection()
    if not conn: return None
    cursor = conn.cursor(dictionary=True)
    hashed_pwd = hash_password(password)
    cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s AND is_active=1", (username, hashed_pwd))
    result = cursor.fetchone()
    if not result:
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s AND is_active=1", (username, password))
        result = cursor.fetchone()
        if result:
            cursor.execute("UPDATE users SET password=%s WHERE username=%s", (hashed_pwd, username))
            conn.commit()
    cursor.close(); conn.close()
    return result

# =========================
# CHAT
# =========================
def load_chat_messages(sender_id):
    conn = get_db_connection()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""CREATE TABLE IF NOT EXISTS chat_messages (
            msg_id INT AUTO_INCREMENT PRIMARY KEY, sender_id INT NOT NULL,
            sender_name VARCHAR(100), message TEXT, sent_at DATETIME DEFAULT NOW(), is_read TINYINT(1) DEFAULT 0)""")
        conn.commit()
        cursor.execute("SELECT * FROM chat_messages ORDER BY sent_at DESC LIMIT 50")
        msgs = cursor.fetchall()
        cursor.close(); conn.close()
        return list(reversed(msgs))
    except: return []

def send_chat_message(sender_id, sender_name, message):
    conn = get_db_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS chat_messages (
            msg_id INT AUTO_INCREMENT PRIMARY KEY, sender_id INT NOT NULL,
            sender_name VARCHAR(100), message TEXT, sent_at DATETIME DEFAULT NOW(), is_read TINYINT(1) DEFAULT 0)""")
        cursor.execute("INSERT INTO chat_messages (sender_id, sender_name, message) VALUES (%s,%s,%s)", (sender_id, sender_name, message))
        conn.commit(); cursor.close(); conn.close()
        return True
    except: return False

def get_unread_count(user_id):
    conn = get_db_connection()
    if not conn: return 0
    try:
        cursor = conn.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS chat_messages (
            msg_id INT AUTO_INCREMENT PRIMARY KEY, sender_id INT NOT NULL,
            sender_name VARCHAR(100), message TEXT, sent_at DATETIME DEFAULT NOW(), is_read TINYINT(1) DEFAULT 0)""")
        cursor.execute("SELECT COUNT(*) FROM chat_messages WHERE sender_id!=%s AND is_read=0", (user_id,))
        count = cursor.fetchone()[0]; cursor.close(); conn.close()
        return count
    except: return 0

# =========================
# SESSION STATE
# =========================
for key, val in [("auth",False),("user_data",None),("show_forgot",False),("otp_sent",False),
                  ("otp_code",None),("otp_user",None),("otp_expiry",None),("show_chat",False),("chat_msg","")]:
    if key not in st.session_state:
        st.session_state[key] = val

# =========================
# LOGIN PAGE
# =========================
if not st.session_state.auth:
    col1, col2, col3 = st.columns([1, 1.4, 1])
    with col2:
        st.markdown("<div style='margin-top:60px;'>", unsafe_allow_html=True)
        display_login_logo()
        st.markdown("""
        <div style='text-align:center;margin-bottom:32px;'>
            <h1 style='font-family:"DM Serif Display",serif;font-size:28px;color:#0a253b;margin:15px 0 7px;'>Morsan HR Management System-[MHRIMS]</h1>
            <p style='color:#8090a6;font-size:13px;'>This is your number one Information Management Platform Operational in:</p>
            <div style='display:flex;justify-content:center;gap:8px;margin-top:14px;flex-wrap:wrap;'>
                <span style='font-size:11px;background:#deeeff;color:#1e5fa8;padding:3px 10px;border-radius:20px;font-weight:600;'>Bungoma</span>
                <span style='font-size:11px;background:#deeeff;color:#1e5fa8;padding:3px 10px;border-radius:20px;font-weight:600;'>Uasin Gishu</span>
                <span style='font-size:11px;background:#deeeff;color:#1e5fa8;padding:3px 10px;border-radius:20px;font-weight:600;'>Mombasa</span>
                <span style='font-size:11px;background:#deeeff;color:#1e5fa8;padding:3px 10px;border-radius:20px;font-weight:600;'>Homabay</span>
                <span style='font-size:11px;background:#deeeff;color:#1e5fa8;padding:3px 10px;border-radius:20px;font-weight:600;'>Nairobi</span>
            </div>
        </div>""", unsafe_allow_html=True)

        if not st.session_state.show_forgot:
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            st.markdown("<div style='height:4px;'></div>", unsafe_allow_html=True)
            if st.button("Sign In →", use_container_width=True):
                if username and password:
                    user = login(username, password)
                    if user:
                        st.session_state.auth = True; st.session_state.user_data = user
                        st.success(f"✅ Welcome back, {user.get('full_name') or user.get('username')}!"); st.rerun()
                    else:
                        st.error("❌ Invalid username or password")
                else:
                    st.warning("Please enter both username and password")
            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
            if st.button("🔑 Forgot Password?", use_container_width=True):
                st.session_state.show_forgot = True; st.rerun()

        elif not st.session_state.otp_sent:
            st.markdown('<div style="text-align:center;font-size:15px;font-weight:700;color:#0d1f3c;margin-bottom:16px;">🔑 Reset Password</div>', unsafe_allow_html=True)
            identifier = st.text_input("Username or Email", placeholder="Enter username or email")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("📧 Send OTP", use_container_width=True):
                    if identifier:
                        user = get_user_by_username_or_email(identifier)
                        if user and user.get('email'):
                            otp = generate_otp()
                            st.session_state.otp_code = otp; st.session_state.otp_user = user
                            st.session_state.otp_expiry = datetime.now() + timedelta(minutes=10)
                            sent = send_otp_email(user['email'], otp, user.get('full_name', user['username']))
                            st.session_state.otp_sent = True
                            if sent: st.success(f"✅ OTP sent to {user['email'][:4]}***@***")
                            else: st.warning(f"⚠️ Email unavailable. Demo OTP: **{otp}**")
                            st.rerun()
                        elif user and not user.get('email'):
                            st.error("❌ No email registered. Contact Super Admin.")
                        else:
                            st.error("❌ Username or email not found")
                    else:
                        st.warning("Please enter your username or email")
            with c2:
                if st.button("← Back to Login", use_container_width=True):
                    st.session_state.show_forgot = False; st.rerun()
        else:
            st.markdown('<div style="text-align:center;font-size:15px;font-weight:700;color:#0d1f3c;margin-bottom:8px;">✅ OTP Sent</div>', unsafe_allow_html=True)
            if st.session_state.otp_expiry:
                mins_left = max(0, int((st.session_state.otp_expiry - datetime.now()).total_seconds() // 60))
                st.markdown(f'<div class="info-box">Enter the 6-digit OTP. Expires in <strong>{mins_left} min</strong>.</div>', unsafe_allow_html=True)
            entered_otp = st.text_input("Enter OTP *", placeholder="6-digit code", max_chars=6)
            new_password = st.text_input("New Password *", type="password")
            confirm_password = st.text_input("Confirm Password *", type="password")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("🔒 Reset Password", use_container_width=True):
                    if not entered_otp or not new_password or not confirm_password:
                        st.warning("Please fill all fields")
                    elif entered_otp != st.session_state.otp_code:
                        st.error("❌ Invalid OTP")
                    elif datetime.now() > st.session_state.otp_expiry:
                        st.error("❌ OTP expired."); st.session_state.otp_sent = False
                    elif new_password != confirm_password:
                        st.error("❌ Passwords do not match")
                    elif len(new_password) < 6:
                        st.warning("Password must be at least 6 characters")
                    else:
                        conn = get_db_connection()
                        if conn:
                            cursor = conn.cursor()
                            cursor.execute("UPDATE users SET password=%s WHERE user_id=%s", (hash_password(new_password), st.session_state.otp_user['user_id']))
                            conn.commit(); conn.close()
                            st.success("✅ Password reset! Please sign in.")
                            for k in ['show_forgot','otp_sent','otp_code','otp_user']:
                                st.session_state[k] = False if k != 'otp_code' else None
                            st.rerun()
            with c2:
                if st.button("← Back", use_container_width=True):
                    st.session_state.otp_sent = False; st.rerun()

        st.markdown('<div style="text-align:center;margin-top:28px;font-size:16.5px;color:#111338;">© 2026 Morsan HR . Powered by PGAnalytics · All Rights Reserved</div>', unsafe_allow_html=True)
    st.stop()

# =========================
# MAIN SYSTEM
# =========================
user_data = st.session_state.user_data
is_super_admin = user_data.get('user_type') == 'super_admin'
is_hr = user_data.get('user_type') == 'hr' or is_super_admin
user_county = user_data.get('county', DEFAULT_COUNTY)
display_name = user_data.get('full_name') or user_data.get('username') or 'User'
current_user_id = user_data.get('user_id', 0)

with st.sidebar:
    display_sidebar_logo()
    st.markdown("<div class='section-sep'></div>", unsafe_allow_html=True)
    role_label = 'Super Administrator' if is_super_admin else 'HR Manager' if is_hr else 'Field Officer'
    st.markdown(f"""
    <div style='padding:4px 0 14px;'>
        <div style='font-size:20px;font-weight:700;color:white;'>{display_name}</div>
        <span class='role-badge'>{role_label}</span>
        {f"<div style='font-size:11px;margin-top:10px;color:rgba(255,255,255,0.5);'>{user_county} County</div>" if not is_hr else ""}
    </div>""", unsafe_allow_html=True)
    st.markdown("<div class='section-sep'></div>", unsafe_allow_html=True)
    if is_super_admin or is_hr:
        menu = st.radio("Navigation", ["📊 Dashboard","👥 Employees","🕒 Attendance","🏖 Leave","💰 Payroll","🏍 Rider KM","⚖️ Discipline","🔄 Relievers","📈 Analytics","💬 Messages","⚙️ Admin"])
    else:
        menu = st.radio("Navigation", ["📊 Dashboard","👥 Employees","🕒 Attendance","🏖 Leave","💰 Payroll","🏍 Rider KM","🔄 Relievers","📈 Analytics","💬 Messages"])
    st.markdown("<div class='section-sep'></div>", unsafe_allow_html=True)
    if st.button("🚪 Sign Out", use_container_width=True):
        st.session_state.auth = False; st.rerun()
    st.markdown(f'<div style="text-align:center;margin-top:16px;font-size:10.5px;color:rgba(255,255,255,0.3);">New Release-Date: {date.today().strftime("%d %b %Y")}</div>', unsafe_allow_html=True)

menu_key = menu.split(" ", 1)[1] if " " in menu else menu

# =====================================================
# DASHBOARD
# =====================================================
if menu_key == "Dashboard":
    scope = "All Counties" if (is_super_admin or is_hr) else f"{user_county} County"
    page_header("Executive Dashboard", f"Overview · {scope}", "📊")
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            if is_super_admin or is_hr:
                cursor.execute("SELECT COUNT(*) FROM employees WHERE status='Active'"); active_emp = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM employees"); total_emp = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM leave_requests WHERE status='Pending'"); pending_leaves = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM discipline_cases WHERE status='Open'"); open_cases = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM attendance WHERE attendance_date>=DATE_SUB(CURDATE(),INTERVAL 30 DAY)"); total_attendance = cursor.fetchone()[0]
            else:
                cursor.execute("SELECT COUNT(*) FROM employees WHERE county=%s AND status='Active'",(user_county,)); active_emp = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM employees WHERE county=%s",(user_county,)); total_emp = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM leave_requests l JOIN employees e ON l.employee_id=e.employee_id WHERE e.county=%s AND l.status='Pending'",(user_county,)); pending_leaves = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM discipline_cases d JOIN employees e ON d.employee_id=e.employee_id WHERE e.county=%s AND d.status='Open'",(user_county,)); open_cases = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM attendance a JOIN employees e ON a.employee_id=e.employee_id WHERE e.county=%s AND a.attendance_date>=DATE_SUB(CURDATE(),INTERVAL 30 DAY)",(user_county,)); total_attendance = cursor.fetchone()[0]
            efficiency = calculate_efficiency(total_attendance, active_emp * 30)
            st.markdown(f"""
            <div class="kpi-grid">
                <div class="kpi-card blue"><div class="kpi-icon">👥</div><div class="kpi-label">Total Employees</div><div class="kpi-value">{total_emp}</div><div class="kpi-sub">✅ {active_emp} active</div></div>
                <div class="kpi-card amber"><div class="kpi-icon">🏖</div><div class="kpi-label">Pending Leaves</div><div class="kpi-value">{pending_leaves}</div><div class="kpi-sub">⏳ Awaiting approval</div></div>
                <div class="kpi-card red"><div class="kpi-icon">⚖️</div><div class="kpi-label">Open Cases</div><div class="kpi-value">{open_cases}</div><div class="kpi-sub">📋 Discipline cases</div></div>
                <div class="kpi-card green"><div class="kpi-icon">📈</div><div class="kpi-label">Efficiency</div><div class="kpi-value">{efficiency:.1f}%</div><div class="kpi-sub">📊 Last 30 days</div></div>
            </div>""", unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                gender_df = pd.read_sql("SELECT gender, COUNT(*) as count FROM employees GROUP BY gender", conn) if (is_super_admin or is_hr) else pd.read_sql("SELECT gender, COUNT(*) as count FROM employees WHERE county=%s GROUP BY gender", conn, params=(user_county,))
                if not gender_df.empty:
                    fig = px.pie(gender_df, names="gender", values="count", title="Gender Distribution", color_discrete_sequence=["#1e5fa8","#4fa3e0","#f0a500"])
                    fig.update_layout(font_family="Plus Jakarta Sans", paper_bgcolor="white", plot_bgcolor="white", margin=dict(t=40,b=10,l=10,r=10), legend=dict(orientation="h",y=-0.1))
                    st.plotly_chart(fig, use_container_width=True)
            with col2:
                if is_super_admin or is_hr:
                    county_df = pd.read_sql("SELECT county, COUNT(*) as count FROM employees GROUP BY county", conn)
                    if not county_df.empty:
                        fig = px.bar(county_df, x="county", y="count", title="Employees by County", color="county", color_discrete_sequence=["#1e5fa8","#2e7ad4","#4fa3e0","#0d1f3c","#f0a500"])
                        fig.update_layout(font_family="Plus Jakarta Sans", paper_bgcolor="white", plot_bgcolor="white", showlegend=False, margin=dict(t=40,b=10,l=10,r=10))
                        fig.update_xaxes(title=""); fig.update_yaxes(title="Count", gridcolor="#f0f4f8")
                        st.plotly_chart(fig, use_container_width=True)
                else:
                    status_df = pd.read_sql("SELECT status, COUNT(*) as count FROM employees WHERE county=%s GROUP BY status", conn, params=(user_county,))
                    if not status_df.empty:
                        fig = px.pie(status_df, names="status", values="count", title="Employee Status", color_discrete_sequence=["#0b8c5a","#f0a500","#c0392b"])
                        fig.update_layout(font_family="Plus Jakarta Sans", paper_bgcolor="white", margin=dict(t=40,b=10))
                        st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error: {e}")
        finally:
            conn.close()

# =====================================================
# EMPLOYEES
# =====================================================
elif menu_key == "Employees":
    page_header("Employee Management", "Manage your workforce records across all counties", "👥")
    if not is_super_admin and not is_hr:
        st.markdown(f'<div class="info-box">📍 Showing employees in <strong>{user_county}</strong> county</div>', unsafe_allow_html=True)

    with st.expander("🔽 Filters", expanded=False):
        fc1, fc2, fc3 = st.columns(3)
        with fc1: filter_status = st.selectbox("Status", ["All","Active","On Leave","Terminated"], key="emp_filter_status")
        with fc2: filter_role = st.text_input("Role contains", placeholder="e.g. Rider, Server...", key="emp_filter_role")
        with fc3: filter_county = st.selectbox("County", ["All"]+COUNTIES, key="emp_filter_county") if (is_super_admin or is_hr) else None

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📋 Employee List","➕ Add Employee","✏️ Edit Employee","📤 Bulk Upload","🔍 Search"])

    with tab1:
        conn = get_db_connection()
        if conn:
            try:
                base_q = "SELECT * FROM employees WHERE 1=1"; params = []
                if not (is_super_admin or is_hr): base_q += " AND county=%s"; params.append(user_county)
                if filter_status != "All": base_q += " AND status=%s"; params.append(filter_status)
                if filter_role: base_q += " AND role LIKE %s"; params.append(f"%{filter_role}%")
                if (is_super_admin or is_hr) and filter_county and filter_county != "All": base_q += " AND county=%s"; params.append(filter_county)
                base_q += " ORDER BY county, full_name"
                df = pd.read_sql(base_q, conn, params=params if params else None)
                if not df.empty:
                    st.markdown(f'<div class="info-box">📊 Total: <strong>{len(df)} employees</strong> found</div>', unsafe_allow_html=True)
                    filtered_df = show_export_toolbar(df, "employees", "Employees")
                    st.dataframe(filtered_df, use_container_width=True, height=420)
                else:
                    st.info("No employees found")
            except Exception as e: st.error(f"Error: {e}")
            finally: conn.close()

    with tab2:
        st.markdown('<div class="card-header">📝 Register New Employee</div>', unsafe_allow_html=True)
        with st.form("add_employee_form"):
            col1, col2 = st.columns(2)
            with col1:
                full_name = st.text_input("Full Name *"); role = st.text_input("Role / Position *")
                workstation = st.text_input("Workstation"); gender = st.selectbox("Gender", ["Male","Female","Other"])
                id_number = st.text_input("ID Number"); kra_pin = st.text_input("KRA PIN")
                nssf_no = st.text_input("NSSF Number"); sha_no = st.text_input("SHA Number")
            with col2:
                phone = st.text_input("Phone Number *"); email = st.text_input("Email Address")
                bank_name = st.selectbox("Bank Name", ["KCB","Equity","Cooperative","Absa","Standard Chartered","Other"])
                bank_account_number = st.text_input("Bank Account Number"); bank_code = st.text_input("Bank Code")
                branch_name = st.text_input("Branch Name"); branch_code = st.text_input("Branch Code")
                hire_date = st.date_input("Hire Date", value=date.today())
                termination_date = st.date_input("Termination Date (if applicable)", value=None)
                salary = st.number_input("Basic Salary (KES)", min_value=0, step=1000, value=0)
                employee_status = st.selectbox("Status", ["Active","On Leave","Terminated"])
                helb_loan = st.number_input("HELB Loan Monthly Deduction (KES)", min_value=0, step=500, value=0)
                county = st.selectbox("County", COUNTIES) if (is_super_admin or is_hr) else user_county
            submitted = st.form_submit_button("💾 Save Employee", use_container_width=True)
            if submitted:
                if not full_name or not role or not phone: st.warning("⚠️ Please fill all required fields (*)")
                elif email and not validate_email(email): st.warning("⚠️ Please enter a valid email address")
                else:
                    conn = get_db_connection()
                    if conn:
                        try:
                            cursor = conn.cursor()
                            cursor.execute("""INSERT INTO employees (full_name,role,workstation,gender,id_number,kra_pin,nssf_no,sha_no,
                                phone,email,bank_name,bank_account_number,bank_code,branch_name,branch_code,
                                hire_date,termination_date,salary,status,county,helb_loan_monthly_deduction)
                                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                                (full_name,role,workstation,gender,id_number,kra_pin,nssf_no,sha_no,
                                 phone,email,bank_name,bank_account_number,bank_code,branch_name,branch_code,
                                 hire_date,termination_date,salary,employee_status,county,helb_loan))
                            conn.commit(); st.success(f"✅ Employee **{full_name}** registered!"); st.rerun()
                        except Error as e: st.error(f"Database error: {e}")
                        finally: conn.close()

    with tab3:
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                if is_super_admin or is_hr: cursor.execute("SELECT employee_id, full_name, county FROM employees ORDER BY full_name")
                else: cursor.execute("SELECT employee_id, full_name FROM employees WHERE county=%s ORDER BY full_name",(user_county,))
                employees = cursor.fetchall()
                if employees:
                    emp_options = [f"{e['full_name']} ({e.get('county','')})" if (is_super_admin or is_hr) else e['full_name'] for e in employees]
                    selected_emp = st.selectbox("Select Employee to Edit", emp_options)
                    selected_index = emp_options.index(selected_emp)
                    cursor.execute("SELECT * FROM employees WHERE employee_id=%s",(employees[selected_index]['employee_id'],))
                    emp_data = cursor.fetchone()
                    if emp_data:
                        with st.form("edit_employee_form"):
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_full_name = st.text_input("Full Name *", value=emp_data.get('full_name',''))
                                edit_role = st.text_input("Role *", value=emp_data.get('role',''))
                                edit_workstation = st.text_input("Workstation", value=emp_data.get('workstation','') or '')
                                edit_gender = st.selectbox("Gender", ["Male","Female","Other"], index=["Male","Female","Other"].index(emp_data.get('gender','Male')) if emp_data.get('gender','Male') in ["Male","Female","Other"] else 0)
                                edit_id_number = st.text_input("ID Number", value=emp_data.get('id_number','') or '')
                                edit_kra_pin = st.text_input("KRA PIN", value=emp_data.get('kra_pin','') or '')
                                edit_nssf_no = st.text_input("NSSF Number", value=emp_data.get('nssf_no','') or '')
                                edit_sha_no = st.text_input("SHA Number", value=emp_data.get('sha_no','') or '')
                            with col2:
                                edit_phone = st.text_input("Phone *", value=emp_data.get('phone',''))
                                edit_email = st.text_input("Email", value=emp_data.get('email','') or '')
                                edit_bank_name = st.selectbox("Bank", ["KCB","Equity","Cooperative","Absa","Standard Chartered","Other"])
                                edit_bank_account = st.text_input("Account Number", value=emp_data.get('bank_account_number','') or '')
                                edit_bank_code = st.text_input("Bank Code", value=emp_data.get('bank_code','') or '')
                                edit_branch_name = st.text_input("Branch Name", value=emp_data.get('branch_name','') or '')
                                edit_branch_code = st.text_input("Branch Code", value=emp_data.get('branch_code','') or '')
                                edit_hire_date = st.date_input("Hire Date", value=emp_data.get('hire_date', date.today()))
                                edit_salary = st.number_input("Basic Salary", min_value=0, step=1000, value=int(emp_data.get('salary',0)))
                                status_options = ["Active","On Leave","Terminated"]
                                edit_status = st.selectbox("Status", status_options, index=status_options.index(emp_data.get('status','Active')) if emp_data.get('status','Active') in status_options else 0)
                                edit_helb_loan = st.number_input("HELB Monthly Deduction", min_value=0, step=500, value=int(emp_data.get('helb_loan_monthly_deduction',0)))
                                if is_super_admin or is_hr:
                                    county_index = COUNTIES.index(emp_data.get('county','Bungoma')) if emp_data.get('county','Bungoma') in COUNTIES else 0
                                    edit_county = st.selectbox("County", COUNTIES, index=county_index)
                                else:
                                    edit_county = user_county
                            if st.form_submit_button("💾 Update Employee", use_container_width=True):
                                cursor.execute("""UPDATE employees SET full_name=%s,role=%s,workstation=%s,gender=%s,id_number=%s,kra_pin=%s,
                                    nssf_no=%s,sha_no=%s,phone=%s,email=%s,bank_name=%s,bank_account_number=%s,bank_code=%s,
                                    branch_name=%s,branch_code=%s,hire_date=%s,salary=%s,status=%s,county=%s,helb_loan_monthly_deduction=%s
                                    WHERE employee_id=%s""",
                                    (edit_full_name,edit_role,edit_workstation,edit_gender,edit_id_number,edit_kra_pin,
                                     edit_nssf_no,edit_sha_no,edit_phone,edit_email,edit_bank_name,edit_bank_account,
                                     edit_bank_code,edit_branch_name,edit_branch_code,edit_hire_date,edit_salary,
                                     edit_status,edit_county,edit_helb_loan,employees[selected_index]['employee_id']))
                                conn.commit(); st.success(f"✅ Employee **{edit_full_name}** updated!"); st.rerun()
                else: st.info("No employees found")
            except Exception as e: st.error(f"Error: {e}")
            finally: conn.close()

    with tab4:
        st.markdown('<div class="info-box">📎 Upload CSV or Excel (.xlsx) with employee data.</div>', unsafe_allow_html=True)
        template_df = pd.DataFrame({'full_name':['John Doe'],'role':['Manager'],'phone':['0712345678'],'gender':['Male'],'salary':[50000],'county':['Bungoma'],'status':['Active'],'workstation':['Main Office'],'id_number':['12345678'],'kra_pin':['A1234567Z'],'nssf_no':['NSSF001'],'sha_no':['SHA001'],'email':['john@example.com'],'bank_name':['KCB'],'bank_account_number':['1234567890'],'bank_code':['01'],'branch_name':['Main Branch'],'branch_code':['001'],'hire_date':['2024-01-15'],'termination_date':[''],'helb_loan_monthly_deduction':[0]})
        c1, c2 = st.columns(2)
        with c1: st.download_button("📥 CSV Template", template_df.to_csv(index=False), "employee_template.csv", "text/csv")
        with c2: st.download_button("📥 Excel Template", df_to_excel_bytes(template_df,"Employees"), "employee_template.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        uploaded_file = st.file_uploader("Choose CSV or Excel file", type=["csv","xlsx","xls"])
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file) if uploaded_file.name.endswith('.csv') else pd.read_excel(uploaded_file)
                st.dataframe(df.head(5), use_container_width=True)
                st.info(f"📊 {len(df)} records ready to upload")
                if st.button("📤 Upload All Employees", use_container_width=True):
                    conn = get_db_connection()
                    if conn:
                        cursor = conn.cursor()
                        success_count, error_count, errors = 0, 0, []
                        for idx, row in df.iterrows():
                            try:
                                full_name = str(row.get('full_name','')).strip(); role = str(row.get('role','')).strip(); phone = str(row.get('phone','')).strip()
                                if not full_name or not role or not phone or full_name=='nan': error_count += 1; errors.append(f"Row {idx+2}: Missing fields"); continue
                                def safe_str(val): return str(val).strip() if pd.notna(val) and str(val).strip() not in ['nan','None',''] else None
                                def safe_float(val, default=0):
                                    try: return float(val) if pd.notna(val) else default
                                    except: return default
                                cursor.execute("""INSERT INTO employees (full_name,role,phone,gender,salary,county,status,helb_loan_monthly_deduction,
                                    workstation,id_number,kra_pin,nssf_no,sha_no,email,bank_name,bank_account_number,bank_code,branch_name,branch_code,hire_date,termination_date)
                                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                                    (full_name,role,phone,safe_str(row.get('gender')) or 'Male',safe_float(row.get('salary')),
                                     safe_str(row.get('county')) or (user_county if not is_super_admin else 'Bungoma'),
                                     safe_str(row.get('status')) or 'Active',safe_float(row.get('helb_loan_monthly_deduction')),
                                     safe_str(row.get('workstation')),safe_str(row.get('id_number')),safe_str(row.get('kra_pin')),
                                     safe_str(row.get('nssf_no')),safe_str(row.get('sha_no')),safe_str(row.get('email')),
                                     safe_str(row.get('bank_name')),safe_str(row.get('bank_account_number')),safe_str(row.get('bank_code')),
                                     safe_str(row.get('branch_name')),safe_str(row.get('branch_code')),safe_str(row.get('hire_date')),safe_str(row.get('termination_date'))))
                                success_count += 1
                            except Exception as e: error_count += 1; errors.append(f"Row {idx+2}: {str(e)}")
                        conn.commit(); conn.close()
                        st.success(f"✅ {success_count} uploaded! ({error_count} errors)")
                        if errors:
                            with st.expander("View errors"): [st.write(e) for e in errors[:10]]
                        st.rerun()
            except Exception as e: st.error(f"Error reading file: {e}")

    with tab5:
        search_term = st.text_input("🔍 Search by name, role, phone, ID", placeholder="Start typing...")
        if search_term:
            conn = get_db_connection()
            if conn:
                try:
                    if is_super_admin or is_hr:
                        df = pd.read_sql("SELECT employee_id,full_name,role,workstation,phone,email,status,county FROM employees WHERE full_name LIKE %s OR role LIKE %s OR id_number LIKE %s OR phone LIKE %s ORDER BY county,full_name", conn, params=(f"%{search_term}%",)*4)
                    else:
                        df = pd.read_sql("SELECT employee_id,full_name,role,workstation,phone,email,status FROM employees WHERE (full_name LIKE %s OR role LIKE %s OR id_number LIKE %s OR phone LIKE %s) AND county=%s ORDER BY full_name", conn, params=(f"%{search_term}%",f"%{search_term}%",f"%{search_term}%",f"%{search_term}%",user_county))
                    if not df.empty:
                        st.success(f"✅ Found **{len(df)}** matching employees")
                        filtered_df = show_export_toolbar(df, "search_results", "Search Results")
                        st.dataframe(filtered_df, use_container_width=True)
                    else: st.info("No matching employees found")
                except Exception as e: st.error(f"Error: {e}")
                finally: conn.close()

# =====================================================
# ATTENDANCE  ← KEY CHANGES HERE
# =====================================================
elif menu_key == "Attendance":
    page_header("Attendance Management", "Track daily attendance and manage relievers", "🕒")
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            current_year = date.today().year
            current_month = date.today().month
            calculate_monthly_max_days(current_year, current_month)
            cursor.execute("SELECT max_working_days, notes FROM monthly_working_days WHERE year=%s AND month=%s",(current_year,current_month))
            max_days_info = cursor.fetchone()
            if max_days_info:
                st.markdown(f'<div class="info-box">📅 This month\'s max working days: <strong>{max_days_info["max_working_days"]} days</strong> — {max_days_info["notes"]}</div>', unsafe_allow_html=True)

            if is_super_admin or is_hr:
                cursor.execute("SELECT employee_id,full_name,role,status,county FROM employees ORDER BY county,full_name")
            else:
                cursor.execute("SELECT employee_id,full_name,role,status FROM employees WHERE county=%s ORDER BY full_name",(user_county,))
            all_employees = cursor.fetchall()
            c1, c2 = st.columns(2)
            c1.metric("Total Employees", len(all_employees))
            c2.metric("Active", len([e for e in all_employees if e['status']=='Active']))

            tab1, tab2, tab3 = st.tabs(["➕ Mark Attendance","📋 Attendance Records","📋 Reliever History"])

            with tab1:
                if all_employees:
                    if is_super_admin or is_hr:
                        emp_list = [(emp['employee_id'],emp['full_name'],emp['role'],emp.get('county','')) for emp in all_employees]
                        emp_names = [f"{name} ({role}) · {county}" for _,name,role,county in emp_list]
                    else:
                        emp_list = [(emp['employee_id'],emp['full_name'],emp['role'],'') for emp in all_employees]
                        emp_names = [f"{name} ({role})" for _,name,role,_ in emp_list]

                    selected_display = st.selectbox("Select Employee", emp_names)
                    selected_index = emp_names.index(selected_display)
                    emp_id = int(emp_list[selected_index][0])
                    selected_name = emp_list[selected_index][1]
                    selected_role = emp_list[selected_index][2]

                    col1, col2 = st.columns(2)
                    with col1:
                        attendance_date = st.date_input("Date", value=date.today())
                        att_status = st.selectbox("Status", ["Present","Absent","Late","Half Day"])
                    with col2:
                        check_in = st.time_input("Check In", value=datetime.strptime("08:00","%H:%M").time())
                        check_out = st.time_input("Check Out", value=datetime.strptime("17:00","%H:%M").time())

                    # Default values
                    reliever_id = None
                    days_relieved = 1
                    compensation = 0
                    reliever_km = 0.0
                    is_unpaid = False
                    unpaid_reason = ""
                    relief_reason = ""
                    relief_notes = ""

                    if att_status == "Absent":
                        st.markdown("<div class='section-sep'></div>", unsafe_allow_html=True)
                        st.markdown("#### 🔄 Assign Reliever")

                        # Check if the absent employee is a rider
                        absent_is_rider = is_rider_role(selected_role)
                        is_monthly_employee = not absent_is_rider and not is_daily_role(selected_role)

                        if is_monthly_employee:
                            st.markdown('<div class="warn-box">⚠️ Monthly employee: absence will deduct salary.</div>', unsafe_allow_html=True)
                            is_unpaid = st.checkbox("Mark as Unpaid Leave", value=True)
                            if is_unpaid:
                                unpaid_reason = st.text_area("Reason for Unpaid Leave")

                        if is_super_admin or is_hr:
                            cursor.execute("SELECT reliever_id,full_name,role,compensation_rate,use_dynamic_rate FROM relievers WHERE is_active=1")
                        else:
                            cursor.execute("SELECT reliever_id,full_name,role,compensation_rate,use_dynamic_rate FROM relievers WHERE is_active=1 AND county=%s",(user_county,))
                        relievers = cursor.fetchall()

                        if relievers:
                            reliever_options = [f"{r['full_name']} ({r['role']})" for r in relievers]
                            selected_reliever = st.selectbox("Select Reliever", reliever_options)
                            reliever_idx = reliever_options.index(selected_reliever)
                            reliever_id = int(relievers[reliever_idx]['reliever_id'])

                            # ============================================================
                            # RIDER RELIEVER LOGIC — KM-based compensation
                            # ============================================================
                            if absent_is_rider:
                                st.markdown('<div class="info-box">🏍 <strong>Rider absent</strong> — reliever compensation is based on <strong>kilometers covered × KES 45</strong>.</div>', unsafe_allow_html=True)
                                reliever_km = st.number_input("Kilometers Covered by Reliever", min_value=0.0, step=0.1, value=0.0, help="Enter the total kilometers the reliever covered for this rider's route")
                                days_relieved = 1  # KM-based, days not applicable
                                compensation = float(reliever_km) * 45.0
                                if reliever_km > 0:
                                    st.markdown(f'<div class="info-box">💰 Compensation: <strong>{reliever_km:.1f} km × KES 45 = KES {compensation:,.2f}</strong></div>', unsafe_allow_html=True)
                                else:
                                    st.markdown('<div class="warn-box">⚠️ Please enter kilometers covered to calculate compensation.</div>', unsafe_allow_html=True)
                            # ============================================================
                            # NON-RIDER RELIEVER LOGIC — Daily rate compensation
                            # ============================================================
                            else:
                                reliever_km = 0.0
                                if relievers[reliever_idx]['use_dynamic_rate'] and is_monthly_employee:
                                    daily_rate = get_daily_rate_safe(emp_id, current_year, current_month)
                                    st.markdown(f'<div class="info-box">💰 Dynamic Daily Rate: <strong>KES {daily_rate:,.2f}</strong></div>', unsafe_allow_html=True)
                                else:
                                    daily_rate = float(relievers[reliever_idx]['compensation_rate'])
                                    st.markdown(f'<div class="info-box">💰 Fixed Rate: <strong>KES {daily_rate:,.2f}</strong>/day</div>', unsafe_allow_html=True)
                                days_relieved = int(st.number_input("Days Relieved", min_value=1, max_value=30, value=1))
                                compensation = float(days_relieved) * float(daily_rate)
                                st.markdown(f'<div class="info-box">💰 Total Compensation: <strong>KES {compensation:,.2f}</strong></div>', unsafe_allow_html=True)

                            relief_reason = st.text_area("Reason for Absence")
                            relief_notes = st.text_area("Additional Notes")
                        else:
                            st.warning("No relievers available.")

                    if st.button("✅ Save Attendance Record", use_container_width=True):
                        cursor.execute("SELECT attendance_id FROM attendance WHERE employee_id=%s AND attendance_date=%s",(emp_id,attendance_date))
                        if cursor.fetchone():
                            st.warning("⚠️ Attendance already recorded for this date")
                        else:
                            cursor.execute("INSERT INTO attendance (employee_id,attendance_date,status,check_in,check_out,is_unpaid,unpaid_reason) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                                (emp_id,attendance_date,att_status,check_in.strftime("%H:%M:%S"),check_out.strftime("%H:%M:%S"),1 if is_unpaid else 0,unpaid_reason))
                            attendance_id = cursor.lastrowid
                            if reliever_id and att_status == "Absent":
                                # Save with is_rider flag and kilometers_covered
                                absent_is_rider_save = is_rider_role(selected_role)
                                cursor.execute("""
                                    INSERT INTO attendance_relievers
                                    (attendance_id, reliever_id, employee_id, relief_date, days_relieved,
                                     compensation_amount, reason, notes, kilometers_covered, is_rider)
                                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                                """, (attendance_id, reliever_id, emp_id, attendance_date, days_relieved,
                                      compensation, relief_reason, relief_notes,
                                      reliever_km if absent_is_rider_save else 0.0,
                                      1 if absent_is_rider_save else 0))
                            conn.commit()
                            st.success(f"✅ Attendance saved for **{selected_name}**")
                            st.rerun()

            with tab2:
                fc1, fc2 = st.columns(2)
                with fc1: att_filter_month = st.selectbox("Month", ["All"]+["January","February","March","April","May","June","July","August","September","October","November","December"], key="att_month_filter")
                with fc2: att_filter_status = st.selectbox("Status", ["All","Present","Absent","Late","Half Day"], key="att_status_filter")
                if is_super_admin or is_hr:
                    q = "SELECT a.attendance_date,e.full_name,e.role,e.county,a.status as attendance_status,a.check_in,a.check_out,a.is_unpaid FROM attendance a JOIN employees e ON a.employee_id=e.employee_id WHERE 1=1"; p = []
                else:
                    q = "SELECT a.attendance_date,e.full_name,e.role,a.status as attendance_status,a.check_in,a.check_out,a.is_unpaid FROM attendance a JOIN employees e ON a.employee_id=e.employee_id WHERE e.county=%s"; p = [user_county]
                if att_filter_month != "All":
                    q += " AND MONTH(a.attendance_date)=%s"; p.append(datetime.strptime(att_filter_month,"%B").month)
                if att_filter_status != "All":
                    q += " AND a.status=%s"; p.append(att_filter_status)
                q += " ORDER BY a.attendance_date DESC LIMIT 200"
                records = pd.read_sql(q, conn, params=p if p else None)
                if not records.empty:
                    filtered_records = show_export_toolbar(records, "attendance_records", "Attendance")
                    st.dataframe(filtered_records, use_container_width=True, height=350)
                else:
                    st.info("No attendance records found")

            with tab3:
                # Show reliever history with KM column for riders
                if is_super_admin or is_hr:
                    rh = pd.read_sql("""
                        SELECT ar.relief_date, r.full_name as reliever_name, r.id_number, r.phone,
                               e.full_name as employee_relieved, e.role,
                               ar.is_rider,
                               ar.days_relieved,
                               ar.kilometers_covered,
                               ar.compensation_amount,
                               ar.reason
                        FROM attendance_relievers ar
                        JOIN relievers r ON ar.reliever_id=r.reliever_id
                        JOIN employees e ON ar.employee_id=e.employee_id
                        ORDER BY ar.relief_date DESC LIMIT 100
                    """, conn)
                else:
                    rh = pd.read_sql("""
                        SELECT ar.relief_date, r.full_name as reliever_name, r.id_number, r.phone,
                               e.full_name as employee_relieved, e.role,
                               ar.is_rider,
                               ar.days_relieved,
                               ar.kilometers_covered,
                               ar.compensation_amount,
                               ar.reason
                        FROM attendance_relievers ar
                        JOIN relievers r ON ar.reliever_id=r.reliever_id
                        JOIN employees e ON ar.employee_id=e.employee_id
                        WHERE e.county=%s
                        ORDER BY ar.relief_date DESC LIMIT 100
                    """, conn, params=(user_county,))

                if not rh.empty:
                    # Add a human-readable compensation basis column
                    def comp_basis(row):
                        if row.get('is_rider') == 1:
                            return f"🏍 {row['kilometers_covered']:.1f} km × KES 45"
                        else:
                            return f"📅 {row['days_relieved']} day(s)"
                    rh['compensation_basis'] = rh.apply(comp_basis, axis=1)
                    # Reorder columns for clarity
                    display_cols = ['relief_date','reliever_name','employee_relieved','role','compensation_basis','compensation_amount','reason']
                    filtered_rh = show_export_toolbar(rh[display_cols], "reliever_history", "Reliever History")
                    st.dataframe(filtered_rh, use_container_width=True)

                    # Summary metrics
                    total_rider_relief = rh[rh['is_rider']==1]['compensation_amount'].sum()
                    total_other_relief = rh[rh['is_rider']==0]['compensation_amount'].sum()
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Total Relief Cost", f"KES {rh['compensation_amount'].sum():,.2f}")
                    c2.metric("🏍 Rider Reliefs", f"KES {total_rider_relief:,.2f}")
                    c3.metric("👷 Other Reliefs", f"KES {total_other_relief:,.2f}")
                else:
                    st.info("No reliever records found")

        except Exception as e:
            st.error(f"Error: {e}")
        finally:
            conn.close()

# =====================================================
# LEAVE
# =====================================================
elif menu_key == "Leave":
    page_header("Leave Management", "Apply, review and track employee leave requests", "🏖")
    tab1, tab2, tab3 = st.tabs(["📝 Apply Leave","✅ Pending Approvals","📋 Leave History"])

    with tab1:
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                if is_super_admin or is_hr:
                    cursor.execute("SELECT employee_id, full_name, county FROM employees ORDER BY county, full_name")
                    employees = cursor.fetchall()
                    emp_names = [f"{emp['full_name']} ({emp['county']})" for emp in employees]
                else:
                    cursor.execute("SELECT employee_id, full_name FROM employees WHERE county=%s ORDER BY full_name",(user_county,))
                    employees = cursor.fetchall()
                    emp_names = [emp['full_name'] for emp in employees]
                if employees:
                    selected_name = st.selectbox("Employee", emp_names)
                    emp_id = int(employees[emp_names.index(selected_name)]['employee_id'])
                    c1, c2 = st.columns(2)
                    with c1:
                        leave_type = st.selectbox("Leave Type", ["Annual","Sick","Emergency","Maternity","Paternity","Unpaid"])
                        start_date = st.date_input("Start Date", min_value=date.today())
                    with c2:
                        end_date = st.date_input("End Date", min_value=date.today())
                        reason = st.text_area("Reason", height=120)
                    if start_date and end_date and end_date >= start_date:
                        days = (end_date - start_date).days + 1
                        st.markdown(f'<div class="info-box">📅 Duration: <strong>{days} days</strong></div>', unsafe_allow_html=True)
                    if st.button("📤 Submit Leave Request", use_container_width=True):
                        if not reason: st.warning("Please provide a reason")
                        elif start_date > end_date: st.warning("End date must be after start date")
                        else:
                            cursor.execute("INSERT INTO leave_requests (employee_id,leave_type,start_date,end_date,reason,status,applied_date) VALUES (%s,%s,%s,%s,%s,'Pending',CURDATE())",(emp_id,leave_type,start_date,end_date,reason))
                            conn.commit(); st.success(f"✅ Leave request submitted for **{selected_name}**"); st.rerun()
                else: st.warning("No employees found")
            except Exception as e: st.error(f"Error: {e}")
            finally: conn.close()

    with tab2:
        conn = get_db_connection()
        if conn:
            try:
                if is_super_admin or is_hr:
                    leaves = pd.read_sql("SELECT l.leave_id,l.leave_type,l.start_date,l.end_date,l.reason,l.applied_date,e.full_name,e.role,e.county FROM leave_requests l JOIN employees e ON l.employee_id=e.employee_id WHERE l.status='Pending' ORDER BY l.applied_date ASC", conn)
                else:
                    leaves = pd.read_sql("SELECT l.leave_id,l.leave_type,l.start_date,l.end_date,l.reason,l.applied_date,e.full_name,e.role FROM leave_requests l JOIN employees e ON l.employee_id=e.employee_id WHERE l.status='Pending' AND e.county=%s ORDER BY l.applied_date ASC", conn, params=(user_county,))
                if not leaves.empty:
                    st.markdown(f'<div class="info-box">📋 <strong>{len(leaves)}</strong> pending leave request(s)</div>', unsafe_allow_html=True)
                    cursor = conn.cursor()
                    for _, row in leaves.iterrows():
                        days = (row['end_date'] - row['start_date']).days + 1
                        county_info = f" · {row['county']}" if 'county' in row else ""
                        with st.expander(f"📌 {row['full_name']} ({row['role']}{county_info}) — {row['leave_type']} · {days} days"):
                            c1, c2, c3 = st.columns(3)
                            c1.write(f"**From:** {row['start_date']}"); c2.write(f"**To:** {row['end_date']}"); c3.write(f"**Duration:** {days} days")
                            st.write(f"**Reason:** {row['reason']}")
                            leave_id = int(row['leave_id'])
                            ca, cb, _ = st.columns([1,1,4])
                            with ca:
                                if st.button("✅ Approve", key=f"approve_{leave_id}"):
                                    cursor.execute("UPDATE leave_requests SET status='Approved',reviewed_date=CURDATE() WHERE leave_id=%s",(leave_id,))
                                    conn.commit(); st.success("Approved"); st.rerun()
                            with cb:
                                if st.button("❌ Reject", key=f"reject_{leave_id}"):
                                    cursor.execute("UPDATE leave_requests SET status='Rejected',reviewed_date=CURDATE() WHERE leave_id=%s",(leave_id,))
                                    conn.commit(); st.info("Rejected"); st.rerun()
                else: st.info("🎉 No pending leave requests!")
            except Exception as e: st.error(f"Error: {e}")
            finally: conn.close()

    with tab3:
        conn = get_db_connection()
        if conn:
            try:
                lc1, lc2 = st.columns(2)
                with lc1: leave_filter_type = st.selectbox("Leave Type", ["All","Annual","Sick","Emergency","Maternity","Paternity","Unpaid"], key="leave_type_filter")
                with lc2: leave_filter_status = st.selectbox("Status", ["All","Pending","Approved","Rejected"], key="leave_status_filter")
                if is_super_admin or is_hr:
                    q = "SELECT l.leave_type,l.start_date,l.end_date,l.status,l.applied_date,l.reviewed_date,e.full_name,e.county FROM leave_requests l JOIN employees e ON l.employee_id=e.employee_id WHERE 1=1"; p = []
                else:
                    q = "SELECT l.leave_type,l.start_date,l.end_date,l.status,l.applied_date,l.reviewed_date,e.full_name FROM leave_requests l JOIN employees e ON l.employee_id=e.employee_id WHERE e.county=%s"; p = [user_county]
                if leave_filter_type != "All": q += " AND l.leave_type=%s"; p.append(leave_filter_type)
                if leave_filter_status != "All": q += " AND l.status=%s"; p.append(leave_filter_status)
                q += " ORDER BY l.applied_date DESC LIMIT 200"
                all_leaves = pd.read_sql(q, conn, params=p if p else None)
                if not all_leaves.empty:
                    c1, c2, c3 = st.columns(3)
                    c1.metric("⏳ Pending", len(all_leaves[all_leaves['status']=='Pending']))
                    c2.metric("✅ Approved", len(all_leaves[all_leaves['status']=='Approved']))
                    c3.metric("❌ Rejected", len(all_leaves[all_leaves['status']=='Rejected']))
                    filtered_leaves = show_export_toolbar(all_leaves, "leave_history", "Leave History")
                    st.dataframe(filtered_leaves, use_container_width=True, height=350)
                else: st.info("No leave records found")
            except Exception as e: st.error(f"Error: {e}")
            finally: conn.close()

# =====================================================
# PAYROLL
# =====================================================
elif menu_key == "Payroll":
    page_header("Payroll System", "Calculate salaries, statutory deductions, and generate payslips", "💰")
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            c1, c2 = st.columns(2)
            with c1: month = st.selectbox("Month", ["January","February","March","April","May","June","July","August","September","October","November","December"])
            with c2: year = int(st.number_input("Year", min_value=2020, max_value=2030, value=date.today().year))
            month_num = datetime.strptime(month, "%B").month

            if st.button("📊 Calculate Max Working Days"):
                with st.spinner("Calculating..."):
                    max_days = calculate_monthly_max_days(year, month_num)
                    st.success(f"✅ Max working days: **{max_days}** days"); st.rerun()

            cursor.execute("SELECT max_working_days, notes, calculated_date FROM monthly_working_days WHERE year=%s AND month=%s",(year,month_num))
            max_days_info = cursor.fetchone()
            if max_days_info:
                st.markdown(f'<div class="info-box">📅 <strong>{month} {year}</strong> — Max Working Days: <strong>{max_days_info["max_working_days"]} days</strong></div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="warn-box">⚠️ Working days not yet calculated. Click the button above.</div>', unsafe_allow_html=True)

            if is_super_admin or is_hr:
                payroll_county_filter = st.selectbox("Filter by County", ["All"]+COUNTIES, key="payroll_county_filter")
            else:
                payroll_county_filter = user_county

            payroll_query_params = (month_num, year, month_num, year, month_num, year, year, month_num)
            where_clause = "WHERE e.status='Active'"
            if not (is_super_admin or is_hr):
                where_clause += " AND e.county=%s"; payroll_query_params = payroll_query_params + (user_county,)
            elif payroll_county_filter != "All":
                where_clause += " AND e.county=%s"; payroll_query_params = payroll_query_params + (payroll_county_filter,)

            cursor.execute(f"""
                SELECT e.employee_id, e.full_name, e.role, e.county,
                    COALESCE(e.salary,0) AS monthly_salary,
                    COALESCE(e.helb_loan_monthly_deduction,0) AS helb_deduction,
                    COALESCE(mwd.max_working_days,22) AS max_working_days,
                    COALESCE(a.days_present,0) AS days_present,
                    COALESCE(ua.unpaid_days,0) AS unpaid_days,
                    COALESCE(r.total_km,0) AS total_km,
                    CASE
                        WHEN e.role IN ('Server','Tapper','Waiter','Bartender') THEN 450
                        WHEN e.role IN ('Rider','Delivery') THEN 45
                        ELSE COALESCE(e.salary,0)/NULLIF(COALESCE(mwd.max_working_days,22),0)
                    END AS daily_rate,
                    CASE
                        WHEN e.role IN ('Server','Tapper','Waiter','Bartender') THEN COALESCE(a.days_present,0)*450
                        WHEN e.role IN ('Rider','Delivery') THEN COALESCE(r.total_km,0)*45
                        ELSE COALESCE(e.salary,0)-(COALESCE(ua.unpaid_days,0)*(COALESCE(e.salary,0)/NULLIF(COALESCE(mwd.max_working_days,22),0)))
                    END AS gross_salary,
                    CASE
                        WHEN e.role IN ('Server','Tapper','Waiter','Bartender') THEN 300
                        WHEN e.role IN ('Rider','Delivery') THEN COALESCE(r.total_km,0)*45*0.0275
                        ELSE (COALESCE(e.salary,0)-(COALESCE(ua.unpaid_days,0)*(COALESCE(e.salary,0)/NULLIF(COALESCE(mwd.max_working_days,22),0))))*0.0275
                    END AS sha,
                    CASE
                        WHEN e.role IN ('Server','Tapper','Waiter','Bartender') THEN COALESCE(a.days_present,0)*450*0.06
                        WHEN e.role IN ('Rider','Delivery') THEN COALESCE(r.total_km,0)*45*0.06
                        ELSE (COALESCE(e.salary,0)-(COALESCE(ua.unpaid_days,0)*(COALESCE(e.salary,0)/NULLIF(COALESCE(mwd.max_working_days,22),0))))*0.06
                    END AS nssf,
                    CASE
                        WHEN e.role IN ('Server','Tapper','Waiter','Bartender') THEN COALESCE(a.days_present,0)*450*0.015
                        WHEN e.role IN ('Rider','Delivery') THEN COALESCE(r.total_km,0)*45*0.015
                        ELSE (COALESCE(e.salary,0)-(COALESCE(ua.unpaid_days,0)*(COALESCE(e.salary,0)/NULLIF(COALESCE(mwd.max_working_days,22),0))))*0.015
                    END AS housing_levy
                FROM employees e
                LEFT JOIN (SELECT employee_id, COUNT(*) AS days_present FROM attendance WHERE status='Present' AND MONTH(attendance_date)=%s AND YEAR(attendance_date)=%s GROUP BY employee_id) a ON a.employee_id=e.employee_id
                LEFT JOIN (SELECT employee_id, SUM(kilometers_covered) AS total_km FROM rider_km_tracking WHERE MONTH(tracking_date)=%s AND YEAR(tracking_date)=%s GROUP BY employee_id) r ON r.employee_id=e.employee_id
                LEFT JOIN (SELECT employee_id, COUNT(*) AS unpaid_days FROM attendance WHERE is_unpaid=1 AND MONTH(attendance_date)=%s AND YEAR(attendance_date)=%s GROUP BY employee_id) ua ON ua.employee_id=e.employee_id
                LEFT JOIN monthly_working_days mwd ON mwd.year=%s AND mwd.month=%s
                {where_clause} ORDER BY e.county, e.full_name
            """, payroll_query_params)
            employees_result = cursor.fetchall()

            if employees_result:
                total_gross = sum(float(r['gross_salary']) for r in employees_result)
                total_deductions = sum(float(r['sha'])+float(r['nssf'])+float(r['housing_levy'])+float(r['helb_deduction']) for r in employees_result)
                total_net = total_gross - total_deductions
                c1, c2, c3 = st.columns(3)
                c1.metric("💰 Total Gross", f"KES {total_gross:,.2f}")
                c2.metric("📉 Total Deductions", f"KES {total_deductions:,.2f}")
                c3.metric("✅ Total Net Pay", f"KES {total_net:,.2f}")

                disp_rows = []
                for r in employees_result:
                    rider = is_rider_role(r['role'])
                    gross = float(r['gross_salary']); nssf_v = float(r['nssf']); sha_v = float(r['sha']); hl_v = float(r['housing_levy']); helb_v = float(r['helb_deduction'])
                    net = gross - nssf_v - sha_v - hl_v - helb_v
                    disp_rows.append({'Name':r['full_name'],'Role':r['role'],'County':r['county'],'Days Present':r['days_present'],'KM Covered':f"{float(r['total_km']):.1f} km" if rider else '-','Gross Salary':f"KES {gross:,.2f}",'NSSF':f"KES {nssf_v:,.2f}",'SHA':f"KES {sha_v:,.2f}",'Housing Levy':f"KES {hl_v:,.2f}",'HELB':f"KES {helb_v:,.2f}",'Net Pay':f"KES {net:,.2f}"})
                payroll_display_df = pd.DataFrame(disp_rows)
                filtered_payroll = show_export_toolbar(payroll_display_df, f"payroll_{month}_{year}", "Payroll")
                st.dataframe(filtered_payroll, use_container_width=True, height=380)

                unpaid_list = [r for r in employees_result if r['unpaid_days'] > 0]
                if unpaid_list:
                    st.markdown("#### 📋 Unpaid Leave Summary")
                    unpaid_df = pd.DataFrame([{'Name':r['full_name'],'Role':r['role'],'County':r['county'],'Unpaid Days':r['unpaid_days'],'Daily Rate':f"KES {float(r['daily_rate']):,.2f}",'Gross':f"KES {float(r['gross_salary']):,.2f}"} for r in unpaid_list])
                    st.dataframe(unpaid_df, use_container_width=True)

                st.markdown("<div class='section-sep'></div>", unsafe_allow_html=True)
                st.markdown("#### 📄 Generate Payslip")
                emp_names = [row['full_name'] for row in employees_result]
                selected_emp = st.selectbox("Select Employee for Payslip", emp_names)
                emp_row = next(r for r in employees_result if r['full_name'] == selected_emp)
                days_present = int(emp_row['days_present']); gross_salary = float(emp_row['gross_salary'])
                nssf_val = float(emp_row['nssf']); sha_val = float(emp_row['sha']); housing_levy = float(emp_row['housing_levy'])
                helb_deduction = float(emp_row['helb_deduction']); net_salary = gross_salary-(nssf_val+sha_val+housing_levy)
                unpaid_deduction = float(emp_row['monthly_salary'])-gross_salary if gross_salary < float(emp_row['monthly_salary']) else 0
                daily_rate = float(emp_row['daily_rate']) if emp_row['daily_rate'] else 0
                total_km = float(emp_row['total_km']) if emp_row['total_km'] else 0
                role_lower = (emp_row['role'] or '').lower()
                if is_rider_role(role_lower): salary_note = f"Rider: {total_km:.1f} km × KES 45/km"
                elif is_daily_role(role_lower): salary_note = f"Daily Rate: KES 450 × {days_present} days"
                else: salary_note = f"Monthly Salary: KES {float(emp_row['monthly_salary']):,.2f}"
                cursor.execute("SELECT * FROM employees WHERE employee_id=%s",(emp_row['employee_id'],))
                full_emp_data = cursor.fetchone()
                if full_emp_data:
                    display_payslip_preview(full_emp_data, month, year, days_present, gross_salary, nssf_val, sha_val, housing_levy, net_salary, user_county, salary_note, unpaid_deduction, daily_rate, helb_deduction, total_km)
                    st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
                    if st.button("📥 Generate PDF Payslip", use_container_width=True):
                        pdf_buffer = generate_payslip_pdf(full_emp_data, month, year, days_present, gross_salary, nssf_val, sha_val, housing_levy, net_salary, user_county, total_km, unpaid_deduction, daily_rate, helb_deduction)
                        safe_name = re.sub(r'[^\w\s-]','',full_emp_data['full_name']).replace(' ','_')
                        st.download_button("💾 Download PDF", data=pdf_buffer, file_name=f"{safe_name}_payslip_{month}_{year}.pdf", mime="application/pdf", use_container_width=True)
            else:
                st.info("No active employees found")
        except Exception as e:
            st.error(f"Error: {e}")
        finally:
            conn.close()

# =====================================================
# RIDER KM
# =====================================================
elif menu_key == "Rider KM":
    page_header("Rider KM Tracking", "Track kilometers covered and calculate rider earnings", "🏍")
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            if is_super_admin or is_hr:
                cursor.execute("SELECT employee_id,full_name,county FROM employees WHERE LOWER(role) LIKE '%rider%' OR LOWER(role) LIKE '%delivery%' ORDER BY county,full_name")
            else:
                cursor.execute("SELECT employee_id,full_name FROM employees WHERE (LOWER(role) LIKE '%rider%' OR LOWER(role) LIKE '%delivery%') AND county=%s ORDER BY full_name",(user_county,))
            riders = cursor.fetchall()
            if riders:
                tab1, tab2 = st.tabs(["➕ Add KM Record","📊 KM History"])
                with tab1:
                    with st.form("km_tracking_form"):
                        rider_options = [f"{r['full_name']} ({r['county']})" if (is_super_admin or is_hr) else r['full_name'] for r in riders]
                        selected_rider = st.selectbox("Select Rider", rider_options)
                        rider_id = riders[rider_options.index(selected_rider)]['employee_id']
                        c1, c2 = st.columns(2)
                        with c1:
                            tracking_date = st.date_input("Date", value=date.today())
                            kilometers = st.number_input("Kilometers Covered", min_value=0.0, step=0.1, value=0.0)
                        with c2:
                            route = st.text_input("Route / Delivery Area")
                            amount = float(kilometers) * 45
                            st.markdown(f'<div class="info-box" style="margin-top:28px;">💰 Earnings: <strong>KES {amount:,.2f}</strong> ({kilometers:.1f} km × KES 45)</div>', unsafe_allow_html=True)
                        if st.form_submit_button("💾 Save KM Record", use_container_width=True):
                            cursor.execute("INSERT INTO rider_km_tracking (employee_id,tracking_date,kilometers_covered,amount_earned,route) VALUES (%s,%s,%s,%s,%s)",(rider_id,tracking_date,kilometers,amount,route))
                            conn.commit(); st.success(f"✅ Recorded {kilometers:.1f} km | KES {amount:,.2f}"); st.rerun()
                with tab2:
                    kc1, kc2 = st.columns(2)
                    with kc1: km_month_filter = st.selectbox("Month", ["All"]+["January","February","March","April","May","June","July","August","September","October","November","December"], key="km_month_filter")
                    with kc2: km_rider_filter = st.selectbox("Rider", ["All"]+[r['full_name'] for r in riders], key="km_rider_filter")
                    if is_super_admin or is_hr:
                        q = "SELECT r.tracking_date,e.full_name,e.county,r.kilometers_covered,r.amount_earned,r.route FROM rider_km_tracking r JOIN employees e ON r.employee_id=e.employee_id WHERE 1=1"; p = []
                    else:
                        q = "SELECT r.tracking_date,e.full_name,r.kilometers_covered,r.amount_earned,r.route FROM rider_km_tracking r JOIN employees e ON r.employee_id=e.employee_id WHERE e.county=%s"; p = [user_county]
                    if km_month_filter != "All": q += " AND MONTH(r.tracking_date)=%s"; p.append(datetime.strptime(km_month_filter,"%B").month)
                    if km_rider_filter != "All": q += " AND e.full_name=%s"; p.append(km_rider_filter)
                    q += " ORDER BY r.tracking_date DESC LIMIT 200"
                    history = pd.read_sql(q, conn, params=p if p else None)
                    if not history.empty:
                        c1, c2 = st.columns(2)
                        c1.metric("Total KM", f"{history['kilometers_covered'].sum():,.1f} km")
                        c2.metric("Total Earnings", f"KES {history['amount_earned'].sum():,.2f}")
                        filtered_history = show_export_toolbar(history, "rider_km", "Rider KM")
                        st.dataframe(filtered_history, use_container_width=True)
                    else: st.info("No KM records found")
            else:
                st.info("No riders found in the system")
        except Exception as e: st.error(f"Error: {e}")
        finally: conn.close()

# =====================================================
# DISCIPLINE
# =====================================================
elif menu_key == "Discipline" and (is_super_admin or is_hr):
    page_header("Discipline Case Management", "Track and manage employee discipline cases", "⚖️")
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            tab1, tab2, tab3, tab4 = st.tabs(["📋 Open Cases","➕ New Case","📁 Closed Cases","📊 Analytics"])
            with tab1:
                dc1, dc2 = st.columns(2)
                with dc1: disc_sev_filter = st.selectbox("Severity", ["All","Low","Medium","High","Critical"], key="disc_sev_filter")
                with dc2: disc_county_filter = st.selectbox("County", ["All"]+COUNTIES, key="disc_county_filter") if (is_super_admin or is_hr) else None
                if is_super_admin or is_hr:
                    q = "SELECT d.case_id,d.case_type,d.severity,d.stage,d.description,d.action_taken,d.hearing_date,d.status,d.created_at,e.full_name,e.role,e.county FROM discipline_cases d JOIN employees e ON d.employee_id=e.employee_id WHERE d.status='Open'"; p = []
                else:
                    q = "SELECT d.case_id,d.case_type,d.severity,d.stage,d.description,d.action_taken,d.hearing_date,d.status,d.created_at,e.full_name,e.role FROM discipline_cases d JOIN employees e ON d.employee_id=e.employee_id WHERE d.status='Open' AND e.county=%s"; p = [user_county]
                if disc_sev_filter != "All": q += " AND d.severity=%s"; p.append(disc_sev_filter)
                if (is_super_admin or is_hr) and disc_county_filter and disc_county_filter != "All": q += " AND e.county=%s"; p.append(disc_county_filter)
                q += " ORDER BY d.created_at DESC"
                cases = pd.read_sql(q, conn, params=p if p else None)
                if not cases.empty:
                    st.markdown(f'<div class="warn-box">⚠️ <strong>{len(cases)}</strong> open discipline case(s)</div>', unsafe_allow_html=True)
                    show_export_toolbar(cases, "open_cases", "Open Cases")
                    for _, case in cases.iterrows():
                        county_info = f" · {case['county']}" if 'county' in case else ""
                        with st.expander(f"Case #{case['case_id']}: {case['full_name']} ({case['role']}{county_info}) — {case['case_type']} [{case['severity']}]"):
                            c1, c2, c3 = st.columns(3)
                            c1.write(f"**Severity:** {case['severity']}"); c2.write(f"**Stage:** {case['stage']}"); c3.write(f"**Hearing:** {case['hearing_date']}")
                            st.write(f"**Description:** {case['description']}"); st.write(f"**Action Taken:** {case['action_taken']}")
                            stage_options = ["Verbal Warning","First Warning","Second Warning","Written Warning","Final Warning","Suspension","Termination"]
                            new_stage = st.selectbox("Update Stage", stage_options, index=stage_options.index(case['stage']) if case['stage'] in stage_options else 0, key=f"stage_sel_{case['case_id']}")
                            ca, cb = st.columns(2)
                            with ca:
                                if st.button("🔄 Update Stage", key=f"stage_{case['case_id']}"):
                                    cursor.execute("UPDATE discipline_cases SET stage=%s WHERE case_id=%s",(new_stage,case['case_id']))
                                    conn.commit(); st.success(f"Stage → {new_stage}"); st.rerun()
                            with cb:
                                if st.button("✅ Close Case", key=f"close_{case['case_id']}"):
                                    cursor.execute("UPDATE discipline_cases SET status='Closed' WHERE case_id=%s",(case['case_id'],))
                                    conn.commit(); st.success("Case closed"); st.rerun()
                else: st.info("🎉 No open discipline cases")
            with tab2:
                if is_super_admin or is_hr: cursor.execute("SELECT employee_id,full_name,county FROM employees ORDER BY full_name")
                else: cursor.execute("SELECT employee_id,full_name FROM employees WHERE county=%s ORDER BY full_name",(user_county,))
                employees = cursor.fetchall()
                if employees:
                    with st.form("new_case_form"):
                        emp_options = [f"{e['full_name']} ({e.get('county','')})" if (is_super_admin or is_hr) else e['full_name'] for e in employees]
                        selected_emp = st.selectbox("Employee", emp_options)
                        emp_id = int(employees[emp_options.index(selected_emp)]['employee_id'])
                        c1, c2 = st.columns(2)
                        with c1:
                            case_type = st.selectbox("Case Type", ["Absenteeism","Misconduct","Poor Performance","Policy Violation","Other"])
                            severity = st.selectbox("Severity", ["Low","Medium","High","Critical"])
                            stage = st.selectbox("Initial Stage", ["Verbal Warning","Written Warning","Final Warning","Suspension","Termination"])
                        with c2:
                            hearing_date = st.date_input("Hearing Date", value=date.today())
                            decision_date = st.date_input("Decision Date", value=date.today()+timedelta(days=7))
                        description = st.text_area("Case Description", height=100)
                        action_taken = st.text_area("Action Taken", height=100)
                        if st.form_submit_button("📝 Create Case", use_container_width=True):
                            cursor.execute("INSERT INTO discipline_cases (employee_id,case_type,severity,stage,description,action_taken,hearing_date,decision_date,status,created_by) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'Open',%s)",(emp_id,case_type,severity,stage,description,action_taken,hearing_date,decision_date,user_data['user_id']))
                            conn.commit(); st.success(f"✅ Case created for {selected_emp}"); st.rerun()
            with tab3:
                if is_super_admin or is_hr:
                    closed = pd.read_sql("SELECT d.case_id,e.full_name,e.county,d.case_type,d.severity,d.stage,d.status,d.created_at FROM discipline_cases d JOIN employees e ON d.employee_id=e.employee_id WHERE d.status='Closed' ORDER BY d.created_at DESC LIMIT 200", conn)
                else:
                    closed = pd.read_sql("SELECT d.case_id,e.full_name,d.case_type,d.severity,d.stage,d.status,d.created_at FROM discipline_cases d JOIN employees e ON d.employee_id=e.employee_id WHERE d.status='Closed' AND e.county=%s ORDER BY d.created_at DESC LIMIT 200", conn, params=(user_county,))
                if not closed.empty:
                    c1,c2,c3,c4 = st.columns(4)
                    c1.metric("Total Closed",len(closed)); c2.metric("Critical/High",len(closed[closed['severity'].isin(['High','Critical'])])); c3.metric("Medium",len(closed[closed['severity']=='Medium'])); c4.metric("Low",len(closed[closed['severity']=='Low']))
                    filtered_closed = show_export_toolbar(closed,"closed_cases","Closed Cases"); st.dataframe(filtered_closed,use_container_width=True)
                else: st.info("No closed cases found")
            with tab4:
                case_stats = pd.read_sql("SELECT severity, COUNT(*) as count FROM discipline_cases GROUP BY severity", conn)
                case_by_type = pd.read_sql("SELECT case_type, COUNT(*) as count FROM discipline_cases GROUP BY case_type", conn)
                if not case_stats.empty:
                    c1,c2 = st.columns(2)
                    with c1:
                        fig = px.pie(case_stats,names="severity",values="count",title="Cases by Severity",color_discrete_sequence=["#0b8c5a","#f0a500","#c0392b","#8b0000"])
                        fig.update_layout(font_family="Plus Jakarta Sans",paper_bgcolor="white"); st.plotly_chart(fig,use_container_width=True)
                    with c2:
                        if not case_by_type.empty:
                            fig = px.bar(case_by_type,x="case_type",y="count",title="Cases by Type",color="case_type",color_discrete_sequence=["#1e5fa8","#2e7ad4","#4fa3e0","#0d1f3c","#f0a500"])
                            fig.update_layout(font_family="Plus Jakarta Sans",paper_bgcolor="white",showlegend=False); st.plotly_chart(fig,use_container_width=True)
        except Exception as e: st.error(f"Error: {e}")
        finally: conn.close()

# =====================================================
# RELIEVERS
# =====================================================
elif menu_key == "Relievers":
    page_header("Relievers Management", "Manage relief staff and track their assignments", "🔄")
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            tab1, tab2 = st.tabs(["📋 Relievers List","➕ Add Reliever"])
            with tab1:
                if is_super_admin or is_hr: cursor.execute("SELECT * FROM relievers ORDER BY county, full_name")
                else: cursor.execute("SELECT * FROM relievers WHERE county=%s ORDER BY full_name",(user_county,))
                relievers = cursor.fetchall()
                if relievers:
                    df = pd.DataFrame(relievers)
                    filtered_relievers = show_export_toolbar(df,"relievers","Relievers"); st.dataframe(filtered_relievers,use_container_width=True)
                    st.markdown("<div class='section-sep'></div>",unsafe_allow_html=True); st.markdown("#### 🗑️ Remove Reliever")
                    reliever_options = [f"{r['full_name']} ({r.get('county','')})" for r in relievers]
                    selected_reliever = st.selectbox("Select Reliever", reliever_options)
                    if st.button("🗑️ Delete / Deactivate Reliever"):
                        idx = reliever_options.index(selected_reliever); reliever_id = int(relievers[idx]['reliever_id'])
                        cursor.execute("SELECT COUNT(*) as count FROM attendance_relievers WHERE reliever_id=%s",(reliever_id,))
                        relief_count = cursor.fetchone()['count']
                        if relief_count > 0:
                            cursor.execute("UPDATE relievers SET is_active=0 WHERE reliever_id=%s",(reliever_id,))
                            conn.commit(); st.success("Reliever deactivated (has history records)"); st.rerun()
                        else:
                            cursor.execute("DELETE FROM relievers WHERE reliever_id=%s",(reliever_id,))
                            conn.commit(); st.success(f"✅ {selected_reliever} deleted"); st.rerun()
                else: st.info("No relievers found.")
            with tab2:
                with st.form("add_reliever_form"):
                    c1, c2 = st.columns(2)
                    with c1:
                        full_name = st.text_input("Full Name *"); id_number = st.text_input("ID Number *"); phone = st.text_input("Phone *")
                    with c2:
                        email = st.text_input("Email"); role = st.text_input("Role / Specialization")
                        compensation_rate = st.number_input("Daily Rate (KES)", min_value=0, step=100, value=500)
                        use_dynamic_rate = st.checkbox("Use dynamic rate (employee's daily rate)", value=True)
                        county = st.selectbox("County", COUNTIES) if (is_super_admin or is_hr) else user_county
                        is_active = st.checkbox("Active", value=True)
                    if st.form_submit_button("💾 Save Reliever", use_container_width=True):
                        if not full_name or not id_number or not phone: st.warning("Please fill required fields (*)")
                        else:
                            try:
                                cursor.execute("INSERT INTO relievers (full_name,id_number,phone,email,role,county,compensation_rate,use_dynamic_rate,is_active) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",(full_name,id_number,phone,email,role,county,compensation_rate,use_dynamic_rate,is_active))
                                conn.commit(); st.success(f"✅ Reliever **{full_name}** added!"); st.rerun()
                            except Error as e: st.error(f"Database error: {e}")
        except Exception as e: st.error(f"Error: {e}")
        finally: conn.close()

# =====================================================
# ANALYTICS
# =====================================================
elif menu_key == "Analytics":
    page_header("HR Analytics", "Comprehensive insights across your workforce", "📈")
    conn = get_db_connection()
    if conn:
        try:
            ac1, ac2 = st.columns(2)
            with ac2: analytics_period = st.selectbox("Period", ["Last 30 Days","Last 60 Days","Last 90 Days","This Year"], key="analytics_period")
            period_days = {"Last 30 Days":30,"Last 60 Days":60,"Last 90 Days":90,"This Year":365}[analytics_period]
            c1, c2 = st.columns(2)
            with c1:
                if is_super_admin or is_hr:
                    role_df = pd.read_sql("SELECT role, county, COUNT(*) as count FROM employees GROUP BY role, county ORDER BY count DESC LIMIT 20", conn)
                    if not role_df.empty:
                        fig = px.bar(role_df,x="role",y="count",color="county",title="Employees by Role & County",color_discrete_sequence=["#1e5fa8","#2e7ad4","#4fa3e0","#0d1f3c","#f0a500"])
                        fig.update_layout(font_family="Plus Jakarta Sans",paper_bgcolor="white",plot_bgcolor="white",margin=dict(t=40,b=10),legend=dict(orientation="h",y=-0.2))
                        fig.update_xaxes(title=""); fig.update_yaxes(gridcolor="#f0f4f8"); st.plotly_chart(fig,use_container_width=True)
                else:
                    role_df = pd.read_sql("SELECT role, COUNT(*) as count FROM employees WHERE county=%s GROUP BY role", conn, params=(user_county,))
                    if not role_df.empty:
                        fig = px.bar(role_df,x="role",y="count",title=f"Roles in {user_county}",color="role",color_discrete_sequence=["#1e5fa8","#2e7ad4","#4fa3e0","#0d1f3c","#f0a500"])
                        fig.update_layout(font_family="Plus Jakarta Sans",paper_bgcolor="white",showlegend=False); st.plotly_chart(fig,use_container_width=True)
            with c2:
                if is_super_admin or is_hr:
                    county_df = pd.read_sql("SELECT county, COUNT(*) as count FROM employees GROUP BY county", conn)
                    if not county_df.empty:
                        fig = px.pie(county_df,names="county",values="count",title="Distribution by County",color_discrete_sequence=["#1e5fa8","#2e7ad4","#4fa3e0","#0d1f3c","#f0a500"])
                        fig.update_layout(font_family="Plus Jakarta Sans",paper_bgcolor="white"); st.plotly_chart(fig,use_container_width=True)
                else:
                    status_df = pd.read_sql("SELECT status, COUNT(*) as count FROM employees WHERE county=%s GROUP BY status", conn, params=(user_county,))
                    if not status_df.empty:
                        fig = px.pie(status_df,names="status",values="count",title="Employee Status",color_discrete_sequence=["#0b8c5a","#f0a500","#c0392b"])
                        fig.update_layout(font_family="Plus Jakarta Sans",paper_bgcolor="white"); st.plotly_chart(fig,use_container_width=True)
            st.markdown(f"#### 📅 Attendance — {analytics_period}")
            if is_super_admin or is_hr:
                att_df = pd.read_sql(f"SELECT a.status as attendance_status, e.county, COUNT(*) as count FROM attendance a JOIN employees e ON a.employee_id=e.employee_id WHERE a.attendance_date>=DATE_SUB(CURDATE(),INTERVAL {period_days} DAY) GROUP BY a.status, e.county", conn)
                if not att_df.empty:
                    fig = px.bar(att_df,x="county",y="count",color="attendance_status",title="Attendance by County",color_discrete_sequence=["#0b8c5a","#f0a500","#c0392b","#2e7ad4"])
                    fig.update_layout(font_family="Plus Jakarta Sans",paper_bgcolor="white",plot_bgcolor="white"); fig.update_yaxes(gridcolor="#f0f4f8"); st.plotly_chart(fig,use_container_width=True)
            else:
                att_df = pd.read_sql(f"SELECT a.status as attendance_status, COUNT(*) as count FROM attendance a JOIN employees e ON a.employee_id=e.employee_id WHERE a.attendance_date>=DATE_SUB(CURDATE(),INTERVAL {period_days} DAY) AND e.county=%s GROUP BY a.status", conn, params=(user_county,))
                if not att_df.empty:
                    fig = px.pie(att_df,names="attendance_status",values="count",title="Attendance Summary",color_discrete_sequence=["#0b8c5a","#f0a500","#c0392b","#2e7ad4"])
                    fig.update_layout(font_family="Plus Jakarta Sans",paper_bgcolor="white"); st.plotly_chart(fig,use_container_width=True)
            st.markdown("#### 🏖 Leave Analysis (Current Year)")
            if is_super_admin or is_hr:
                leave_df = pd.read_sql("SELECT l.leave_type, l.status, COUNT(*) as count FROM leave_requests l JOIN employees e ON l.employee_id=e.employee_id WHERE YEAR(l.applied_date)=YEAR(CURDATE()) GROUP BY l.leave_type, l.status", conn)
                if not leave_df.empty:
                    fig = px.bar(leave_df,x="leave_type",y="count",color="status",title="Leave by Type & Status",color_discrete_sequence=["#f0a500","#0b8c5a","#c0392b"])
                    fig.update_layout(font_family="Plus Jakarta Sans",paper_bgcolor="white",plot_bgcolor="white"); fig.update_yaxes(gridcolor="#f0f4f8"); st.plotly_chart(fig,use_container_width=True)
        except Exception as e: st.error(f"Error: {e}")
        finally: conn.close()

# =====================================================
# MESSAGES
# =====================================================
elif menu_key == "Messages":
    page_header("Team Messages", "Internal communication channel for HR team and county admins", "💬")
    unread = get_unread_count(current_user_id)
    if unread > 0:
        st.markdown(f'<div class="info-box">💬 You have <strong>{unread} unread message(s)</strong></div>', unsafe_allow_html=True)
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""CREATE TABLE IF NOT EXISTS chat_messages (
                msg_id INT AUTO_INCREMENT PRIMARY KEY, sender_id INT NOT NULL,
                sender_name VARCHAR(100), message TEXT, sent_at DATETIME DEFAULT NOW(), is_read TINYINT(1) DEFAULT 0)""")
            cursor.execute("UPDATE chat_messages SET is_read=1 WHERE sender_id!=%s",(current_user_id,))
            conn.commit()
        except: pass
        finally: conn.close()

    if 'messages_cleaned' not in st.session_state:
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT msg_id, message FROM chat_messages")
                old_msgs = cursor.fetchall()
                for msg_id, msg_text in old_msgs:
                    if msg_text and ('<' in msg_text or '>' in msg_text):
                        clean_text = re.sub(r'<[^>]+>', '', msg_text)
                        cursor.execute("UPDATE chat_messages SET message=%s WHERE msg_id=%s",(clean_text,msg_id))
                conn.commit(); st.session_state.messages_cleaned = True
            except: pass
            finally: conn.close()

    st.markdown('<div style="background:white;border:1px solid #dde6f0;border-radius:14px;overflow:hidden;margin-bottom:16px;"><div style="background:linear-gradient(135deg,#0d1f3c,#1e5fa8);padding:14px 20px;color:white;font-weight:700;font-size:14px;">💬 HR Team Channel</div>', unsafe_allow_html=True)
    messages = load_chat_messages(current_user_id)
    st.markdown('<div style="padding:16px;max-height:420px;overflow-y:auto;background:#f8fafc;">', unsafe_allow_html=True)
    if not messages:
        st.markdown('<div style="text-align:center;color:#8090a6;padding:40px;font-size:13px;">No messages yet. Start the conversation!</div>', unsafe_allow_html=True)
    else:
        for msg in messages:
            is_me = msg['sender_id'] == current_user_id
            name = "You" if is_me else msg.get('sender_name','Unknown')
            time_str = msg['sent_at'].strftime('%d %b %H:%M') if msg.get('sent_at') else ''
            message_text = re.sub(r'<[^>]+>','',str(msg['message']) if msg['message'] else '')
            if is_me:
                st.markdown(f'<div style="text-align:right;margin-bottom:12px;"><div style="font-size:10px;color:#8090a6;margin-bottom:3px;font-weight:600;">{name} · {time_str}</div><div style="display:inline-block;padding:9px 14px;border-radius:12px;max-width:70%;font-size:13px;background:#1e5fa8;color:white;border-bottom-right-radius:4px;">{message_text}</div></div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div style="text-align:left;margin-bottom:12px;"><div style="font-size:10px;color:#8090a6;margin-bottom:3px;font-weight:600;">{name} · {time_str}</div><div style="display:inline-block;padding:9px 14px;border-radius:12px;max-width:70%;font-size:13px;background:white;color:#0d1f3c;border:1px solid #dde6f0;border-bottom-left-radius:4px;">{message_text}</div></div>', unsafe_allow_html=True)
    st.markdown('</div></div>', unsafe_allow_html=True)
    c1, c2 = st.columns([5, 1])
    with c1: new_message = st.text_input("Type your message...", placeholder="Write a message to the HR team...", label_visibility="collapsed", key="chat_input_main")
    with c2:
        if st.button("📤 Send", use_container_width=True):
            if new_message and new_message.strip():
                send_chat_message(current_user_id, display_name, new_message.strip()); st.rerun()
            else: st.warning("Please type a message")
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT full_name, user_type, county FROM users WHERE is_active=1 ORDER BY user_type")
            all_users = cursor.fetchall()
            st.markdown("#### 👥 HR Team Members")
            cols = st.columns(min(len(all_users), 4))
            for i, u in enumerate(all_users):
                with cols[i % 4]:
                    badge = "🔴 Super Admin" if u['user_type']=='super_admin' else "🟡 HR" if u['user_type']=='hr' else f"🟢 {u.get('county','')}"
                    st.markdown(f'<div style="background:white;border:1px solid #dde6f0;border-radius:10px;padding:12px;text-align:center;margin-bottom:8px;"><div style="font-weight:600;font-size:13px;color:#0d1f3c;">{u["full_name"]}</div><div style="font-size:11px;color:#8090a6;margin-top:4px;">{badge}</div></div>', unsafe_allow_html=True)
        except: pass
        finally: conn.close()

# =====================================================
# ADMIN
# =====================================================
elif menu_key == "Admin" and (is_super_admin or is_hr):
    page_header("Admin Panel", "User management and system configuration", "⚙️")
    tab1, tab2, tab3, tab4 = st.tabs(["👥 Admins","➕ Create Admin","✏️ Edit Users","📊 System Overview"])
    with tab1:
        conn = get_db_connection()
        if conn:
            admins = pd.read_sql("SELECT user_id,username,full_name,email,user_type,county,is_active FROM users WHERE user_type IN ('county_admin','hr') ORDER BY county,username", conn)
            if not admins.empty:
                filtered_admins = show_export_toolbar(admins,"admin_users","Admin Users"); st.dataframe(filtered_admins,use_container_width=True)
                st.markdown("<div class='section-sep'></div>",unsafe_allow_html=True)
                admin_options = [f"{row['username']} ({row.get('county','N/A')})" for _,row in admins.iterrows()]
                selected_admin = st.selectbox("Select Account to Delete", admin_options)
                if st.button("⚠️ Delete Admin Account"):
                    idx = admin_options.index(selected_admin); admin_id = int(admins.iloc[idx]['user_id'])
                    confirm = st.text_input("Type DELETE to confirm")
                    if confirm == "DELETE":
                        cursor = conn.cursor(); cursor.execute("DELETE FROM users WHERE user_id=%s",(admin_id,)); conn.commit(); st.success("Admin deleted"); st.rerun()
            conn.close()
    with tab2:
        conn = get_db_connection()
        if conn:
            with st.form("add_admin_form"):
                c1, c2 = st.columns(2)
                with c1: new_username=st.text_input("Username *"); new_fullname=st.text_input("Full Name *"); new_email=st.text_input("Email *")
                with c2: new_county=st.selectbox("County",COUNTIES); new_user_type=st.selectbox("User Type",["county_admin","hr"]); new_password=st.text_input("Initial Password",value="Abcd1234")
                if st.form_submit_button("➕ Create Admin Account", use_container_width=True):
                    if not new_username or not new_fullname or not new_email: st.warning("Please fill all fields")
                    elif not validate_email(new_email): st.warning("Please enter a valid email")
                    else:
                        cursor = conn.cursor()
                        try:
                            cursor.execute("INSERT INTO users (username,password,full_name,email,role,user_type,county,is_active) VALUES (%s,%s,%s,%s,'Administrator',%s,%s,1)",(new_username,hash_password(new_password),new_fullname,new_email,new_user_type,new_county))
                            conn.commit(); st.success(f"✅ Account created. Password: {new_password}"); st.rerun()
                        except Error as e: st.error(f"Error: {e}")
            conn.close()
    with tab3:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT user_id,username,full_name,email,user_type,county,is_active FROM users ORDER BY username")
            users = cursor.fetchall()
            if users:
                user_options = [f"{u['username']} ({u['full_name']}) [{u['user_type']}]" for u in users]
                selected_user = st.selectbox("Select User to Edit", user_options)
                idx = user_options.index(selected_user); sel = users[idx]
                with st.form("edit_user_form"):
                    c1, c2 = st.columns(2)
                    with c1: edit_username=st.text_input("Username",value=sel['username']); edit_fullname=st.text_input("Full Name",value=sel['full_name'] or ''); edit_email=st.text_input("Email",value=sel['email'] or '')
                    with c2:
                        edit_user_type=st.selectbox("User Type",["county_admin","hr","super_admin"],index=["county_admin","hr","super_admin"].index(sel['user_type']) if sel['user_type'] in ["county_admin","hr","super_admin"] else 0)
                        edit_county=st.selectbox("County",COUNTIES+["All"],index=COUNTIES.index(sel['county']) if sel['county'] in COUNTIES else len(COUNTIES))
                        edit_is_active=st.checkbox("Active",value=sel['is_active']==1); new_password=st.text_input("New Password (blank=keep)",type="password")
                    if st.form_submit_button("💾 Update User", use_container_width=True):
                        try:
                            if new_password: cursor.execute("UPDATE users SET username=%s,full_name=%s,email=%s,user_type=%s,county=%s,is_active=%s,password=%s WHERE user_id=%s",(edit_username,edit_fullname,edit_email,edit_user_type,edit_county if edit_county!="All" else None,edit_is_active,hash_password(new_password),sel['user_id']))
                            else: cursor.execute("UPDATE users SET username=%s,full_name=%s,email=%s,user_type=%s,county=%s,is_active=%s WHERE user_id=%s",(edit_username,edit_fullname,edit_email,edit_user_type,edit_county if edit_county!="All" else None,edit_is_active,sel['user_id']))
                            conn.commit(); st.success(f"✅ User {edit_username} updated!"); st.rerun()
                        except Error as e: st.error(f"Error: {e}")
            conn.close()
    with tab4:
        conn = get_db_connection()
        if conn:
            stats = pd.read_sql("""SELECT e.county, COUNT(DISTINCT e.employee_id) as total_employees,
                SUM(CASE WHEN e.status='Active' THEN 1 ELSE 0 END) as active_employees,
                COUNT(DISTINCT l.leave_id) as leave_requests, COUNT(DISTINCT d.case_id) as discipline_cases
                FROM employees e LEFT JOIN leave_requests l ON e.employee_id=l.employee_id
                LEFT JOIN discipline_cases d ON e.employee_id=d.employee_id GROUP BY e.county""", conn)
            if not stats.empty:
                filtered_stats = show_export_toolbar(stats,"system_overview","System Overview"); st.dataframe(filtered_stats,use_container_width=True)
                fig = px.bar(stats,x="county",y="total_employees",color="county",title="Employees per County",color_discrete_sequence=["#1e5fa8","#2e7ad4","#4fa3e0","#0d1f3c","#f0a500"])
                fig.update_layout(font_family="Plus Jakarta Sans",paper_bgcolor="white",showlegend=False); st.plotly_chart(fig,use_container_width=True)
            conn.close()

# =========================
# FOOTER
# =========================
st.markdown('<div class="footer">© 2026 Morsan HR Consulting LTD &nbsp;·&nbsp; Powered by PGAnalytics Inc &nbsp;·&nbsp;All Rights Reserved</div>', unsafe_allow_html=True)

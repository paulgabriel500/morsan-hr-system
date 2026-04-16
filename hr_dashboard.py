# =========================================================
# MORSAN HR CONSULTING LTD
# ENTERPRISE HR SYSTEM v9 (CLEAN + STABLE)
# =========================================================

import streamlit as st
import mysql.connector
import pandas as pd
import plotly.express as px
from reportlab.pdfgen import canvas
from io import BytesIO

# =========================
# CONFIG
# =========================
st.set_page_config(page_title="Morsan HR System", layout="wide")

# =========================
# DATABASE
# =========================
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="@pAULWEKESA1996#",
    database="Morsanhr_workforce_db"
)
cursor = conn.cursor()

# =========================
# LOGIN FUNCTION
# =========================
def login(u, p):
    cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (u, p))
    return cursor.fetchone()

if "auth" not in st.session_state:
    st.session_state.auth = False

# =========================
# LOGIN PAGE
# =========================
if not st.session_state.auth:

    st.title("🔐 Morsan HR Consulting LTD")

    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if st.button("Login"):
        if login(u, p):
            st.session_state.auth = True
            st.rerun()
        else:
            st.error("Invalid credentials")

# =========================
# MAIN SYSTEM
# =========================
else:

    st.sidebar.title("Morsan HR SYSTEM 🚀")

    menu = st.sidebar.radio(
        "Modules",
        ["Dashboard", "Employees", "Attendance", "Leave", "Payroll", "Analytics"]
    )

    if st.sidebar.button("Logout"):
        st.session_state.auth = False
        st.rerun()

    # =====================================================
    # DASHBOARD
    # =====================================================
    if menu == "Dashboard":

        st.title("📊 HR Dashboard")

        emp = pd.read_sql("SELECT COUNT(*) c FROM employees", conn).iloc[0,0]
        att = pd.read_sql("SELECT COUNT(*) c FROM attendance", conn).iloc[0,0]
        leave = pd.read_sql("SELECT COUNT(*) c FROM leave_requests", conn).iloc[0,0]

        c1, c2, c3 = st.columns(3)
        c1.metric("Employees", emp)
        c2.metric("Attendance", att)
        c3.metric("Leaves", leave)

        role = pd.read_sql("SELECT role, COUNT(*) total FROM employees GROUP BY role", conn)
        st.plotly_chart(px.bar(role, x="role", y="total", color="role"))

        gender = pd.read_sql("SELECT gender, COUNT(*) total FROM employees GROUP BY gender", conn)
        st.plotly_chart(px.pie(gender, names="gender", values="total"))

        bank_name = pd.read_sql("SELECT bank_name, COUNT(*) total FROM employees GROUP BY bank_name", conn) 
        st.plotly_chart(px.bar(bank_name, x="bank_name", y="total", color="bank_name")) 
        
        hire_date = pd.read_sql("SELECT hire_date, COUNT(*) total FROM employees GROUP BY hire_date", conn) 
        st.plotly_chart(px.bar(hire_date, x="hire_date", y="total", color="hire_date")) 
        
        termination_date = pd.read_sql("SELECT termination_date, COUNT(*) total FROM employees GROUP BY termination_date", conn) 
        st.plotly_chart(px.bar(termination_date, x="termination_date", y="total", color="termination_date"))

    # =====================================================
    # EMPLOYEES
    # =====================================================
    elif menu == "Employees":

        st.title("👨‍💼 Employees")
        df = pd.read_sql("SELECT * FROM employees", conn)
        st.dataframe(df, use_container_width=True)

    # =====================================================
    # ATTENDANCE
    # =====================================================
    elif menu == "Attendance":

        st.title("🕒 Attendance")

        df = pd.read_sql("SELECT * FROM attendance", conn)
        st.dataframe(df)

        st.subheader("➕ Add Attendance")

        emp = st.selectbox(
            "Employee",
            pd.read_sql("SELECT employee_id FROM employees", conn)["employee_id"]
        )

        date = st.date_input("Date")
        status = st.selectbox("Status", ["Present", "Absent"])

        if st.button("Save Attendance"):
            cursor.execute("""
                INSERT INTO attendance (employee_id, attendance_date, status, check_in, check_out)
                VALUES (%s,%s,%s,%s,%s)
            """, (emp, date, status, "08:00:00", "16:00:00"))
            conn.commit()
            st.success("Attendance saved")

    # =====================================================
    # LEAVE MODULE
    # =====================================================
    elif menu == "Leave":

        st.title("🏖 Leave Management")

        tab1, tab2, tab3 = st.tabs(["Apply Leave", "Manage Requests", "Analytics"])

        with tab1:
            emp_df = pd.read_sql("SELECT employee_id, full_name FROM employees", conn)

            if emp_df.empty:
                st.warning("No employees found")
            else:
                emp_name = st.selectbox("Employee", emp_df["full_name"])
                emp_id = emp_df[emp_df["full_name"] == emp_name]["employee_id"].values[0]

                leave_type = st.selectbox("Leave Type", ["Annual", "Sick", "Emergency"])
                start = st.date_input("Start Date")
                end = st.date_input("End Date")
                reason = st.text_area("Reason")

                if st.button("Submit Leave"):
                    cursor.execute("""
                        INSERT INTO leave_requests 
                        (employee_id, leave_type, start_date, end_date, reason, status)
                        VALUES (%s,%s,%s,%s,%s,'Pending')
                    """, (emp_id, leave_type, start, end, reason))
                    conn.commit()
                    st.success("Leave submitted")

        with tab2:
            leave_df = pd.read_sql("""
                SELECT l.*, e.full_name
                FROM leave_requests l
                LEFT JOIN employees e ON l.employee_id = e.employee_id
            """, conn)

            if not leave_df.empty:
                st.dataframe(leave_df)

                id_col = "leave_id" if "leave_id" in leave_df.columns else leave_df.columns[0]
                leave_id = st.selectbox("Select Leave", leave_df[id_col])

                if st.button("Approve"):
                    cursor.execute(f"""
                        UPDATE leave_requests SET status='Approved'
                        WHERE {id_col}=%s
                    """, (leave_id,))
                    conn.commit()
                    st.success("Approved")

                if st.button("Reject"):
                    cursor.execute(f"""
                        UPDATE leave_requests SET status='Rejected'
                        WHERE {id_col}=%s
                    """, (leave_id,))
                    conn.commit()
                    st.error("Rejected")
            else:
                st.info("No leave records")

        with tab3:
            leave_df = pd.read_sql("""
                SELECT e.full_name, e.role, l.leave_type
                FROM leave_requests l
                LEFT JOIN employees e ON l.employee_id = e.employee_id
            """, conn)

            if not leave_df.empty:
                st.plotly_chart(px.bar(
                    leave_df.groupby("full_name").size().reset_index(name="count"),
                    x="full_name", y="count"
                ))

                st.plotly_chart(px.bar(
                    leave_df.groupby("role").size().reset_index(name="count"),
                    x="role", y="count"
                ))

                st.plotly_chart(px.pie(
                    leave_df.groupby("leave_type").size().reset_index(name="count"),
                    names="leave_type", values="count"
                ))
            else:
                st.info("No analytics data")

    # =====================================================
    # PAYROLL
    # =====================================================
    elif menu == "Payroll":

        st.title("💰 Payroll System")

        df = pd.read_sql("SELECT * FROM payroll_summary", conn)
        st.dataframe(df)

        if not df.empty:

            col1, col2 = st.columns(2)

            month = col1.selectbox("Select Month", [
                "January","February","March","April","May","June",
                "July","August","September","October","November","December"
            ])

            year = col2.number_input("Year", min_value=2020, max_value=2100, value=2026)

            emp = st.selectbox("Select Employee", df["full_name"])
            d = df[df["full_name"] == emp].iloc[0]

            st.subheader("📄 Payslip Preview")

            st.markdown(f"""
            <div style="text-align:center;">
                <h2>MORSAN HR CONSULTING LTD</h2>
                <h4>Payslip - {month} {year}</h4>
            </div>

            <hr>

            <b>Employee Name:</b> {d['full_name']}<br>
            <b>Role:</b> {d['role']}<br>
            <b>Days Present:</b> {d.get('days_present',0)}<br>

            <hr>

            <b>Gross Salary:</b> {d['gross_salary']}<br>
            <b>SHA:</b> {d['sha']}<br>
            <b>NSSF:</b> {d['nssf']}<br>
            <b>Housing Levy:</b> {d['housing_levy']}<br>

            <hr>

            <b>Total Deductions:</b> {d.get('total_deductions',0)}<br>
            <h3>NET PAY: {d.get('net_salary',0)}</h3>

            <hr>
            <center><i>System Generated Document - No Signature Required</i></center>
            """, unsafe_allow_html=True)

            if st.button("Download Payslip PDF"):

                buffer = BytesIO()
                p = canvas.Canvas(buffer, pagesize=(595, 842))

                try:
                    p.drawImage("logo.png", 230, 730, width=120, height=80)
                except:
                    pass

                p.setFont("Helvetica-Bold", 14)
                p.drawCentredString(300, 710, "MORSAN HR CONSULTING LTD")

                p.setFont("Helvetica", 11)
                p.drawCentredString(300, 695, f"PAYSLIP - {month.upper()} {year}")

                y = 660
                p.setFont("Helvetica", 10)

                p.drawCentredString(300, y, f"Employee: {d['full_name']}"); y -= 20
                p.drawCentredString(300, y, f"Days Worked: {d['days_present']}"); y -= 20
                p.drawCentredString(300, y, f"Role: {d['role']}"); y -= 20
                p.drawCentredString(300, y, f"Gross: {d['gross_salary']}"); y -= 20
                p.drawCentredString(300, y, f"SHA: {d['sha']}"); y -= 20
                p.drawCentredString(300, y, f"Housing_levy: {d['housing_levy']}"); y -= 20
                p.drawCentredString(300, y, f"NSSF: {d['nssf']}"); y -= 20

                p.drawCentredString(300, y, f"Net Pay: {d.get('net_salary',0)}")

                p.save()
                buffer.seek(0)

                st.download_button(
                    "Download PDF",
                    buffer,
                    file_name=f"{emp}_payslip.pdf"
                )

    # =====================================================
    # ANALYTICS
    # =====================================================
    elif menu == "Analytics":

        st.title("📊 HR Analytics")

        df = pd.read_sql("SELECT * FROM attendance", conn)

        st.metric("Total Records", len(df))
        st.metric("Absent", len(df[df["status"] == "Absent"]))

        st.plotly_chart(px.histogram(df, x="status", color="status"))

# =========================
# FOOTER
# =========================
st.markdown("---")
st.markdown("© 2026 Morsan HR Consulting LTD | Developed by Paul Gabriel")
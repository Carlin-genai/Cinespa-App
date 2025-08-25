"""
Integrated Streamlit Task Manager
- Authentication (SQLite)
- Roles: manager / employee
- User Management (Add/Edit/Delete users)
- Task Management (CRUD with priority, status, attachments)
- Daily Reports (with file uploads)
- Analytics (charts, status/priority breakdown)
- Colorful Dashboard
"""

import streamlit as st
import sqlite3
from datetime import datetime, date
import pandas as pd
import os

# -------------------------------
# Constants
# -------------------------------
DB_PATH = "app_data.db"
UPLOAD_DIR = "uploads"
STATUS_OPTIONS = ["Not Started", "On Process", "Almost Done", "In Progress", "Blocked", "Completed"]
PRIORITY_OPTIONS = ["Low", "Medium", "High", "Critical"]

os.makedirs(UPLOAD_DIR, exist_ok=True)

# -------------------------------
# Database Setup
# -------------------------------
def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT,
        full_name TEXT
    )""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        assignee_id INTEGER,
        priority TEXT,
        status TEXT,
        created_by INTEGER,
        created_at TEXT,
        attachment TEXT
    )""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS reports(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER,
        report_date TEXT,
        description TEXT,
        attachment TEXT
    )""")

    conn.commit()

    # Create default admin
    cur.execute("SELECT * FROM users WHERE username=?", ("admin",))
    if not cur.fetchone():
        cur.execute("INSERT INTO users (username,password,role,full_name) VALUES (?,?,?,?)",
                    ("admin", "admin", "manager", "Administrator"))
        conn.commit()
    conn.close()

init_db()

# -------------------------------
# Helpers
# -------------------------------
def authenticate(username, password):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def get_users(role=None):
    conn = get_conn()
    cur = conn.cursor()
    if role:
        cur.execute("SELECT * FROM users WHERE role=?", (role,))
    else:
        cur.execute("SELECT * FROM users")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def save_uploaded_file(uploaded_file):
    if not uploaded_file: return None
    ts = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    filename = f"{ts}_{uploaded_file.name}"
    path = os.path.join(UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return path

def add_user(username, password, role, full_name):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO users (username,password,role,full_name) VALUES (?,?,?,?)",
                    (username, password, role, full_name))
        conn.commit()
        return True, "✅ User added"
    except sqlite3.IntegrityError:
        return False, "❌ Username already exists"
    finally:
        conn.close()

def update_user(uid, username, full_name, role):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE users SET username=?, full_name=?, role=? WHERE id=?",
                (username, full_name, role, uid))
    conn.commit()
    conn.close()

def delete_user(uid):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE id=?", (uid,))
    conn.commit()
    conn.close()

def create_task(title, desc, assignee_id, priority, created_by, attachment):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO tasks (title,description,assignee_id,priority,status,created_by,created_at,attachment) VALUES (?,?,?,?,?,?,?,?)",
                (title, desc, assignee_id, priority, "Not Started", created_by, datetime.utcnow().isoformat(), attachment))
    conn.commit()
    conn.close()

def update_task(task_id, title, desc, assignee_id, priority, status, attachment):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE tasks SET title=?, description=?, assignee_id=?, priority=?, status=?, attachment=? WHERE id=?",
                (title, desc, assignee_id, priority, status, attachment, task_id))
    conn.commit()
    conn.close()

def delete_task(task_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()
    conn.close()

def list_tasks(filter_assignee=None):
    conn = get_conn()
    cur = conn.cursor()
    if filter_assignee:
        cur.execute("SELECT t.*, u.full_name as assignee_name FROM tasks t LEFT JOIN users u ON t.assignee_id=u.id WHERE assignee_id=? ORDER BY created_at DESC",
                    (filter_assignee,))
    else:
        cur.execute("SELECT t.*, u.full_name as assignee_name FROM tasks t LEFT JOIN users u ON t.assignee_id=u.id ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_report(employee_id, desc, file):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO reports (employee_id,report_date,description,attachment) VALUES (?,?,?,?)",
                (employee_id, date.today().isoformat(), desc, file))
    conn.commit()
    conn.close()

def get_reports():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT r.*, u.full_name as employee FROM reports r LEFT JOIN users u ON r.employee_id=u.id ORDER BY report_date DESC")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# -------------------------------
# App UI
# -------------------------------
st.set_page_config(page_title="🎨 Task Manager", layout="wide")

if "user" not in st.session_state:
    st.session_state.user = None

# --- Login ---
with st.sidebar:
    st.title("🎨 Task Manager")
    if st.session_state.user:
        st.write(f"👤 {st.session_state.user['full_name']} ({st.session_state.user['role']})")
        if st.button("Logout"):
            st.session_state.user = None
            st.rerun()
    else:
        st.subheader("Login")
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("Sign In"):
            user = authenticate(u.strip(), p)
            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("❌ Invalid credentials")
        st.info("Default login: admin / admin")

if not st.session_state.user:
    st.stop()

user = st.session_state.user
menu = ["Dashboard", "My Tasks", "Assign Task", "Team", "Daily Reports", "Analytics"] if user["role"]=="manager" else ["Dashboard","My Tasks","Daily Reports","Analytics"]
choice = st.sidebar.radio("📌 Menu", menu)

# --- Dashboard ---
if choice=="Dashboard":
    st.header("📊 Dashboard")
    tasks = list_tasks() if user["role"]=="manager" else list_tasks(filter_assignee=user["id"])
    df = pd.DataFrame(tasks)
    if df.empty:
        st.info("No tasks yet")
    else:
        col1,col2,col3 = st.columns(3)
        col1.metric("Total", len(df))
        col2.metric("Completed", len(df[df["status"]=="Completed"]))
        col3.metric("Blocked", len(df[df["status"]=="Blocked"]))
        st.dataframe(df[["id","title","assignee_name","priority","status"]])

# --- My Tasks ---
elif choice=="My Tasks":
    st.header("📝 My Tasks")
    tasks = list_tasks(filter_assignee=user["id"]) if user["role"]!="manager" else list_tasks()
    if not tasks: st.info("No tasks yet")
    for t in tasks:
        st.markdown(f"**{t['title']}** ({t['priority']}) — {t['status']}")
        st.write(t["description"])
        if t.get("attachment"): st.write("📎", t["attachment"])
        if user["role"]=="manager":
            c1,c2 = st.columns(2)
            if c1.button(f"✏️ Edit {t['id']}"): st.session_state.editing_task=t; st.rerun()
            if c2.button(f"🗑 Delete {t['id']}"): delete_task(t["id"]); st.rerun()

# --- Assign Task ---
elif choice=="Assign Task":
    if user["role"]!="manager": st.error("Only managers can assign tasks"); st.stop()
    editing = st.session_state.get("editing_task")
    st.header("➕ Assign/Edit Task")
    title = st.text_input("Title", value=editing["title"] if editing else "")
    desc = st.text_area("Description", value=editing["description"] if editing else "")
    assignee = st.selectbox("Assign To", [(u["id"], u["full_name"]) for u in get_users("employee")], format_func=lambda x:x[1])
    pr = st.selectbox("Priority", PRIORITY_OPTIONS, index=0 if not editing else PRIORITY_OPTIONS.index(editing["priority"]))
    st_status = st.selectbox("Status", STATUS_OPTIONS, index=0 if not editing else STATUS_OPTIONS.index(editing["status"]))
    f = st.file_uploader("Attachment")
    if editing:
        if st.button("Update Task"):
            path = save_uploaded_file(f) if f else editing["attachment"]
            update_task(editing["id"], title, desc, assignee[0], pr, st_status, path)
            st.session_state.editing_task=None; st.rerun()
    else:
        if st.button("Create Task"):
            path = save_uploaded_file(f) if f else None
            create_task(title, desc, assignee[0], pr, user["id"], path)
            st.rerun()

# --- Team ---
elif choice=="Team":
    if user["role"]!="manager": st.error("Access denied"); st.stop()
    st.header("👥 Team Management")
    st.subheader("Add User")
    newu = st.text_input("Username")
    newf = st.text_input("Full name")
    newp = st.text_input("Password", type="password")
    newr = st.selectbox("Role", ["employee","manager"])
    if st.button("Add User"):
        ok,msg = add_user(newu,newp,newr,newf)
        st.success(msg) if ok else st.error(msg)
    st.subheader("All Users")
    df = pd.DataFrame(get_users())
    st.dataframe(df[["id","username","full_name","role"]])
    with st.expander("Edit/Delete User"):
        uid = st.number_input("User ID", min_value=1, step=1)
        if st.button("Delete User"): delete_user(uid); st.rerun()

# --- Daily Reports ---
elif choice=="Daily Reports":
    st.header("📝 Daily Reports")
    desc = st.text_area("Work Description")
    f = st.file_uploader("Attachment")
    if st.button("Submit Report"):
        path = save_uploaded_file(f) if f else None
        add_report(user["id"], desc, path)
        st.success("✅ Report submitted")
    st.subheader("All Reports")
    st.dataframe(pd.DataFrame(get_reports()))

# --- Analytics ---
elif choice=="Analytics":
    st.header("📈 Analytics")
    reports = pd.DataFrame(get_reports())
    if not reports.empty:
        st.write("Reports Count per Employee")
        st.bar_chart(reports["employee"].value_counts())
        st.write("Reports Over Time")
        st.line_chart(reports.groupby("report_date").size())
    tasks = pd.DataFrame(list_tasks())
    if not tasks.empty:
        st.write("Task Status Distribution")
        st.bar_chart(tasks["status"].value_counts())
        st.write("Priority Distribution")
        st.bar_chart(tasks["priority"].value_counts())

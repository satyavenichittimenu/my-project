
import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Performance Dashboard")
st.markdown("Manage and analyze student academic performance.")

conn = sqlite3.connect("students.db", check_same_thread=False)

conn.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY,
    name TEXT,
    gender TEXT,
    grade TEXT,
    marks REAL,
    gpa REAL,
    participation REAL,
    absent INTEGER,
    attendance REAL,
    physics REAL,
    arts REAL,
    english REAL,
    maths REAL,
    science REAL
)
""")
conn.commit()

def load_data():
    return pd.read_sql_query(
        "SELECT * FROM students", conn
    )

st.sidebar.header("Student Management")
menu = st.sidebar.selectbox(
    "Choose Action",
    ["Dashboard", "Add Student", "Update Student",
     "Delete Student"]
)

if menu == "Add Student":
    st.header("➕ Add Student")

    with st.form("add_student"):
        sid = st.number_input("Student ID", min_value=1, step=1)
        name = st.text_input("Student Name")
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        grade = st.selectbox(
            "Grade", ["Grade 1", "Grade 2", "Grade 3",
                      "Grade 4", "Grade 5"]
        )
        marks = st.number_input("Average Marks", 0.0, 100.0)
        gpa = st.number_input("GPA", 0.0, 10.0)
        participation = st.number_input("Participation", 0.0, 100.0)
        absent = st.number_input("Days Absent", 0, step=1)
        attendance = st.number_input("Attendance", 0.0, 100.0)

        physics = st.number_input("Physics", 0.0, 100.0)
        arts = st.number_input("Arts", 0.0, 100.0)
        english = st.number_input("English", 0.0, 100.0)
        maths = st.number_input("Maths", 0.0, 100.0)
        science = st.number_input("Science", 0.0, 100.0)

        submit = st.form_submit_button("Add Student")

        if submit:
            if not name.strip():
                st.error("Enter student name.")
            else:
                try:
                    conn.execute("""
                    INSERT INTO students VALUES
                    (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    """, (
                        sid, name, gender, grade, marks, gpa,
                        participation, absent, attendance,
                        physics, arts, english, maths, science
                    ))
                    conn.commit()
                    st.success("Student added successfully!")
                except sqlite3.IntegrityError:
                    st.error("Student ID already exists.")

elif menu == "Update Student":
    st.header("✏️ Update Student")
    df = load_data()

    if not df.empty:
        sid = st.selectbox("Select Student ID", df["id"].tolist())
        student = df[df["id"] == sid].iloc[0]

        with st.form("update_student"):
            name = st.text_input("Name", str(student["name"]))
            grade = st.selectbox(
                "Grade",
                ["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5"],
                index=["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5"].index(student["grade"])
            )
            marks = st.number_input("Average Marks", 0.0, 100.0, float(student["marks"]))
            attendance = st.number_input("Attendance", 0.0, 100.0, float(student["attendance"]))
            update = st.form_submit_button("Update")

            if update:
                conn.execute(
                    "UPDATE students SET name=?, grade=?, marks=?, attendance=? WHERE id=?",
                    (name, grade, marks, attendance, sid)
                )
                conn.commit()
                st.success("Student updated!")
                st.rerun()
    else:
        st.info("No students available.")

elif menu == "Delete Student":
    st.header("🗑️ Delete Student")
    df = load_data()

    if not df.empty:
        sid = st.selectbox("Select Student ID", df["id"].tolist())
        if st.button("Delete Student"):
            conn.execute("DELETE FROM students WHERE id=?", (sid,))
            conn.commit()
            st.success("Student deleted!")
            st.rerun()
    else:
        st.info("No students available.")

else:
    st.header("📊 Student Dashboard")

    df = load_data()

    if not df.empty:
        search = st.text_input("Search Student")
        grades = ["All"] + sorted(df["grade"].dropna().unique().tolist())
        grade = st.selectbox("Filter by Grade", grades)

        if search:
            df = df[
                df["name"].str.contains(search, case=False, na=False)
                | df["id"].astype(str).str.contains(search)
            ]

        if grade != "All":
            df = df[df["grade"] == grade]

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Students", len(df))
        c2.metric(
            "Average Marks",
            f"{df['marks'].mean():.2f}" if len(df) else "0"
        )
        c3.metric(
            "Average Attendance",
            f"{df['attendance'].mean():.2f}%" if len(df) else "0"
        )

        st.subheader("Student Academic Details")
        st.dataframe(df, use_container_width=True)

        if not df.empty:
            st.subheader("Subject Average Marks")
            subjects = ["physics", "arts", "english", "maths", "science"]
            averages = df[subjects].mean()

            fig, ax = plt.subplots()
            averages.plot(kind="bar", color="#4285d4", ax=ax)
            ax.set_ylim(0, 100)
            ax.set_ylabel("Average Marks")
            st.pyplot(fig)
            plt.close(fig)

            st.subheader("Students by Grade")
            st.bar_chart(df["grade"].value_counts())

            st.subheader("Marks Distribution")
            st.bar_chart(df.set_index("name")["marks"])
    else:
        st.info("No student records found. Add students to view the dashboard.")

conn.close()

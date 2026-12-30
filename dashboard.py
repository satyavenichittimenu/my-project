
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# DATABASE
conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("""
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

# MAIN WINDOW
root = tk.Tk()
root.title("Student Performance Dashboard")
root.geometry("1300x850")
root.configure(bg="#eeeeee")

# VARIABLES
entries = {}

# HEADER
header = tk.Frame(root, bg="#263b5e")
header.pack(fill="x")

tk.Label(
    header,
    text="STUDENT PERFORMANCE DASHBOARD",
    font=("Arial", 20, "bold"),
    fg="white",
    bg="#263b5e"
).pack(pady=15)

# INPUT FORM
form = tk.LabelFrame(
    root, text="Enter Student Details",
    font=("Arial", 12, "bold"),
    bg="white"
)
form.pack(fill="x", padx=10, pady=8)

fields = [
    "Student ID", "Student Name", "Gender", "Grade",
    "Average Marks", "GPA", "Participation",
    "Days Absent", "Attendance",
    "Physics", "Arts", "English", "Maths", "Science"
]

for i, field in enumerate(fields):
    r = i // 7
    c = (i % 7) * 2

    tk.Label(
        form, text=field, bg="white"
    ).grid(row=r*2, column=c, padx=5, pady=3)

    if field == "Gender":
        widget = ttk.Combobox(
            form, values=["Male", "Female", "Other"], width=12
        )
    elif field == "Grade":
        widget = ttk.Combobox(
            form,
            values=[
                "Grade 1", "Grade 2", "Grade 3",
                "Grade 4", "Grade 5"
            ],
            width=12
        )
    else:
        widget = tk.Entry(form, width=14)

    widget.grid(row=r*2+1, column=c, padx=5, pady=3)
    entries[field] = widget

# BUTTONS
button_frame = tk.Frame(root, bg="#eeeeee")
button_frame.pack(pady=5)

def get_values():
    try:
        return (
            int(entries["Student ID"].get()),
            entries["Student Name"].get().strip(),
            entries["Gender"].get(),
            entries["Grade"].get(),
            float(entries["Average Marks"].get()),
            float(entries["GPA"].get()),
            float(entries["Participation"].get()),
            int(entries["Days Absent"].get()),
            float(entries["Attendance"].get()),
            float(entries["Physics"].get()),
            float(entries["Arts"].get()),
            float(entries["English"].get()),
            float(entries["Maths"].get()),
            float(entries["Science"].get())
        )
    except ValueError:
        messagebox.showerror(
            "Error", "Please enter valid numeric values."
        )
        return None

def add_student():
    data = get_values()
    if data is None:
        return
    if not data[1] or not data[2] or not data[3]:
        messagebox.showerror("Error", "Fill all student details.")
        return

    if any(v < 0 for v in data[4:]):
        messagebox.showerror("Error", "Values cannot be negative.")
        return

    if data[4] > 100 or data[6] > 100 or data[8] > 100:
        messagebox.showerror("Error", "Marks and percentages must be 0-100.")
        return

    try:
        cursor.execute(
            "INSERT INTO students VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            data
        )
        conn.commit()
        refresh()
        clear_form()
        messagebox.showinfo("Success", "Student Added Successfully")
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Student ID already exists.")

def update_student():
    data = get_values()
    if data is None:
        return
    if not data[1] or not data[2] or not data[3]:
        messagebox.showerror("Error", "Fill all student details.")
        return
    if any(v < 0 for v in data[4:]) or data[4] > 100 or data[6] > 100 or data[8] > 100:
        messagebox.showerror("Error", "Check marks and percentage values.")
        return

    cursor.execute("""
    UPDATE students SET
    name=?, gender=?, grade=?, marks=?, gpa=?,
    participation=?, absent=?, attendance=?,
    physics=?, arts=?, english=?, maths=?, science=?
    WHERE id=?
    """, data[1:] + (data[0],))

    conn.commit()
    refresh()
    messagebox.showinfo("Success", "Student Updated")

def delete_student():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a student")
        return

    sid = tree.item(selected[0])["values"][0]

    if messagebox.askyesno("Confirm", "Delete this student?"):
        cursor.execute("DELETE FROM students WHERE id=?", (sid,))
        conn.commit()
        refresh()
        clear_form()

def clear_form():
    for widget in entries.values():
        widget.delete(0, tk.END)

def select_student(event):
    selected = tree.selection()
    if not selected:
        return

    values = tree.item(selected[0])["values"]

    for field, value in zip(fields, values):
        entries[field].delete(0, tk.END)
        entries[field].insert(0, str(value))

tk.Button(
    button_frame, text="Add Student",
    bg="#28a745", fg="white",
    command=add_student
).pack(side="left", padx=5)

tk.Button(
    button_frame, text="Update",
    bg="#2980b9", fg="white",
    command=update_student
).pack(side="left", padx=5)

tk.Button(
    button_frame, text="Delete",
    bg="#e74c3c", fg="white",
    command=delete_student
).pack(side="left", padx=5)

tk.Button(
    button_frame, text="Clear",
    command=clear_form
).pack(side="left", padx=5)

# FILTERS
filter_frame = tk.Frame(root, bg="white")
filter_frame.pack(fill="x", padx=10, pady=5)

tk.Label(filter_frame, text="Search:", bg="white").pack(side="left", padx=5)

search = tk.Entry(filter_frame)
search.pack(side="left", padx=5)

tk.Label(filter_frame, text="Grade:", bg="white").pack(side="left", padx=5)

grade_filter = ttk.Combobox(
    filter_frame,
    values=["All", "Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5"],
    width=12
)
grade_filter.set("All")
grade_filter.pack(side="left", padx=5)

# SUMMARY CARDS
cards = tk.Frame(root, bg="#eeeeee")
cards.pack(fill="x", padx=10, pady=5)

card_labels = {}

for title in ["Total Students", "Average Marks", "Physics", "Arts",
              "English", "Maths", "Science"]:

    card = tk.Frame(cards, bg="white", bd=1, relief="solid")
    card.pack(side="left", expand=True, fill="both", padx=3)

    tk.Label(
        card, text=title, bg="white",
        font=("Arial", 9)
    ).pack(pady=5)

    value = tk.Label(
        card, text="0", bg="white",
        fg="#263b5e", font=("Arial", 15, "bold")
    )
    value.pack(pady=5)

    card_labels[title] = value

# STUDENT TABLE
table_frame = tk.LabelFrame(
    root, text="Student Academic Details",
    bg="white", font=("Arial", 11, "bold")
)
table_frame.pack(fill="x", padx=10, pady=5)

columns = fields

tree = ttk.Treeview(
    table_frame, columns=columns,
    show="headings", height=5
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=105, anchor="center")

scroll = ttk.Scrollbar(
    table_frame, orient="vertical",
    command=tree.yview
)
tree.configure(yscrollcommand=scroll.set)

tree.pack(side="left", fill="x", expand=True)
scroll.pack(side="right", fill="y")

tree.bind("<<TreeviewSelect>>", select_student)

# CHARTS
chart_frame = tk.Frame(root, bg="white")
chart_frame.pack(fill="both", expand=True, padx=10, pady=8)

fig = Figure(figsize=(12, 3.2), dpi=100)
ax1 = fig.add_subplot(131)
ax2 = fig.add_subplot(132)
ax3 = fig.add_subplot(133)

canvas = FigureCanvasTkAgg(fig, master=chart_frame)
canvas.get_tk_widget().pack(fill="both", expand=True)

def refresh():
    for item in tree.get_children():
        tree.delete(item)

    keyword = search.get().strip().lower()
    selected_grade = grade_filter.get()

    cursor.execute("SELECT * FROM students")
    all_data = cursor.fetchall()

    filtered = [
        row for row in all_data
        if (keyword in str(row[0]).lower()
            or keyword in row[1].lower())
        and (selected_grade == "All" or row[3] == selected_grade)
    ]

    for row in filtered:
        tree.insert("", "end", values=row)

    df = pd.DataFrame(
        filtered,
        columns=["id", "name", "gender", "grade", "marks",
                 "gpa", "participation", "absent", "attendance",
                 "physics", "arts", "english", "maths", "science"]
    )

    card_data = {
        "Total Students": str(len(df)),
        "Average Marks": f"{df['marks'].mean():.2f}" if len(df) else "0",
        "Physics": f"{df['physics'].mean():.2f}" if len(df) else "0",
        "Arts": f"{df['arts'].mean():.2f}" if len(df) else "0",
        "English": f"{df['english'].mean():.2f}" if len(df) else "0",
        "Maths": f"{df['maths'].mean():.2f}" if len(df) else "0",
        "Science": f"{df['science'].mean():.2f}" if len(df) else "0"
    }

    for title, value in card_data.items():
        card_labels[title].config(text=value)

    ax1.clear()
    ax2.clear()
    ax3.clear()

    if len(df):
        grade_counts = df["grade"].value_counts()
        ax1.bar(grade_counts.index, grade_counts.values, color="#4285d4")
        ax1.set_title("Students by Grade")

        subjects = ["physics", "arts", "english", "maths", "science"]
        averages = [df[s].mean() for s in subjects]

        ax2.barh(subjects, averages, color="#55a5d6")
        ax2.set_xlim(0, 100)
        ax2.set_title("Subject Average Marks")

        ax3.hist(df["marks"], bins=5, color="#28a745")
        ax3.set_title("Student Marks Distribution")
        ax3.set_xlabel("Average Marks")
    else:
        ax1.set_title("Students by Grade")
        ax2.set_title("Subject Average Marks")
        ax3.set_title("Marks Distribution")

    fig.tight_layout()
    canvas.draw()

tk.Button(
    filter_frame, text="Search",
    command=refresh
).pack(side="left", padx=5)

grade_filter.bind("<<ComboboxSelected>>", lambda e: refresh())

# INITIAL LOAD
refresh()

root.mainloop()

conn.close()

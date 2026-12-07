
import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime

# DATABASE CONNECTION
def create_database():
    conn = sqlite3.connect("water_wise.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS water_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, 
            drinking REAL,
            cooking REAL,
            bathing REAL,
            washing REAL,
            cleaning REAL,
            total REAL,
            status TEXT,
            tip TEXT,
            date_time TEXT
        )
    """)

    conn.commit()
    conn.close()


# CALCULATE AND SAVE RECORD
def calculate_consumption():

    name = entry_name.get().strip()

    if not name:
        messagebox.showwarning("Input Error", "Please enter your name!")
        return

    try:
        drinking = float(entry_drinking.get() or 0)
        cooking = float(entry_cooking.get() or 0)
        bathing = float(entry_bathing.get() or 0)
        washing = float(entry_washing.get() or 0)
        cleaning = float(entry_cleaning.get() or 0)

        values = [drinking, cooking, bathing, washing, cleaning]

        if any(value < 0 for value in values):
            messagebox.showerror(
                "Input Error", "Water usage cannot be negative!"
            )
            return

        total = sum(values)

        if total > 300:
            status = "HIGH"
            tip = "Reduce unnecessary water usage."
            color = "#DA3262"

        elif total > 150:
            status = "MODERATE"
            tip = "Use water carefully."
            color = "#F57C00"

        else:
            status = "LOW"
            tip = "Continue saving water."
            color = "#388E3C"

        # SAVE DATA INTO DATABASE
        conn = sqlite3.connect("water_wise.db")
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO water_records
            (name, drinking, cooking, bathing, washing,
             cleaning, total, status, tip, date_time)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            name, drinking, cooking, bathing, washing,
            cleaning, total, status, tip,
            datetime.now().strftime("%d-%m-%Y %I:%M %p")
        ))

        conn.commit()
        conn.close()

        # DISPLAY REPORT
        report = (
            f"User: {name}\n"
            f"--------------------------------\n"
            f"Drinking: {drinking:.1f} L\n"
            f"Cooking: {cooking:.1f} L\n"
            f"Bathing: {bathing:.1f} L\n"
            f"Washing Clothes: {washing:.1f} L\n"
            f"Cleaning: {cleaning:.1f} L\n"
            f"--------------------------------\n"
            f"Total Consumption: {total:.1f} Litres\n"
            f"Usage Level: {status}\n"
            f"Tip: {tip}\n"
            f"\nRecord saved successfully!"
        )

        lbl_result.config(text=report, fg="#1A237E")
        lbl_status.config(text=f"Status: {status}", fg=color)

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Please enter valid numeric values!"
        )


# VIEW SAVED RECORDS
def view_records():

    window = tk.Toplevel(root)
    window.title("Water Consumption Records")
    window.geometry("850x400")
    window.configure(bg="#F0F4F8")

    tk.Label(
        window,
        text="SAVED WATER CONSUMPTION RECORDS",
        font=("Arial", 14, "bold"),
        bg="#F0F4F8",
        fg="#1976D2"
    ).pack(pady=12)

    columns = ("ID", "Name", "Total", "Status", "Date & Time")

    tree = ttk.Treeview(
        window,
        columns=columns,
        show="headings"
    )

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=145, anchor="center")

    tree.pack(fill="both", expand=True, padx=12, pady=10)

    scrollbar = ttk.Scrollbar(
        window,
        orient="vertical",
        command=tree.yview
    )
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    conn = sqlite3.connect("water_wise.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, total, status, date_time
        FROM water_records
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    for record in records:
        tree.insert("", "end", values=record)

    if not records:
        messagebox.showinfo(
            "No Records", "No saved records found!", parent=window
        )


# RESET FIELDS
def reset_fields():

    for entry in [
        entry_name,
        entry_drinking,
        entry_cooking,
        entry_bathing,
        entry_washing,
        entry_cleaning
    ]:
        entry.delete(0, tk.END)

    lbl_result.config(text="")
    lbl_status.config(text="")
    entry_name.focus()


# CREATE DATABASE
create_database()


# MAIN WINDOW
root = tk.Tk()
root.title("Water Wise - Household Water Consumption Tracker")
root.geometry("500x690")
root.resizable(False, False)
root.configure(bg="#F0F4F8")


# HEADER
header = tk.Frame(root, bg="#1976D2", pady=12)
header.pack(fill="x")

tk.Label(
    header,
    text="WATER WISE HOUSEHOLD",
    font=("Arial", 16, "bold"),
    fg="white",
    bg="#1976D2"
).pack()

tk.Label(
    header,
    text=" Water Consumption Tracker ",
    font=("Arial", 10),
    fg="#E3F2FD",
    bg="#1976D2"
).pack()


# INPUT FORM
form = tk.Frame(root, bg="#F0F4F8", padx=25, pady=15)
form.pack(fill="x")

fields = [
    "Name:",
    "Drinking (L):",
    "Cooking (L):",
    "Bathing (L):",
    "Washing Clothes (L):",
    "Cleaning (L):"
]

entries = []

for i, label in enumerate(fields):

    tk.Label(
        form,
        text=label,
        font=("Arial", 10, "bold"),
        bg="#F0F4F8"
    ).grid(row=i, column=0, sticky="w", pady=5)

    entry = tk.Entry(form, font=("Arial", 10), width=25)
    entry.grid(row=i, column=1, padx=10, pady=5)

    entries.append(entry)


entry_name = entries[0]
entry_drinking = entries[1]
entry_cooking = entries[2]
entry_bathing = entries[3]
entry_washing = entries[4]
entry_cleaning = entries[5]


# BUTTONS
btn_frame = tk.Frame(root, bg="#F0F4F8")
btn_frame.pack(pady=8)

tk.Button(
    btn_frame,
    text="Calculate & Save",
    command=calculate_consumption,
    bg="#2E7D32",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=10
).grid(row=0, column=0, padx=5)

tk.Button(
    btn_frame,
    text="Reset",
    command=reset_fields,
    bg="#C62828",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=10
).grid(row=0, column=1, padx=5)

tk.Button(
    btn_frame,
    text="View Records",
    command=view_records,
    bg="#1976D2",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=10
).grid(row=0, column=2, padx=5)


# STATUS
lbl_status = tk.Label(
    root,
    text="",
    font=("Arial", 11, "bold"),
    bg="#F0F4F8"
)
lbl_status.pack(pady=5)


# RESULT
result_frame = tk.LabelFrame(
    root,
    text="Water Consumption Report",
    font=("Arial", 10, "bold"),
    bg="white",
    padx=12,
    pady=10
)
result_frame.pack(fill="both", expand=True, padx=20, pady=10)

lbl_result = tk.Label(
    result_frame,
    text="Enter details and click Calculate & Save.",
    font=("Courier New", 9),
    bg="white",
    justify="left",
    anchor="nw"
)
lbl_result.pack(fill="both", expand=True)


root.mainloop()

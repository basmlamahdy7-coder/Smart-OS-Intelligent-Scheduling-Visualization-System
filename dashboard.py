import tkinter as tk
from tkinter import messagebox
import sqlite3
from datetime import datetime
import ttkbootstrap as tb 
from ttkbootstrap.constants import *
import subprocess  

conn = sqlite3.connect("smart_os.db")
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, date TEXT)")
conn.commit()

class SmartOSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart-OS | Task Manager")
        self.root.geometry("1000x700")
        self.style = tb.Style(theme="superhero") 
        self.create_layout()
        self.show_tasks_page()

    def create_layout(self):
        self.sidebar = tb.Frame(self.root, bootstyle="dark")
        self.sidebar.pack(side="left", fill="y")
        
        tb.Label(self.sidebar, text="🚀 Smart-OS", font=("Helvetica", 16, "bold"), 
                 bootstyle="inverse-dark").pack(pady=40,padx=20)

        tb.Button(self.sidebar, text="📝 My Tasks", bootstyle="link", command=self.show_tasks_page).pack(pady=10,fill="x")
        tb.Button(self.sidebar, text="🎨 Theme", bootstyle="link", command=self.toggle_theme).pack(pady=10,fill="x")

        tb.Button(self.sidebar, text="📊 3D Engine", bootstyle="link", command=self.open_3d_engine).pack(pady=10,fill="x")

        self.main = tb.Frame(self.root, padding=35)
        self.main.pack(expand=True, fill="both")

    def clear_main(self):
        for w in self.main.winfo_children():
            w.destroy()

    def open_3d_engine(self):
        try:
            subprocess.Popen(['python', 'main.py'])
        except Exception as e:
            messagebox.showerror("Error", f"Could not open 3D Engine: {e}")

    def show_tasks_page(self):
        self.clear_main()
        header_frame = tb.Frame(self.main)
        header_frame.pack(fill="x", pady=(0, 25))
        tb.Label(header_frame, text="Daily Management", font=("Helvetica", 24, "bold")).pack(side="left")

        add_frame = tb.Frame(self.main)
        add_frame.pack(fill="x", pady=(0, 20))
        self.task_entry = tb.Entry(add_frame, font=("Helvetica", 13), bootstyle="primary")
        self.task_entry.pack(side="left", expand=True,fill="x", padx=(0, 15))
        self.task_entry.bind("<Return>", lambda e: self.add_task())
        tb.Button(add_frame, text="+ Add Task", command=self.add_task,bootstyle="primary", width=15).pack(side="left")

        columns = ("no", "title", "date", "real_id")
        self.task_tree = tb.Treeview(self.main, columns=columns,show="headings", bootstyle="primary", height=10)
        self.task_tree.heading("no", text="#")
        self.task_tree.heading("title", text="What to do?")
        self.task_tree.heading("date", text="Date Created")
        self.task_tree.column("no", width=50, anchor="center")
        self.task_tree.column("date", width=150, anchor="center")
        self.task_tree.column("real_id", width=0,stretch=False) 
        self.task_tree.pack(fill="both", expand=True)
        self.task_tree.bind("<<TreeviewSelect>>", self.on_task_select)

        controls_container = tb.Labelframe(self.main, text=" Task Controls ", padding=20)
        controls_container.pack(fill="x", pady=(25, 0))

        tb.Button(controls_container, text="✅ Check Done", command=self.complete_task, bootstyle="primary",width=18).pack(side="left", padx=10, expand=True)
        tb.Button(controls_container, text="✏️ Update Name", command=self.update_task, bootstyle="warning",width=18).pack(side="left", padx=10, expand=True)
        tb.Button(controls_container, text="🗑️ Delete Task", command=self.delete_task, bootstyle="danger",width=18).pack(side="left", padx=10, expand=True)

        self.load_tasks()

    def load_tasks(self):
        for i in self.task_tree.get_children():
            self.task_tree.delete(i)
        cursor.execute("SELECT id, title, date FROM tasks")
        rows = cursor.fetchall()
        for index, row in enumerate(rows, start=1):
            self.task_tree.insert("", "end", values=(index, row[1], row[2], row[0]))

    def add_task(self):
        title = self.task_entry.get()
        if title.strip():
            date_str = datetime.now().strftime("%Y-%m-%d")
            cursor.execute("INSERT INTO tasks (title, date) VALUES (?, ?)", (title, date_str))
            conn.commit()
            self.task_entry.delete(0, tk.END)
            self.load_tasks() 

    def on_task_select(self, event):
        selected = self.task_tree.selection()
        if selected:
            item = self.task_tree.item(selected)['values']
            self.task_entry.delete(0, tk.END)
            self.task_entry.insert(0, item[1])

    def complete_task(self): 
        selected = self.task_tree.selection()
        if not selected: return
        task_id = self.task_tree.item(selected)['values'][3] 
        task_name = self.task_tree.item(selected)['values'][1]
        cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        conn.commit()
        self.load_tasks() 
        
        messagebox.showinfo("Smart-OS", f"Task Done! Sending to 3D Visualization...")
        self.open_3d_engine()

    def update_task(self):
        selected = self.task_tree.selection()
        new_name = self.task_entry.get()
        if selected and new_name.strip():
            task_id = self.task_tree.item(selected)['values'][3]
            cursor.execute("UPDATE tasks SET title=? WHERE id=?", (new_name, task_id))
            conn.commit()
            self.load_tasks()
            self.task_entry.delete(0, tk.END)

    def delete_task(self):
        selected = self.task_tree.selection()
        if selected:
            task_id = self.task_tree.item(selected)['values'][3]
            cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
            conn.commit()
            self.load_tasks()

    def toggle_theme(self):
        current = self.style.theme.name
        new_theme = "flatly" if current == "superhero" else "superhero"
        self.style.theme_use(new_theme)

if __name__ == "__main__":
    root = tb.Window(themename="superhero")
    app = SmartOSApp(root)
    root.mainloop()
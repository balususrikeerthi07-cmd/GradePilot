import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import csv

class GradePilotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("GradePilot - Academic Performance Tracker")
        self.root.geometry("1050x700")
        self.root.minsize(900, 600)
        self.root.configure(bg="#f3f6fb")

        self.subjects = []
        self.setup_styles()
        self.build_ui()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#f3f6fb")
        style.configure("Card.TFrame", background="white")
        style.configure("TLabel", background="#f3f6fb", foreground="#1f2937", font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#172554")
        style.configure("Subtitle.TLabel", font=("Segoe UI", 10), foreground="#64748b")
        style.configure("CardTitle.TLabel", background="white", font=("Segoe UI", 12, "bold"), foreground="#172554")
        style.configure("TButton", font=("Segoe UI", 10), padding=8)
        style.configure("Accent.TButton", background="#2563eb", foreground="white")
        style.map("Accent.TButton", background=[("active", "#1d4ed8")])
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def build_ui(self):
        header = ttk.Frame(self.root, padding=(24, 18))
        header.pack(fill="x")
        ttk.Label(header, text="GradePilot", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Academic Performance Tracker  |  Manage marks, attendance and progress",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(3, 0))

        main = ttk.Frame(self.root, padding=(20, 0, 20, 18))
        main.pack(fill="both", expand=True)

        # Input panel
        form = ttk.Frame(main, style="Card.TFrame", padding=16)
        form.pack(fill="x", pady=(0, 14))
        ttk.Label(form, text="Add subject details", style="CardTitle.TLabel").grid(
            row=0, column=0, columnspan=8, sticky="w", pady=(0, 12)
        )

        self.subject_var = tk.StringVar()
        self.marks_var = tk.StringVar()
        self.max_marks_var = tk.StringVar(value="100")
        self.attended_var = tk.StringVar()
        self.total_var = tk.StringVar()

        fields = [
            ("Subject name", self.subject_var, 18),
            ("Marks obtained", self.marks_var, 12),
            ("Maximum marks", self.max_marks_var, 12),
            ("Classes attended", self.attended_var, 12),
            ("Total classes", self.total_var, 12),
        ]
        for i, (label, variable, width) in enumerate(fields):
            col = i * 2
            ttk.Label(form, text=label).grid(row=1, column=col, sticky="w", padx=(0, 8))
            ttk.Entry(form, textvariable=variable, width=width).grid(
                row=2, column=col, sticky="ew", padx=(0, 12), pady=(5, 0)
            )
        ttk.Button(form, text="Add subject", style="Accent.TButton",
                   command=self.add_subject).grid(row=2, column=10, sticky="ew", padx=(4, 0))
        ttk.Label(
            form,
            text="Enter marks and attendance as numbers. Example: 42 out of 50; 18 classes attended out of 20.",
            style="Subtitle.TLabel"
        ).grid(row=3, column=0, columnspan=11, sticky="w", pady=(10, 0))

        # Subject table
        table_card = ttk.Frame(main, style="Card.TFrame", padding=16)
        table_card.pack(fill="both", expand=True)
        top = ttk.Frame(table_card, style="Card.TFrame")
        top.pack(fill="x", pady=(0, 10))
        ttk.Label(top, text="Subject performance", style="CardTitle.TLabel").pack(side="left")
        ttk.Button(top, text="Delete selected", command=self.delete_selected).pack(side="right")

        columns = ("subject", "marks", "percentage", "attendance", "status")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", height=10)
        headings = {
            "subject": "Subject",
            "marks": "Marks",
            "percentage": "Percentage",
            "attendance": "Attendance",
            "status": "Performance status",
        }
        widths = {
            "subject": 220,
            "marks": 120,
            "percentage": 130,
            "attendance": 150,
            "status": 180
        }

        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="center")

        self.tree.pack(fill="both", expand=True)

        summary = ttk.Frame(main)
        summary.pack(fill="x", pady=14)

        self.average_label = tk.Label(
            summary, text="Overall Average: 0%",
            font=("Arial", 12), bg="#f3f6fb"
        )
        self.average_label.pack(side="left", padx=20)

        self.attendance_label = tk.Label(
            summary, text="Attendance: 0%",
            font=("Arial", 12), bg="#f3f6fb"
        )
        self.attendance_label.pack(side="left", padx=20)

    def add_subject(self):
        name = self.subject_var.get()
        try:
            marks = float(self.marks_var.get())
            maximum = float(self.max_marks_var.get())
            attended = int(self.attended_var.get())
            total = int(self.total_var.get())

            if not name or maximum <= 0 or total <= 0:
                raise ValueError

            if marks < 0 or marks > maximum or attended < 0 or attended > total:
                raise ValueError

            percentage = marks / maximum * 100
            attendance = attended / total * 100

            status = "Excellent" if percentage >= 75 else (
                "Good" if percentage >= 50 else "Needs improvement"
            )

            self.tree.insert("", "end", values=(
                name, f"{marks:g}/{maximum:g}",
                f"{percentage:.1f}%",
                f"{attendance:.1f}%",
                status
            ))

            self.average_label.config(
                text=f"Percentage: {percentage:.1f}%"
            )
            self.attendance_label.config(
                text=f"Attendance: {attendance:.1f}%"
            )

            self.subject_var.set("")
            self.marks_var.set("")
            self.attended_var.set("")
            self.total_var.set("")

        except ValueError:
            messagebox.showerror(
                "Error",
                "Please enter valid marks and attendance details."
            )

    def delete_selected(self):
        selected = self.tree.selection()
        for item in selected:
            self.tree.delete(item)


if __name__ == "__main__":
    root = tk.Tk()
    app = GradePilotApp(root)
    root.mainloop()

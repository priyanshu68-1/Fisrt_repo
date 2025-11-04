import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

DATA_FILE = "data.json"

# ---------------- Safe Storage Handling ----------------
def load_data():
    """Load existing data safely, even if file is empty or corrupted."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            else:
                return []
    except (json.JSONDecodeError, ValueError):
        # If file is empty or invalid JSON, start fresh
        return []

def save_data(data):
    """Save data safely in pretty JSON format."""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---------------- App Class ----------------
class HealthPulseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("HealthPulse - Symptom Tracking System")
        self.root.geometry("800x600")
        self.root.config(bg="#eef")

        self.data = load_data()
        self.filtered_data = self.data.copy()
        self.selected_item = None

        self.create_widgets()
        self.refresh_table()

    # ---------------- UI Setup ----------------
    def create_widgets(self):
        title = tk.Label(self.root, text="🩺 HealthPulse - Symptom Tracker", 
                         font=("Helvetica", 18, "bold"), bg="#eef", fg="#333")
        title.pack(pady=10)

        form_frame = tk.Frame(self.root, bg="#eef")
        form_frame.pack(pady=10)

        # Form labels and entries
        tk.Label(form_frame, text="Symptom:", bg="#eef").grid(row=0, column=0, sticky="w")
        self.symptom_entry = tk.Entry(form_frame, width=25)
        self.symptom_entry.grid(row=0, column=1, padx=5, pady=3)

        tk.Label(form_frame, text="Category:", bg="#eef").grid(row=1, column=0, sticky="w")
        self.category_entry = tk.Entry(form_frame, width=25)
        self.category_entry.grid(row=1, column=1, padx=5, pady=3)

        tk.Label(form_frame, text="Severity (1-10):", bg="#eef").grid(row=0, column=2, sticky="w")
        self.severity_entry = tk.Entry(form_frame, width=10)
        self.severity_entry.grid(row=0, column=3, padx=5, pady=3)

        tk.Label(form_frame, text="Notes:", bg="#eef").grid(row=1, column=2, sticky="w")
        self.notes_entry = tk.Entry(form_frame, width=25)
        self.notes_entry.grid(row=1, column=3, padx=5, pady=3)

        # Buttons
        button_frame = tk.Frame(self.root, bg="#eef")
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="Add", width=10, command=self.add_symptom).grid(row=0, column=0, padx=5)
        tk.Button(button_frame, text="Update", width=10, command=self.update_symptom).grid(row=0, column=1, padx=5)
        tk.Button(button_frame, text="Delete", width=10, command=self.delete_symptom).grid(row=0, column=2, padx=5)
        tk.Button(button_frame, text="Clear", width=10, command=self.clear_form).grid(row=0, column=3, padx=5)
        tk.Button(button_frame, text="Show Report", width=12, command=self.show_summary).grid(row=0, column=4, padx=5)

        # Filtering
        filter_frame = tk.Frame(self.root, bg="#eef")
        filter_frame.pack(pady=10)
        tk.Label(filter_frame, text="Filter by Category:", bg="#eef").grid(row=0, column=0)
        self.filter_entry = tk.Entry(filter_frame, width=20)
        self.filter_entry.grid(row=0, column=1, padx=5)
        tk.Button(filter_frame, text="Apply Filter", command=self.apply_filter).grid(row=0, column=2, padx=5)
        tk.Button(filter_frame, text="Reset Filter", command=self.reset_filter).grid(row=0, column=3, padx=5)

        # Table
        columns = ("Symptom", "Category", "Severity", "Notes")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        self.tree.pack(fill=tk.BOTH, expand=True, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

    # ---------------- CRUD Operations ----------------
    def add_symptom(self):
        symptom = self.symptom_entry.get().strip()
        category = self.category_entry.get().strip()
        severity = self.severity_entry.get().strip()
        notes = self.notes_entry.get().strip()

        if not symptom or not category or not severity:
            messagebox.showwarning("Missing Info", "Please fill all required fields.")
            return

        try:
            severity = int(severity)
            if not (1 <= severity <= 10):
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid Input", "Severity must be a number (1–10).")
            return

        self.data.append({
            "Symptom": symptom,
            "Category": category,
            "Severity": severity,
            "Notes": notes
        })
        save_data(self.data)
        self.filtered_data = self.data.copy()
        self.refresh_table()
        self.clear_form()

    def update_symptom(self):
        if not self.selected_item:
            messagebox.showinfo("Select", "Please select an item to update.")
            return

        updated = {
            "Symptom": self.symptom_entry.get(),
            "Category": self.category_entry.get(),
            "Severity": int(self.severity_entry.get()),
            "Notes": self.notes_entry.get()
        }

        for i, item in enumerate(self.data):
            if item == self.selected_item:
                self.data[i] = updated
                break

        save_data(self.data)
        self.filtered_data = self.data.copy()
        self.refresh_table()
        self.clear_form()

    def delete_symptom(self):
        if not self.selected_item:
            messagebox.showinfo("Select", "Please select an item to delete.")
            return

        self.data = [d for d in self.data if d != self.selected_item]
        save_data(self.data)
        self.filtered_data = self.data.copy()
        self.refresh_table()
        self.clear_form()

    # ---------------- Helpers ----------------
    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for item in self.filtered_data:
            self.tree.insert("", tk.END, values=(
                item["Symptom"], item["Category"], item["Severity"], item["Notes"]
            ))

    def on_row_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0], "values")
        symptom, category, severity, notes = values
        self.selected_item = {
            "Symptom": symptom,
            "Category": category,
            "Severity": int(severity),
            "Notes": notes
        }

        self.symptom_entry.delete(0, tk.END)
        self.category_entry.delete(0, tk.END)
        self.severity_entry.delete(0, tk.END)
        self.notes_entry.delete(0, tk.END)

        self.symptom_entry.insert(0, symptom)
        self.category_entry.insert(0, category)
        self.severity_entry.insert(0, severity)
        self.notes_entry.insert(0, notes)

    def clear_form(self):
        self.symptom_entry.delete(0, tk.END)
        self.category_entry.delete(0, tk.END)
        self.severity_entry.delete(0, tk.END)
        self.notes_entry.delete(0, tk.END)
        self.selected_item = None

    def apply_filter(self):
        category = self.filter_entry.get().strip().lower()
        if category:
            self.filtered_data = [d for d in self.data if category in d["Category"].lower()]
        else:
            self.filtered_data = self.data.copy()
        self.refresh_table()

    def reset_filter(self):
        self.filter_entry.delete(0, tk.END)
        self.filtered_data = self.data.copy()
        self.refresh_table()

    # ---------------- Reporting ----------------
    def show_summary(self):
        if not self.data:
            messagebox.showinfo("Summary", "No data to summarize.")
            return

        total = len(self.data)
        avg_severity = sum(d["Severity"] for d in self.data) / total
        categories = {}
        for d in self.data:
            categories[d["Category"]] = categories.get(d["Category"], 0) + 1

        summary = f"Total Symptoms: {total}\n"
        summary += f"Average Severity: {avg_severity:.2f}\n\n"
        summary += "Category Breakdown:\n"
        for cat, count in categories.items():
            summary += f"  - {cat}: {count}\n"

        messagebox.showinfo("HealthPulse Summary", summary)

# ---------------- Main ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = HealthPulseApp(root)
    root.mainloop()

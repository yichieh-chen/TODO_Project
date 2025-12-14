import csv
import json
from datetime import date, datetime
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, filedialog

import customtkinter as ctk
from tkcalendar import Calendar


PALETTE = {
    "app_bg": ("#f5f7fb", "#1f2937"),
    "card": ("#f6f8fb", "#1f2937"),
    "panel": ("#eef2f7", "#1f2937"),
    "accent": "#22c55e",
    "accent_alt": "#16a34a",
    "text_on_accent": "#ffffff",
    "border": ("#d7e2f3", "#1f2937"),
}


class TodoApp:
    """Simple tkinter-based TODO list with basic persistence."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Tk TODO List")
        self.storage_path = Path("tasks.json")
        self.tasks: list[dict[str, object]] = []
        self._visible_indices: list[int] = []

        self._build_ui()
        self._load_tasks()
        self._refresh_listbox()

    def _build_ui(self) -> None:
        # Input section
        input_frame = ctk.CTkFrame(
            self.root,
            corner_radius=16,
            fg_color=PALETTE["card"],
            border_color=PALETTE["border"],
            border_width=1,
        )
        input_frame.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        input_body = ctk.CTkFrame(input_frame, fg_color="transparent")
        input_body.grid(row=0, column=0, sticky="nsew", padx=14, pady=14)
        for i in range(4):
            input_body.columnconfigure(i, weight=1)

        self.date_var = tk.StringVar(value=date.today().isoformat())
        ctk.CTkLabel(input_body, text="Date").grid(row=0, column=0, sticky="w")
        date_row = ctk.CTkFrame(input_body, fg_color="transparent")
        date_row.grid(row=1, column=0, sticky="ew", padx=(0, 6))
        date_row.columnconfigure(0, weight=1)
        date_entry = ctk.CTkEntry(date_row, textvariable=self.date_var, state="readonly")
        date_entry.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(date_row, text="Pick", width=64, command=lambda: self._open_date_picker(self.date_var, "Select date"))\
            .grid(row=0, column=1, padx=(6, 0))

        self.due_var = tk.StringVar()
        ctk.CTkLabel(input_body, text="Due (optional)").grid(row=0, column=1, sticky="w")
        due_row = ctk.CTkFrame(input_body, fg_color="transparent")
        due_row.grid(row=1, column=1, sticky="ew", padx=(0, 6))
        due_row.columnconfigure(0, weight=1)
        due_entry = ctk.CTkEntry(due_row, textvariable=self.due_var, state="readonly")
        due_entry.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(due_row, text="Pick", width=64, command=lambda: self._open_date_picker(self.due_var, "Select due date", allow_blank=True))\
            .grid(row=0, column=1, padx=(6, 0))

        self.title_var = tk.StringVar()
        ctk.CTkLabel(input_body, text="Title").grid(row=0, column=2, sticky="w")
        title_entry = ctk.CTkEntry(input_body, textvariable=self.title_var)
        title_entry.grid(row=1, column=2, sticky="ew", padx=(0, 6))
        title_entry.bind("<Return>", lambda _event: self.add_task())

        add_btn = ctk.CTkButton(input_body, text="Add", command=self.add_task, fg_color=PALETTE["accent"], hover_color=PALETTE["accent_alt"], text_color=PALETTE["text_on_accent"])
        add_btn.grid(row=1, column=3, sticky="ew")

        ctk.CTkLabel(input_body, text="Detail").grid(row=2, column=0, columnspan=4, sticky="w", pady=(10, 0))
        self.detail_text = ctk.CTkTextbox(input_body, height=96, wrap="word")
        self.detail_text.grid(row=3, column=0, columnspan=4, sticky="ew")

        # Listbox with scrollbar
        list_frame = ctk.CTkFrame(
            self.root,
            corner_radius=16,
            fg_color=PALETTE["panel"],
            border_color=PALETTE["border"],
            border_width=1,
        )
        list_frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=6)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=0)
        list_frame.rowconfigure(1, weight=1)
        list_body = ctk.CTkFrame(list_frame, fg_color="transparent")
        list_body.grid(row=0, column=0, sticky="nsew", padx=14, pady=14)
        list_body.rowconfigure(1, weight=1)
        list_body.columnconfigure(0, weight=1)

        filter_container = ctk.CTkFrame(
            list_body,
            fg_color=PALETTE["card"],
            corner_radius=12,
            border_color=PALETTE["border"],
            border_width=1,
        )
        filter_container.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        filter_container.columnconfigure(0, weight=1)

        filter_frame = ctk.CTkFrame(filter_container, fg_color="transparent")
        filter_frame.grid(row=0, column=0, sticky="ew", padx=12, pady=10)
        filter_frame.columnconfigure(1, weight=1)
        ctk.CTkLabel(filter_frame, text="View date (empty = all)").grid(row=0, column=0, sticky="w")
        self.view_date_var = tk.StringVar()
        view_entry = ctk.CTkEntry(filter_frame, textvariable=self.view_date_var)
        view_entry.grid(row=0, column=1, sticky="ew", padx=(6, 6))
        ctk.CTkButton(filter_frame, text="Apply", command=self._refresh_listbox, width=80).grid(row=0, column=2)

        self.listbox = tk.Listbox(
            list_body,
            height=12,
            activestyle="dotbox",
            bd=0,
            highlightthickness=0,
            relief="flat",
            bg=PALETTE["panel"][0],
            fg="#111827",
            selectbackground=PALETTE["accent"],
            selectforeground=PALETTE["text_on_accent"],
        )
        self.listbox.grid(row=1, column=0, sticky="nsew", padx=(0, 8), pady=(0, 4))
        self.listbox.bind("<<ListboxSelect>>", lambda _event: self._refresh_detail())

        scrollbar = ctk.CTkScrollbar(list_body, orientation="vertical", command=self.listbox.yview)
        scrollbar.grid(row=1, column=1, sticky="ns", pady=(0, 4))
        self.listbox.config(yscrollcommand=scrollbar.set)

        # Detail viewer
        detail_frame = ctk.CTkFrame(
            self.root,
            corner_radius=16,
            fg_color=PALETTE["card"],
            border_color=PALETTE["border"],
            border_width=1,
        )
        detail_frame.grid(row=2, column=0, sticky="nsew", padx=12, pady=6)
        detail_frame.columnconfigure(0, weight=1)
        detail_frame.rowconfigure(0, weight=1)
        detail_body = ctk.CTkFrame(detail_frame, fg_color="transparent")
        detail_body.grid(row=0, column=0, sticky="nsew", padx=14, pady=14)
        detail_body.columnconfigure(0, weight=1)
        detail_body.rowconfigure(1, weight=1)
        ctk.CTkLabel(detail_body, text="Selected detail", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.detail_view = ctk.CTkTextbox(detail_body, height=120, state="disabled", wrap="word")
        self.detail_view.grid(row=1, column=0, sticky="nsew")

        # Action buttons
        btn_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        btn_frame.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 12))
        btn_frame.columnconfigure((0, 1, 2, 3), weight=1)

        toggle_btn = ctk.CTkButton(btn_frame, text="Toggle Done", command=self.toggle_task)
        toggle_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        delete_btn = ctk.CTkButton(btn_frame, text="Delete", command=self.delete_task)
        delete_btn.grid(row=0, column=1, sticky="ew", padx=(0, 6))

        save_btn = ctk.CTkButton(btn_frame, text="Save", command=self.save_tasks)
        save_btn.grid(row=0, column=2, sticky="ew")

        export_btn = ctk.CTkButton(btn_frame, text="Export CSV", command=self.export_csv)
        export_btn.grid(row=0, column=3, sticky="ew", padx=(6, 0))

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def add_task(self) -> None:
        title = self.title_var.get().strip()
        task_date = self.date_var.get().strip()
        due_date = self.due_var.get().strip()
        detail = self.detail_text.get("1.0", tk.END).strip()

        if not title:
            messagebox.showinfo("Empty", "Please enter a title before adding.")
            return
        if task_date and not self._valid_date(task_date):
            messagebox.showinfo("Invalid date", "Task date must be YYYY-MM-DD.")
            return
        if due_date and not self._valid_date(due_date):
            messagebox.showinfo("Invalid date", "Due date must be YYYY-MM-DD or blank.")
            return

        self.tasks.append({
            "title": title,
            "detail": detail,
            "date": task_date or date.today().isoformat(),
            "due": due_date,
            "done": False,
        })
        self.title_var.set("")
        self.detail_text.delete("1.0", tk.END)
        self._refresh_listbox()
        self._refresh_detail()

    def export_csv(self) -> None:
        # Exports all tasks (not just filtered view) to a CSV file.
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Export tasks to CSV",
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.writer(fh)
                writer.writerow(["title", "detail", "date", "due", "done"])
                for task in self.tasks:
                    writer.writerow([
                        task.get("title", ""),
                        task.get("detail", ""),
                        task.get("date", ""),
                        task.get("due", ""),
                        "yes" if task.get("done") else "no",
                    ])
            messagebox.showinfo("Export complete", f"Saved to {path}")
        except OSError as exc:
            messagebox.showerror("Export failed", f"Could not write CSV: {exc}")

    def delete_task(self) -> None:
        index = self._selected_index()
        if index is None:
            messagebox.showinfo("No selection", "Select a task to delete.")
            return
        del self.tasks[index]
        self._refresh_listbox()

    def toggle_task(self) -> None:
        index = self._selected_index()
        if index is None:
            messagebox.showinfo("No selection", "Select a task to toggle.")
            return
        self.tasks[index]["done"] = not bool(self.tasks[index]["done"])
        self._refresh_listbox()
        self._refresh_detail()

    def save_tasks(self) -> None:
        try:
            with self.storage_path.open("w", encoding="utf-8") as fh:
                json.dump(self.tasks, fh, ensure_ascii=False, indent=2)
        except OSError as exc:
            messagebox.showerror("Save failed", f"Could not save tasks: {exc}")

    def _load_tasks(self) -> None:
        if not self.storage_path.exists():
            return
        try:
            with self.storage_path.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data, list):
                self.tasks = [task for task in data if isinstance(task, dict) and "title" in task]
        except (OSError, json.JSONDecodeError):
            # Start fresh on errors.
            self.tasks = []

    def _refresh_listbox(self) -> None:
        self.listbox.delete(0, tk.END)
        view_date = self.view_date_var.get().strip()
        self._visible_indices = []
        for idx, task in enumerate(self.tasks):
            if view_date and task.get("date") != view_date:
                continue
            status = "[x]" if task.get("done") else "[ ]"
            date_label = task.get("date", "")
            due_label = task.get("due") or ""
            summary = f"{status} {date_label} | {task.get('title', '')}"
            if due_label:
                summary += f" (due {due_label})"
            self.listbox.insert(tk.END, summary)
            self._visible_indices.append(idx)

    def _refresh_detail(self) -> None:
        index = self._selected_index()
        if index is None:
            self.detail_view.configure(state="normal")
            self.detail_view.delete("1.0", tk.END)
            self.detail_view.configure(state="disabled")
            return

        task = self.tasks[index]
        lines = [
            f"Title: {task.get('title', '')}",
            f"Date: {task.get('date', '')}",
            f"Due: {task.get('due', '')}",
            f"Done: {'Yes' if task.get('done') else 'No'}",
            "",
            task.get("detail", ""),
        ]
        self.detail_view.configure(state="normal")
        self.detail_view.delete("1.0", tk.END)
        self.detail_view.insert("1.0", "\n".join(lines))
        self.detail_view.configure(state="disabled")

    def _selected_index(self) -> int | None:
        selection = self.listbox.curselection()
        if not selection:
            return None
        list_pos = selection[0]
        if list_pos < len(self._visible_indices):
            return self._visible_indices[list_pos]
        return None

    @staticmethod
    def _valid_date(value: str) -> bool:
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def on_close(self) -> None:
        self.save_tasks()
        self.root.destroy()

    def _open_date_picker(self, target_var: tk.StringVar, title: str, allow_blank: bool = False) -> None:
        picker = ctk.CTkToplevel(self.root)
        picker.title(title)
        picker.grab_set()
        picker.resizable(False, False)

        today = date.today()
        cal = Calendar(picker, selectmode="day", year=today.year, month=today.month, day=today.day, date_pattern="yyyy-mm-dd")
        cal.grid(row=0, column=0, columnspan=3, padx=12, pady=12)

        def set_date(value: str) -> None:
            target_var.set(value)
            picker.destroy()

        ctk.CTkButton(picker, text="Today", command=lambda: set_date(date.today().isoformat())).grid(row=1, column=0, padx=8, pady=(0, 12))
        ctk.CTkButton(picker, text="Select", command=lambda: set_date(cal.get_date())).grid(row=1, column=1, padx=8, pady=(0, 12))
        clear_cmd = lambda: set_date("") if allow_blank else None
        ctk.CTkButton(picker, text="Clear" if allow_blank else "Cancel", command=clear_cmd or picker.destroy).grid(row=1, column=2, padx=8, pady=(0, 12))


def main() -> None:
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("green")
    root = ctk.CTk(fg_color=PALETTE.get("app_bg", "#FFFFFF"))
    root.title("Tk TODO List")
    root.rowconfigure(1, weight=2)  # list section grows
    root.rowconfigure(2, weight=1)  # detail viewer grows
    root.columnconfigure(0, weight=1)
    TodoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

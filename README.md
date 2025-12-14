# Tk TODO List

A simple tkinter/customtkinter GUI for managing dated TODO items with details and due dates. Tasks persist to `tasks.json`, and you can export them to CSV.

## Features
- Add tasks with date, optional due date, title, and multi-line detail
- Date pickers (tkcalendar) for date and due fields; optional due clearing
- Filter tasks by date
- Toggle done, delete, save (auto on close)
- View selected task detail
- Export all tasks to CSV

## Requirements
- Python 3.10+ (tested with 3.13)
- Dependencies:
  - customtkinter
  - tkcalendar

## Setup
```bash
# from project root
python -m venv .venv
# activate (PowerShell)
.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install customtkinter tkcalendar
```

## Run
```bash
# inside the virtual environment
python main.py
```

## Notes
- Tasks are stored in `tasks.json` alongside the script.
- CSV export writes all tasks (not just filtered) with headers: title, detail, date, due, done.

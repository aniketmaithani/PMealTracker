# 🥗 PMealTracker

**Personal Meal Tracker** — a lightweight desktop app for logging meals, tracking hunger levels, and monitoring blood glucose. Built for people managing weight loss or diabetes who want a simple, private, offline-first tool that lives on their own machine.

---

## Screenshots

> UI follows Apple's Human Interface Guidelines — `#F2F2F7` system background, white cards with soft shadows, `#007AFF` blue accents, and color-coded meal types.

---

## Features

- **Meal logging** — record what you ate, when, and what type of meal it was (Breakfast, Lunch, Dinner, Snack, Cheat Meal)
- **Hunger tracking** — log hunger level before and after each meal on a 0–10 scale to identify overeating patterns
- **Glucose tracking** — optional blood sugar readings before and after meals for diabetic monitoring
- **Meal photos** — attach a photo to any meal entry; photos are stored locally and deleted automatically when the meal is deleted
- **Today's summary** — at-a-glance stat cards showing meals logged, average glucose, and average hunger for the current day
- **Meal history table** — scrollable list of the last 100 meals with color-coded meal types
- **Export to CSV** — generate a report for any custom date range and save it wherever you like
- **File menu** — `Ctrl+E` to export, `Ctrl+Q` to quit
- **Fully offline** — all data stored locally in SQLite, no account or internet connection required

---

## Tech Stack

| Layer            | Technology                  |
| ---------------- | --------------------------- |
| UI Framework     | PyQt6                       |
| Database         | SQLite3 (via Python stdlib) |
| Image handling   | PyQt6 QPixmap               |
| Data export      | Python csv module           |
| Storage location | `~/.meal_tracker_app/`      |

---

## Installation

### Prerequisites

- Python 3.9 or higher
- pip

### Steps

```bash
# Clone the repo
git clone https://github.com/yourusername/pmealtracker.git
cd pmealtracker

# Create a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# Install dependencies
pip install PyQt6

# Run the app
python app.py
```

### macOS note

If you are running Anaconda and see a Qt platform plugin error on startup, the app handles this automatically by patching `QT_QPA_PLATFORM_PLUGIN_PATH` at launch.

---

## Data Storage

All data is stored locally on your machine. Nothing is sent to any server.

```
~/.meal_tracker_app/
├── meal_tracker.db       # SQLite database with all meal records
└── photos/               # Meal photos copied here on attach
    ├── meal_20260331_221500.jpg
    └── ...
```

When you delete a meal, its associated photo file is also permanently removed from disk.

---

## Database Schema

```sql
CREATE TABLE meals (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    meal_datetime   TEXT NOT NULL,
    meal_type       TEXT NOT NULL,
    foods           TEXT NOT NULL,
    notes           TEXT,
    hunger_before   INTEGER DEFAULT 0,
    hunger_after    INTEGER DEFAULT 0,
    glucose_before  INTEGER,
    glucose_after   INTEGER,
    photo_path      TEXT,
    created_at      TEXT NOT NULL
);
```

---

## Keyboard Shortcuts

| Shortcut | Action        |
| -------- | ------------- |
| `Ctrl+E` | Export report |
| `Ctrl+Q` | Quit          |

---

## Roadmap

- [ ] Weekly and monthly glucose trend charts
- [ ] Meal tagging and search/filter
- [ ] Daily calorie estimation
- [ ] Reminder notifications
- [ ] Dark mode support
- [ ] Windows and Linux packaging (PyInstaller)

---

## About

**PMealTracker** — Personal Meal Tracker  
Version: `0.1.0`  
Created by **Aniket Maithani**

---

## License

MIT License. Free to use, modify, and distribute.

# 💰 Budget Planner — 0/1 Knapsack DP

A Streamlit web app that optimises your monthly budget using Dynamic Programming.

---

## How It Works

The app models budget allocation as a **0/1 Knapsack problem**:

| Budget concept | Knapsack analogy |
|----------------|-----------------|
| Monthly income | Knapsack capacity |
| Expense cost   | Item weight       |
| Priority score | Item value        |

The DP algorithm finds the combination of expenses that **maximises total priority** without exceeding your income.

---

## Setup & Run

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
streamlit run app.py
```

The app opens automatically at **http://localhost:8501**

---

## Features

- ➕ Add/remove expenses with name, cost, priority, and category
- 📊 Optimal plan generated via 0/1 Knapsack (DP)
- ✅ / 🚫 Shows selected and excluded expenses
- 📈 Charts: spending pie, priority bar, budget utilisation gauge
- 🗂 Needs vs Wants category breakdown
- 🔢 Simple input validation (no negatives, required fields)
- 🎲 One-click sample data loader

---

## Project Structure

```
budget_app/
├── app.py           # Main Streamlit app (UI + logic)
├── requirements.txt # Python dependencies
└── README.md        # This file
```

The single `app.py` is split into logical sections:
- **KNAPSACK LOGIC** — pure DP function, no Streamlit
- **INPUT VALIDATION** — separate validation helper
- **SESSION STATE** — expense list and result stored here
- **SIDEBAR** — input handling (income, add/remove expenses)
- **MAIN** — output display (table, metrics, charts)

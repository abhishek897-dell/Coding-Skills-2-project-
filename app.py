"""
Budget Planning Application
Uses 0/1 Knapsack (Dynamic Programming) to optimize expense allocation
within a given monthly income/budget.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ─────────────────────────────────────────────
# PAGE CONFIGURATION
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Budget Planner",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* Dark elegant background */
    .stApp {
        background: #0f0f13;
        color: #e8e4dc;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #16161d !important;
        border-right: 1px solid #2a2a38;
    }
    [data-testid="stSidebar"] * {
        color: #e8e4dc !important;
    }

    /* Main header */
    .app-header {
        font-family: 'DM Serif Display', serif;
        font-size: 3rem;
        color: #f0c060;
        letter-spacing: -1px;
        line-height: 1.1;
        margin-bottom: 0.2rem;
    }
    .app-subtitle {
        font-size: 0.95rem;
        color: #888;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 2rem;
    }

    /* Cards */
    .metric-card {
        background: #1a1a24;
        border: 1px solid #2a2a38;
        border-radius: 12px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1rem;
    }
    .metric-label {
        font-size: 0.75rem;
        color: #888;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 0.3rem;
    }
    .metric-value {
        font-family: 'DM Serif Display', serif;
        font-size: 2rem;
        color: #f0c060;
    }
    .metric-value.green { color: #6fcf97; }
    .metric-value.red   { color: #eb5757; }
    .metric-value.blue  { color: #56ccf2; }

    /* Section header */
    .section-title {
        font-family: 'DM Serif Display', serif;
        font-size: 1.4rem;
        color: #f0c060;
        border-bottom: 1px solid #2a2a38;
        padding-bottom: 0.5rem;
        margin: 1.5rem 0 1rem 0;
    }

    /* Expense rows */
    .expense-row {
        background: #1a1a24;
        border: 1px solid #2a2a38;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        margin-bottom: 0.5rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .expense-row.selected {
        border-color: #f0c060;
        background: #1f1f2c;
    }
    .expense-row.excluded {
        opacity: 0.5;
        border-color: #eb5757;
    }

    /* Badges */
    .badge {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 1px;
        text-transform: uppercase;
    }
    .badge-need  { background: #1a3a2a; color: #6fcf97; border: 1px solid #6fcf97; }
    .badge-want  { background: #2a1a3a; color: #bb6bd9; border: 1px solid #bb6bd9; }
    .badge-in    { background: #2a2a10; color: #f0c060; border: 1px solid #f0c060; }
    .badge-out   { background: #2a1010; color: #eb5757; border: 1px solid #eb5757; }

    /* Streamlit button overrides */
    .stButton > button {
        background: #f0c060 !important;
        color: #0f0f13 !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-family: 'DM Sans', sans-serif !important;
        padding: 0.6rem 1.4rem !important;
        transition: opacity 0.2s !important;
    }
    .stButton > button:hover {
        opacity: 0.85 !important;
    }

    /* Input fields */
    .stTextInput input, .stNumberInput input, .stSelectbox select {
        background: #1a1a24 !important;
        border: 1px solid #2a2a38 !important;
        color: #e8e4dc !important;
        border-radius: 8px !important;
    }

    /* Slider */
    .stSlider [data-baseweb="slider"] {
        padding: 0 !important;
    }

    /* Hide default Streamlit header */
    header[data-testid="stHeader"] { display: none; }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }

    /* Divider */
    hr { border-color: #2a2a38 !important; }

    /* Info/warning boxes */
    .info-box {
        background: #1a2a1a;
        border: 1px solid #2d4a2d;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        color: #a0d4a0;
        font-size: 0.9rem;
        margin: 1rem 0;
    }
    .warn-box {
        background: #2a1a10;
        border: 1px solid #4a2d10;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        color: #d4a060;
        font-size: 0.9rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# KNAPSACK LOGIC (Dynamic Programming)
# ─────────────────────────────────────────────
def knapsack(income: int, costs: list[int], priorities: list[int]) -> tuple[int, list[int]]:
    """
    0/1 Knapsack via bottom-up Dynamic Programming.

    We build a 2D DP table where:
        dp[i][w] = max total priority using first i items with budget w

    At each cell, we either:
        - Skip item i  → dp[i-1][w]
        - Take item i  → dp[i-1][w - cost[i]] + priority[i]  (if it fits)

    After filling the table, we backtrack to find which items were selected.

    Time complexity : O(n × W)  where W = income (treated as integer cents)
    Space complexity: O(n × W)
    """
    n = len(costs)

    # Guard: nothing to process
    if n == 0 or income <= 0:
        return 0, []

    # Work in integer rupees/cents to avoid float issues
    W = income

    # Build DP table (n+1 rows, W+1 cols), initialised to 0
    dp = [[0] * (W + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        cost_i     = costs[i - 1]
        priority_i = priorities[i - 1]
        for w in range(W + 1):
            # Option A: skip this expense
            dp[i][w] = dp[i - 1][w]
            # Option B: include this expense (only if it fits)
            if cost_i <= w:
                val_with = dp[i - 1][w - cost_i] + priority_i
                if val_with > dp[i][w]:
                    dp[i][w] = val_with

    # ── Backtrack to recover selected items ──
    selected = []
    w = W
    for i in range(n, 0, -1):
        # Item i was selected if dp[i][w] differs from dp[i-1][w]
        if dp[i][w] != dp[i - 1][w]:
            selected.append(i - 1)   # store 0-based index
            w -= costs[i - 1]

    return dp[n][W], selected


# ─────────────────────────────────────────────
# INPUT VALIDATION
# ─────────────────────────────────────────────
def validate_expense(name: str, cost: float, priority: int) -> str | None:
    """Return an error string if invalid, else None."""
    if not name.strip():
        return "Expense name cannot be empty."
    if cost <= 0:
        return "Cost must be a positive number."
    if not (1 <= priority <= 10):
        return "Priority must be between 1 and 10."
    return None


# ─────────────────────────────────────────────
# SESSION STATE INITIALISATION
# ─────────────────────────────────────────────
if "expenses" not in st.session_state:
    st.session_state.expenses = []

if "result" not in st.session_state:
    st.session_state.result = None


# ─────────────────────────────────────────────
# SIDEBAR — Add Expenses
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 💰 Budget Planner")
    st.markdown("---")

    # Monthly income
    income = st.number_input(
        "Monthly Income (₹)",
        min_value=0,
        max_value=10_000_000,
        value=50000,
        step=1000,
        help="Your total monthly take-home income"
    )

    st.markdown("---")
    st.markdown("#### ➕ Add Expense")

    exp_name     = st.text_input("Expense Name",     placeholder="e.g. Rent, Netflix…")
    exp_cost     = st.number_input("Monthly Cost (₹)", min_value=0, max_value=10_000_000, step=100)
    exp_priority = st.slider("Priority (1 = low, 10 = critical)", 1, 10, 5)
    exp_category = st.selectbox("Category", ["Need", "Want"])

    if st.button("Add Expense", use_container_width=True):
        err = validate_expense(exp_name, exp_cost, exp_priority)
        if err:
            st.error(err)
        else:
            st.session_state.expenses.append({
                "name":     exp_name.strip(),
                "cost":     int(exp_cost),
                "priority": exp_priority,
                "category": exp_category,
            })
            st.session_state.result = None  # clear old result
            st.success(f"Added: {exp_name.strip()}")

    st.markdown("---")

    # Quick load sample data
    if st.button("Load Sample Data", use_container_width=True):
        st.session_state.expenses = [
            {"name": "Rent",        "cost": 15000, "priority": 10, "category": "Need"},
            {"name": "Groceries",   "cost": 6000,  "priority": 9,  "category": "Need"},
            {"name": "Electricity", "cost": 2000,  "priority": 8,  "category": "Need"},
            {"name": "Transport",   "cost": 3000,  "priority": 7,  "category": "Need"},
            {"name": "Phone Bill",  "cost": 500,   "priority": 6,  "category": "Need"},
            {"name": "Gym",         "cost": 1500,  "priority": 5,  "category": "Want"},
            {"name": "Netflix",     "cost": 649,   "priority": 3,  "category": "Want"},
            {"name": "Dining Out",  "cost": 5000,  "priority": 4,  "category": "Want"},
            {"name": "Shopping",    "cost": 8000,  "priority": 3,  "category": "Want"},
            {"name": "Savings SIP", "cost": 5000,  "priority": 9,  "category": "Need"},
        ]
        st.session_state.result = None
        st.success("Sample data loaded!")

    if st.button("Clear All", use_container_width=True):
        st.session_state.expenses = []
        st.session_state.result = None


# ─────────────────────────────────────────────
# MAIN CONTENT
# ─────────────────────────────────────────────
st.markdown('<div class="app-header">Budget Planner</div>', unsafe_allow_html=True)
st.markdown('<div class="app-subtitle">0/1 Knapsack · Dynamic Programming</div>', unsafe_allow_html=True)

expenses = st.session_state.expenses

# ── Show current expense list ──────────────────
if expenses:
    st.markdown('<div class="section-title">Your Expenses</div>', unsafe_allow_html=True)

    cols_header = st.columns([3, 2, 1, 1, 1])
    cols_header[0].markdown("**Name**")
    cols_header[1].markdown("**Cost**")
    cols_header[2].markdown("**Priority**")
    cols_header[3].markdown("**Category**")
    cols_header[4].markdown("**Remove**")

    to_remove = None
    for idx, exp in enumerate(expenses):
        c1, c2, c3, c4, c5 = st.columns([3, 2, 1, 1, 1])
        c1.write(exp["name"])
        c2.write(f"₹{exp['cost']:,}")
        c3.write(f"{exp['priority']}/10")
        badge_cls = "badge-need" if exp["category"] == "Need" else "badge-want"
        c4.markdown(f'<span class="badge {badge_cls}">{exp["category"]}</span>', unsafe_allow_html=True)
        if c5.button("✕", key=f"del_{idx}"):
            to_remove = idx

    if to_remove is not None:
        st.session_state.expenses.pop(to_remove)
        st.session_state.result = None
        st.rerun()

    total_listed = sum(e["cost"] for e in expenses)
    st.markdown(
        f'<div class="warn-box">📋 Total listed expenses: <strong>₹{total_listed:,}</strong> '
        f'| Income: <strong>₹{income:,}</strong></div>',
        unsafe_allow_html=True
    )
else:
    st.markdown(
        '<div class="info-box">👈 Add your expenses in the sidebar, or click <strong>Load Sample Data</strong> to try a demo.</div>',
        unsafe_allow_html=True
    )


# ── Generate Budget Plan button ────────────────
st.markdown("")
col_btn, _ = st.columns([2, 5])
with col_btn:
    run = st.button("⚡ Generate Budget Plan", use_container_width=True)

if run:
    if not expenses:
        st.warning("Please add at least one expense first.")
    elif income <= 0:
        st.warning("Please enter a valid monthly income.")
    else:
        costs      = [e["cost"]     for e in expenses]
        priorities = [e["priority"] for e in expenses]

        total_priority, selected_indices = knapsack(income, costs, priorities)

        selected_set = set(selected_indices)
        selected_items  = [expenses[i] for i in range(len(expenses)) if i in selected_set]
        excluded_items  = [expenses[i] for i in range(len(expenses)) if i not in selected_set]
        total_spending  = sum(e["cost"] for e in selected_items)
        remaining       = income - total_spending

        st.session_state.result = {
            "selected":        selected_items,
            "excluded":        excluded_items,
            "total_spending":  total_spending,
            "remaining":       remaining,
            "total_priority":  total_priority,
            "income":          income,
        }

# ── Display results ────────────────────────────
if st.session_state.result:
    r = st.session_state.result

    st.markdown("---")
    st.markdown('<div class="section-title">📊 Optimal Budget Plan</div>', unsafe_allow_html=True)

    # Summary metrics
    m1, m2, m3, m4 = st.columns(4)

    with m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Monthly Income</div>
            <div class="metric-value blue">₹{r['income']:,}</div>
        </div>""", unsafe_allow_html=True)

    with m2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Allocated Spend</div>
            <div class="metric-value">₹{r['total_spending']:,}</div>
        </div>""", unsafe_allow_html=True)

    with m3:
        color = "green" if r["remaining"] >= 0 else "red"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Remaining</div>
            <div class="metric-value {color}">₹{r['remaining']:,}</div>
        </div>""", unsafe_allow_html=True)

    with m4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Priority Score</div>
            <div class="metric-value green">{r['total_priority']}</div>
        </div>""", unsafe_allow_html=True)

    # Two columns: selected + excluded
    col_sel, col_exc = st.columns(2)

    with col_sel:
        st.markdown(f"#### ✅ Selected ({len(r['selected'])} items)")
        for e in r["selected"]:
            badge_cls = "badge-need" if e["category"] == "Need" else "badge-want"
            st.markdown(f"""
            <div class="expense-row selected">
                <span>
                    <span class="badge {badge_cls}">{e['category']}</span>
                    &nbsp;<strong>{e['name']}</strong>
                </span>
                <span style="color:#f0c060; font-weight:600;">
                    ₹{e['cost']:,}
                    <span style="color:#888; font-size:0.8rem; margin-left:6px;">P{e['priority']}</span>
                </span>
            </div>""", unsafe_allow_html=True)

    with col_exc:
        st.markdown(f"#### 🚫 Excluded ({len(r['excluded'])} items)")
        if r["excluded"]:
            for e in r["excluded"]:
                badge_cls = "badge-need" if e["category"] == "Need" else "badge-want"
                st.markdown(f"""
                <div class="expense-row excluded">
                    <span>
                        <span class="badge {badge_cls}">{e['category']}</span>
                        &nbsp;{e['name']}
                    </span>
                    <span style="color:#888;">
                        ₹{e['cost']:,}
                        <span style="font-size:0.8rem; margin-left:6px;">P{e['priority']}</span>
                    </span>
                </div>""", unsafe_allow_html=True)
        else:
            st.markdown('<div class="info-box">🎉 All expenses fit within your budget!</div>', unsafe_allow_html=True)

    # ── Charts ─────────────────────────────────
    st.markdown('<div class="section-title">📈 Visualisations</div>', unsafe_allow_html=True)

    ch1, ch2 = st.columns(2)

    # Pie chart — spending breakdown
    with ch1:
        if r["selected"]:
            df_pie = pd.DataFrame(r["selected"])
            fig_pie = px.pie(
                df_pie,
                names="name",
                values="cost",
                title="Spending Breakdown",
                color_discrete_sequence=px.colors.sequential.YlOrBr[::-1],
                hole=0.45
            )
            fig_pie.update_layout(
                paper_bgcolor="#0f0f13",
                plot_bgcolor="#0f0f13",
                font=dict(color="#e8e4dc", family="DM Sans"),
                title_font=dict(color="#f0c060", size=16),
                legend=dict(font=dict(color="#e8e4dc"))
            )
            fig_pie.update_traces(textfont_color="#0f0f13")
            st.plotly_chart(fig_pie, use_container_width=True)

    # Bar chart — priority vs cost
    with ch2:
        all_df = pd.DataFrame(expenses)
        all_df["status"] = ["✅ In" if i in {expenses.index(e) for e in r["selected"]} else "🚫 Out"
                            for i, _ in enumerate(expenses)]
        fig_bar = px.bar(
            all_df,
            x="name",
            y="priority",
            color="status",
            title="Priority Scores",
            color_discrete_map={"✅ In": "#f0c060", "🚫 Out": "#eb5757"},
            text="priority"
        )
        fig_bar.update_layout(
            paper_bgcolor="#0f0f13",
            plot_bgcolor="#1a1a24",
            font=dict(color="#e8e4dc", family="DM Sans"),
            title_font=dict(color="#f0c060", size=16),
            xaxis=dict(showgrid=False, tickfont=dict(color="#888")),
            yaxis=dict(showgrid=True, gridcolor="#2a2a38", tickfont=dict(color="#888")),
            legend=dict(font=dict(color="#e8e4dc")),
            showlegend=True
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # Budget utilisation gauge
    pct = (r["total_spending"] / r["income"]) * 100 if r["income"] > 0 else 0
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=pct,
        number={"suffix": "%", "font": {"color": "#f0c060", "size": 36}},
        delta={"reference": 100, "suffix": "%"},
        title={"text": "Budget Utilisation", "font": {"color": "#e8e4dc", "size": 16}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#888"},
            "bar": {"color": "#f0c060"},
            "bgcolor": "#1a1a24",
            "bordercolor": "#2a2a38",
            "steps": [
                {"range": [0,   70],  "color": "#1a2a1a"},
                {"range": [70,  90],  "color": "#2a2a10"},
                {"range": [90,  100], "color": "#2a1010"},
            ],
            "threshold": {
                "line": {"color": "#eb5757", "width": 3},
                "thickness": 0.75,
                "value": 100
            }
        }
    ))
    fig_gauge.update_layout(
        paper_bgcolor="#0f0f13",
        font=dict(color="#e8e4dc"),
        height=280
    )
    st.plotly_chart(fig_gauge, use_container_width=True)

    # ── Category Summary ────────────────────────
    st.markdown('<div class="section-title">🗂 Category Summary</div>', unsafe_allow_html=True)

    needs_sel  = [e for e in r["selected"]  if e["category"] == "Need"]
    wants_sel  = [e for e in r["selected"]  if e["category"] == "Want"]

    cs1, cs2 = st.columns(2)
    with cs1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Needs Allocated</div>
            <div class="metric-value green">₹{sum(e['cost'] for e in needs_sel):,}</div>
            <div style="color:#888; font-size:0.85rem; margin-top:4px;">{len(needs_sel)} item(s) selected</div>
        </div>""", unsafe_allow_html=True)

    with cs2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Wants Allocated</div>
            <div class="metric-value" style="color:#bb6bd9;">₹{sum(e['cost'] for e in wants_sel):,}</div>
            <div style="color:#888; font-size:0.85rem; margin-top:4px;">{len(wants_sel)} item(s) selected</div>
        </div>""", unsafe_allow_html=True)

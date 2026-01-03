import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output, callback

# =========================================================
# LOAD & PREPARE DATA
# =========================================================
df = pd.read_csv("Sample - Superstore.csv", encoding="ISO-8859-1")
df["Order Date"] = pd.to_datetime(df["Order Date"])
df["Month"] = df["Order Date"].dt.to_period("M").astype(str)
df = df.sort_values("Order Date")

# Derived metric (key enhancement)
df["Profit_Margin"] = df["Profit"] / df["Sales"].replace(0, pd.NA)

# =========================================================
# THEME COLORS
# =========================================================
COLORS = {
    "bg": "#020617",
    "card": "#0b1120",
    "text": "#e5e7eb",
    "muted": "#9ca3af",
    "accent": "#38bdf8",
    "accent2": "#a855f7",
    "accent3": "#f97316",
    "border": "rgba(148,163,184,0.35)",
}

# =========================================================
# APP INIT
# =========================================================
app = Dash(__name__)

# =========================================================
# LAYOUT - FIXED
# =========================================================
app.layout = html.Div(
    style={
        "backgroundColor": COLORS["bg"],
        "padding": "40px",
        "minHeight": "100vh",
        "fontFamily": "Segoe UI, Arial",
    },
    children=[
        # TITLE
        html.Div(
            [
                html.H1(
                    "🛒 Superstore Profitability Analysis",
                    style={"color": COLORS["text"], "marginBottom": "8px"},
                ),
                html.P(
                    "Identify profitable vs risky categories using margins, trends, and segments",
                    style={"color": COLORS["muted"]},
                ),
            ],
            style={"textAlign": "center", "marginBottom": "30px"},
        ),

        # FILTERS
        html.Div(
            [
                html.Div(
                    [
                        html.Label("Region", style={"color": COLORS["text"]}),
                        dcc.Dropdown(
                            id="region",
                            options=["ALL"] + sorted(df["Region"].dropna().unique().tolist()),
                            value="ALL",
                            clearable=False,
                        ),
                    ],
                    style={"flex": 1, "marginRight": "12px"},
                ),
                html.Div(
                    [
                        html.Label("Category", style={"color": COLORS["text"]}),
                        dcc.Dropdown(
                            id="category",
                            options=["ALL"] + sorted(df["Category"].dropna().unique().tolist()),
                            value="ALL",
                            clearable=False,
                        ),
                    ],
                    style={"flex": 1, "marginRight": "12px"},
                ),
                html.Div(
                    [
                        html.Label("Segment", style={"color": COLORS["text"]}),
                        dcc.Dropdown(
                            id="segment",
                            options=["ALL"] + sorted(df["Segment"].dropna().unique().tolist()),
                            value="ALL",
                            clearable=False,
                        ),
                    ],
                    style={"flex": 1},
                ),
            ],
            style={
                "display": "flex",
                "backgroundColor": COLORS["card"],
                "padding": "20px",
                "borderRadius": "12px",
                "marginBottom": "20px",
            },
        ),

        # ROW 1: LINE + KPIs
        html.Div(
            [
                html.Div(
                    dcc.Graph(id="line-chart"),
                    style={
                        "flex": 2,
                        "backgroundColor": COLORS["card"],
                        "padding": "20px",
                        "borderRadius": "12px",
                        "marginRight": "16px",
                    },
                ),
                html.Div(
                    id="kpi-cards",
                    style={
                        "flex": 1,
                        "backgroundColor": COLORS["card"],
                        "padding": "20px",
                        "borderRadius": "12px",
                    },
                ),
            ],
            style={"display": "flex", "marginBottom": "20px"},
        ),

        # ROW 2: MARGIN BAR + PROFIT PIE
        html.Div(
            [
                html.Div(
                    dcc.Graph(id="margin-bar"),
                    style={
                        "flex": 2,
                        "backgroundColor": COLORS["card"],
                        "padding": "20px",
                        "borderRadius": "12px",
                        "marginRight": "16px",
                    },
                ),
                html.Div(
                    dcc.Graph(id="profit-pie"),
                    style={
                        "flex": 1,
                        "backgroundColor": COLORS["card"],
                        "padding": "20px",
                        "borderRadius": "12px",
                    },
                ),
            ],
            style={"display": "flex"},
        ),
    ]  # ← FIXED: Properly closed children list
)

# =========================================================
# CALLBACK - FIXED LOGIC
# =========================================================
@callback(
    [
        Output("line-chart", "figure"),
        Output("margin-bar", "figure"),
        Output("profit-pie", "figure"),
        Output("kpi-cards", "children"),
    ],
    [
        Input("line-chart", "clickData"),
        Input("region", "value"),
        Input("category", "value"),
        Input("segment", "value"),
    ],
)
def update_dashboard(clickData, region, category, segment):
    # Start with full data
    dff = df.copy()

    # Apply filters
    if region != "ALL":
        dff = dff[dff["Region"] == region]
    if category != "ALL":
        dff = dff[dff["Category"] == category]
    if segment != "ALL":
        dff = dff[dff["Segment"] == segment]

    # Month filter - FIXED parsing
    period_label = "All Months"
    if clickData and clickData.get("points"):
        try:
            # Extract month from clickData safely
            point_x = clickData["points"][0]["x"]
            selected_month = str(point_x)[:7]  # Get YYYY-MM
            dff = dff[dff["Month"].str.startswith(selected_month)]
            period_label = selected_month
        except:
            pass  # Keep full data if parsing fails

    # LINE CHART — FIXED: Use filtered data for trend too
    trend_data = dff.groupby("Month")["Sales"].sum().reset_index()
    line_fig = px.line(
        trend_data,
        x="Month",
        y="Sales",
        title="Monthly Sales Trend (Click to drill down)",
    )
    line_fig.update_traces(line_color=COLORS["accent"], line_width=3)
    line_fig.update_layout(
        plot_bgcolor=COLORS["card"],
        paper_bgcolor=COLORS["card"],
        font=dict(color=COLORS["text"]),
        height=350,
    )

    # MARGIN BAR — Key Insight Chart
    margins = dff.groupby("Category")[["Sales", "Profit"]].sum()
    margins["Margin"] = margins["Profit"] / margins["Sales"].replace(0, 0.0001)
    margins = margins.reset_index().sort_values("Margin")

    margin_fig = px.bar(
        margins,
        x="Category",
        y="Margin",
        title=f"Profit Margin by Category — {period_label}",
        color="Margin",
        color_continuous_scale=["#ef4444", "#22c55e"],
    )
    margin_fig.update_yaxes(tickformat=".0%")
    margin_fig.update_layout(
        plot_bgcolor=COLORS["card"],
        paper_bgcolor=COLORS["card"],
        font=dict(color=COLORS["text"]),
        height=350,
    )

    # PROFIT PIE — Contribution
    profit_seg = dff.groupby("Segment")["Profit"].sum().reset_index()
    pie_fig = px.pie(
        profit_seg,
        names="Segment",
        values="Profit",
        title=f"Profit by Segment — {period_label}",
        color_discrete_sequence=[COLORS["accent"], COLORS["accent2"], COLORS["accent3"]],
    )
    pie_fig.update_layout(
        plot_bgcolor=COLORS["card"],
        paper_bgcolor=COLORS["card"],
        font=dict(color=COLORS["text"]),
        height=350,
    )

    # KPI CARDS
    total_sales = dff["Sales"].sum()
    total_profit = dff["Profit"].sum()
    avg_margin = df["Profit_Margin"].mean() if dff.empty else dff["Profit_Margin"].mean()

    kpis = html.Div(
        [
            html.Div(
                [
                    html.H3(f"${total_sales:,.0f}", style={"color": COLORS["accent"]}),
                    html.P("Total Sales", style={"color": COLORS["muted"]}),
                ],
                style={"textAlign": "center", "marginBottom": "16px"},
            ),
            html.Div(
                [
                    html.H3(f"${total_profit:,.0f}", style={"color": "#22c55e"}),
                    html.P("Total Profit", style={"color": COLORS["muted"]}),
                ],
                style={"textAlign": "center", "marginBottom": "16px"},
            ),
            html.Div(
                [
                    html.H3(f"{avg_margin:.1%}", style={"color": COLORS["accent2"]}),
                    html.P("Average Margin", style={"color": COLORS["muted"]}),
                ],
                style={"textAlign": "center"},
            ),
        ]
    )

    return line_fig, margin_fig, pie_fig, kpis

# =========================================================
# RUN
# =========================================================
if __name__ == "__main__":
    app.run(debug=True, port=8050)

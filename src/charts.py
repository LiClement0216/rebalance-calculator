import plotly.express as px
import pandas as pd

def plot_current_allocation(df: pd.DataFrame):
    fig = px.pie(
        df,
        names="asset",
        values="current_value",
        title="Current Allocation",
        hole=0.35
    )
    fig.update_layout(template="plotly_white")
    return fig

def plot_target_allocation(df: pd.DataFrame, adjusted_total: float):
    chart_df = df.copy()
    chart_df["target_value_chart"] = adjusted_total * (chart_df["target_weight"] / 100)

    fig = px.pie(
        chart_df,
        names="asset",
        values="target_value_chart",
        title="Target Allocation",
        hole=0.35
    )
    fig.update_layout(template="plotly_white")
    return fig

def plot_drift_bar(df: pd.DataFrame):
    chart_df = df.copy()
    chart_df["drift_pct"] = chart_df["drift"] * 100

    fig = px.bar(
        chart_df,
        x="asset",
        y="drift_pct",
        title="Allocation Drift (%)",
        color="drift_pct",
        color_continuous_scale="RdYlGn_r"
    )
    fig.update_layout(template="plotly_white")
    return fig

def plot_trade_bar(df: pd.DataFrame):
    fig = px.bar(
        df,
        x="asset",
        y="trade",
        title="Suggested Trades",
        color="action",
        color_discrete_map={"Buy": "#2e8b57", "Sell": "#c0392b", "Hold": "#7f8c8d"}
    )
    fig.update_layout(template="plotly_white")
    return fig
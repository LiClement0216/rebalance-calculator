from pathlib import Path
import streamlit as st

from src.rebalance import (
    load_rebalance_csv,
    get_model_portfolio,
    get_empty_portfolio_template,
    calculate_full_rebalance,
    calculate_cash_only_rebalance,
    apply_drift_threshold,
    format_output_table
)
from src.charts import (
    plot_current_allocation,
    plot_target_allocation,
    plot_drift_bar,
    plot_trade_bar
)

st.set_page_config(
    page_title="Portfolio Rebalance Calculator",
    page_icon="⚖️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CSV = BASE_DIR / "sample_portfolio.csv"


@st.cache_data
def load_default_csv(path):
    return load_rebalance_csv(path)


@st.cache_data
def convert_df_to_csv(df):
    return df.to_csv(index=False).encode("utf-8")


st.title("Portfolio Rebalance Calculator")
st.caption("Edit a portfolio, compare current vs target allocation, and generate suggested trades.")


with st.sidebar:
    st.header("Inputs")

    input_mode = st.radio(
        "Portfolio input method",
        ["Editable Table", "Upload CSV", "Preset Portfolio"]
    )

    uploaded_file = None
    preset_choice = "Custom"

    if input_mode == "Upload CSV":
        uploaded_file = st.file_uploader("Upload portfolio CSV", type=["csv"])

    elif input_mode == "Preset Portfolio":
        preset_choice = st.selectbox(
            "Model portfolio preset",
            ["Conservative", "Moderate", "Aggressive"]
        )

    mode = st.radio("Mode", ["Full Rebalance", "New Cash Only"])
    new_cash = st.number_input("New cash", min_value=0.0, value=1000.0, step=100.0)
    threshold_pct = st.slider(
        "Drift threshold (%)",
        min_value=1.0,
        max_value=15.0,
        value=5.0,
        step=0.5
    )
    show_only_needed = st.checkbox("Show only assets needing rebalance", value=False)

    st.caption("Presets use simple ETF mixes: VTI (US stocks), VXUS (international stocks), BND (bonds).")
    st.markdown("### CSV format")
    st.code("asset,current_value,target_weight", language="text")


try:
    if input_mode == "Upload CSV":
        if uploaded_file is not None:
            portfolio_df = load_rebalance_csv(uploaded_file)
        else:
            st.info("Upload a CSV file to continue.")
            st.stop()

    elif input_mode == "Preset Portfolio":
        portfolio_df = get_model_portfolio(preset_choice)

    else:
        if "editor_df" not in st.session_state:
            st.session_state.editor_df = get_empty_portfolio_template()

        st.subheader("Edit Portfolio")
        st.caption("Add, edit, or delete rows directly in the table below.")

        edited_df = st.data_editor(
            st.session_state.editor_df,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "asset": st.column_config.TextColumn(
                    "Asset",
                    help="Ticker or asset name"
                ),
                "current_value": st.column_config.NumberColumn(
                    "Current Value",
                    min_value=0.0,
                    format="%.2f",
                    step=100.0
                ),
                "target_weight": st.column_config.NumberColumn(
                    "Target Weight (%)",
                    min_value=0.0,
                    max_value=100.0,
                    format="%.2f",
                    step=1.0
                ),
            },
            key="portfolio_editor"
        )

        st.session_state.editor_df = edited_df
        portfolio_df = edited_df

        input_csv = convert_df_to_csv(portfolio_df)
        st.download_button(
            label="Download current input CSV",
            data=input_csv,
            file_name="portfolio_input.csv",
            mime="text/csv"
        )

    if len(portfolio_df) == 0:
        st.warning("Please add at least one asset.")
        st.stop()

    if mode == "Full Rebalance":
        result_df, summary = calculate_full_rebalance(portfolio_df, new_cash=new_cash)
    else:
        result_df, summary = calculate_cash_only_rebalance(portfolio_df, new_cash=new_cash)

    if mode == "New Cash Only":
        st.caption("New cash is directed only to underweight assets. No sells are made in this mode.")
    else:
        st.caption("Full rebalance may suggest both buys and sells to move back to target allocation.")

    result_df = apply_drift_threshold(result_df, threshold_pct=threshold_pct)
    display_df = format_output_table(result_df)

    if show_only_needed:
        display_df = display_df[display_df["status"] == "Rebalance Needed"]

    top_cols = st.columns(4)
    top_cols[0].metric("Current Portfolio Value", f"${summary['total_current']:,.2f}")
    top_cols[1].metric("New Cash", f"${summary['new_cash']:,.2f}")
    top_cols[2].metric("Adjusted Total", f"${summary['adjusted_total']:,.2f}")

    if "unused_cash" in summary:
        top_cols[3].metric("Unused Cash", f"${summary['unused_cash']:,.2f}")
    else:
        top_cols[3].metric("Unused Cash", "$0.00")

    mid_cols = st.columns(3)
    needed_count = int((result_df["status"] == "Rebalance Needed").sum())
    within_count = int((result_df["status"] == "Within Band").sum())
    buy_count = int((result_df["trade"] > 1e-6).sum())

    mid_cols[0].metric("Assets Needing Rebalance", needed_count)
    mid_cols[1].metric("Assets Within Band", within_count)

    if mode == "New Cash Only":
        mid_cols[2].metric("Assets Receiving New Cash", buy_count)
    else:
        sell_count = int((result_df["trade"] < -1e-6).sum())
        mid_cols[2].metric("Assets to Sell", sell_count)

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.plotly_chart(
            plot_current_allocation(result_df),
            use_container_width=True
        )
    with chart_col2:
        st.plotly_chart(
            plot_target_allocation(result_df, summary["adjusted_total"]),
            use_container_width=True
        )

    st.plotly_chart(plot_drift_bar(result_df), use_container_width=True)
    st.plotly_chart(plot_trade_bar(result_df), use_container_width=True)

    st.subheader("Rebalance Plan")

    styled_df = display_df.copy()
    for col in ["current_value", "current_weight_pct", "target_weight", "drift_pct", "target_value", "trade"]:
        if col in styled_df.columns:
            styled_df[col] = styled_df[col].map(lambda x: round(x, 2))

    st.dataframe(styled_df, use_container_width=True)

    result_csv = convert_df_to_csv(styled_df)
    st.download_button(
        label="Download rebalance plan CSV",
        data=result_csv,
        file_name="rebalance_plan.csv",
        mime="text/csv"
    )

except Exception as e:
    st.error(f"App error: {e}")
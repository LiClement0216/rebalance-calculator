import pandas as pd

REQUIRED_COLUMNS = ["asset", "current_value", "target_weight"]

def load_rebalance_csv(file_or_path):
    df = pd.read_csv(file_or_path)
    df.columns = [c.strip().lower() for c in df.columns]
    return df

def get_model_portfolio(preset: str) -> pd.DataFrame:
    preset = preset.lower().strip()

    presets = {
        "conservative": [
            {"asset": "VTI", "current_value": 3000, "target_weight": 30},
            {"asset": "VXUS", "current_value": 1000, "target_weight": 10},
            {"asset": "BND", "current_value": 6000, "target_weight": 60},
        ],
        "moderate": [
            {"asset": "VTI", "current_value": 4500, "target_weight": 45},
            {"asset": "VXUS", "current_value": 2000, "target_weight": 20},
            {"asset": "BND", "current_value": 3500, "target_weight": 35},
        ],
        "aggressive": [
            {"asset": "VTI", "current_value": 6000, "target_weight": 60},
            {"asset": "VXUS", "current_value": 2500, "target_weight": 25},
            {"asset": "BND", "current_value": 1500, "target_weight": 15},
        ],
    }

    if preset not in presets:
        raise ValueError(f"Unknown preset: {preset}")

    return pd.DataFrame(presets[preset])

def validate_rebalance_df(df: pd.DataFrame):
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df.copy()
    df["asset"] = df["asset"].astype(str).str.strip()
    df["current_value"] = pd.to_numeric(df["current_value"], errors="coerce")
    df["target_weight"] = pd.to_numeric(df["target_weight"], errors="coerce")

    df = df.dropna(subset=["asset", "current_value", "target_weight"])

    total_target = df["target_weight"].sum()
    if abs(total_target - 100) > 1e-6:
        raise ValueError(f"Target weights must sum to 100. Current sum: {total_target:.2f}")

    if (df["current_value"] < 0).any():
        raise ValueError("Current value cannot be negative.")

    if (df["target_weight"] < 0).any():
        raise ValueError("Target weight cannot be negative.")

    return df

def calculate_full_rebalance(df: pd.DataFrame, new_cash: float = 0.0):
    df = validate_rebalance_df(df).copy()

    total_current = df["current_value"].sum()
    adjusted_total = total_current + new_cash

    df["current_weight"] = df["current_value"] / total_current
    df["target_weight_decimal"] = df["target_weight"] / 100
    df["target_value"] = adjusted_total * df["target_weight_decimal"]
    df["trade"] = df["target_value"] - df["current_value"]
    df["drift"] = df["current_weight"] - df["target_weight_decimal"]

    df["action"] = df["trade"].apply(
        lambda x: "Buy" if x > 1e-6 else ("Sell" if x < -1e-6 else "Hold")
    )

    summary = {
        "total_current": total_current,
        "new_cash": new_cash,
        "adjusted_total": adjusted_total
    }

    return df, summary

def calculate_cash_only_rebalance(df: pd.DataFrame, new_cash: float = 0.0):
    df = validate_rebalance_df(df).copy()

    total_current = df["current_value"].sum()
    adjusted_total = total_current + new_cash

    df["current_weight"] = df["current_value"] / total_current
    df["target_weight_decimal"] = df["target_weight"] / 100

    current_target_value = total_current * df["target_weight_decimal"]
    df["gap_to_target_now"] = current_target_value - df["current_value"]
    df["drift"] = df["current_weight"] - df["target_weight_decimal"]

    underweight_gap = df["gap_to_target_now"].clip(lower=0)
    total_underweight_gap = underweight_gap.sum()

    if new_cash <= 0 or total_underweight_gap <= 0:
        df["trade"] = 0.0
    else:
        allocated_cash = min(new_cash, total_underweight_gap)
        df["trade"] = (underweight_gap / total_underweight_gap) * allocated_cash

    df["new_value_after_trade"] = df["current_value"] + df["trade"]
    final_total = total_current + df["trade"].sum()
    df["target_value"] = final_total * df["target_weight_decimal"]

    df["action"] = df["trade"].apply(
        lambda x: "Buy" if x > 1e-6 else "Hold"
    )

    summary = {
        "total_current": total_current,
        "new_cash": new_cash,
        "adjusted_total": total_current + df["trade"].sum(),
        "unused_cash": max(new_cash - df["trade"].sum(), 0)
    }

    return df, summary

def apply_drift_threshold(df: pd.DataFrame, threshold_pct: float = 5.0):
    df = df.copy()
    df["drift_pct"] = df["drift"] * 100
    df["status"] = df["drift_pct"].abs().apply(
        lambda x: "Rebalance Needed" if x >= threshold_pct else "Within Band"
    )

    df["action"] = df.apply(
        lambda row: "Hold"
        if row["status"] == "Within Band"
        else ("Buy" if row["trade"] > 1e-6 else ("Sell" if row["trade"] < -1e-6 else "Hold")),
        axis=1
    )

    return df

def format_output_table(df: pd.DataFrame):
    display_df = df.copy()
    display_df["current_weight_pct"] = display_df["current_weight"] * 100

    cols = [
        "asset",
        "current_value",
        "current_weight_pct",
        "target_weight",
        "drift_pct",
        "status",
        "target_value",
        "trade",
        "action"
    ]

    existing_cols = [c for c in cols if c in display_df.columns]
    return display_df[existing_cols].sort_values(
        "drift_pct",
        ascending=False,
        key=lambda s: s.abs()
    )

def get_empty_portfolio_template() -> pd.DataFrame:
    return pd.DataFrame([
        {"asset": "VTI", "current_value": 3000.0, "target_weight": 50.0},
        {"asset": "VXUS", "current_value": 2000.0, "target_weight": 30.0},
        {"asset": "BND", "current_value": 1000.0, "target_weight": 20.0},
    ])
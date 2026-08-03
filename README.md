# Portfolio Rebalance Calculator

A simple Streamlit app for beginner investors to compare their current portfolio against a target allocation and generate practical rebalance suggestions.

The app supports:
- Editable table input
- CSV upload
- Preset model portfolios
- Full rebalance mode
- New cash only mode
- Drift threshold / tolerance band filtering
- CSV export for both inputs and rebalance plans

## Features

### 1. Editable portfolio input
You can type your portfolio directly into the app using an editable table. Streamlit's data editor supports interactive table editing, including adding and deleting rows, which makes it a good fit for this workflow. [web:655][web:596]

### 2. CSV upload
If you already have a file, you can upload a CSV with this format:

```csv
asset,current_value,target_weight
VTI,3000,50
VXUS,2000,30
BND,1000,20
```

### 3. Preset portfolios
The app includes simple ETF-based model portfolios:

- Conservative
- Moderate
- Aggressive

These presets use:
- `VTI` = US stocks
- `VXUS` = international stocks
- `BND` = bonds

### 4. Full rebalance mode
This mode calculates exact buy and sell amounts needed to move the portfolio back to target allocation.

### 5. New cash only mode
This mode sends new money only to underweight assets and does not generate sells. This follows the common practical idea of cash-flow rebalancing, where contributions are used to reduce drift before selling anything. [web:623][web:568]

### 6. Drift threshold
The app supports threshold-based rebalancing. Instead of reacting to every small deviation, it can label holdings as:
- `Within Band`
- `Rebalance Needed`

Threshold-based rebalancing uses tolerance bands such as ±5 percentage points and is a common practical approach to avoid overtrading. [web:559][web:568]

### 7. CSV export
You can download:
- the current input portfolio table
- the generated rebalance plan

## How it works

The app compares each asset’s current allocation with its target allocation.

### Key formulas

#### Current portfolio value
```text
Total Current Value = sum(current_value)
```

#### Current weight
```text
Current Weight = current_value / total_current_value
```

#### Target value
```text
Target Value = adjusted_total_value × target_weight
```

#### Drift
```text
Drift = current_weight - target_weight
```

#### Trade amount
```text
Trade = target_value - current_value
```

Interpretation:
- Positive trade = buy
- Negative trade = sell

## Modes

### Full Rebalance
Use this when you want to fully align the portfolio with the target allocation.

Behavior:
- may suggest both buys and sells
- useful when you want exact target weights

### New Cash Only
Use this when you want to invest fresh money without selling existing holdings.

Behavior:
- only underweight assets receive cash
- no sell orders are generated
- good for beginner investors still building positions

This mode is based on the idea of rebalancing with new cash flows, which is often used to reduce unnecessary trading. [web:623][web:633]

## Input methods

### Editable Table
Best for quick personal use.

You can:
- edit asset names
- edit current values
- edit target weights
- add rows
- delete rows

### Upload CSV
Best if you want repeatable saved inputs.

Required columns:
- `asset`
- `current_value`
- `target_weight`

### Preset Portfolio
Best for demo/testing or users who do not want to define target weights from scratch.

## Example workflow

1. Open the app.
2. Choose an input method:
   - Editable Table
   - Upload CSV
   - Preset Portfolio
3. Enter or load your portfolio.
4. Choose a mode:
   - Full Rebalance
   - New Cash Only
5. Enter a new cash amount.
6. Set a drift threshold, such as 5%.
7. Review:
   - KPI cards
   - current vs target allocation charts
   - drift chart
   - trade suggestions
8. Download the rebalance plan CSV if needed.

## Installation

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd <your-repo-folder>
```

### 2. Create and activate a virtual environment
#### Windows PowerShell
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

#### macOS / Linux
```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

## Run the app

```bash
streamlit run app.py
```

If needed, you can also run it as:

```bash
python -m streamlit run app.py
```

Running a Streamlit script this way starts a local server and opens the app in your browser. [web:653][web:654][web:656]

## Project structure

```text
rebalance-calculator/
├─ app.py
├─ requirements.txt
├─ README.md
├─ sample_portfolio.csv
└─ src/
   ├─ rebalance.py
   └─ charts.py
```

## Notes

- Target weights must sum to 100.
- Current values must be non-negative.
- In `New Cash Only` mode, the app does not sell assets.
- In threshold mode, assets inside the tolerance band are labeled `Within Band`.

## Good use cases

This project is useful for:
- beginner investors building an ETF portfolio
- investors contributing money regularly
- simple target-allocation planning
- learning how rebalancing works

## Limitations

This is an educational tool, not a brokerage or tax engine.

It does not currently include:
- transaction fees
- taxes
- fractional share rules
- automatic price fetching
- brokerage integration

## Future ideas

Possible future improvements:
- preset explanations for each risk profile
- recurring monthly contribution simulator
- automatic market price integration
- improved cash-only allocation logic
- optimizer integration
- backtesting rebalance rules

## Disclaimer

This app is for education and personal planning only. It does not provide investment advice.
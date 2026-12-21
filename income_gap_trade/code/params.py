"""Parameters (NOT data). Every number here is a labelled placeholder or a frozen-spec constant."""

# --- frozen-spec constants -------------------------------------------------
HORIZON_TRADING_DAYS = 20          # exit = close of 20th trading day after entry day (spec 4)
MIN_TRAIN_MONTHS = 24              # distinct survey release months required in training (spec 7)
HURDLE_MULT = 1.5                  # stressed hurdle = 1.5 x expected round-trip cost (spec 8)
SEAL_FRAC = 0.30                   # final 30% of survey months sealed (spec 11)
STUDY_ID = "income-gap-dev-1"      # spec 12
APPROVER = "shaque32"              # spec 12

# --- PLACEHOLDER PARAMETERS, NOT DATA ---------------------------------------
# Expected round-trip cost as a fraction of notional, keyed by size bin.
# These values are illustrative placeholders chosen only so the code runs; they are not estimates.
COST_TABLE_ROUND_TRIP = {"small": 0.0060, "mid": 0.0030, "large": 0.0015}
DEFAULT_SIZE_BIN = "mid"           # used when events.csv has no size_bin column / value

# Ledger defaults (spec 9). max_position, min_notional, cash_rate are placeholders.
LEDGER_DEFAULTS = dict(
    initial_cash=3500.0,
    annual_budget=250.0,            # per strategy per calendar year
    combined_annual_budget=500.0,   # B + C combined per calendar year
    max_position=100.0,             # PLACEHOLDER per-position notional cap
    min_notional=1.0,               # PLACEHOLDER smallest order
    fractional=True,
    settle_lag=2,                   # T+2 trading days
    cash_rate_annual=0.0,           # optional cash interest (PLACEHOLDER 0)
    missed_fill_prob=0.0,           # PLACEHOLDER
    seed=0,
)

# Cash return over the 20-day holding window used to turn raw returns into excess returns.
CASH_RETURN_OVER_HORIZON = 0.0     # PLACEHOLDER (optional input in real use)

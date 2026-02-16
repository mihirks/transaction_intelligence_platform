import pandas as pd
import numpy as np
import gc

# ================= CONFIG =================
INPUT_FILE  = "transactions_sorted.csv"
OUTPUT_FILE = "fraud_features.csv"
CHUNK_ACCOUNTS = 50000

FINAL_COLUMNS = [
    "device_new",
    "amount_ratio_30d",
    "txns_1min",
    "txns_5min",
    "failed_txns_10min",
    "device_attack_score",
    "account_age_days",
    "user_daily_txn_count",
    "label"
]

# =============== LOAD DATA ===============
print("📥 Loading data...")

df = pd.read_csv(
    INPUT_FILE,
    usecols=[
        "timestamp","account_id","user_id",
        "device_id","amount","is_failed","label"
    ],
    parse_dates=["timestamp"]
)

for c in ["account_id","user_id","device_id"]:
    df[c] = df[c].astype("category")

df["is_failed"] = df["is_failed"].astype("int8")
df["label"]     = df["label"].astype("int8")

df = df.sort_values(["account_id","timestamp"], kind="mergesort")

pd.DataFrame(columns=FINAL_COLUMNS).to_csv(OUTPUT_FILE, index=False)

acct_ids = df["account_id"].cat.categories
total = len(acct_ids)

print(f"🚀 Processing {total} accounts")

# =============== PROCESS ==================
for i in range(0, total, CHUNK_ACCOUNTS):
    chunk_ids = acct_ids[i:i + CHUNK_ACCOUNTS]
    d = df[df["account_id"].isin(chunk_ids)].copy()

    d["date"] = d["timestamp"].dt.date
    g = d.groupby("account_id", group_keys=False, observed=False)

    # ---- identify sparse accounts (1 txn) ----
    txn_counts = g["timestamp"].transform("count")
    multi = txn_counts > 1

    # init defaults
    d["txns_1min"] = 0
    d["txns_5min"] = 0
    d["failed_txns_10min"] = 0
    d["device_attack_score"] = 0

    # ---- rolling only on multi-txn accounts ----
    d.loc[multi, "txns_1min"] = (
        d[multi]
        .groupby("account_id", group_keys=False)
        .rolling("1min", on="timestamp")["timestamp"]
        .count()
        .groupby(level=0).shift(1)
        .fillna(0)
        .astype("int16")
        .values
    )

    d.loc[multi, "txns_5min"] = (
        d[multi]
        .groupby("account_id", group_keys=False)
        .rolling("5min", on="timestamp")["timestamp"]
        .count()
        .groupby(level=0).shift(1)
        .fillna(0)
        .astype("int16")
        .values
    )

    d.loc[multi, "failed_txns_10min"] = (
        d[multi]
        .groupby("account_id", group_keys=False)
        .rolling("10min", on="timestamp")["is_failed"]
        .sum()
        .groupby(level=0).shift(1)
        .fillna(0)
        .astype("int16")
        .values
    )

    # ---- user daily ----
    d["user_daily_txn_count"] = (
        d.groupby(["user_id","date"], observed=False)
         .cumcount()
         .astype("int16")
    )

    # ---- account age ----
    first_seen = g["timestamp"].transform("min")
    d["account_age_days"] = (
        (d["timestamp"] - first_seen)
        .dt.days.clip(lower=0)
        .astype("int32")
    )

    # ---- device new ----
    dev_first = d.groupby("device_id", observed=False)["timestamp"].transform("min")
    d["device_new"] = (d["timestamp"] == dev_first).astype("int8")

    # ---- amount ratio ----
    avg_30d = (
        g.rolling("30D", on="timestamp")["amount"]
         .mean()
         .groupby(level=0).shift(1)
    )

    d["amount_ratio_30d"] = (
        d["amount"] / avg_30d.replace(0, np.nan)
    ).fillna(1.0).astype("float32")

    # ---- device attack score ----
    dev_g = d.groupby("device_id", group_keys=False, observed=False)
    dev_cnt = dev_g["timestamp"].transform("count")
    dev_multi = dev_cnt > 1

    d.loc[dev_multi, "device_attack_score"] = (
        d[dev_multi]
        .groupby("device_id", group_keys=False)
        .rolling("10min", on="timestamp")["timestamp"]
        .count()
        .groupby(level=0).shift(1)
        .fillna(0)
        .astype("int16")
        .values
    )

    # ---- label engineering ----
    d["orig_fraud"] = d["label"]

    future = (
        g.rolling("30min", on="timestamp")["orig_fraud"]
         .max()
         .groupby(level=0).shift(-1)
         .fillna(0)
    )

    d["label"] = future.astype("int8")

    d["cum"] = g["orig_fraud"].cumsum()
    d = d[d["cum"] <= 1]

    d[FINAL_COLUMNS].to_csv(
        OUTPUT_FILE,
        mode="a",
        index=False,
        header=False
    )

    print(f"✅ Accounts processed: {i} → {min(i + CHUNK_ACCOUNTS, total)}")

    del d
    gc.collect()

print("🎯 DONE. Features saved to:", OUTPUT_FILE)

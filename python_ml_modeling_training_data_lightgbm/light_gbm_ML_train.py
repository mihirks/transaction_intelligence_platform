import pandas as pd
import lightgbm as lgb
import joblib
import gc
import json

from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score

# =========================
# CONFIG
# =========================
TRAIN_PATH = "features.csv"
TEST_PATH  = "features_test.csv"
TARGET_COL = "label"

MODEL_PATH   = "fraud_lgbm.txt"
FEATURE_PATH = "feature_order.pkl"
PRED_PATH    = "test_predictions.csv"
METRIC_PATH  = "metrics.json"

FEATURES = [
    "device_new",
    "amount_ratio_30d",
    "txns_1min",
    "txns_5min",
    "failed_txns_10min",
    "device_attack_score",
    "account_age_days",
    "user_daily_txn_count"
]

DTYPES = {
    "device_new": "int8",
    "amount_ratio_30d": "float32",
    "txns_1min": "int16",
    "txns_5min": "int16",
    "failed_txns_10min": "int16",
    "device_attack_score": "float32",
    "account_age_days": "int32",
    "user_daily_txn_count": "int16",
    "label": "int8"
}

# =========================
# LOAD TRAIN DATA
# =========================
print("📥 Loading training data...")

train_df = pd.read_csv(
    TRAIN_PATH,
    usecols=FEATURES + [TARGET_COL],
    dtype=DTYPES
)

X = train_df[FEATURES]
y = train_df[TARGET_COL]

del train_df
gc.collect()

# =========================
# TRAIN / VALIDATION SPLIT
# =========================
X_train, X_val, y_train, y_val = train_test_split(
    X,
    y,
    test_size=0.1,           # 10% validation
    random_state=42,
    stratify=y               # critical for fraud
)

del X, y
gc.collect()

# =========================
# LIGHTGBM DATASETS
# =========================
train_data = lgb.Dataset(X_train, label=y_train)
val_data   = lgb.Dataset(X_val, label=y_val)

# =========================
# PARAMS (fraud-optimized)
# =========================
params = {
    "objective": "binary",
    "metric": "auc",
    "boosting_type": "gbdt",

    "learning_rate": 0.05,
    "num_leaves": 64,
    "min_data_in_leaf": 200,

    "feature_fraction": 0.8,
    "bagging_fraction": 0.8,
    "bagging_freq": 5,

    "lambda_l1": 0.1,
    "lambda_l2": 0.1,

    "is_unbalance": True,
    "verbosity": -1
}

# =========================
# TRAIN
# =========================
print("🚀 Training LightGBM...")

model = lgb.train(
    params,
    train_data,
    num_boost_round=400,
    valid_sets=[train_data, val_data],
    valid_names=["train", "val"],
    callbacks=[lgb.log_evaluation(period=10)]
)

# =========================
# VALIDATION ROC-AUC
# =========================
print("📊 Calculating validation ROC-AUC...")

val_pred = model.predict(X_val)
val_auc = roc_auc_score(y_val, val_pred)

print(f"✅ Validation ROC-AUC: {val_auc:.6f}")

# =========================
# SAVE METRICS
# =========================
metrics = {
    "model": "fraud_lgbm",
    "validation_roc_auc": round(val_auc, 6),
    "num_features": len(FEATURES),
    "num_boost_round": 400
}

with open(METRIC_PATH, "w") as f:
    json.dump(metrics, f, indent=4)

# =========================
# SAVE MODEL & FEATURES
# =========================
model.save_model(MODEL_PATH)
joblib.dump(FEATURES, FEATURE_PATH)

print("💾 Model, features, and metrics saved")
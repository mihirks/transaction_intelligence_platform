import pandas as pd
import lightgbm as lgb
import joblib
import gc
import json
from sklearn.model_selection import train_test_split, StratifiedKFold, GroupKFold
from sklearn.metrics import roc_auc_score, precision_recall_curve, auc

# =========================
# CONFIG
# =========================
TRAIN_PATH = "features_memory_safe.csv"
# TEST_PATH  = "features_test.csv"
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
    "device_accounts_score",
    "device_txns_score",
    "account_age_days",
    "user_daily_txn_count"
]

DTYPES = {
    "device_new": "int8",
    "amount_ratio_30d": "float32",
    "txns_1min": "int16",
    "txns_5min": "int16",
    "failed_txns_10min": "int16",
    "device_accounts_score": "float32",
    "device_txns_score": "float32",
    "account_age_days": "int32",
    "user_daily_txn_count": "int16",
    "label": "int8"
}

# =========================
# LOAD TRAIN DATA
# =========================
print("📥 Loading training data...")

train_df = pd.read_csv(TRAIN_PATH, usecols=FEATURES + [TARGET_COL], dtype=DTYPES)
X = train_df[FEATURES]
y = train_df[TARGET_COL]
del train_df
gc.collect()

# =========================
# STRATIFIED SPLIT (no leakage)
# =========================
# Use stratify + optionally group by account_id or device_id if available
X_train, X_val, y_train, y_val = train_test_split(
    X, y,
    test_size=0.2,
    stratify=y,
    random_state=42
)
del X, y
gc.collect()

# =========================
# LIGHTGBM DATASETS
# =========================
train_data = lgb.Dataset(X_train, label=y_train)
val_data   = lgb.Dataset(X_val, label=y_val)

# =========================
# MODEL PARAMETERS
# =========================
params = {
    "objective": "binary",
    "metric": "auc",
    "boosting_type": "gbdt",
    "learning_rate": 0.03,       # keep low to reduce overfitting
    "num_leaves": 32,            # reduce complexity
    "min_data_in_leaf": 600,     # higher to prevent overfitting on rare frauds
    "feature_fraction": 0.6,     # random feature subsampling
    "bagging_fraction": 0.6,     # random row subsampling
    "bagging_freq": 5,
    "lambda_l1": 0.1,
    "lambda_l2": 0.1,
    "is_unbalance": True,        # handle imbalance
    "verbosity": -1,
    "max_depth": 5,              # shallower tree
    "min_child_weight": 5        # prevents tiny splits
}


# params = {
#     "objective": "binary",
#     "metric": "auc",
#     "boosting_type": "gbdt",
#     "learning_rate": 0.05,
#     "num_leaves": 128,            # larger for more complexity
#     "min_data_in_leaf": 100,      # smaller for rare fraud events
#     "feature_fraction": 0.8,
#     "bagging_fraction": 0.8,
#     "bagging_freq": 5,
#     "lambda_l1": 0.1,
#     "lambda_l2": 0.1,
#     "is_unbalance": True,         # handles class imbalance
#     "verbosity": -1,
#     "max_depth": 8,
#     "min_child_weight": 1
# }

# =========================
# TRAIN
# =========================
print("🚀 Training LightGBM...")

model = lgb.train(
    params,
    train_data,
    num_boost_round=200,
    valid_sets=[train_data, val_data],
    valid_names=["train", "val"],
    # early_stopping_rounds=50,      # stop if val AUC not improving
    callbacks=[lgb.log_evaluation(period=10)]
)

# =========================
# VALIDATION METRICS
# =========================
val_pred = model.predict(X_val)
val_auc = roc_auc_score(y_val, val_pred)

# Also PR-AUC for fraud
precision, recall, _ = precision_recall_curve(y_val, val_pred)
pr_auc = auc(recall, precision)

print(f"✅ Validation ROC-AUC: {val_auc:.6f}")
print(f"✅ Validation PR-AUC: {pr_auc:.6f}")

# =========================
# SAVE METRICS
# =========================
metrics = {
    "model": "fraud_lgbm",
    "validation_roc_auc": round(val_auc, 6),
    "validation_pr_auc": round(pr_auc, 6),
    "num_features": len(FEATURES),
    "num_boost_round": model.best_iteration
}

with open(METRIC_PATH, "w") as f:
    json.dump(metrics, f, indent=4)

# =========================
# SAVE MODEL & FEATURES
# =========================
model.save_model(MODEL_PATH)
joblib.dump(FEATURES, FEATURE_PATH)

print("💾 Model, features, and metrics saved")

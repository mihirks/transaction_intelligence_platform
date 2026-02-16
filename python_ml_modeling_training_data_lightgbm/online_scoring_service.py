import math
import numpy as np
import lightgbm as lgb
from fastapi import FastAPI
from pydantic import BaseModel

# ================= APP =================
app = FastAPI(title="Real-Time Fraud Decision Engine")

# ================= MODEL =================
model = lgb.Booster(model_file="fraud_lgbm.txt")

# ================= INPUT SCHEMA (RAW VALUES) =================
class Transaction(BaseModel):
    device_new: int
    amount_ratio_30d: float
    txns_1min: int
    txns_5min: int
    failed_txns_10min: int
    device_accounts_score: float     # RAW count
    device_txns_score: float         # RAW count
    account_age_days: int
    user_daily_txn_count: int

# ================= RULE ENGINE (RAW VALUES ONLY) =================
def rule_engine(txn: Transaction):
    reasons = []

    if txn.txns_1min >= 50:
        return "BLOCK", "High txns_1min"
    if txn.txns_1min >= 10:
        reasons.append("Elevated txns_1min")

    if txn.txns_5min >= 150:
        return "BLOCK", "High txns_5min"
    if txn.txns_5min >= 60:
        reasons.append("Elevated txns_5min")

    if txn.failed_txns_10min >= 40:
        return "BLOCK", "High failed_txns_10min"
    if txn.failed_txns_10min >= 15:
        reasons.append("Multiple failed transactions")

    if reasons:
        return "2FA", ", ".join(reasons)

    return "ALLOW", None

# ================= FEATURE ENGINEERING (MATCH TRAINING) =================
def build_ml_features(txn: Transaction):
    device_accounts_score = round(math.log1p(min(txn.device_accounts_score, 100)), 4)
    device_txns_score    = round(math.log1p(min(txn.device_txns_score, 1000)), 4)

    return np.array([[
        txn.device_new,
        txn.amount_ratio_30d,
        txn.txns_1min,
        txn.txns_5min,
        txn.failed_txns_10min,
        device_accounts_score,
        device_txns_score,
        txn.account_age_days,
        txn.user_daily_txn_count
    ]])

# ================= FINAL DECISION =================
def final_decision(txn: Transaction):
    # ---- RULES FIRST ----
    rule_decision, rule_reason = rule_engine(txn)

    if rule_decision == "BLOCK":
        return {
            "decision": "BLOCK",
            "reason": rule_reason,
            "source": "RULE"
        }

    # ---- ML SCORE ----
    features = build_ml_features(txn)
    score = float(model.predict(features)[0])

    if score >= 0.8:
        return {
            "decision": "BLOCK",
            "risk_score": round(score, 4),
            "source": "ML"
        }

    if score >= 0.50 or rule_decision == "2FA":
        response = {
            "decision": "2FA",
            "risk_score": round(score, 4),
            "source": "RULE+ML"
        }
        if rule_reason:
            response["reason"] = rule_reason
        return response


    return {
        "decision": "ALLOW",
        "risk_score": round(score, 4),
        "source": "ML"
    }

# ================= API =================
@app.post("/predict")
def predict(txn: Transaction):
    return final_decision(txn)

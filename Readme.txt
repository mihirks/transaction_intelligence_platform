# 🚀 Real-Time Fraud Detection Platform

A high-throughput, low-latency fraud detection system processing 50K+ transactions per minute using a hybrid Rule Engine + LightGBM ML model, backed by Kafka streaming and Redis real-time feature engineering 

* Spring Boot (Java)
* Kafka (Event Streaming)
* Redis (Feature Store)
* Python (FastAPI + LightGBM)
* React (Frontend Dashboard)
* Postgres

---

# 📊 Dataset & Training

### Dataset Statistics

* Total Rows: 26,677,308
* Fraud Rows: 341,379
* Fraud %: 1.28%
* Realistic class imbalance (similar to production fintech systems)

The dataset was synthetically generated with:

* Device sharing patterns
* Brute-force attack bursts
* Sudden transaction spikes
* Mule-account behaviour
* Velocity anomalies
* Failed transaction

---

# 🧠 Machine Learning Model

### Model

* LightGBM Gradient Boosting
* Optimized for imbalanced classification
* Log transformation on high-cardinality device features
* Threshold tuning for false positive reduction

---

## 🔍 Feature Importance

| Feature               | Importance |
| --------------------- | ---------- |
| device_txns_score     | 4.10e+08   |
| amount_ratio_30d      | 1.32e+08   |
| user_daily_txn_count  | 1.83e+07   |
| device_new            | 1.55e+07   |
| txns_1min             | 8.21e+06   |
| device_accounts_score | 7.66e+06   |
| txns_5min             | 3.89e+06   |
| failed_txns_10min     | 1.55e+06   |
| account_age_days      | 1.14e+04   |

### Insight:

Device behaviour dominates fraud prediction — exactly what real-world systems observe.

---

# ⚙️ Hybrid Fraud Engine

This system uses two-layer fraud detection:

---

## 🛑 Layer 1 — Rule-Based Engine (Fast Hard Blocks)

Immediate blocking without ML if:

* txns_1min ≥ 50
* txns_5min ≥ 150
* failed_txns_10min ≥ 40

Medium anomalies trigger 2FA challenge.

Rules handle:

* Bot attacks
* Brute force testing
* Burst fraud

---

## 🤖 Layer 2 — ML Scoring (LightGBM)

If not blocked by rules:

1. Redis-built features are passed to ML
2. Score is generated
3. Decision thresholds:

| Score     | Decision |
| --------- | -------- |
| ≥ 0.80    | BLOCK    |
| 0.50–0.79 | 2FA      |
| < 0.50    | ALLOW    |

This hybrid approach:

* Reduces false positives (~42%)
* Maintains high detection coverage
* Ensures deterministic hard stops

---

# 🧮 Real-Time Feature Engineering (Redis)

Redis acts as a stateful feature store.

## Maintained Counters

| Feature               | Meaning                       |
| --------------------- | ----------------------------- |
| device_new            | First-time device             |
| amount_ratio_30d      | Sudden spike detection        |
| txns_1min / txns_5min | Velocity                      |
| failed_txns_10min     | Brute-force detection         |
| device_accounts_score | Device shared across accounts |
| device_txns_score     | Device activity intensity     |
| account_age_days      | Trust factor                  |
| user_daily_txn_count  | Daily abuse indicator         |

---

## Redis Design

* Sliding window counters via TTL
* Set-based device registry
* Account-device mapping
* Log1p transformation for memory safety
* Pipelining for high throughput

All features are built in O(1) per transaction.

---

# 🏗 System Architecture

```
                ┌─────────────┐
                │   React UI  │
                └──────┬──────┘
                       ↓
                POST /api/txn
                       ↓
         ┌───────────────────────────┐
         │  Spring Boot (Fraud API)  │
         └────────────┬──────────────┘
                      ↓
         FraudService.processTransaction()
                      ↓
        ┌────────────────────────────┐
        │ Redis Feature Engineering  │
        └────────────────────────────┘
                      ↓
        ┌────────────────────────────┐
        │ Python ML (LightGBM API)   │
        └────────────────────────────┘
                      ↓
              FraudResponseDTO
                      ↓
              Kafka Event Publish
                      ↓
               Postgres Storage
                      ↓
               React Response
```

---

# 📦 Tech Stack

| Layer          | Technology        |
| -------------- | ----------------- |
| Data Streaming | Kafka             |
| Backend        | Spring Boot       |
| ML             | Python + LightGBM |
| Feature Store  | Redis             |
| DB             | Postgres          |
| API            | REST              |
| Frontend       | React             |


---

# 🔄 End-to-End Flow

React
   ↓
POST /api/txn
   ↓
FraudService.processTransaction()
   ↓
Redis Feature Engineering
   ↓
Rule Engine Evaluation
   ↓
ML Scoring (LightGBM)
   ↓
Decision JSON Response
   ↓
Kafka Event Published
   ↓
React Displays Result
---

# 🚀 Performance

* 50K+ transactions per minute
* Sub-100ms decision latency
* O(1) feature computation
* Async Kafka event publishing
* Stateless ML inference service


# 📈 Key Achievements

✔ Designed high-throughput event pipeline
✔ Built hybrid Rule + ML fraud engine
✔ Implemented stateful device profiling
✔ Realistic fraud simulation at scale (26M+ rows)


#🐳 Run with Docker

## Prerequisites
- Docker
- Docker Compose

## Start All Services

bash:
docker-compose up --build
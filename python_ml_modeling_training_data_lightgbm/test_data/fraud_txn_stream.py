# fraud_txn_stream.py
import random, datetime
import numpy as np
# from account_gen import accounts_data, user_data
from data_loader import users, accounts, devices
from fraud_devices import generate_fraud_devices

# accounts = accounts_data()
# users = user_data()

fraud_devices = generate_fraud_devices(100)
START_DATE = datetime.datetime(2026,2,10)
random.seed(202)
np.random.seed(202)

def fraud_txn_stream():
    for device in fraud_devices:
        # one fraud device attacks 30–200 accounts
        victims = random.sample(list(accounts.keys()), random.randint(10,150))
        base_time = START_DATE + datetime.timedelta(days=random.randint(5,25))
        for acct in victims:
            a = accounts[acct]
            user = users[a["user_id"]]

            base = a["avg_amount"]
            # spread attack within 5–15 minutes
            t1 = base_time + datetime.timedelta(seconds=random.randint(0,60))
            t2 = t1 + datetime.timedelta(seconds=random.randint(10,120))
            t3 = t2 + datetime.timedelta(seconds=random.randint(30,180))

            # ---- 3 phase attack ----
            # 1️⃣ test txn
            yield {
                "ts": t1.strftime("%Y-%m-%d %H:%M:%S"),
                "account_id": acct,
                "user_id": a["user_id"],
                "device_id": device,
                "amount": round(random.uniform(10,100),2),
                "is_failed": random.random() < 0.15 ,
                "label": 1
            }

            # 2️⃣ medium drain
            yield {
                "ts": t2.strftime("%Y-%m-%d %H:%M:%S"),
                "account_id": acct,
                "user_id": a["user_id"],
                "device_id": device,
                "amount": round(base * random.uniform(0.3,0.8),2),
                "is_failed": random.random() < 0.15,
                "label": 1
            }

            # 3️⃣ large drain
            yield {
                "ts": t3.strftime("%Y-%m-%d %H:%M:%S"),
                "account_id": acct,
                "user_id": a["user_id"],
                "device_id": device,
                "amount": round(base * random.uniform(1.3,3.5),2),
                "is_failed": random.random() < 0.15,
                "label": 1
            }

# count = 0
# for tx in fraud_txn_stream():
#     count+=1
#     print(tx)
# print(count)

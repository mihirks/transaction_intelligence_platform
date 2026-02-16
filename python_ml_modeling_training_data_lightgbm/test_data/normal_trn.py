import datetime
# import account_gen
import numpy as np
from data_loader import users, accounts, devices
import random, uuid

# accounts=  accounts_data()
# users=user_data()
# device


START_DATE = datetime.datetime(2026,2,10)
DAYS = 30
random.seed(99)
np.random.seed(99)

normal_txns = []
def normal_txn_stream(accounts, users):
    # print("hi")
    for acct, a in accounts.items():
        user = users[a["user_id"]]

        if user["income_band"] == "retail":
            txns_per_day = random.randint(2,6)
            hours = (9,22)
            active_prob = 0.4
        elif user["income_band"] == "salary":
            txns_per_day = random.randint(3,10)
            hours = (8,23)
            active_prob = 0.6
        else:
            txns_per_day = random.randint(10,40)
            hours = (0,23)
            active_prob = 0.9

        for day in range(DAYS):
            active_prob *= random.uniform(0.95, 1.05)
            active_prob = min(1.0, max(0.0, active_prob))
            if random.random() > active_prob:
                continue

            base_date = START_DATE + datetime.timedelta(days=day)

            for _ in range(txns_per_day):
                h = random.randint(hours[0], hours[1])
                m = random.randint(0,59)
                ts = base_date.replace(hour=h, minute=m, second=random.randint(0,59))

                yield {
                    "ts": ts.strftime("%Y-%m-%d %H:%M:%S"),
                    "account_id": acct,
                    "user_id": a["user_id"],
                    "device_id": random.choice(user["devices"]),
                    "amount": float(np.random.lognormal(np.log(a["avg_amount"]*1.05), 0.75)),
                    "is_failed": random.random() < 0.06,
                    "label": 0
                }


txn_stream =normal_txn_stream(accounts, users)

# count = 0
# for tx in normal_txn_stream(accounts, users):
#     count+=1
#     # print(tx)
# print(count)

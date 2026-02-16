import csv
import redis
import math
from data_loader import accounts

r = redis.Redis(decode_responses=True)

IN_FILE = "transactions_test_sorted.csv"
OUT_FILE = "features_test.csv"

r.flushall()   # fresh feature store

pipe = r.pipeline()

def f(x, d=1):
    return float(x) if x else d

with open(IN_FILE) as fin, open(OUT_FILE,"w",newline="") as fout:
    reader = csv.DictReader(fin)
    writer = csv.writer(fout)

    writer.writerow([
        "device_new",
        "amount_ratio_30d",
        "txns_1min",
        "txns_5min",
        "failed_txns_10min",
        "device_attack_score",
        "account_age_days",
        "user_daily_txn_count",
        "label"
    ])

    total = 0

    for row in reader:
        total += 1
        if total % 1_000_000 == 0:
            print("Processed", total)

        acct = row["account_id"]
        device = row["device_id"]
        amount = float(row["amount"])
        is_failed = row["is_failed"] == "True"
        label = int(row["label"])
        user = accounts[acct]["user_id"]

        # Compact keys
        kD = f"a:{acct}:d"
        kS = f"a:{acct}:s30"
        kC = f"a:{acct}:c30"
        k1 = f"a:{acct}:1m"
        k5 = f"a:{acct}:5m"
        kF = f"a:{acct}:f10"
        kDA = f"d:{device}:a"
        kDT = f"d:{device}:t"
        kUD = f"u:{user}:d"

        # -------- PIPELINE --------
        pipe.sismember(kD, device)
        pipe.sadd(kD, device)

        pipe.get(kS)
        pipe.get(kC)

        pipe.incrbyfloat(kS, amount)
        pipe.incr(kC)
        
        pipe.expire(kS, 30*86400)
        pipe.expire(kC, 30*86400)

        pipe.incr(k1); pipe.ttl(k1)
        pipe.incr(k5); pipe.ttl(k5)

        if is_failed:
            pipe.incr(kF); pipe.ttl(kF)
        else:
            pipe.get(kF)

        pipe.sadd(kDA, acct)
        pipe.scard(kDA)
        pipe.incr(kDT); pipe.ttl(kDT)

        pipe.incr(kUD); pipe.ttl(kUD)
        pipe.get(kUD)

        res = pipe.execute()

        # -------- UNPACK --------
        i = 0
        device_seen = res[i]; i+=1
        i+=1
        sum30 = f(res[i]); i+=1
        cnt30 = f(res[i]); i+=1
        i+=4
        tx1 = res[i]; ttl1 = res[i+1]; i+=2
        tx5 = res[i]; ttl5= res[i+1]; i+=2
        if is_failed:
            fail10  = res[i]; ttlF = res[i+1]; i+=2
        else:
            fail10 = res[i] or 0; i+=1
            ttlF = None
        i+=1 
        dev_accts = res[i]; i+=1
        dev_txns = res[i]; ttlDT = res[i+1];i+=2
        daily = int(res[i]);ttlUD = res[i+1]

        tx1 = int(tx1)
        tx5 = int(tx5)
        fail10 = int(fail10)
        dev_accts = int(dev_accts)
        dev_txns = int(dev_txns)
        avg30 = sum30 / cnt30
        # amount_ratio = amount / avg30 if avg30>0 else 1

        if cnt30 < 3:
            amount_ratio = 1.0
        else:
            amount_ratio = min(amount / avg30, 20.0)

        if ttl1 == -1:   r.expire(k1, 60)
        if ttl5 == -1:   r.expire(k5, 300)
        if ttlF == -1 and is_failed:  r.expire(kF, 600)
        if ttlDT == -1:  r.expire(kDT, 600)
        if ttlUD == -1:  r.expire(kUD, 86400)


        writer.writerow([
            0 if device_seen else 1,
            round(amount_ratio,2),
            tx1,
            tx5,
            fail10,
            round(math.log1p(dev_accts * dev_txns), 4),
            accounts[acct]["account_age"],
            daily,
            label
        ])

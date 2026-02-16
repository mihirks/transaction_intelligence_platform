import csv
from normal_trn import normal_txn_stream
from fraud_txn_stream import fraud_txn_stream
from data_loader import users, accounts

OUT_FILE = "transactions_test.csv"

with open(OUT_FILE, "w", newline="") as f:
    writer = csv.writer(f)

    writer.writerow([
        "timestamp",
        "account_id",
        "user_id",
        "device_id",
        "amount",
        "is_failed",
        "label"
    ])

    total = 0

    print("Writing normal transactions...")
    for tx in normal_txn_stream(accounts, users):
        writer.writerow([
            tx["ts"],
            tx["account_id"],
            tx["user_id"],
            tx["device_id"],
            round(tx["amount"],2),
            tx["is_failed"],
            tx["label"]
        ])
        total += 1

        if total % 1_000_000 == 0:
            print("Written", total)

    print("Writing fraud transactions...")
    for tx in fraud_txn_stream():
        writer.writerow([
            tx["ts"],
            tx["account_id"],
            accounts[tx["account_id"]]["user_id"],
            tx["device_id"],
            round(tx["amount"],2),
            False,
            1
        ])
        total += 1

        if total % 1_000_000 == 0:
            print("Written", total)

print("Final rows:", total)
print("CSV ready → transactions_test.csv")

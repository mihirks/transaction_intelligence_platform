import csv

fraud = 0
total = 0

with open("features_memory_safe.csv") as f:
    reader = csv.DictReader(f)
    for row in reader:
        total += 1
        if row["label"] == "1":
            # print(row)
            fraud += 1
        # if fraud==50:
        #     break 

print("Total rows:", total)
print("Fraud rows:", fraud)
print("Fraud %:", fraud * 100 / total)
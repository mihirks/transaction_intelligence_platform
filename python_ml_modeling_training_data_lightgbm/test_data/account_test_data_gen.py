import random, uuid, json

NUM_USERS = 10000

users = {}
accounts = {}
devices = {}

account_counter = 0

def generate_device_id():
    types = ["mob","web"]
    os_map = {
        "mob": ["android","ios"],
        "web": ["win10","mac","linux"]
    }
    models = ["samsung","pixel","iphone","oneplus","dell","hp","macbook"]

    t = random.choice(types)
    os = random.choice(os_map[t])
    model = random.choice(models)
    fp = uuid.uuid4().hex[:8]
    return f"{t}-{os}-{model}-{fp}"

# --- generate world ---
for i in range(NUM_USERS):
    user_id = f"USR{i}"

    income_band = random.choices(["retail","salary","hni"], [0.6,0.3,0.1])[0]

    if income_band == "retail":
        avg = random.randint(5_000, 25_000)
    elif income_band == "salary":
        avg = random.randint(30_000, 200_000)
    else:
        avg = random.randint(300_000, 2_000_000)

    users[user_id] = {
        "income_band": income_band,
        "avg_amount": avg,
        "devices": []
    }

    for _ in range(random.randint(2,3)):
        d = generate_device_id()
        users[user_id]["devices"].append(d)
        devices[d] = {"user_id": user_id}

    for _ in range(random.randint(1,3)):
        acct = f"ACCT{account_counter}"
        account_counter += 1
        accounts[acct] = {
            "user_id": user_id,
            "avg_amount": avg,
            "account_age": random.randint(1,2000)
        }

# ---- save to disk ----
json.dump(users, open("users_test_data.json","w"))
json.dump(accounts, open("accounts_test_data.json","w"))
json.dump(devices, open("devices_test_data.json","w"))

print("World created")
print("Users:", len(users))
print("Accounts:", len(accounts))
print("Devices:", len(devices))

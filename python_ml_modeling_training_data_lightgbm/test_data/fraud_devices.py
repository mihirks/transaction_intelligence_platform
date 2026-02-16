# fraud_devices.py
import random, uuid
from data_loader import users, accounts, devices


fraud_devices = {}

def generate_fraud_devices(n=500):
    for _ in range(n):
        os = random.choice(["android","ios","win10","mac"])
        model = random.choice(["samsung","iphone","pixel","dell","hp","macbook"])
        fp = uuid.uuid4().hex[:8]
        d = f"mob-{os}-{model}-{fp}"

        fraud_devices[d] = {"compromised": True}
        devices[d] = {"user_id": None}   # unknown owner

    return fraud_devices

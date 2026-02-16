import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
users = json.load(open(BASE_DIR /"users_test_data.json"))
accounts = json.load(open(BASE_DIR /"./accounts_test_data.json"))
devices = json.load(open(BASE_DIR /"./devices_test_data.json"))

def user_data():
    return users

def accounts_data():
    return accounts

def devices_data():
    return devices

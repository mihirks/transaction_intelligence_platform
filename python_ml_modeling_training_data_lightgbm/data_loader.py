import json

users = json.load(open("users.json"))
accounts = json.load(open("accounts.json"))
devices = json.load(open("devices.json"))

def user_data():
    return users

def accounts_data():
    return accounts

def devices_data():
    return devices

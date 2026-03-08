import json

def load_accounts():
    with open("json_data/accounts.json", "r") as file:
        return json.load(file)["accounts"]

def lookup_account(query):
    accounts = load_accounts()
    for account in accounts:
        if account["name"].lower() in query.lower():
            return account
    return None

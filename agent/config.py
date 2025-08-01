import json

def load_appsettings(path="appsetting.json"):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

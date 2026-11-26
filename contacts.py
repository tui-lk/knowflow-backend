import json
from pathlib import Path

def save_contacts(path,contacts):
    filename=Path(path)
    with open(filename,"w",encoding="utf-8")as f:
        json.dump(contacts,f,ensure_ascii=False,indent=2)

def load_contacts(path):
    if not Path(path).exists():
        return []
    filename=Path(path)
    with open(filename,"r",encoding="utf-8")as f:
        return json.load(f)

if __name__=="__main__":
    contacts=[{"name":"乐琪","phone":"123"}]

    save_contacts("contacts.json",contacts)
    print(load_contacts("contacts.json"))
    print(load_contacts("nope.json"))
    save_contacts("contacts.json",[{"name":"张三","phone":"456"}])
    print(load_contacts("contacts.json"))


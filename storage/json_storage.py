import json
from json import JSONDecodeError

from models.account import Account

class JsonStorage:
    def __init__(self, filename="data.json"):
        self.filename = filename
        self._data = []
        self.load()

    def load(self):
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, list):
                self._data = [Account.from_dict(x) for x in raw]
            else:
                self._data = []
        except (FileNotFoundError, JSONDecodeError):
            self._data = []

    def save(self):
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(
                [a.to_dict() for a in self._data],
                f,
                indent=2,
                ensure_ascii=False,
            )

    def set_all(self, accounts):
        self._data = accounts
        self.save()

    def all(self):
        return self._data

    def add(self, acc):
        self._data.append(acc)
        self.save()

    def update(self, i, acc):
        self._data[i] = acc
        self.save()

    def delete(self, i):
        del self._data[i]
        self.save()

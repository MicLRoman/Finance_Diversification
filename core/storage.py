import json
import os
from typing import List
# Импортируем теперь из core.models
from core.models import BaseInstrument, Deposit, Bond, SavingsAccount

DB_FILE = "data/db.json"

class Storage:
    def __init__(self, filepath: str = DB_FILE):
        self.filepath = filepath
        self._ensure_dir()

    def _ensure_dir(self):
        directory = os.path.dirname(self.filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        if not os.path.exists(self.filepath):
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump([], f)

    def load_instruments(self) -> List[BaseInstrument]:
        if not os.path.exists(self.filepath):
            return []
        with open(self.filepath, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)

        instruments = []
        for item in raw_data:
            type_class = item.get('type_class')
            try:
                if type_class == 'Deposit':
                    instruments.append(Deposit.from_dict(item))
                elif type_class == 'Bond':
                    instruments.append(Bond.from_dict(item))
                elif type_class == 'SavingsAccount':
                    instruments.append(SavingsAccount.from_dict(item))
            except Exception as e:
                print(f"Error loading {item}: {e}")
        return instruments
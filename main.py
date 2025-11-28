import sys
import os

# Хакаем путь, чтобы Python видел наши пакеты
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.storage import Storage
from simulations.engine import SimulationEngine

def main():
    # 1. Загружаем данные (Ядро)
    # Обрати внимание: storage.py нужно обновить, чтобы он импортировал models из core.models
    # (Я сгенерирую обновленный storage ниже)
    storage = Storage()
    instruments = storage.load_instruments()
    
    if not instruments:
        print("База данных пуста! Запусти один раз, чтобы создать db.json, и добавь туда данные.")
        return

    # 2. Создаем и запускаем симуляцию (Мир)
    # Параметры: 100 000 руб, 365 дней
    sim = SimulationEngine(instruments, start_capital=100000.0, days=365)
    sim.run()


main()
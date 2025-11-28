from abc import ABC, abstractmethod
from typing import List, Tuple, Optional, Set
from core.models import BaseInstrument, ActiveInvestment

class Strategy(ABC):
    """
    Интерфейс, который должна реализовать любая стратегия.
    Движок будет вызывать метод make_decision каждый день.
    """
    
    @abstractmethod
    def make_decision(
        self,
        current_day: int,
        cash: float,
        portfolio: List[ActiveInvestment],
        available_instruments: List[BaseInstrument],
        remaining_days: int,
        used_promos: Set[str]
    ) -> Optional[Tuple[BaseInstrument, float, int]]:
        """
        Возвращает решение:
        - None: Ничего не делать (Wait)
        - Tuple: (Инструмент, Сумма, Срок_в_днях) -> Купить (Buy)
        """
        pass
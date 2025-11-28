from typing import List, Tuple, Optional, Set
from core.models import BaseInstrument, Deposit, ActiveInvestment
from services.calculator import YieldCalculator
from strategies.interface import Strategy

class SimpleGreedyStrategy(Strategy):
    """
    Жадная стратегия для ежедневного цикла:
    1. Если есть свободный кэш (> min_threshold).
    2. Ищет лучший инструмент на рынке.
    3. Вкладывает ВЕСЬ кэш.
    """
    
    def make_decision(
        self,
        current_day: int,
        cash: float,
        portfolio: List[ActiveInvestment],
        available_instruments: List[BaseInstrument],
        remaining_days: int,
        used_promos: Set[str]
    ) -> Optional[Tuple[BaseInstrument, float, int]]:
        
        # Минимальная сумма, ради которой стоит дергаться
        min_investment_threshold = 1000.0 
        
        if cash < min_investment_threshold:
            return None # Ждем, копим кэш

        best_instr = None
        max_daily_yield = -1.0
        best_duration = 0

        for instr in available_instruments:
            # 1. Проверка Промо
            if getattr(instr, 'one_time_promo', False) and instr.name in used_promos:
                continue

            # 2. Проверка Срока
            duration = 0
            if isinstance(instr, Deposit):
                # Не открываем вклад, если он длиннее, чем осталось жить симуляции
                if instr.term_days > remaining_days:
                    continue
                duration = instr.term_days
            else:
                # Для накопительных/облигаций берем горизонт 30 дней
                duration = min(30, remaining_days)
            
            if duration == 0: continue

            # 3. Расчет эффективности
            # Считаем, сколько даст инструмент, если вложить текущий кэш
            profit = YieldCalculator.calculate_profit(instr, cash, duration)
            daily_yield = profit / duration

            if daily_yield > max_daily_yield:
                max_daily_yield = daily_yield
                best_instr = instr
                best_duration = duration

        if best_instr:
            # Решение: Инвестируем всю котлету (cash)
            return (best_instr, cash, best_duration)
        
        return None
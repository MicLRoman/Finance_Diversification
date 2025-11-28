from typing import List, Tuple, Optional, Dict
from core.models import BaseInstrument, ActiveInvestment
from strategies.interface import Strategy
from strategies.simple import SimpleGreedyStrategy
from services.calculator import YieldCalculator
from services.tax import TaxManager # Импортируем налоговика
from simulations.analyze import print_simulation_report

class SimulationEngine:
    def __init__(self, instruments: List[BaseInstrument], start_capital: float, days: int):
        self.available_instruments = instruments
        self.start_capital = start_capital
        self.total_days = days
        
        # Портфель
        self.cash = start_capital
        self.portfolio: List[ActiveInvestment] = []
        
        # Состояние
        self.current_day = 0
        self.used_promos = set()
        self.history: List[Dict] = []
        
        # Сервисы
        self.strategy: Strategy = SimpleGreedyStrategy() 
        self.tax_manager = TaxManager() # Инициализируем

    def run(self):
        print(f"🏁 START. Capital: {self.cash:,.2f}, Days: {self.total_days}")
        
        self._record_history(0)

        for day in range(1, self.total_days + 1):
            self.current_day = day
            remaining_days = self.total_days - day
            
            # Если наступил Новый Год (кратный 365), сбрасываем налоговую базу НДФЛ
            if day > 1 and (day - 1) % 365 == 0:
                print(f"[{day:3}] 🎉 Новый год! Налоговая база НДФЛ обнулена.")
                self.tax_manager.reset_year()
            
            self._process_daily_payouts(day)
            decision = self._make_daily_decision(day, remaining_days)
            self._execute_daily_decision(day, decision)
            self._record_history(day)

        # Передаем в отчет еще и налоги
        print_simulation_report(self.history, self.start_capital, self.tax_manager.total_tax_paid)

    def _record_history(self, day: int):
        portfolio_value = 0.0
        # Считаем стоимость портфеля ("грязными", т.к. налог платится при фиксации)
        for inv in self.portfolio:
            days_held = day - inv.start_day
            profit = YieldCalculator.calculate_profit(inv.instrument, inv.amount_invested, days_held)
            portfolio_value += inv.amount_invested + profit
            
        total_equity = self.cash + portfolio_value
        
        record = {
            'day': day,
            'cash': round(self.cash, 2),
            'portfolio_value': round(portfolio_value, 2),
            'total_equity': round(total_equity, 2),
            'taxes_paid_total': round(self.tax_manager.total_tax_paid, 2) # Пишем в историю
        }
        self.history.append(record)

    def _process_daily_payouts(self, day: int):
        active_investments_next = []
        for inv in self.portfolio:
            if inv.end_day == day:
                duration = inv.end_day - inv.start_day
                gross_profit = YieldCalculator.calculate_profit(inv.instrument, inv.amount_invested, duration)
                
                # --- НАЛОГОВАЯ МАГИЯ ---
                tax = 0.0
                if inv.instrument.is_taxable:
                    tax = self.tax_manager.calculate_tax(gross_profit)
                
                net_profit = gross_profit - tax
                total_payout = inv.amount_invested + net_profit
                
                self.cash += total_payout
                
                log_msg = f"[{day:3}] 💰 Возврат: '{inv.instrument.name}'."
                log_msg += f" Прибыль: +{gross_profit:.2f}."
                if tax > 0:
                    log_msg += f" Налог: -{tax:.2f}."
                log_msg += f" Итого в кэш: {total_payout:.2f}"
                print(log_msg)
                
                if getattr(inv.instrument, 'one_time_promo', False):
                    self.used_promos.add(inv.instrument.name)
            else:
                active_investments_next.append(inv)
        
        self.portfolio = active_investments_next

    def _make_daily_decision(self, day: int, remaining_days: int) -> Optional[Tuple[BaseInstrument, float, int]]:
        return self.strategy.make_decision(
            current_day=day,
            cash=self.cash,
            portfolio=self.portfolio,
            available_instruments=self.available_instruments,
            remaining_days=remaining_days,
            used_promos=self.used_promos
        )

    def _execute_daily_decision(self, day: int, decision: Optional[Tuple[BaseInstrument, float, int]]):
        if not decision:
            return

        instr, amount, duration = decision
        amount = min(amount, self.cash)
        if amount <= 0:
            return

        self.cash -= amount
        
        new_inv = ActiveInvestment(
            instrument=instr,
            amount_invested=amount,
            start_day=day,
            end_day=day + duration
        )
        self.portfolio.append(new_inv)
        
        print(f"[{day:3}] 🛒 Покупка: '{instr.name}' на {amount:,.0f} RUB (до {day+duration} дня)")
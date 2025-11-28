from core.models import BaseInstrument, Deposit, SavingsAccount, Bond, PayoutFrequency
from datetime import date

class YieldCalculator:
    """
    Сервис, отвечающий за интерпретацию условий инструментов
    и расчет финансового результата.
    """

    @staticmethod
    def calculate_profit(instrument: BaseInstrument, amount: float, duration_days: int) -> float:
        if isinstance(instrument, Deposit):
            return YieldCalculator._calc_deposit(instrument, amount, duration_days)
        elif isinstance(instrument, SavingsAccount):
            return YieldCalculator._calc_savings(instrument, amount, duration_days)
        elif isinstance(instrument, Bond):
            return YieldCalculator._calc_bond(instrument, amount, duration_days)
        else:
            return 0.0

    @staticmethod
    def _calc_deposit(depo: Deposit, amount: float, duration_days: int) -> float:
        working_amount = amount
        excess_amount = 0.0
        
        # Учет лимитов
        if depo.max_amount and amount > depo.max_amount:
            working_amount = depo.max_amount
            excess_amount = amount - depo.max_amount
        
        # Учет штрафа за досрочное расторжение
        rate = depo.interest_rate
        if duration_days < depo.term_days:
            rate = depo.early_termination_rate
        
        # Простой расчет (можно усложнить до сложного процента)
        effective_rate_period = rate * (duration_days / 365) / 100
        profit = working_amount * effective_rate_period
        
        # Остаток под 0.01%
        profit += excess_amount * (0.01 * (duration_days / 365) / 100)
        return round(profit, 2)

    @staticmethod
    def _calc_savings(acc: SavingsAccount, amount: float, duration_days: int) -> float:
        working_amount = amount
        if acc.max_amount and amount > acc.max_amount:
            working_amount = acc.max_amount
            
        daily_rate = acc.interest_rate / 365 / 100
        
        if acc.capitalization:
            final_amount = working_amount * ((1 + daily_rate) ** duration_days)
            return round(final_amount - working_amount, 2)
        else:
            return round(working_amount * daily_rate * duration_days, 2)

    @staticmethod
    def _calc_bond(bond: Bond, amount: float, duration_days: int) -> float:
        # Упрощенный расчет через YTM на текущий момент
        # В идеале тут нужна симуляция изменения цены тела облигации, но для начала YTM сойдет
        ytm = YieldCalculator._calc_bond_ytm(bond)
        return round(amount * (ytm / 100) * (duration_days / 365), 2)

    @staticmethod
    def _calc_bond_ytm(bond: Bond, current_date: date = date.today()) -> float:
        days_to_maturity = (bond.maturity_date - current_date).days
        years_to_maturity = days_to_maturity / 365
        if years_to_maturity <= 0: return 0.0

        purchase_price = (bond.current_price_percent / 100 * bond.nominal_value) + bond.accumulated_coupon
        total_coupon_income = (bond.coupon_value * bond.coupon_freq) * years_to_maturity
        profit_from_nominal = bond.nominal_value - purchase_price
        
        annual_yield = (total_coupon_income + profit_from_nominal) / purchase_price / years_to_maturity * 100
        return round(annual_yield, 2)
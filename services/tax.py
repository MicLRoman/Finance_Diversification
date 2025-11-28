class TaxManager:
    """
    Управляет расчетом НДФЛ с учетом прогрессивной шкалы (2025+).
    Сбрасывать yearly_income нужно в начале каждого года.
    """
    def __init__(self):
        self.yearly_income = 0.0
        self.total_tax_paid = 0.0 # Всего уплачено за всё время (статистика)

    def calculate_tax(self, profit_amount: float) -> float:
        """
        Считает налог на конкретную сумму прибыли (profit_amount),
        добавляя её к уже накопленному годовому доходу.
        """
        if profit_amount <= 0:
            return 0.0

        # Считаем налог на ДОХОД_ДО (старый) и ДОХОД_ПОСЛЕ (новый)
        # Разница между ними — это налог на текущую операцию.
        # Это самый надежный способ не запутаться в границах диапазонов.
        
        tax_before = self._get_total_tax_on_sum(self.yearly_income)
        
        new_total_income = self.yearly_income + profit_amount
        tax_after = self._get_total_tax_on_sum(new_total_income)
        
        tax_for_operation = tax_after - tax_before
        
        # Обновляем состояние
        self.yearly_income = new_total_income
        self.total_tax_paid += tax_for_operation
        
        return round(tax_for_operation, 2)

    def _get_total_tax_on_sum(self, income: float) -> float:
        """
        Считает абсолютную сумму налога на переданный годовой доход
        по ступенчатой системе.
        """
        tax = 0.0
        remaining_income = income

        # 1. до 2.4 млн — 13%
        step1_limit = 2_400_000
        if remaining_income > 0:
            taxable_part = min(remaining_income, step1_limit)
            tax += taxable_part * 0.13
            remaining_income -= taxable_part
        
        # 2. 2.4 - 5 млн — 15%
        step2_limit = 5_000_000 - 2_400_000 # 2.6 млн
        if remaining_income > 0:
            taxable_part = min(remaining_income, step2_limit)
            tax += taxable_part * 0.15
            remaining_income -= taxable_part

        # 3. 5 - 20 млн — 18%
        step3_limit = 20_000_000 - 5_000_000 # 15 млн
        if remaining_income > 0:
            taxable_part = min(remaining_income, step3_limit)
            tax += taxable_part * 0.18
            remaining_income -= taxable_part

        # 4. 20 - 50 млн — 20%
        step4_limit = 50_000_000 - 20_000_000 # 30 млн
        if remaining_income > 0:
            taxable_part = min(remaining_income, step4_limit)
            tax += taxable_part * 0.20
            remaining_income -= taxable_part

        # 5. свыше 50 млн — 22%
        if remaining_income > 0:
            tax += remaining_income * 0.22

        return tax

    def reset_year(self):
        """Новый год — новая налоговая база"""
        self.yearly_income = 0.0
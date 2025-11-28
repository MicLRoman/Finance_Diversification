from typing import List, Dict

def print_simulation_report(history: List[Dict], start_capital: float, total_taxes: float = 0.0):
    """
    Анализирует историю симуляции и выводит отчет.
    """
    if not history:
        print("Нет данных для анализа.")
        return

    final_state = history[-1]
    end_capital = final_state['total_equity']
    total_profit = end_capital - start_capital
    days = final_state['day']
    
    roi = (total_profit / start_capital) * 100
    annualized_roi = roi * (365 / days) if days > 0 else 0

    print("\n" + "="*40)
    print("📊 АНАЛИТИЧЕСКИЙ ОТЧЕТ (NET)")
    print("="*40)
    
    print(f"Дней в симуляции:  {days}")
    print(f"Начальный капитал: {start_capital:,.2f} RUB")
    print(f"Конечный капитал:  {end_capital:,.2f} RUB")
    print("-" * 40)
    print(f"Уплачено налогов:  {total_taxes:,.2f} RUB 🏛️")
    print(f"Чистая прибыль:    {total_profit:+,.2f} RUB")
    print(f"ROI (Чистый):      {roi:.2f}%")
    print(f"ROI (Годовых):     {annualized_roi:.2f}%")
    
    print("\n📈 Динамика портфеля:")
    print(f"{'День':<5} | {'Кэш':<12} | {'Портфель':<12} | {'Капитал':<12}")
    print("-" * 50)
    
    for record in history:
        if record['day'] == 1 or record['day'] % 30 == 0 or record['day'] == days:
            print(f"{record['day']:<5} | {record['cash']:<12,.0f} | {record['portfolio_value']:<12,.0f} | {record['total_equity']:<12,.0f}")
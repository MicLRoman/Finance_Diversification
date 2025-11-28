from dataclasses import dataclass, asdict
from enum import Enum
from typing import Optional, Any, Dict
from datetime import date

class PayoutFrequency(Enum):
    AT_MATURITY = "В конце срока"
    MONTHLY = "Ежемесячно"
    QUARTERLY = "Ежеквартально"
    ANNUALLY = "Ежегодно"
    DAILY = "Ежедневно"

class InstrumentType(Enum):
    DEPOSIT = "Вклад"
    SAVINGS_ACCOUNT = "Накопительный счет"
    BOND = "Облигация"

@dataclass(kw_only=True)
class BaseInstrument:
    name: str
    instrument_type: InstrumentType
    currency: str = "RUB"
    is_taxable: bool = True 

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['instrument_type'] = self.instrument_type.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        if 'instrument_type' in data:
            for item in InstrumentType:
                if item.value == data['instrument_type']:
                    data['instrument_type'] = item
                    break
        return cls(**data)

@dataclass(kw_only=True)
class Deposit(BaseInstrument):
    interest_rate: float  
    term_days: int        
    min_amount: float     
    payout_freq: PayoutFrequency 
    capitalization: bool  
    is_refillable: bool   
    is_withdrawable: bool 
    early_termination_rate: float = 0.01
    one_time_promo: bool = False 
    max_amount: Optional[float] = None 

    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data['payout_freq'] = self.payout_freq.value
        data['type_class'] = 'Deposit' 
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        if 'payout_freq' in data:
            for item in PayoutFrequency:
                if item.value == data['payout_freq']:
                    data['payout_freq'] = item
                    break
        if 'type_class' in data:
            del data['type_class']
        return super().from_dict(data)

@dataclass(kw_only=True)
class SavingsAccount(BaseInstrument):
    interest_rate: float
    payout_freq: PayoutFrequency = PayoutFrequency.MONTHLY 
    capitalization: bool = True
    one_time_promo: bool = False
    max_amount: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data['payout_freq'] = self.payout_freq.value
        data['type_class'] = 'SavingsAccount'
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        if 'payout_freq' in data:
            for item in PayoutFrequency:
                if item.value == data['payout_freq']:
                    data['payout_freq'] = item
                    break
        if 'type_class' in data:
            del data['type_class']
        return super().from_dict(data)

@dataclass(kw_only=True)
class Bond(BaseInstrument):
    current_price_percent: float 
    nominal_value: float         
    coupon_value: float          
    coupon_freq: int             
    maturity_date: date          
    accumulated_coupon: float = 0.0 

    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data['maturity_date'] = self.maturity_date.isoformat()
        data['type_class'] = 'Bond'
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        if 'maturity_date' in data and isinstance(data['maturity_date'], str):
            data['maturity_date'] = date.fromisoformat(data['maturity_date'])
        if 'type_class' in data:
            del data['type_class']
        return super().from_dict(data)

# --- НОВОЕ: Сущность активной инвестиции в портфеле ---
@dataclass
class ActiveInvestment:
    instrument: BaseInstrument
    amount_invested: float
    start_day: int
    end_day: int # День, когда инвестиция вернется в кэш (для вкладов)
    
    def days_passed(self, current_day: int) -> int:
        return current_day - self.start_day
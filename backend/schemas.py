from pydantic import BaseModel, Field
from typing import Optional

class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    is_advisor: Optional[bool] = False  # only used by /register; ignored by /login

class UserRead(BaseModel):
    id: int
    name: str
    email: str
    role: str
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserRead

class AdvisorInviteRead(BaseModel):
    code: str
    expires_at: str

class LinkAdvisorRequest(BaseModel):
    code: str

class AdvisorClientRead(BaseModel):
    id: int
    name: str
    email: str
    status: str
    linked_since: str
    health_score: int
    total_debt: float

class IncomeBase(BaseModel):
    source: str
    amount: float
    date: str

class IncomeCreate(IncomeBase):
    pass

class IncomeRead(IncomeBase):
    id: int
    class Config:
        from_attributes = True

class ExpenseBase(BaseModel):
    description: str
    amount: float
    category: str
    date: str
    type: str

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseRead(ExpenseBase):
    id: int
    class Config:
        from_attributes = True

class LoanBase(BaseModel):
    name: str
    original_amount: float
    balance: float
    monthly_payment: float
    interest_rate: float

class LoanCreate(LoanBase):
    pass

class LoanUpdate(BaseModel):
    balance: Optional[float] = None
    monthly_payment: Optional[float] = None
    interest_rate: Optional[float] = None

class LoanRead(LoanBase):
    id: int
    class Config:
        from_attributes = True

class RecurringBase(BaseModel):
    name: str
    amount: float
    day_of_month: int

class RecurringCreate(RecurringBase):
    pass

class RecurringRead(RecurringBase):
    id: int
    class Config:
        from_attributes = True

class BudgetTargetBase(BaseModel):
    category: str
    target: float

class BudgetTargetCreate(BudgetTargetBase):
    pass

class BudgetTargetRead(BudgetTargetBase):
    id: int
    class Config:
        from_attributes = True

class SavingsGoalBase(BaseModel):
    name: str
    target: float
    saved: float
    deadline: str

class SavingsGoalCreate(SavingsGoalBase):
    pass

class SavingsGoalRead(SavingsGoalBase):
    id: int
    class Config:
        from_attributes = True

class FinancialHealth(BaseModel):
    overall: int
    grade: str
    debt_score: int
    savings_score: int
    budget_score: int
    emergency_score: int

class QuickWins(BaseModel):
    recommendations: list[str]

# ~10 MB file once base64-encoded (base64 inflates size by 4/3). Rejected by
# validation before any decoding, PDF rendering, or AI call happens.
MAX_SCAN_DATA_URL_CHARS = 14_000_000

class ScanRequest(BaseModel):
    file: str = Field(max_length=MAX_SCAN_DATA_URL_CHARS)  # base64 data URL — image/jpeg, image/png, or application/pdf

class ScannedExpense(BaseModel):
    description: str
    amount: float
    date: str
    category: str
    type: str
    is_recurring: bool = False
    recurring_day: int = 1

class ScanResponse(BaseModel):
    transactions: list[ScannedExpense]
    document_type: str
    truncated: bool = False
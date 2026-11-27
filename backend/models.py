from sqlalchemy import Column, Integer, String, Float, ForeignKey
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    password = Column(String)
    role = Column(String, default="individual")  # individual | advisor | client

class AdvisorClient(Base):
    __tablename__ = "advisor_clients"
    id = Column(Integer, primary_key=True, index=True)
    advisor_id = Column(Integer, ForeignKey("users.id"), index=True)
    client_id = Column(Integer, ForeignKey("users.id"), unique=True)  # one advisor per client in v1
    status = Column(String, default="active")  # active | removed
    created_at = Column(String)

class AdvisorInvite(Base):
    __tablename__ = "advisor_invites"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True)
    advisor_id = Column(Integer, ForeignKey("users.id"), index=True)
    expires_at = Column(String)
    used_by_client_id = Column(Integer, ForeignKey("users.id"), nullable=True)

class Income(Base):
    __tablename__ = "income"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    source = Column(String)
    amount = Column(Float)
    date = Column(String)

class Expense(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    description = Column(String)
    amount = Column(Float)
    category = Column(String)
    date = Column(String)
    type = Column(String)

class Loan(Base):
    __tablename__ = "loans"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    name = Column(String)
    original_amount = Column(Float)
    balance = Column(Float)
    monthly_payment = Column(Float)
    interest_rate = Column(Float)

class RecurringPayment(Base):
    __tablename__ = "recurring"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    name = Column(String)
    amount = Column(Float)
    day_of_month = Column(Integer)

class BudgetTarget(Base):
    __tablename__ = "budget_targets"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    category = Column(String)
    target = Column(Float)

class SavingsGoal(Base):
    __tablename__ = "savings_goals"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    name = Column(String)
    target = Column(Float)
    saved = Column(Float, default=0)
    deadline = Column(String)
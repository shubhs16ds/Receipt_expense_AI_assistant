from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, field_validator, ConfigDict

class ExpenseData(BaseModel):
    model_config = ConfigDict(extra="ignore")
    merchant: str | None = None
    expense_date: str | None = None
    amount: float = Field(gt=0)
    currency: str = "INR"
    category: str | None = None
    payment_method: str | None = None
    tax: float | None = Field(default=None, ge=0)
    description: str | None = None
    source: Literal["receipt", "text_description"] = "text_description"

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value):
        value = value.strip().upper()
        if len(value) != 3 or not value.isalpha():
            raise ValueError("Currency must be a three-letter ISO code, e.g. INR.")
        return value

    @field_validator("expense_date")
    @classmethod
    def validate_date(cls, value):
        if value in (None, ""):
            return None
        date.fromisoformat(value)
        return value

class ExpenseBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expenses: list[ExpenseData] = Field(min_length=1)

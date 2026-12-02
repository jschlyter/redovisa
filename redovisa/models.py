import re
import uuid
from datetime import UTC, date, datetime
from hashlib import sha256
from typing import Self

from pydantic import BaseModel, Field, model_validator

from .oidc.models import Session


class ExpenseItem(BaseModel):
    account: int
    account_name: str | None
    description: str | None
    amount: float


class Recipient(BaseModel):
    name: str
    email: str
    account: int | None


class ExpenseReport(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    title: str | None = Field(default=None)
    description: str | None = Field(default=None)
    date: date
    items: list[ExpenseItem]
    total_amount: float
    recipient: Recipient

    def get_report_hash(self) -> str:
        """Return SHA-256 hash of the report, excluding id and timestamp."""
        return sha256(self.model_dump_json(exclude={"id", "timestamp"}).encode("utf-8")).hexdigest()

    def get_short_id(self) -> str:
        """Return the last 12 characters of the report ID."""
        return self.id[-12:]

    @model_validator(mode="after")
    def check_total_amount_and_recipient_account(self) -> Self:
        """Check that the total amount and recipient account are consistent."""
        if self.total_amount >= 0 and self.recipient.account is None:
            raise ValueError("Recipient account must be set when total amount is non-negative")
        return self

    @classmethod
    def from_form(
        cls,
        form,
        session: Session,
        accounts: dict[str, str],
    ):
        items = []

        for name in form:
            if match := re.match(r"^(\d+):account$", name):
                row = match.group(1)

                if account := form.get(name):
                    amount = float(re.sub(r"\s", "", form.get(f"{row}:amount")).replace(",", "."))
                    items.append(
                        ExpenseItem(
                            account=int(account),
                            account_name=accounts.get(account),
                            description=form.get(f"{row}:description"),
                            amount=amount,
                        )
                    )

        if recipient_account := form.get("recipient_account"):
            account = int(re.sub(r"[^\d]", "", recipient_account))
        else:
            account = None

        return cls(
            title=form.get("title"),
            description=form.get("description"),
            date=form["date"],
            items=items,
            total_amount=sum([item.amount for item in items]),
            recipient=Recipient(
                name=session.name,
                email=session.email,
                account=account,
            ),
        )

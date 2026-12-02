from datetime import date, datetime

import pytest

from redovisa.models import ExpenseItem, ExpenseReport, Recipient
from redovisa.oidc.models import Session


def test_expense_report():
    items = [
        ExpenseItem(
            account=1001,
            account_name="Test",
            description="Description 1",
            amount=42.0,
        ),
        ExpenseItem(
            account=1002,
            account_name="Test",
            description="Description 2",
            amount=1984.0,
        ),
    ]
    recipient = Recipient(name="Firstname Lastname", email="user@example.com", account=1234567890)
    report = ExpenseReport(
        id="8F1D3271-6A25-4170-B88D-DB0A6D12EB1A",
        timestamp=datetime(year=1984, month=1, day=1),
        date=date(year=1984, month=1, day=1),
        recipient=recipient,
        items=items,
        total_amount=sum([item.amount for item in items]),
    )
    report_hash = report.get_report_hash()
    assert report_hash == "48841dddcc41d19f55c5ea6f47f9fd257370d9670516c6adebeda89af65764ff"


@pytest.mark.parametrize(
    "amount,expected",
    [
        ("-50", -50.0),
        (" -50", -50.0),
        ("- 50,00", -50.0),
        ("-\t50", -50.0),
        ("-\u00a050", -50.0),
        ("-\u202f50.25", -50.25),
    ],
)
def test_from_form_amount_whitespace(amount: str, expected: float):
    session = Session(iss="https://op.example.com", sub="sub", email="user@example.com", name="User")
    form = {
        "date": "2026-01-01",
        "0:account": "1001",
        "0:description": "Description",
        "0:amount": amount,
    }
    report = ExpenseReport.from_form(form, session=session, accounts={"1001": "Test"})
    assert report.items[0].amount == expected
    assert report.total_amount == expected

from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock
from app.services.reports_service import ReportsService
def make_count_query(count):
    query = MagicMock()
    query.count.return_value = count
    query.filter.return_value.count.return_value = count
    return query
def test_get_booking_report():
    db = MagicMock()
    db.query.side_effect = [
        make_count_query(10),
        make_count_query(2),
        make_count_query(3),
        make_count_query(4),
        make_count_query(1)
    ]
    result = ReportsService.get_booking_report(db)
    assert result == {
        "total_bookings": 10,
        "pending": 2,
        "confirmed": 3,
        "completed": 4,
        "cancelled": 1
    }
def test_get_rental_report():
    db = MagicMock()
    db.query.side_effect = [
        make_count_query(8),
        make_count_query(3),
        make_count_query(5)
    ]
    result = ReportsService.get_rental_report(db)
    assert result == {
        "total_rentals": 8,
        "active": 3,
        "completed": 5
    }
def test_get_sales_report():
    db = MagicMock()
    total_query = MagicMock()
    total_query.filter.return_value.scalar.return_value = Decimal("50000")
    orders_query = make_count_query(6)
    completed_query = make_count_query(4)
    db.query.side_effect = [
        total_query,
        orders_query,
        completed_query
    ]
    result = ReportsService.get_sales_report(db)
    assert result == {
        "total_orders": 6,
        "completed_orders": 4,
        "completed_sales_amount": 50000.0
    }
def test_get_revenue_report():
    db = MagicMock()
    revenue_query = MagicMock()
    revenue_query.filter.return_value.scalar.return_value = Decimal("25000")
    successful_query = make_count_query(5)
    pending_query = make_count_query(2)
    failed_query = make_count_query(1)
    db.query.side_effect = [
        revenue_query,
        successful_query,
        pending_query,
        failed_query
    ]
    result = ReportsService.get_revenue_report(db)
    assert result == {
        "total_collected_revenue": 25000.0,
        "successful_payments": 5,
        "pending_payments": 2,
        "failed_payments": 1
    }
def test_get_monthly_revenue_report():
    db = MagicMock()
    rows = [
        SimpleNamespace(
            year=2026,
            month=12,
            revenue=Decimal("15000")
        )
    ]
    db.query.return_value.filter.return_value.group_by.return_value.order_by.return_value.all.return_value = rows
    result = ReportsService.get_monthly_revenue_report(db)
    assert result == [
        {
            "year": 2026,
            "month": 12,
            "revenue": 15000.0
        }
    ]
def test_get_monthly_revenue_report_empty():
    db = MagicMock()
    db.query.return_value.filter.return_value.group_by.return_value.order_by.return_value.all.return_value = []
    result = ReportsService.get_monthly_revenue_report(db)
    assert result == []
def test_get_invoice_report():
    db = MagicMock()
    db.query.side_effect = [
        make_count_query(10),
        make_count_query(7),
        make_count_query(3)
    ]
    result = ReportsService.get_invoice_report(db)
    assert result == {
        "total_invoices": 10,
        "paid": 7,
        "unpaid": 3
    }
def test_get_activity_report():
    db = MagicMock()
    activity = SimpleNamespace(
        id=1,
        user_id=2,
        action="CREATE",
        entity_type="Car",
        entity_id=5,
        description="Car created",
        created_at=None
    )
    query = db.query.return_value
    query.count.return_value = 1
    query.order_by.return_value.limit.return_value.all.return_value = [activity]
    result = ReportsService.get_activity_report(db)
    assert result["total_activities"] == 1
    assert len(result["recent_activities"]) == 1
    assert result["recent_activities"][0]["action"] == "CREATE"

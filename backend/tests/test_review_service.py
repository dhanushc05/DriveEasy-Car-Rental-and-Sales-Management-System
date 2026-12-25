from types import SimpleNamespace
from unittest.mock import MagicMock
import pytest
from app.services.review_service import ReviewService
def test_create_review_success(monkeypatch):
    db = MagicMock()
    customer = SimpleNamespace(id=1)
    booking = SimpleNamespace(
        id=10,
        customer_id=1,
        car_id=5,
        status="completed"
    )
    customer_query = MagicMock()
    customer_query.filter.return_value.first.return_value = customer
    booking_query = MagicMock()
    booking_query.filter.return_value.first.return_value = booking
    existing_query = MagicMock()
    existing_query.filter.return_value.first.return_value = None
    db.query.side_effect = [
        customer_query,
        booking_query,
        existing_query
    ]
    fake_review_model = MagicMock()
    fake_review_model.booking_id = MagicMock()
    fake_review_model.customer_id = MagicMock()
    fake_review_model.side_effect = lambda **kwargs: SimpleNamespace(**kwargs)
    monkeypatch.setattr(
        "app.services.review_service.Review",
        fake_review_model
    )
    data = SimpleNamespace(
        booking_id=10,
        sales_order_id=None,
        car_id=5,
        rating=5,
        title="Excellent",
        comment="Very good car"
    )
    result = ReviewService.create_review(db, 1, data)
    assert result.customer_id == 1
    assert result.car_id == 5
    assert result.status == "pending"
    db.add.assert_called_once_with(result)
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)
def test_create_review_customer_not_found():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None
    data = SimpleNamespace(
        booking_id=10,
        sales_order_id=None
    )
    with pytest.raises(ValueError, match="Customer not found"):
        ReviewService.create_review(db, 1, data)
def test_create_review_requires_one_order_reference():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = SimpleNamespace(id=1)
    data = SimpleNamespace(
        booking_id=None,
        sales_order_id=None
    )
    with pytest.raises(ValueError, match="Provide either"):
        ReviewService.create_review(db, 1, data)
def test_create_review_booking_not_found():
    db = MagicMock()
    customer_query = MagicMock()
    customer_query.filter.return_value.first.return_value = SimpleNamespace(id=1)
    booking_query = MagicMock()
    booking_query.filter.return_value.first.return_value = None
    db.query.side_effect = [customer_query, booking_query]
    data = SimpleNamespace(
        booking_id=10,
        sales_order_id=None
    )
    with pytest.raises(ValueError, match="Booking not found"):
        ReviewService.create_review(db, 1, data)
def test_get_review_by_id():
    db = MagicMock()
    expected = SimpleNamespace(id=1)
    db.query.return_value.filter.return_value.first.return_value = expected
    result = ReviewService.get_review_by_id(db, 1)
    assert result == expected
def test_get_customer_reviews():
    db = MagicMock()
    expected = [SimpleNamespace(id=1)]
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = expected
    result = ReviewService.get_customer_reviews(db, 1)
    assert result == expected
def test_get_car_reviews():
    db = MagicMock()
    expected = [SimpleNamespace(id=1, status="approved")]
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = expected
    result = ReviewService.get_car_reviews(db, 5)
    assert result == expected
def test_update_review_success():
    db = MagicMock()
    review = SimpleNamespace(status="pending", title="Old title")
    db.query.return_value.filter.return_value.first.return_value = review
    data = SimpleNamespace(
        model_dump=lambda **kwargs: {"title": "Updated title"}
    )
    result = ReviewService.update_review(db, 1, 1, data)
    assert result.title == "Updated title"
    db.commit.assert_called_once()
def test_update_approved_review_rejected():
    db = MagicMock()
    review = SimpleNamespace(status="approved")
    db.query.return_value.filter.return_value.first.return_value = review
    data = SimpleNamespace(model_dump=lambda **kwargs: {})
    with pytest.raises(ValueError, match="Approved reviews"):
        ReviewService.update_review(db, 1, 1, data)
def test_delete_review_success():
    db = MagicMock()
    review = SimpleNamespace(id=1)
    db.query.return_value.filter.return_value.first.return_value = review
    result = ReviewService.delete_review(db, 1, 1)
    assert result["message"] == "Review deleted successfully"
    db.delete.assert_called_once_with(review)
    db.commit.assert_called_once()
def test_moderate_review_success():
    db = MagicMock()
    review = SimpleNamespace(status="pending")
    db.query.return_value.filter.return_value.first.return_value = review
    result = ReviewService.moderate_review(db, 1, "approved")
    assert result.status == "approved"
    db.commit.assert_called_once()
def test_moderate_review_invalid_status():
    db = MagicMock()
    review = SimpleNamespace(status="pending")
    db.query.return_value.filter.return_value.first.return_value = review
    with pytest.raises(ValueError, match="Invalid review status"):
        ReviewService.moderate_review(db, 1, "invalid")
def test_get_car_average_rating():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = (4.567, 3)
    result = ReviewService.get_car_average_rating(db, 5)
    assert result == {
        "car_id": 5,
        "average_rating": 4.57,
        "total_reviews": 3
    }

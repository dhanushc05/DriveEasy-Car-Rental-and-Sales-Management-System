from types import SimpleNamespace
from unittest.mock import MagicMock
from app.services.recommendation_service import RecommendationService
def test_generate_recommendations_success(monkeypatch):
    db = MagicMock()
    cars = [
        SimpleNamespace(id=1),
        SimpleNamespace(id=2)
    ]
    query = db.query.return_value
    query.filter.return_value = query
    query.limit.return_value.all.return_value = cars
    monkeypatch.setattr(
        "app.services.recommendation_service.Recommendation",
        lambda **kwargs: SimpleNamespace(**kwargs)
    )
    result = RecommendationService.generate_recommendations(
        db,
        1,
        {"brand": "Hyundai"}
    )
    assert result.customer_id == 1
    assert result.recommended_car_ids == [1, 2]
    assert result.recommendation_type == "rule_based"
    assert "2 cars" in result.explanation
    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()
def test_generate_recommendations_no_matching_cars(monkeypatch):
    db = MagicMock()
    query = db.query.return_value
    query.filter.return_value = query
    query.limit.return_value.all.return_value = []
    monkeypatch.setattr(
        "app.services.recommendation_service.Recommendation",
        lambda **kwargs: SimpleNamespace(**kwargs)
    )
    result = RecommendationService.generate_recommendations(
        db,
        1,
        {}
    )
    assert result.recommended_car_ids == []
    assert "No cars currently match" in result.explanation
def test_generate_recommendations_anonymous_customer(monkeypatch):
    db = MagicMock()
    query = db.query.return_value
    query.filter.return_value = query
    query.limit.return_value.all.return_value = []
    monkeypatch.setattr(
        "app.services.recommendation_service.Recommendation",
        lambda **kwargs: SimpleNamespace(**kwargs)
    )
    result = RecommendationService.generate_recommendations(
        db,
        None,
        {"fuel_type": "Petrol"}
    )
    assert result.customer_id is None
def test_generate_recommendations_rollback_on_error(monkeypatch):
    db = MagicMock()
    query = db.query.return_value
    query.filter.return_value = query
    query.limit.return_value.all.return_value = []
    monkeypatch.setattr(
        "app.services.recommendation_service.Recommendation",
        lambda **kwargs: SimpleNamespace(**kwargs)
    )
    db.commit.side_effect = Exception("Database error")
    import pytest
    with pytest.raises(Exception, match="Database error"):
        RecommendationService.generate_recommendations(
            db,
            1,
            {}
        )
    db.rollback.assert_called_once()
def test_get_customer_recommendations():
    db = MagicMock()
    expected = [SimpleNamespace(id=1)]
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = expected
    result = RecommendationService.get_customer_recommendations(db, 1)
    assert result == expected

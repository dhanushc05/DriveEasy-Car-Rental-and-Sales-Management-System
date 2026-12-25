
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from app.services.damage_service import DamageService


def make_user(role="admin", user_id=1):
    return SimpleNamespace(id=user_id, role=role)


def make_data(**overrides):
    values = {
        "inspection_id": 1,
        "severity": "minor",
        "status": "reported",
        "description": "Small scratch",
    }
    values.update(overrides)

    return SimpleNamespace(
        model_dump=lambda **kwargs: values.copy(),
        **values
    )


def test_create_damage_customer_forbidden():
    db = MagicMock()

    with pytest.raises(HTTPException) as exc:
        DamageService.create(
            db, make_data(), make_user("customer")
        )

    assert exc.value.status_code == 403


def test_create_damage_invalid_severity():
    db = MagicMock()
    inspection = SimpleNamespace(id=1)

    with patch(
        "app.services.damage_service.InspectionService.get_by_id",
        return_value=inspection,
    ):
        with pytest.raises(HTTPException) as exc:
            DamageService.create(
                db,
                make_data(severity="invalid"),
                make_user("admin"),
            )

    assert exc.value.status_code == 400


def test_create_damage_invalid_status():
    db = MagicMock()
    inspection = SimpleNamespace(id=1)

    with patch(
        "app.services.damage_service.InspectionService.get_by_id",
        return_value=inspection,
    ):
        with pytest.raises(HTTPException) as exc:
            DamageService.create(
                db,
                make_data(status="invalid"),
                make_user("admin"),
            )

    assert exc.value.status_code == 400


def test_create_damage_success():
    db = MagicMock()
    inspection = SimpleNamespace(id=1)
    expected = SimpleNamespace(id=5)

    with patch(
        "app.services.damage_service.InspectionService.get_by_id",
        return_value=inspection,
    ), patch(
        "app.services.damage_service.DamageRepository.create",
        return_value=expected,
    ) as repository_create:
        result = DamageService.create(
            db, make_data(), make_user("admin")
        )

    assert result == expected

    saved_data = repository_create.call_args.args[1]
    assert saved_data["severity"] == "minor"
    assert saved_data["status"] == "reported"


def test_create_resolved_damage_sets_resolved_at():
    db = MagicMock()
    inspection = SimpleNamespace(id=1)
    expected = SimpleNamespace(id=5)

    with patch(
        "app.services.damage_service.InspectionService.get_by_id",
        return_value=inspection,
    ), patch(
        "app.services.damage_service.DamageRepository.create",
        return_value=expected,
    ) as repository_create:
        DamageService.create(
            db,
            make_data(status="resolved"),
            make_user("admin"),
        )

    saved_data = repository_create.call_args.args[1]
    assert saved_data["resolved_at"] is not None


def test_get_damage_not_found():
    db = MagicMock()

    with patch(
        "app.services.damage_service.DamageRepository.get_by_id",
        return_value=None,
    ):
        with pytest.raises(HTTPException) as exc:
            DamageService.get_by_id(
                db, 1, make_user("admin")
            )

    assert exc.value.status_code == 404


def test_get_damage_success():
    db = MagicMock()
    damage = SimpleNamespace(
        id=1,
        inspection_id=10,
    )

    with patch(
        "app.services.damage_service.DamageRepository.get_by_id",
        return_value=damage,
    ), patch(
        "app.services.damage_service.InspectionService.get_by_id",
        return_value=SimpleNamespace(id=10),
    ):
        result = DamageService.get_by_id(
            db, 1, make_user("admin")
        )

    assert result == damage


def test_get_all_admin():
    db = MagicMock()
    damages = [SimpleNamespace(id=1)]

    with patch(
        "app.services.damage_service.DamageRepository.get_all",
        return_value=damages,
    ):
        result = DamageService.get_all(
            db, make_user("admin")
        )

    assert result == damages


def test_get_all_invalid_role_forbidden():
    db = MagicMock()

    with pytest.raises(HTTPException) as exc:
        DamageService.get_all(db, make_user("other"))

    assert exc.value.status_code == 403


def test_get_all_customer_only_accessible_damage():
    db = MagicMock()

    damage1 = SimpleNamespace(id=1, inspection_id=10)
    damage2 = SimpleNamespace(id=2, inspection_id=20)

    with patch(
        "app.services.damage_service.DamageRepository.get_all",
        return_value=[damage1, damage2],
    ), patch(
        "app.services.damage_service.InspectionService.get_by_id",
        side_effect=[
            SimpleNamespace(id=10),
            HTTPException(status_code=403, detail="Forbidden"),
        ],
    ):
        result = DamageService.get_all(
            db, make_user("customer")
        )

    assert result == [damage1]


def test_get_by_inspection():
    db = MagicMock()
    damages = [SimpleNamespace(id=1)]

    query = MagicMock()
    query.filter.return_value = query
    query.all.return_value = damages
    db.query.return_value = query

    with patch(
        "app.services.damage_service.InspectionService.get_by_id",
        return_value=SimpleNamespace(id=1),
    ):
        result = DamageService.get_by_inspection(
            db, 1, make_user("admin")
        )

    assert result == damages


def test_update_damage_customer_forbidden():
    db = MagicMock()

    with pytest.raises(HTTPException) as exc:
        DamageService.update(
            db,
            1,
            make_data(),
            make_user("customer"),
        )

    assert exc.value.status_code == 403


def test_update_damage_invalid_severity():
    db = MagicMock()
    damage = SimpleNamespace(id=1)

    with patch.object(
        DamageService,
        "get_by_id",
        return_value=damage,
    ):
        with pytest.raises(HTTPException) as exc:
            DamageService.update(
                db,
                1,
                make_data(severity="invalid"),
                make_user("admin"),
            )

    assert exc.value.status_code == 400


def test_update_damage_invalid_status():
    db = MagicMock()
    damage = SimpleNamespace(id=1)

    with patch.object(
        DamageService,
        "get_by_id",
        return_value=damage,
    ):
        with pytest.raises(HTTPException) as exc:
            DamageService.update(
                db,
                1,
                make_data(status="invalid"),
                make_user("admin"),
            )

    assert exc.value.status_code == 400


def test_update_damage_resolved_sets_timestamp():
    db = MagicMock()
    damage = SimpleNamespace(id=1)
    expected = SimpleNamespace(id=1)

    with patch.object(
        DamageService,
        "get_by_id",
        return_value=damage,
    ), patch(
        "app.services.damage_service.DamageRepository.update",
        return_value=expected,
    ) as repository_update:
        result = DamageService.update(
            db,
            1,
            make_data(status="resolved"),
            make_user("admin"),
        )

    assert result == expected

    update_data = repository_update.call_args.args[2]
    assert update_data["resolved_at"] is not None


def test_update_damage_under_repair_clears_resolved_timestamp():
    db = MagicMock()
    damage = SimpleNamespace(id=1)

    with patch.object(
        DamageService,
        "get_by_id",
        return_value=damage,
    ), patch(
        "app.services.damage_service.DamageRepository.update",
        return_value=damage,
    ) as repository_update:
        DamageService.update(
            db,
            1,
            make_data(status="under_repair"),
            make_user("admin"),
        )

    update_data = repository_update.call_args.args[2]
    assert update_data["resolved_at"] is None

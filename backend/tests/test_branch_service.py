
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.services.branch_service import BranchService


def test_create_branch():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    data = SimpleNamespace(
        branch_code=" chn01 ",
        model_dump=lambda: {
            "branch_name": "Chennai Branch",
            "branch_code": " chn01 "
        }
    )

    result = BranchService.create(db, data)

    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)
    assert result.branch_code == "CHN01"


def test_create_duplicate_branch():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = object()

    data = SimpleNamespace(
        branch_code="chn01",
        model_dump=lambda: {"branch_code": "chn01"}
    )

    with pytest.raises(ValueError, match="Branch code already exists"):
        BranchService.create(db, data)

    db.add.assert_not_called()


def test_get_all_branches():
    db = MagicMock()

    BranchService.get_all(db, skip=0, limit=10)

    db.query.return_value.offset.return_value.limit.return_value.all.assert_called_once()


def test_get_branch_by_id():
    db = MagicMock()

    BranchService.get_by_id(db, branch_id=1)

    db.query.return_value.filter.return_value.first.assert_called_once()


def test_update_branch():
    db = MagicMock()

    branch = SimpleNamespace(
        id=1,
        branch_name="Old Branch",
        branch_code="OLD01",
        is_active=True
    )

    data = SimpleNamespace(
        model_dump=lambda exclude_unset=True: {
            "branch_name": "New Branch"
        }
    )

    result = BranchService.update(db, branch, data)

    assert result.branch_name == "New Branch"
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(branch)


def test_update_branch_code():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    branch = SimpleNamespace(
        id=1,
        branch_name="Chennai",
        branch_code="OLD01",
        is_active=True
    )

    data = SimpleNamespace(
        model_dump=lambda exclude_unset=True: {
            "branch_code": "chn02"
        }
    )

    result = BranchService.update(db, branch, data)

    assert result.branch_code == "CHN02"
    db.commit.assert_called_once()


def test_update_duplicate_branch_code():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = object()

    branch = SimpleNamespace(id=1, branch_code="OLD01")

    data = SimpleNamespace(
        model_dump=lambda exclude_unset=True: {
            "branch_code": "chn02"
        }
    )

    with pytest.raises(ValueError, match="Branch code already exists"):
        BranchService.update(db, branch, data)


def test_cannot_deactivate_branch_with_staff():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None
    db.query.return_value.filter.return_value.count.return_value = 2

    branch = SimpleNamespace(
        id=1,
        branch_code="CHN01",
        is_active=True
    )

    data = SimpleNamespace(
        model_dump=lambda exclude_unset=True: {
            "is_active": False
        }
    )

    with pytest.raises(
        ValueError,
        match="Cannot deactivate branch while staff are assigned"
    ):
        BranchService.update(db, branch, data)

    db.commit.assert_not_called()


def test_deactivate_branch_without_staff():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None
    db.query.return_value.filter.return_value.count.return_value = 0

    branch = SimpleNamespace(
        id=1,
        branch_code="CHN01",
        is_active=True
    )

    data = SimpleNamespace(
        model_dump=lambda exclude_unset=True: {
            "is_active": False
        }
    )

    result = BranchService.update(db, branch, data)

    assert result.is_active is False
    db.commit.assert_called_once()

import pytest

from src.manager import Manager
from src.models import ApartmentEvent, ApartmentSettlement, Parameters


@pytest.fixture
def manager():
    manager = Manager(Parameters())
    manager.load_additional_data()
    return manager


def test_load_apartment_events(manager):
    assert len(manager.apartment_events) == 3
    for event in manager.apartment_events:
        assert isinstance(event, ApartmentEvent)
        assert event.apartment in manager.apartments
        assert event.solved is False


def test_apartment_events_report_only_unsolved(manager):
    manager.apartment_events[0].solved = True

    unsolved = manager.generate_apartment_events_report("apart-polanka")
    all_events = manager.generate_apartment_events_report("apart-polanka", only_unsolved=False)

    assert len(unsolved) == 2
    assert len(all_events) == 3
    assert all(not event.solved for event in unsolved)


def test_apartment_events_report_invalid_apartment(manager):
    with pytest.raises(ValueError, match="Apartment key does not exist"):
        manager.generate_apartment_events_report("apart-invalid")


def test_invalid_month_raises_error(manager):
    settlement = ApartmentSettlement(
        key="apart-polanka-2025-13",
        apartment="apart-polanka",
        year=2025,
        month=13,
        total_due_pln=0.0,
    )
    with pytest.raises(ValueError, match="Month must be between 1 and 12"):
        manager.get_settlement("apart-polanka", 2025, 13)
    with pytest.raises(ValueError, match="Month must be between 1 and 12"):
        manager.create_tenants_settlements(settlement)
    with pytest.raises(ValueError, match="Month must be between 1 and 12"):
        manager.get_debtors("apart-polanka", 2025, 0)
    with pytest.raises(ValueError, match="Month must be between 1 and 12"):
        manager.has_any_bills("apart-polanka", 2025, 13)


def test_unknown_apartment(manager):
    settlement = ApartmentSettlement(
        key="apart-invalid-2025-1",
        apartment="apart-invalid",
        year=2025,
        month=1,
        total_due_pln=0.0,
    )
    assert manager.get_settlement("apart-invalid", 2025, 1) is None
    assert manager.create_tenants_settlements(settlement) is None
    with pytest.raises(ValueError, match="Apartment key does not exist"):
        manager.has_any_bills("apart-invalid", 2025, 1)

from types import SimpleNamespace
from pathlib import Path
import sys

from sc2.ids.unit_typeid import UnitTypeId as UnitID
from sc2.position import Point2

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ares-sc2" / "src"))
from bot.managers.production_manager import ProductionManager


def test_carrier_battery_cap_counts_existing_and_pending_per_base():
    main, natural = Point2((10, 10)), Point2((50, 50))
    manager = object.__new__(ProductionManager)
    manager._flow = SimpleNamespace(name="carrier")
    manager.ai = SimpleNamespace(
        start_location=main,
        townhalls=[SimpleNamespace(position=main), SimpleNamespace(position=natural)],
        structures=[SimpleNamespace(type_id=UnitID.SHIELDBATTERY, position=main)],
    )
    manager._pending_near = lambda sid, pos, radius: int(pos == natural)

    assert manager._dispatch_structure(UnitID.SHIELDBATTERY, main) == "base_battery_cap"
    assert manager._dispatch_structure(UnitID.SHIELDBATTERY, natural) == "base_battery_cap"
    # closest_to can target an expansion even when the placement pool is the main.
    assert manager._dispatch_structure(
        UnitID.SHIELDBATTERY, main, closest_to=natural
    ) == "base_battery_cap"

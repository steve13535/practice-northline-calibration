"""Reference data for a local copy of the workshop."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Asset:
    account: str
    tag: str
    serial: str
    description: str
    unit: str
    tolerance: Decimal
    months: int


CUSTOMERS = {
    "MERE": "Merewater Engineering",
    "FELL": "Fellside Cold Stores",
    "ASTR": "Aster Pump Works",
    "ORCH": "Orchard Packaging",
}

ASSETS = [
    Asset("MERE", "PG-14", "GP-7741", "Line pressure gauge", "bar", Decimal("0.05"), 12),
    Asset("MERE", "DT-03", "DT-9200", "Bench dial indicator", "mm", Decimal("0.02"), 6),
    Asset("MERE", "TW-11", "TW-9952", "Assembly torque wrench", "Nm", Decimal("0.5"), 12),
    Asset("FELL", "TH-02", "FM-4820", "Chiller return probe", "degC", Decimal("0.20"), 6),
    Asset("FELL", "TH-09", "FM-4866", "Cold-room reference probe", "degC", Decimal("0.10"), 6),
    Asset("FELL", "PT-01", "FM-7004", "Defrost pressure tester", "bar", Decimal("0.05"), 12),
    Asset("ASTR", "PG-14", "AP-6108", "Pump skid pressure gauge", "bar", Decimal("0.10"), 12),
    Asset("ASTR", "DT-21", "AP-2708", "Shaft runout indicator", "mm", Decimal("0.025"), 6),
    Asset("ASTR", "TW-06", "AP-9133", "Flange torque wrench", "Nm", Decimal("0.40"), 12),
    Asset("ORCH", "BL-04", "OP-8818", "Checkweigher balance", "g", Decimal("0.50"), 12),
    Asset("ORCH", "TH-07", "OP-6603", "Sealer temperature probe", "degC", Decimal("0.30"), 3),
    Asset("ORCH", "CL-12", "OP-3321", "Inspection calliper", "mm", Decimal("0.03"), 6),
]

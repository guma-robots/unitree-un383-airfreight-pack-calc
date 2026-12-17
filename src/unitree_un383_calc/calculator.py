"""UN38.3 / IATA lithium battery airfreight and crate weight calculator."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import math
from typing import Any, Dict, List, Optional, Tuple

from .models import RobotBatteryProfile, get_battery_profile


PACKAGING_MODES = ("contained", "with_equipment", "standalone")


@dataclass
class AirfreightAssessment:
    robot_profile: str
    unit_count: int
    battery_count: int
    packaging_mode: str
    un_number: str
    iata_pi: str
    iata_section: str
    aircraft_mode: str  # PASSENGER_OR_CAO | CARGO_AIRCRAFT_ONLY | OVERPACK_SPLIT_REQUIRED
    pack_wh: float
    energy_density_wh_per_kg: float
    net_battery_kg: float
    soc_pct: float
    gross_weight_kg: float
    volumetric_weight_air_kg: float
    volumetric_weight_courier_kg: float
    chargeable_weight_air_kg: float
    crate_cm: Tuple[int, int, int]
    status: str  # PASS | WARN | REJECT
    warnings: List[str] = field(default_factory=list)
    reject_reasons: List[str] = field(default_factory=list)
    required_documents: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_text(self) -> str:
        dims = "x".join(str(d) for d in self.crate_cm)
        lines = [
            f"Unitree UN38.3 Airfreight Assessment [{self.status}]",
            f"  Model / Units      : {self.robot_profile} x{self.unit_count} | batteries={self.battery_count} ({self.packaging_mode})",
            f"  UN / IATA Class    : {self.un_number} | {self.iata_pi} {self.iata_section} | {self.aircraft_mode}",
            f"  Pack Wh & Density  : {self.pack_wh:.1f} Wh ({self.energy_density_wh_per_kg:.1f} Wh/kg) | net battery={self.net_battery_kg:.2f} kg | SOC={self.soc_pct:.1f}%",
            f"  Crate ({dims} cm)  : gross={self.gross_weight_kg:.2f} kg | vol(6000)={self.volumetric_weight_air_kg:.2f} kg | chargeable={self.chargeable_weight_air_kg:.2f} kg",
            f"  Courier Vol(5000)  : {self.volumetric_weight_courier_kg:.2f} kg",
            f"  Required Docs      : {', '.join(self.required_documents)}",
        ]
        for w in self.warnings:
            lines.append(f"  [WARN]   {w}")
        for r in self.reject_reasons:
            lines.append(f"  [REJECT] {r}")
        return "\n".join(lines)


def _require_positive_finite(name: str, val: float) -> None:
    if not math.isfinite(val) or val <= 0.0:
        raise ValueError(f"{name} must be finite and > 0 (got {val}).")


def calculate_shipment(
    profile_name: str,
    *,
    unit_count: int = 1,
    battery_count: Optional[int] = None,
    packaging_mode: str = "with_equipment",
    soc_pct: float = 28.0,
    crate_cm: Optional[Tuple[int, int, int]] = None,
    crate_tare_kg: Optional[float] = None,
    pack_wh_override: Optional[float] = None,
    pack_mass_override_kg: Optional[float] = None,
) -> AirfreightAssessment:
    """Compute UN38.3 / IATA PI965-967 rules and crate chargeable weight."""
    prof: RobotBatteryProfile = get_battery_profile(profile_name)
    mode = packaging_mode.strip().lower()
    if mode not in PACKAGING_MODES:
        raise ValueError(f"packaging_mode must be one of {PACKAGING_MODES} (got '{packaging_mode}').")

    if unit_count < 0:
        raise ValueError("unit_count must be >= 0.")
    if mode != "standalone" and unit_count < 1:
        raise ValueError("unit_count must be >= 1 unless packaging_mode='standalone'.")

    batt_count = battery_count if battery_count is not None else max(unit_count, 1)
    if batt_count < 1:
        raise ValueError("battery_count must be >= 1.")

    if not math.isfinite(soc_pct) or soc_pct < 0.0 or soc_pct > 100.0:
        raise ValueError(f"soc_pct must be finite in 0..100 (got {soc_pct}).")

    pack_wh = float(pack_wh_override if pack_wh_override is not None else prof.pack_wh)
    pack_mass_kg = float(pack_mass_override_kg if pack_mass_override_kg is not None else prof.pack_mass_kg)
    _require_positive_finite("pack_wh", pack_wh)
    _require_positive_finite("pack_mass_kg", pack_mass_kg)

    dims = crate_cm or prof.default_crate_cm
    if len(dims) != 3 or any(d <= 0 for d in dims):
        raise ValueError(f"crate_cm must have 3 positive integers in cm (got {dims}).")

    tare_kg = float(crate_tare_kg if crate_tare_kg is not None else (prof.default_crate_tare_kg if mode != "standalone" else 2.5))
    if not math.isfinite(tare_kg) or tare_kg < 0.0:
        raise ValueError(f"crate_tare_kg must be finite and >= 0 (got {tare_kg}).")

    energy_density = pack_wh / pack_mass_kg
    net_battery_kg = pack_mass_kg * batt_count
    robot_dry_total = 0.0 if mode == "standalone" else (prof.robot_dry_kg * unit_count)
    gross_kg = robot_dry_total + net_battery_kg + tare_kg

    vol_cm3 = float(dims[0] * dims[1] * dims[2])
    vol_air_kg = vol_cm3 / 6000.0
    vol_courier_kg = vol_cm3 / 5000.0
    chargeable_air_kg = max(gross_kg, vol_air_kg)

    un_number = "UN3480" if mode == "standalone" else "UN3481"
    iata_pi = {"standalone": "PI965", "with_equipment": "PI966", "contained": "PI967"}[mode]
    iata_section = "Section I (Class 9)" if pack_wh > 100.0 else "Section II (<=100 Wh)"

    warnings: List[str] = []
    reject_reasons: List[str] = []

    # SOC checks (IATA 2026 mandates <=30% SOC on UN3480 PI965 and UN3481 PI966 >2.7Wh; advised for PI967)
    if soc_pct > 30.0:
        if mode in {"standalone", "with_equipment"}:
            reject_reasons.append(
                f"Battery SOC {soc_pct:.1f}% > 30.0% IATA airfreight ceiling for {un_number} {iata_pi}."
            )
        else:
            warnings.append(
                f"Battery SOC {soc_pct:.1f}% > 30.0%; discharge to 25-30% before air pickup to prevent carrier rejection."
            )
    elif soc_pct < 15.0:
        warnings.append(f"Battery SOC {soc_pct:.1f}% < 15.0%; deep-sleep risk during multi-week transit.")

    # Net battery mass gates per package: 5 kg Passenger limit, 35 kg Cargo Aircraft Only (CAO) limit
    if net_battery_kg > 35.0:
        aircraft_mode = "OVERPACK_SPLIT_REQUIRED"
        reject_reasons.append(
            f"Net battery mass {net_battery_kg:.2f} kg exceeds 35.0 kg IATA Cargo Aircraft Only per-package ceiling; split into multiple DG boxes."
        )
    elif mode == "standalone":
        aircraft_mode = "CARGO_AIRCRAFT_ONLY"
        warnings.append("UN3480 PI965 standalone batteries are Cargo Aircraft Only (CAO), forbidden on passenger flights.")
    elif net_battery_kg > 5.0:
        aircraft_mode = "CARGO_AIRCRAFT_ONLY"
        warnings.append(
            f"Net battery mass {net_battery_kg:.2f} kg > 5.0 kg passenger limit; book Cargo Aircraft Only (CAO) or split spare packs."
        )
    else:
        aircraft_mode = "PASSENGER_OR_CAO"

    if energy_density > 220.0:
        warnings.append(
            f"Calculated pack density {energy_density:.1f} Wh/kg is unusually high; re-check physical pack mass and Wh label."
        )

    docs = [
        "UN38.3 Test Summary (Manufacturer)",
        "MSDS / Transport Safety Sheet (2026)",
        "SOC <= 30% Signed Declaration",
        "Insulated Terminal & Short-Circuit Photo",
    ]
    if pack_wh > 100.0:
        docs.append(f"IATA Shipper's Declaration for Dangerous Goods ({un_number} {iata_pi} Section I)")
    if aircraft_mode != "PASSENGER_OR_CAO":
        docs.append("Cargo Aircraft Only (CAO) Orange Label")

    status = "REJECT" if reject_reasons else ("WARN" if warnings else "PASS")

    return AirfreightAssessment(
        robot_profile=prof.name,
        unit_count=unit_count,
        battery_count=batt_count,
        packaging_mode=mode,
        un_number=un_number,
        iata_pi=iata_pi,
        iata_section=iata_section,
        aircraft_mode=aircraft_mode,
        pack_wh=round(pack_wh, 2),
        energy_density_wh_per_kg=round(energy_density, 2),
        net_battery_kg=round(net_battery_kg, 2),
        soc_pct=round(soc_pct, 1),
        gross_weight_kg=round(gross_kg, 2),
        volumetric_weight_air_kg=round(vol_air_kg, 2),
        volumetric_weight_courier_kg=round(vol_courier_kg, 2),
        chargeable_weight_air_kg=round(chargeable_air_kg, 2),
        crate_cm=dims,
        status=status,
        warnings=warnings,
        reject_reasons=reject_reasons,
        required_documents=docs,
    )


def generate_packing_list_markdown(assessment: AirfreightAssessment) -> str:
    """Render a forwarder-ready Markdown packing summary table."""
    prof = get_battery_profile(assessment.robot_profile)
    dims = f"{assessment.crate_cm[0]} x {assessment.crate_cm[1]} x {assessment.crate_cm[2]} cm"
    lines = [
        f"## Forwarder Packing Summary — `{assessment.robot_profile}` ({assessment.status})",
        "",
        "| Field | Value |",
        "| :--- | :--- |",
        f"| Robot HS Code (Reference) | `{prof.default_hs_robot}` (Confirm broker tariff) |",
        f"| Battery HS Code (Spares) | `8507.60` (Lithium-ion pack) |",
        f"| UN Classification | `{assessment.un_number}` · `{assessment.iata_pi}` · `{assessment.iata_section}` |",
        f"| Aircraft Eligibility | `{assessment.aircraft_mode}` |",
        f"| Battery Specs | `{assessment.battery_count}` pack(s) × `{assessment.pack_wh:.1f} Wh` (`{assessment.net_battery_kg:.2f} kg` net, `{assessment.energy_density_wh_per_kg:.1f} Wh/kg`, SOC `{assessment.soc_pct:.1f}%`) |",
        f"| Crate Dimensions | `{dims}` |",
        f"| Gross / Volumetric (6000) | `{assessment.gross_weight_kg:.2f} kg` / `{assessment.volumetric_weight_air_kg:.2f} kg` |",
        f"| Air Chargeable Weight | **`{assessment.chargeable_weight_air_kg:.2f} kg`** (Courier `/5000`: `{assessment.volumetric_weight_courier_kg:.2f} kg`) |",
        "",
        "### Mandatory Pre-Tender Documents",
    ]
    for doc in assessment.required_documents:
        lines.append(f"- {doc}")
    return "\n".join(lines)

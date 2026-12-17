"""Reference battery pack and crate profiles for Unitree robots.

Note: Nominal Wh, battery mass, and crate sizes are planning baselines.
Always verify the physical UN38.3 Test Summary and label before booking cargo.
"""

from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass(frozen=True)
class RobotBatteryProfile:
    name: str
    robot_dry_kg: float
    pack_wh: float
    pack_mass_kg: float
    default_crate_cm: Tuple[int, int, int]
    default_crate_tare_kg: float
    default_hs_robot: str
    notes: str


BATTERY_PROFILES: Dict[str, RobotBatteryProfile] = {
    "go2-edu": RobotBatteryProfile(
        name="go2-edu",
        robot_dry_kg=13.5,
        pack_wh=432.0,
        pack_mass_kg=2.3,
        default_crate_cm=(78, 48, 44),
        default_crate_tare_kg=6.5,
        default_hs_robot="8479.50",
        notes="Unitree Go2 EDU long-endurance pack (432 Wh > 100 Wh => Class 9 UN3481/UN3480).",
    ),
    "r1-a7": RobotBatteryProfile(
        name="r1-a7",
        robot_dry_kg=23.0,
        pack_wh=144.4,
        pack_mass_kg=1.4,
        default_crate_cm=(108, 56, 46),
        default_crate_tare_kg=11.0,
        default_hs_robot="8479.50",
        notes="Unitree R1 modular pack (~144 Wh > 100 Wh; check spare UN3480 PI965 CAO vs PI966).",
    ),
    "g1-edu": RobotBatteryProfile(
        name="g1-edu",
        robot_dry_kg=33.0,
        pack_wh=421.2,
        pack_mass_kg=2.9,
        default_crate_cm=(132, 62, 52),
        default_crate_tare_kg=14.5,
        default_hs_robot="8479.50",
        notes="Unitree G1 EDU 421 Wh Li-ion pack (>100 Wh Class 9; keep SOC <= 30% for air cargo).",
    ),
    "b2-industrial": RobotBatteryProfile(
        name="b2-industrial",
        robot_dry_kg=47.2,
        pack_wh=2268.0,
        pack_mass_kg=12.8,
        default_crate_cm=(118, 66, 62),
        default_crate_tare_kg=18.0,
        default_hs_robot="8479.50",
        notes="Unitree B2 high-capacity 2268 Wh pack (>5 kg net battery => Cargo Aircraft Only PI966/PI967).",
    ),
    "h2-humanoid": RobotBatteryProfile(
        name="h2-humanoid",
        robot_dry_kg=62.0,
        pack_wh=1100.0,
        pack_mass_kg=8.5,
        default_crate_cm=(165, 72, 60),
        default_crate_tare_kg=22.0,
        default_hs_robot="8479.50",
        notes="Unitree H2 full-size humanoid (>5 kg net battery => Cargo Aircraft Only; split spares <= 35 kg/box).",
    ),
}


def get_battery_profile(name: str) -> RobotBatteryProfile:
    key = name.strip().lower()
    if key not in BATTERY_PROFILES:
        valid = ", ".join(sorted(BATTERY_PROFILES.keys()))
        raise ValueError(f"Unknown robot profile '{name}'. Choose from: {valid}")
    return BATTERY_PROFILES[key]

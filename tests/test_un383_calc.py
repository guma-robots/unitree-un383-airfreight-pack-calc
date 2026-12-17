"""Unit tests for unitree-un383-calc."""

import json
import math
from pathlib import Path
import tempfile
import unittest

from unitree_un383_calc.calculator import calculate_shipment, generate_packing_list_markdown
from unitree_un383_calc.cli import main as cli_main


class TestUnitreeUn383Calc(unittest.TestCase):
    def test_g1_edu_single_unit_with_equipment_passes(self) -> None:
        res = calculate_shipment("g1-edu", unit_count=1, battery_count=1, packaging_mode="with_equipment", soc_pct=28.0)
        self.assertEqual(res.status, "PASS")
        self.assertEqual(res.un_number, "UN3481")
        self.assertEqual(res.iata_pi, "PI966")
        self.assertEqual(res.aircraft_mode, "PASSENGER_OR_CAO")
        self.assertAlmostEqual(res.energy_density_wh_per_kg, 421.2 / 2.9, places=1)

    def test_high_soc_rejected_on_pi966_and_pi965(self) -> None:
        res_966 = calculate_shipment("go2-edu", packaging_mode="with_equipment", soc_pct=45.0)
        self.assertEqual(res_966.status, "REJECT")
        self.assertTrue(any("30.0%" in r for r in res_966.reject_reasons))

        res_965 = calculate_shipment("r1-a7", unit_count=0, battery_count=2, packaging_mode="standalone", soc_pct=35.0)
        self.assertEqual(res_965.status, "REJECT")
        self.assertEqual(res_965.un_number, "UN3480")
        self.assertEqual(res_965.iata_pi, "PI965")

    def test_high_soc_warns_only_when_contained_inside_equipment(self) -> None:
        res = calculate_shipment("go2-edu", packaging_mode="contained", soc_pct=42.0)
        self.assertEqual(res.status, "WARN")
        self.assertEqual(res.iata_pi, "PI967")

    def test_b2_and_h2_require_cargo_aircraft_only(self) -> None:
        res_b2 = calculate_shipment("b2-industrial", soc_pct=25.0)
        self.assertEqual(res_b2.status, "WARN")
        self.assertEqual(res_b2.aircraft_mode, "CARGO_AIRCRAFT_ONLY")
        self.assertIn("Cargo Aircraft Only (CAO) Orange Label", res_b2.required_documents)

        res_h2 = calculate_shipment("h2-humanoid", soc_pct=28.0)
        self.assertEqual(res_h2.aircraft_mode, "CARGO_AIRCRAFT_ONLY")

    def test_net_battery_over_35kg_rejected_for_split(self) -> None:
        res = calculate_shipment("b2-industrial", unit_count=1, battery_count=3, packaging_mode="with_equipment", soc_pct=25.0)
        self.assertEqual(res.status, "REJECT")
        self.assertEqual(res.aircraft_mode, "OVERPACK_SPLIT_REQUIRED")
        self.assertTrue(any("35.0 kg" in r for r in res.reject_reasons))

    def test_volumetric_vs_gross_chargeable_weight(self) -> None:
        # 132 x 62 x 52 = 425,568 cm^3 -> /6000 = 70.93 kg (> 50.4 kg gross)
        res = calculate_shipment("g1-edu", crate_cm=(132, 62, 52), soc_pct=28.0)
        self.assertAlmostEqual(res.volumetric_weight_air_kg, 70.93, places=2)
        self.assertAlmostEqual(res.volumetric_weight_courier_kg, 85.11, places=2)
        self.assertAlmostEqual(res.chargeable_weight_air_kg, 70.93, places=2)

    def test_low_soc_deep_sleep_warning(self) -> None:
        res = calculate_shipment("r1-a7", soc_pct=10.0)
        self.assertEqual(res.status, "WARN")
        self.assertTrue(any("15.0%" in w for w in res.warnings))

    def test_nan_and_out_of_range_inputs_fail_closed(self) -> None:
        with self.assertRaises(ValueError):
            calculate_shipment("g1-edu", soc_pct=math.nan)
        with self.assertRaises(ValueError):
            calculate_shipment("g1-edu", soc_pct=105.0)
        with self.assertRaises(ValueError):
            calculate_shipment("g1-edu", pack_wh_override=-10.0)
        with self.assertRaises(ValueError):
            calculate_shipment("g1-edu", packaging_mode="parcel")

    def test_markdown_packlist_contains_hs_and_chargeable_weight(self) -> None:
        res = calculate_shipment("go2-edu", soc_pct=27.0)
        md = generate_packing_list_markdown(res)
        self.assertIn("8479.50", md)
        self.assertIn("8507.60", md)
        self.assertIn("UN3481", md)
        self.assertIn("PI966", md)

    def test_cli_calc_json_and_strict_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_p = Path(tmp) / "g1.json"
            rc = cli_main(["calc", "--profile", "g1-edu", "--soc", "28", "--format", "json", "--out", str(out_p)])
            self.assertEqual(rc, 0)
            payload = json.loads(out_p.read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "PASS")

        self.assertEqual(cli_main(["calc", "--profile", "g1-edu", "--soc", "50"]), 1)
        self.assertEqual(cli_main(["calc", "--profile", "b2-industrial", "--soc", "25"]), 0)
        self.assertEqual(cli_main(["calc", "--profile", "b2-industrial", "--soc", "25", "--strict"]), 2)

    def test_cli_packlist_and_demo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            md_path = Path(tmp) / "pack.md"
            rc = cli_main(["packlist", "--profile", "r1-a7", "--crate-cm", "110x60x50", "--out", str(md_path)])
            self.assertEqual(rc, 0)
            self.assertIn("110 x 60 x 50 cm", md_path.read_text(encoding="utf-8"))

        self.assertEqual(cli_main(["demo", "--profile", "go2-edu"]), 0)

    def test_unknown_profile_raises(self) -> None:
        with self.assertRaises(ValueError):
            calculate_shipment("unknown-model")


if __name__ == "__main__":
    unittest.main()

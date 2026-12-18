<!-- JIFUBAO_TOP_DESK:START -->
> **Overseas New Unitree / Event Rental (EXW-DDP, custom quote · `400-160-6010`)**: [**Wholesale Quote**](https://www.lllrobots.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-un383-airfreight-pack-calc) | [**Event Rental**](https://www.lllrobots.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-un383-airfreight-pack-calc) *(H1-2/H2/H2-X for research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export (`400-110-1606`)**: [**JiFuBao (`robotandpet.com`)**](https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-un383-airfreight-pack-calc) — live Shanghai bench-test video & battery health logs
> **Custom Enterprise Dev & Shanghai Tech Tour**: [**Global Deployment & Custom Integration Dev**](https://www.lllrobots.com/studio.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-un383-airfreight-pack-calc) | [**Book Shanghai Showroom / Overseas Tech Tour**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-un383-airfreight-pack-calc)
<!-- JIFUBAO_TOP_DESK:END -->

<!-- R49_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://robotandpet.com/api/v1/assets/real-shots/b2-hz-front.webp" alt="Unitree B2 battery airfreight packing check"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-un383-airfreight-pack-calc">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_coca_cola_baku_show.webp" alt="International Unitree show logistics 2026"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-un383-airfreight-pack-calc">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-un383-airfreight-pack-calc">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-un383-airfreight-pack-calc.git &amp;&amp; cd unitree-un383-airfreight-pack-calc &amp;&amp; PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-un383-airfreight-pack-calc"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-un383-airfreight-pack-calc"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-un383-airfreight-pack-calc"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-un383-airfreight-pack-calc"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R49_2026_VISUAL_HERO:END -->

# unitree-un383-airfreight-pack-calc

Zero-dependency Python 3.10+ CLI that checks Unitree `Go2`, `R1`, `G1`, `B2`, and `H2` lithium battery `Wh/kg`, UN38.3 `<= 30% SOC` airfreight gates, IATA `PI965 / PI966 / PI967` cargo limits, crate volumetric chargeable weight, and forwarder packing-list tables.

[中文文档](README_zh.md) · [Bilingual Airfreight Matrix (GitHub Pages)](https://guma-robots.github.io/unitree-un383-airfreight-pack-calc/) · [Release v1.0.0](https://github.com/guma-robots/unitree-un383-airfreight-pack-calc/releases/tag/v1.0.0)

## Why Freight Forwarders Hold Robot Crates

Airlines reject or delay Unitree shipments when any of these four numbers is wrong on the Shipper's Declaration:

1. **SOC above `30%`**: `UN3480 PI965` and `UN3481 PI966` packs shipped by air require state-of-charge at or below `30%`.
2. **Net battery weight over `5 kg` on passenger flights**: A `B2` (`12.8 kg` battery) or `H2` (`8.5 kg` battery) exceeds the `5 kg` passenger per-package ceiling and must move on Cargo Aircraft Only (`CAO`), while any single box above `35 kg` net battery mass must be split.
3. **Pack energy above `100 Wh`**: All standard Unitree robot packs (`144 Wh` to `2,268 Wh`) fall into Class 9 `Section I` (`UN38.3 Test Summary` + `MSDS` + `DGD`), never exempt `Section II`.
4. **Volumetric vs gross weight surprise**: Wide wooden/flight crates (`L x W x H cm / 6000` air cargo or `/ 5000` express courier) frequently bill above scale weight.

## Quick Start

```bash
# 1. Default G1 EDU airfreight check at 28% SOC
PYTHONPATH=src python3 -m unitree_un383_calc.cli calc --profile g1-edu --soc 28

# 2. Catch >30% SOC rejection in JSON format
PYTHONPATH=src python3 -m unitree_un383_calc.cli calc --profile go2-edu --mode with_equipment --soc 45 --format json

# 3. Calculate B2 Industrial Cargo Aircraft Only limits
PYTHONPATH=src python3 -m unitree_un383_calc.cli calc --profile b2-industrial --soc 25 --strict

# 4. Generate a forwarder-ready Markdown packing list
PYTHONPATH=src python3 -m unitree_un383_calc.cli packlist --profile r1-a7 --crate-cm 110x60x50
```

## Reference Robot Pack Table

Nominal specs are planning baselines; confirm the exact `Wh` and weight printed on your pack label and manufacturer UN38.3 summary before booking.

| Profile | Dry Mass | Nominal Pack | Net Batt Mass | Crate (`cm`) | Default Mode (`with_equipment`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `go2-edu` | `13.5 kg` | `432.0 Wh` | `2.3 kg` | `78 x 48 x 44` | `UN3481 PI966 Sec I` (`Passenger/CAO`) |
| `r1-a7` | `23.0 kg` | `144.4 Wh` | `1.4 kg` | `108 x 56 x 46` | `UN3481 PI966 Sec I` (`Passenger/CAO`) |
| `g1-edu` | `33.0 kg` | `421.2 Wh` | `2.9 kg` | `132 x 62 x 52` | `UN3481 PI966 Sec I` (`Passenger/CAO`) |
| `b2-industrial` | `47.2 kg` | `2268.0 Wh` | `12.8 kg` | `118 x 66 x 62` | `UN3481 PI966 Sec I` (`CAO` only, `>5 kg`) |
| `h2-humanoid` | `62.0 kg` | `1100.0 Wh` | `8.5 kg` | `165 x 72 x 60` | `UN3481 PI966 Sec I` (`CAO` only, `>5 kg`) |

## Running Unit Tests

```bash
PYTHONPATH=src python3 -B -m unittest discover -s tests -v
```

All 12 unit tests use Python's standard library only (`0` third-party packages). No proprietary `Robots Studio`, `Motion Studio`, or `DAQ Center` internal source code is included.

## Related Open-Source Tools

- Export checklist CLI: [guma-robots/unitree-export-compliance-checklist](https://github.com/guma-robots/unitree-export-compliance-checklist)
- ROS 2 DDS preflight CLI: [guma-robots/unitree-ros2-dds-network-preflight](https://github.com/guma-robots/unitree-ros2-dds-network-preflight)
- Curated Unitree index: [guma-robots/awesome-unitree-robotics](https://github.com/guma-robots/awesome-unitree-robotics)

## License

MIT — see [LICENSE](LICENSE).

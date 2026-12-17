# Unitree UN38.3 & IATA Airfreight Gates (EN / ZH)

Reference matrix for `guma-robots/unitree-un383-airfreight-pack-calc` (`v1.0.0`, MIT).

| Gate / 检查项 | Pass / 通过 | Warn / 警告 | Reject / 拦截 |
| :--- | :--- | :--- | :--- |
| SOC Ceiling | `15.0% <= SOC <= 30.0%` | `< 15%` deep-sleep risk or `PI967 > 30%` | `SOC > 30.0%` on `PI965`/`PI966` |
| Net Battery Weight / Box | `<= 5.0 kg` (`Passenger/CAO`) | `5.0 < net <= 35.0 kg` (`CAO` only) or `PI965` | `net > 35.0 kg` (must split overpack) |
| IATA Wh Section | `<= 100 Wh` (`Sec II`) | `> 100 Wh` (`Sec I Class 9` DGD required) | `<= 0` or `NaN`/`Inf` |
| Chargeable Weight | `max(gross_kg, L*W*H/6000)` | Courier `L*W*H/5000` also printed | Negative or zero box dimensions |

## Logistics & Hardware Links

- Export & Customs Desk: [GUMA Robots (`lllrobots.com`)](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_un383_calc) · `400-160-6010` · `hi@lllrobots.com`
- Pre-Owned 48-Pt Inspected Robots: [JiFuBao (`robotandpet.com`)](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_un383_calc) · `400-110-1606` · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`

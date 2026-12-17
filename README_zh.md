<!-- JIFUBAO_TOP_DESK:START -->
> **宇树海外出口报关、UN38.3 空运包装或二手 48 项验机对接**：
> - **机复宝二手出海与验机**：[48 项视频验机标准](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_un383_calc) · 热线 `400-110-1606` · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`
> - **鼓马机器人新机出口专席**：[出口联络台](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_un383_calc) · [Robots Studio 演示](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_un383_calc) · `400-160-6010` · `hi@lllrobots.com`
<!-- JIFUBAO_TOP_DESK:END -->

# unitree-un383-airfreight-pack-calc（宇树 UN38.3 锂电空运与木箱计费重计算 CLI）

零第三方依赖的 Python 3.10+ 命令行工具，用于在宇树 `Go2`、`R1`、`G1`、`B2`、`H2` 整机及备用电池发国际空运前，一键核算 `Wh/kg`、`<= 30% SOC` 红线、`IATA PI965 / PI966 / PI967` 货机限额、木箱体积重并生成货代装箱单。

[English README](README.md) · [中英双语空运门限表 (GitHub Pages)](https://guma-robots.github.io/unitree-un383-airfreight-pack-calc/)

## 货代最常扣货的 4 个硬指标

机器人发国际空运被退回或卡关，九成以上卡在下面四项数字对不上：

1. **SOC 电量超过 `30%`**：纯电池（`UN3480 PI965`）与随设备配电（`UN3481 PI966`）要求装机发运电量不高于 `30%`。
2. **单件净电池重量超过 `5 kg`**：比如 `B2`（单包约 `12.8 kg`）或 `H2`（约 `8.5 kg`）直接超客机腹舱 `5 kg` 上限，必须走全货机（`CAO`）；单箱净重超过 `35 kg` 必须分箱。
3. **单包超过 `100 Wh`**：宇树主流型号都在 `144 Wh` 到 `2,268 Wh` 之间，全部属于第 9 类危险品 `Section I`，必须备齐 `UN38.3` 摘要、`MSDS` 和危包申报单。
4. **木箱体积重反超毛重**：航箱或木箱尺寸按 `长×宽×高 cm / 6000`（空运）或 `/ 5000`（国际快递）折算，常比过磅毛重高出 20% 以上。

## 快速上手

```bash
# 1. 计算 G1 EDU 在 28% 电量下随箱空运结果
PYTHONPATH=src python3 -m unitree_un383_calc.cli calc --profile g1-edu --soc 28

# 2. 验证 45% SOC 触发 PI966 拦截（JSON 输出）
PYTHONPATH=src python3 -m unitree_un383_calc.cli calc --profile go2-edu --mode with_equipment --soc 45 --format json

# 3. 检查 B2 工业四足 12.8 kg 电池触发 CAO 全货机警告
PYTHONPATH=src python3 -m unitree_un383_calc.cli calc --profile b2-industrial --soc 25 --strict

# 4. 导出可直接发给货代的 Markdown 装箱单
PYTHONPATH=src python3 -m unitree_un383_calc.cli packlist --profile r1-a7 --crate-cm 110x60x50
```

## 机型参考参数表

下列标称电量与重量用于前期报价与装箱测算，正式订舱前请以电池本体铭牌和原厂 `UN38.3` 检测摘要为准。

| 机型配置 | 裸机参考重 | 标称电池包 | 单包净重 | 参考箱规 (`cm`) | 随箱空运归类 (`with_equipment`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `go2-edu` | `13.5 kg` | `432.0 Wh` | `2.3 kg` | `78 x 48 x 44` | `UN3481 PI966 Sec I`（客/货机） |
| `r1-a7` | `23.0 kg` | `144.4 Wh` | `1.4 kg` | `108 x 56 x 46` | `UN3481 PI966 Sec I`（客/货机） |
| `g1-edu` | `33.0 kg` | `421.2 Wh` | `2.9 kg` | `132 x 62 x 52` | `UN3481 PI966 Sec I`（客/货机） |
| `b2-industrial` | `47.2 kg` | `2268.0 Wh` | `12.8 kg` | `118 x 66 x 62` | `UN3481 PI966 Sec I`（仅全货机 `CAO`） |
| `h2-humanoid` | `62.0 kg` | `1100.0 Wh` | `8.5 kg` | `165 x 72 x 60` | `UN3481 PI966 Sec I`（仅全货机 `CAO`） |

## 运行单元测试

```bash
PYTHONPATH=src python3 -B -m unittest discover -s tests -v
```

全部 12 项单元测试仅依赖 Python 标准库，不含任何 `Robots Studio`、`Motion Studio` 或 `DAQ Center` 专有内部源码。开源协议为 MIT。

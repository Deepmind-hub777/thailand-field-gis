# Public indicator dictionary · 公开指标字典

[Statistical Yearbook Thailand 2025](https://www.nso.go.th/public/e-book/Statistical-Yearbook/SYB-2025_webPage/File%20SYB/2025/Full/Statistical%20Yearbook%20Thailand%202025.pdf) · Records for all 77 provinces. Links, units, publisher, dates and review state are in [sources](../sources/registry.json). Publication year is distinct from measurement year.

| Layer | Table · PDF page | Field · interpretation |
|---|---|---|
| L1 | 21.4 · 621–623 | forestPct 森林面积占比，2024，百分数。直接使用林业部门表值，非地形高程，不以简化几何算面积 |
| L2 | 1.5 · 77–79 | registered 户籍登记人口，density 原表每平方公里人数，2024。不是常住人口或 eSTAR 分母 |
| L2 | 1.6 · 80–82 | municipal 2024 市辖区登记人口。对照页按同年同府 municipal / registered 换算百分比，非城市化率估计 |
| L2 / L7 | 10.14 · 342–344 | gppMillionBaht 当年价格府生产总值（百万泰铢），perCapitaBaht 人均府产值（泰铢，以原表预测人口为分母）。2021 修订、2022 列报、2023 初值。不能解释为收入或实际增长 |
| L6 | 5.10 · 245–247 | licensedSales2025 2025-03-17 ขย1 类现代药品销售许可证数，非药店、医院数量或可达性 |
| L6 | 6.5 · 257–259 | insured332024 2024 社保第33条参保人数。非全体参保者或保障缺口 |

## Reproduction & limits

From the repository root run `python tools/extract_nso.py /path/to/yearbook.pdf` using Poppler. The script pins the PDF SHA-256, verifies table headings, column counts and province names, and reconstructs 462 rows without writing them to the repository. Population is reconciled against sex and administrative-zone totals. 77 provinces total 65,951,210 registered residents, 22,629,249 municipal registrations, 19,206 licences and 12,081,112 section 33 insured persons. Gross provincial product sums differ from the published national values by 0, −4 and −3 million THB respectively. Preserve the published values without redistribution of residuals. Rounding may contribute. Do not backfill missing years, reuse a denominator from another source or infer service need from an absolute count.

These are selected public statistical facts and our own derived fields, not a redistribution of the Yearbook. No general reuse grant is presumed. Terms review remains pending before site release. The figures do not establish which services are available to any individual.

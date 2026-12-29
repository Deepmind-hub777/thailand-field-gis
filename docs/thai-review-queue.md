# 泰文四语境审核首轮台账

2026-12-30 · 主线 2b58ca3d19 · 范围为 #32–42。按各 PR 差异选取文献和页面，扫描对应提交的整份文件。继承的旧句会重复出现，不能逐行累加，也不能据此归责于当前稿件。七词取自下表 #32，命中只供定位。每次更新以最新提交重核。

| 稿件 | 提交 | 抽查文件 | 检索提示 | 审核状态 |
|---|---|---|---|---|
| [#32](https://github.com/Deepmind-hub777/thailand-field-gis/pull/32) | ef2f3606ac | docs/bangkok-faith.md、v05/bangkok.html | ทรงมีพระราชดำริ、โปรดให้、กวาดต้อน、เจ้าอาวาสวัดลำไทร、วินิจฉัยคำสอน、ปริมณฑล、ปี 2363 | 待补 |
| [#33](https://github.com/Deepmind-hub777/thailand-field-gis/pull/33) | c182fd5cb9 | 缓存脚本与测试 | 无读者正文，复核不适用依据 | 待核缓存版本 |
| [#34](https://github.com/Deepmind-hub777/thailand-field-gis/pull/34) | 3d83cb2581 | docs/bangkok-p1-readings.md | 未命中七词，仍需审读 | 待补 |
| [#35](https://github.com/Deepmind-hub777/thailand-field-gis/pull/35) | 7bc2eb4d63 | docs/maitrichit-history.md | 未命中七词，仍需审读 | 待补 |
| [#36](https://github.com/Deepmind-hub777/thailand-field-gis/pull/36) | e909588a41 | docs/bangkok-sapanluang-sathorn.md | 未命中七词，仍需审读 | 待补 |
| [#37](https://github.com/Deepmind-hub777/thailand-field-gis/pull/37) | d22937b582 | docs/sapanluang-1973.md | 未命中七词，仍需审读 | 待补 |
| [#38](https://github.com/Deepmind-hub777/thailand-field-gis/pull/38) | 3b1ccd5672 | docs/wattana-church-school.md | 未命中七词，仍需审读 | 待补 |
| [#39](https://github.com/Deepmind-hub777/thailand-field-gis/pull/39) | d7c2f5d36f | docs/christ-church-ecb.md | 未命中七词，仍需审读 | 待补 |
| [#40](https://github.com/Deepmind-hub777/thailand-field-gis/pull/40) | fb5ecc4574 | v05/bangkok.html | ทรงมีพระราชดำริ、โปรดให้、กวาดต้อน、เจ้าอาวาสวัดลำไทร、วินิจฉัยคำสอน、ปริมณฑล、ปี 2363 | 待补 |
| [#41](https://github.com/Deepmind-hub777/thailand-field-gis/pull/41) | 1641934347 | v05/bangkok.html | ทรงมีพระราชดำริ、โปรดให้、กวาดต้อน、เจ้าอาวาสวัดลำไทร、วินิจฉัยคำสอน、ปริมณฑล、ปี 2363 | 待补 |
| [#42](https://github.com/Deepmind-hub777/thailand-field-gis/pull/42) | 1a44499fd9 | docs/bangkok-baptist-networks.md、v05/bangkok.html | ทรงมีพระราชดำริ、โปรดให้、กวาดต้อน、เจ้าอาวาสวัดลำไทร、วินิจฉัยคำสอน、ปริมณฑล、ปี 2363 | 待补 |

## 按文本归并复核

- #32 → #33 → #40 → #41 → #42 逐级依赖。先校最早引入的段落，再比对下游是否覆盖。#34–39 逐份对照其文献与实际采用段落。#42 已附的局部清单仅覆盖本批入口与浸信会条目。
- 主线 v05/bangkok.html 中 กวาดต้อน 命中一次。先辨明被迁者、原居地、年代与强迫性质。保留被迫迁移的事实，制度背景须有史料。农卓区首次出现神父即明确天主教身份。引文、地名与公共分类分别处理。
- 主线 v05/index.html 的 ฤดูกาลที่ 共 6 处，分布在两季标题和导航。逐项复核 จากเตียง、แนวตรวจ、ทั้งสองนิกาย，统计年份与动态标签另查。
- 主线 v05/lessons.js 与 season01/lanna/th.txt 均有 เจ้าหลวงออกทัพไป。先核原文与现有录音，称谓注可放阅读旁注。若改朗读稿，同步复听、重核时间点及离线包，保留旧版回退。不得默认消耗配音额度。

## 执行

按照[四语境清单](thai-style-guide.md)逐项填写 PR 说明。既有 PR 在规范落入相应目标分支后需重新触发检查。若分支尚未包含工作流，由主编按同表人工把关。未完成人工泰语校阅的记录不得标为通过。

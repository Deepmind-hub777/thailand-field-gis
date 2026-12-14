# 曼谷区图与初到泰国四课实习 · v0.4 测试版

[曼谷 50 区](../bangkok.html) ｜ [四课实习](../index.html#orientation) ｜ [两篇三语点读](sg-s01-e01.zh-CN.md)

## 地图范围

曼谷在全国 77 个府级单元中仍仅占 TH-10 一项。市内六组依曼谷市政府 2567 年统计系统的 zones 划分，分别含 9、10、9、7、8、7 个区，不加入全国 NSO 五区汇总。行政区界用于研习。相邻区按简化区界的共同边线筛选，跨河相邻不保证有道路或桥梁。

- [曼谷市政府统计系统](https://monitor.bangkok.go.th/statistic/site/index?syear=2567) 的 2024 年逐区数据以泰文区名去掉 เขต 前缀连接，无缺失或重名。人口和面积逐行对照[年报](https://monitor.bangkok.go.th/statistic/site/download?syear=2567)表 3-6，注册人口合计 5,455,020，与表 3-1 和全国图曼谷值一致。区面积总计 1,568.65 km²。密度采用人口合计除以面积合计。表前摘要 3,488.09 与按表格计算约 3,477.53 有差异，区图采用后者。全国图保留原 NSO 口径。
- 市属学校和学生逐行核对表 4-2。2567 学年市属学校共 437 所，在校生 258,316 人。学生列按市教育局统计字段和表 4-1 总计交叉确认。不能与教育部所属学校互换。人口登记、学生数不表示平日人流或某一社区的信仰、就学需求。
- [GeoThai boundaries](https://github.com/GeoThai/boundaries) 2026.12.7 的 districts.geojson 取 province_code 10。边界经局部等距近似投影、取整，代表点位于各自区内。GeoThai, from OCHA COD-AB and the Royal Thai Survey Department. [署名与变更](bangkok-NOTICE.txt) · [CC BY 3.0 IGO](bangkok-CC-BY-3.0-IGO.txt)。[GeoThai/data](https://github.com/GeoThai/data) 的区码与 180 个แขวง名称依 district_code 关联，适用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。仅提供แขวง名录和所属区，不为共享边界分配推测形状。中文区名是检索辅助译写。
- 年报 PDF SHA-256 为 0858c2210251c79e9cd048addc54774e2a75e8233cf4221d38c52b74392d0425。区界为 6c52e6c12bccdb7abeb67216f0dd28d3a6d4342b9d93e270e37b2f546def6d75。GeoThai/data 的 json/subdistricts.json 为 831cd24e385896288ddc5a0d488364820c84f24544f7c533aab44ddcb15c1189。

## 课程与验收

每课 45 分钟。学员依次完成离线返程卡、教会合作便签、一分钟邻里对话、三句代祷信与复盘约定。资料核对移到选修。页面不收集个人填写内容。自评只保存在当前页面内存，跨页或刷新会重置。

本地运行需 Python Playwright 与 Chromium。依次执行 python tests/arrival.py、python tests/atlas.py、python tests/readalong.py、python tests/lanna.py。可用 CHROMIUM 指定程序。线上复查可把 ATLAS_URL 设为带末尾斜线的网站根地址，再运行 arrival.py。自动回归覆盖中文、英语、泰语、四课分支、地区检索、图层、区界、地图回跳、点读与音频跳转。浏览器模拟不代替母语审校和真机验收。

## 版本

本次公开测试基于 6da4c129ef0e7a233d0bcddf0a223e94d038e2c6 和双篇点读 a896448e695bcc7b007ab73b8b1a153ed51b54a3。如需回退，可将前一公开提交的文件树作为新提交恢复，保留历史。

# 曼谷分区图补全记录

在 #21 原有 162 个分区图形上增加 18 个。全市总图、原始区界、行政统计和其余 43 区的详情图保持原样。进入下列七区的行政图时显示社区绘制的独立图层。点击编号可切换原图链接，离线可看图，查原图需联网。

|区码|区名|分区数|OSM 区界面积 km²|原统计 km²|OSM 区及分区对象，按图号排列|
|---|---|---:|---:|---:|---|
|1009|帕卡农|2|13.174|13.986|[เขตพระโขนง](https://www.openstreetmap.org/relation/3146642/history/12) · [แขวงบางจาก](https://www.openstreetmap.org/relation/11507745/history/4) · [แขวงพระโขนงใต้](https://www.openstreetmap.org/relation/11507744/history/4)|
|1014|披耶泰|2|9.246|9.595|[เขตพญาไท](https://www.openstreetmap.org/relation/92068/history/22) · [แขวงสามเสนใน](https://www.openstreetmap.org/relation/11487349/history/6) · [แขวงพญาไท](https://www.openstreetmap.org/relation/11487350/history/6)|
|1026|邻登|2|8.459|8.354|[เขตดินแดง](https://www.openstreetmap.org/relation/2938031/history/14) · [แขวงดินแดง](https://www.openstreetmap.org/relation/11487348/history/5) · [แขวงรัชดาภิเษก](https://www.openstreetmap.org/relation/11487347/history/5)|
|1034|萱銮|3|24.367|23.678|[เขตสวนหลวง](https://www.openstreetmap.org/relation/3146643/history/14) · [แขวงสวนหลวง](https://www.openstreetmap.org/relation/11507746/history/6) · [แขวงอ่อนนุช](https://www.openstreetmap.org/relation/11507748/history/6) · [แขวงพัฒนาการ](https://www.openstreetmap.org/relation/11507747/history/4)|
|1044|沙攀松|3|27.911|28.124|[เขตสะพานสูง](https://www.openstreetmap.org/relation/3146415/history/10) · [แขวงสะพานสูง](https://www.openstreetmap.org/relation/11513948/history/4) · [แขวงราษฎร์พัฒนา](https://www.openstreetmap.org/relation/11513947/history/4) · [แขวงทับช้าง](https://www.openstreetmap.org/relation/11513949/history/4)|
|1047|挽那|2|19.052|18.789|[เขตบางนา](https://www.openstreetmap.org/relation/3146412/history/26) · [แขวงบางนาเหนือ](https://www.openstreetmap.org/relation/11507743/history/5) · [แขวงบางนาใต้](https://www.openstreetmap.org/relation/11507742/history/9)|
|1050|挽汶|4|34.025|34.745|[เขตบางบอน](https://www.openstreetmap.org/relation/3147312/history/18) · [แขวงบางบอนเหนือ](https://www.openstreetmap.org/relation/11347185/history/6) · [แขวงบางบอนใต้](https://www.openstreetmap.org/relation/11347186/history/8) · [แขวงคลองบางพราน](https://www.openstreetmap.org/relation/11347184/history/5) · [แขวงคลองบางบอน](https://www.openstreetmap.org/relation/11347183/history/7)|

## 使用限制与校验

- 依泰文区名、分区名、行政层级及空间包含关系匹配。1009 的 Bang Chak 选用关系 11507745，排除区外同名关系 11347170。1050 的提取范围缺少道路或界线对象 1371151077，按 OSM 原始 way 第 2 版恢复，已有节点坐标一致。
- 用 UTM 47N 计算面积。七组分区分别与同源上级区界做对称差，结果均为 0 平方米。简化和取整后再检查无重叠、无孔洞、无断裂。各区独立缩放，不能跨图量距或拼接。
- 同源吻合不保证行政精度。尤其 1009 的图形面积较原统计小约 5.8%，需优先对照市府法定界线。保留统计原值，不据新图重算密度或判定地址归属。

## 数据与复现

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。[独立衍生数据](data/bangkok-osm.json)按同一许可发布。网页内嵌同一份数据供离线使用。relations 各行是对象编号、版本及泰文名，首行为区，其后依次对应分区。shapes 各行是零起始序号、SVG 路径与标号中心坐标。

[BBBike 曼谷提取包](https://download.bbbike.org/osm/bbbike/Bangkok/Bangkok.osm.pbf)的 Last-Modified 为 2026-12-26，SHA-256 为 `50b6f28f7c07d2af80df23200de8b9d48a7c05bbd041442145c5f411435c5bbd`。补段来自 [OSM API](https://api.openstreetmap.org/api/0.6/way/1371151077/full.json)。两者会更新，更新时核对版本与图形差异。原始坐标经投影、共同边简化及屏幕坐标取整。构建环境为 osmium 4.4.0、Shapely 2.2.0、pyproj 3.8.0。

```sh
python tools/bangkok-osm.py Bangkok.osm.pbf way.json > /tmp/bkk.json
cmp /tmp/bkk.json docs/data/bangkok-osm.json
git show 872f77f:v05/bangkok.html > /tmp/bkk-prev.html
node tests/bangkok-pilot.mjs v05/bangkok.html /tmp/bkk-prev.html
python tests/bangkok-offline.py v05/bangkok.html
```

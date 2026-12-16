# 《从须弥山到皇家孔剧》图片资产库 / Image assets

关联 Issue #2。此目录只建立素材收集结构；50 项均为 planned，未宣称图片已取得或获授权。

## 目录
- `01-royal-ceremony/` — 皇家葬礼 / Royal ceremony (5)
- `02-cosmology/` — 须弥山与三界 / Mount Meru and the three worlds (6)
- `03-kingship/` — 王权象征 / Symbols of kingship (5)
- `04-ramakien/` — 拉玛坚人物图鉴 / Ramakien character atlas (12)
- `05-phrommat/` — 梵天神箭篇 / Phrommat episode (6)
- `06-khon-art/` — 皇家孔剧艺术 / Royal Khon arts (6)
- `07-death/` — 死亡观与礼仪 / Death and ritual (4)
- `08-theology/` — 比较神学 / Comparative theology (4)
- `09-intercultural/` — 跨文化研习 / Intercultural study (2)

## 录入规范
- 每项保持稳定 ID，文件名采用 `<ID>-<slug>.<ext>`，path 相对 assets/；图像优先 WebP/JPEG，原创图解可用静态 SVG。
- status: planned → located → rights_verified → downloaded → verified；另设 blocked / rejected。仅 verified 可纳入正式作品；许可、身份、文件完整性任一未确认则不得标 verified。发现权限问题可回退状态。
- 记录来源页、原始文件 URL、作者、机构、年代、访问日期、许可 ID/链接、署名、再分发许可与人工审核。无证据填 null，不编造。
- 记录双语独立图注及 alt、处理方式、尺寸、字节数、SHA-256（64位小写十六进制）；保留原始哈希以便溯源。原始素材和衍生版本许可一致性必须核验。
- 原创图解注明教学示意、作者及依据；不得冒充照片。因陀罗吉特本体与伪装分别核对；历史照片年份明确。用户提供图片亦需核实发布授权。
- 不引入远程图片依赖、跟踪脚本、凭证或无授权文件；不得改 main 或现有 index.html。最终集成、离线封装和人工验收另行进行。

## 检查
`manifest.json` 是唯一素材登记表，`LICENSES.md` 是署名及许可汇总说明。正式收录前核验路径、唯一 ID、文件 SHA-256、人物身份和授权。此阶段没有下载任何图片。

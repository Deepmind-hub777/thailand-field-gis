# RC4 复听接续与离线复验

2026-12-31 · 复听表第 2 版。地图及双季正文仍用 RC4，未发布。候选提交 41590c7dcb8730e07b8753ff515423da7d5ed4b2。退回复听表初版时保留新版 JSON 备份，初版没有导入功能。

## 使用

1. 先在原复听表导出 JSON。已解压 RC4 的读者只需把新版 review.html 放在原 index.html 同级，保留 s01 和 s02 文件夹。换机后可直接解压新版双季包。无需上传记录。
2. 打开 review.html，选择完整 JSON。预览会列明补入数及冲突。导入以本机记录优先，只有勾选的冲突项才被替换。未测且无备注的行不会覆盖已有复核。选择取消不会改动记录。
3. 用三个进度按钮定位未测、需修订及已听待核的章节。点正文从段首播放，插入时间并填写复听人和意见。每次结束后重新导出。本地缓存可能随浏览器、文件路径或清理数据而变化。状态只表示手工标记，不能作为已核身份的签名。
4. 兼容 RC4 初版导出的 171 行 JSON。拒收章节不全、重复、标题或起点不匹配的文件。记录里有复听人和备注，交给他人前请确认内容适合共享。

## 实测边界

用 Chromium 独立持久配置分别验证解压文件和本地 HTTP 缓存。网页模式确认 218 个本地路径已缓存，关闭浏览器进程、关闭本地服务器，再用同一配置断网重启。两种入口各恢复 22 篇。选取两季 E00、E01、E04、E10，每篇中英泰各一轨，每轨跳到第一、二节边界前约 0.45 秒，验证连续越界、暂停、跳回第 2 秒、续播与切换语言后旧音停止。每种入口 24 组通过。测试使用程序修改播放位置，未模拟手指拖动，未替代整轨听辨或 OnePlus 12 真机断网测试。尚未复验真实公开域名和旧站升级。

复听表用三个隔离浏览器上下文测试旧版导出、新版导入、冲突保留及指定替换、错误拒收、刷新恢复、再次导出导入和 5 个重点播放入口。未使用真实个人复听数据。纯文件导入，无云同步。

## 重建与回归

在仓库根目录提供 RC4 原包及解压目录，安装 Python Playwright 并设置 CHROMIUM。网页回归使用原仓库媒体目录结构。导入测试的第二个参数指原包初版文件。

```sh
python tools/upgrade-rc4-review.py Thailand-GIS-v051-RC4.zip new.zip
python -m zipfile -e new.zip unpacked
python tests/rc4-import.py unpacked/review.html original/review.html
python tests/rc4-review.py unpacked
python tests/rc4-reopen.py unpacked file
python tests/rc4-reopen.py unpacked web
```

原包 SHA-256 为 6c4babab9eecb5cd8b0d4f5377ee539dde7fb5a6042aeb489b81f7ec8dae1356。输出摘要见 verify.log。两包同为 225 个文件，逐项读取后只有 review.html 改动。独立复听页 SHA-256 为 e8e64e480cc1399338fdb4b4f5d312abbf675a44f5358a10968389cb34b242ea。未变更主站、第三季、音频和图片。沿用 RC4 退修结论。

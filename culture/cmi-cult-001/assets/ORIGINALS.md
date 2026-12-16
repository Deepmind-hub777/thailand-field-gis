# 高清原图归档 / Original image archive

第一批9个候选来源（7个计划项、2个补充参考）。原始字节单独保存于各组 `originals/`，不压缩、不裁剪、不覆盖。只对具备来源作者及许可初步证据的6项尝试下载；另外3项需进一步核对。运行 `python3 culture/cmi-cult-001/assets/collect_originals.py`，脚本通过 Commons 正常 API 获取原图 URL、尺寸、许可和作者，并比对 SHA-1、计算 SHA-256，输出 `original-receipts.json`。错误即记录受阻，不能冒称完成。下载后身份和许可仍需人工复核，再制作展示衍生图；不自动发布、不合并 main。现阶段仅入库来源清单和脚本，未获得实际图像字节。

# 训练文件验证

版本：2026-12-31。

每套课程包含中文说明、结构化 JSON 和 ZIP。ZIP 按周、训练日分组，含 FIT Workout 与 ZWO 两种格式。休息日不生成虚构训练文件。本仓库不含任何小程序、客户端或后端业务源码、用户档案或凭据。

## 可复现的离线校验

```sh
python3 tools/verify.py
```

使用 Python 标准库检查 33 个 ZIP 的内部 CRC、全部 1,294 个 FIT 的文件结构、头部与文件 CRC、训练类型及步骤索引，解析全部 1,294 个 ZWO XML，比对每个训练日的完整时间轴、总时长、原计划 FTP 百分比。FIT 中超过设备常见步数上限的四堂课使用无嵌套的重复块；展开后与原始阶段一致。当前实际最高 32 个编码步骤。休息日无对应文件。按 SHA256SUMS.txt 核对所有公开文件。

实际离线结果：33 套（基础 9、进阶 9、职业 15），1,778 个日历日，484 个休息日，1,294 个可训练日；FIT、ZWO 各 1,294 份。全部通过。

## 格式依据和限制

- [Garmin FIT Workout 格式](https://developer.garmin.com/fit/articles/file-types/workout.html)、[FIT 协议](https://developer.garmin.com/fit/protocol/)。
- [Zwift 自定义训练导入](https://support.zwift.com/en_us/-ryGOTVEPs)。
- FIT 是计划训练指令，非历史骑行记录。每个普通 FIT 目标区间以计划 FTP 百分比为中心上下各 5 个百分点（目标很低时不跨零）；ZWO 使用目标比例中心值。实际码表的 FTP、功率提示和训练台控制逻辑由设备决定。
- 校验表明文件数据与编排一致，不证明训练效果、所有设备导入支持、WeChat 文件发送或 ERG 实机控制。每套研究来源与适用条件在对应课程页面中；职业风格计划仅为原创编排示例。

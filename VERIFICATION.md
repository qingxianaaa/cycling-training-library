# 训练文件验证 · 2027-01-01

主目录 catalog.json 和跟练页 follow/index.json 均包含 3 个等级、5 个目标、15 套八周计划。原有数据见 [归档](courses/ARCHIVE.md)。新版职业课引用的训练实例见各课程末尾，具体周量、恢复、百分比和组合由课程库编排。计划负荷取决于 FTP 设置与执行情况。

单日导出示例为 `python3 tools/export.py plan-32 --week 7 --day 2 --ftp 280 -o day.zip`。省略 --day 导出指定周，省略 --week 和 --day 导出整套。固定功率 ERG 使用自行指定的 FTP。

在仓库根目录用 Python 3.10 以上执行，无需联网或第三方包。不要使用 -O 关闭断言。

```sh
python3 tools/verify.py
python3 tools/check_export.py
python3 tools/check_follow.py
node tools/check_calendar.js
```

- 归档 80 套、3094 个日历日、956 个休息日、2138 个训练日。新旧 FIT、ZWO 各 2138 个。141 个独立主课文件夹是子集，不重复计数。
- 检查文件散列、ZIP CRC、FIT 头与数据 CRC、工作段及重复块展开、功率上下限、日周时长、ZWO 时间轴。新版再比较踏频、MRC、CSV、逐日 JSON、主课包和减量周。最多 35 个 FIT 编码步骤。另抽样验证旧版及新版的按天、按周、整套导出和 ERG 瓦数。
- 新版计划 IF 按逐秒目标功率的完整 30 秒滑动均值四次方平均再开四次方，以 FTP 归一化。日 TSS 估算为小时数 × IF² × 100，周值为日值之和。短加速的神经肌肉负担无法仅凭该指标判断。旧版保留原估算。
- 新版 plan.json 的 schemaVersion 为 2，延续旧版 weeks、days、slots 和 steps，新增可选 cadence（每分钟转数）、plannedIf、plannedTss 和 focus、support 等日类型。归档索引 courses/archive.json 沿用原核心字段并增加 sessions 路径。

## 重建与修改

编辑 courses/blocks.tsv、evidence.tsv 和 follow/guide.md 后运行 python3 tools/build.py，再运行上面的两项验证。旧版页面和目录由 courses/legacy.md 和 legacy.json 保留，33 套旧计划和原始 ZIP 不会被覆盖。校验清单由构建器生成，先单独验证下载的原本，再重建。压缩字节可能随 zlib 版本变化。

blocks.tsv 每行的元数据依次为编号、方向、名称、来源键、课位、提示。竖线后依次为三周主课。A、B、C 依次偏短课、标准课和长骑，具体星期见 schedule。每段用“分钟:FTP百分比@踏频”表示，秒数带 s，踏频可省略。加号连接连续段，分号连接训练块。例：3x8*40s:115/20s:85/30:65 表示 3 组 8 次 40/20，组间 30 分钟。40 秒组每次都含 20 秒回落，其他重复块最后一次直接进入下一段。代码另加热身与放松。

## 格式依据和限制

- [Garmin FIT Workout 格式](https://developer.garmin.com/fit/articles/file-types/workout.html)、[FIT 协议](https://developer.garmin.com/fit/protocol/)。
- [Zwift 自定义训练导入](https://support.zwift.com/en_us/-ryGOTVEPs)。
- FIT 是计划训练指令，非历史骑行记录。每个普通 FIT 目标区间以计划 FTP 百分比为中心上下各 5 个百分点（目标很低时不跨零）；ZWO 使用目标比例中心值。实际码表的 FTP、功率提示和训练台控制逻辑由设备决定。
- 校验表明文件数据与编排一致，不证明训练效果、所有设备导入支持、WeChat 文件发送或 ERG 实机控制。每套研究来源与适用条件在对应课程页面中；职业风格计划仅为原创编排示例。

## 八周跟练验证

tools/follow.py 编排跟练内容并生成离线页面，tools/check_follow.py 对比 120 周、580 个训练日的时长、功率、踏频、FIT 和 ZWO，并校验职业专项步骤。Node.js 使用模拟界面测试选课、日期、打卡和下载绑定。旧版负荷复算数据保留在 follow/audit.csv。

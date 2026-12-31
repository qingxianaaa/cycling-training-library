# 骑行训练课程库

**想直接跟练？先打开 [八周跟练日历](follow/README.md)** · [下载离线版 ride.html](https://raw.githubusercontent.com/qingxianaaa/cycling-training-library/main/follow/ride.html)

耐力、阈值、爬坡、冲刺、比赛各有五档，共 25 条组合路径。一次选择，按日期查看训练或休息，直接下载当天 FIT / ZWO。保存 HTML 后用浏览器打开。也可在上方日历页面直接下载任一套 ZIP。跟练路径与下方原课表二选一。

**80 套计划 · 20 套入门 / 30 套进阶 / 30 套职业**　｜　2027-01-01

[按方向浏览 47 套四周专项](courses/README.md)　·　[141 堂主课打包下载](courses/sessions.zip)　·　[原有 33 套长周期](#课程目录)　·　[机器可读索引](catalog.json)

| 从哪里开始 | 踏频与协调 | 爬坡 | 阈值 | 冲刺与变速 |
| --- | --- | --- | --- | --- |
| 入门（数据中沿用“基础”） | [舒适转速](plans/basic/block-b01/README.md) | [缓坡换挡](plans/basic/block-b04/README.md) | [配速预备](plans/basic/block-b07/README.md) | [受控提速](plans/basic/block-b05/README.md) |
| 进阶 | [等功率换转速](plans/advanced/block-a12/README.md) | [坡度变化](plans/advanced/block-a04/README.md) | [跨阈回落](plans/advanced/block-a02/README.md) | [冲线前提速](plans/advanced/block-a06/README.md) |
| 职业训练量 | [低转接快踩](plans/professional/block-p02/README.md) | [多坡转换](plans/professional/block-p06/README.md) | [十六分钟长间歇](plans/professional/block-p08/README.md) | [UAE 40/20](plans/professional/block-p01/README.md) |

## 选择与使用

- 从未骑过或久停后刚回归，请从[分段轻松踩踏](plans/basic/basic-first-hour-v1/README.md)或[恢复计划](plans/basic/basic-return-v1/README.md)开始。能轻松骑 30 分钟后再尝试短变速。不必力竭测试。
- 希望连续训练 6–8 周可看下方长周期。只想练一项能力请选择四周专项，或用其中一堂替换原计划的重点日，不叠加。第三周是完整版本，第四周减量。恢复不足可延后或取消主课。
- 141 堂指 47 个方向各 3 个渐进版本，均含热身与放松。它们属于计划内的主课，不额外计入训练日。文件名 W03-D4 表示第 3 周周四。查找示例：UAE 40/20 为 GY-block-p01-W03-D4，低转接快踩为 GY-block-p02-W03-D4。
- 研究支持的是练习类型或部分结构。新计划按每套页面底部的来源区分训练干预、综述、观察及媒体案例。功率、恢复、递进、周安排均为编辑改编，不声称验证过整套效果。职业指训练量，不表示选手认证。
- 训练台短冲刺、转速变化可能有控制延迟，建议手动选择阻力模式。FTP 只是参考，尤其 6–15 秒的目标不能代表个人冲刺能力。无稳定功率基准先按体感练。踏频不合适可自行调整。
- [逐日单课索引](courses/sessions.json) · [格式与复核](VERIFICATION.md) · [专项来源表](courses/evidence.tsv)

### 单日、整周及整套导出

下载仓库到本地，用 Python 3.10+ 运行。全部 80 套可用，省略周、日即导出完整计划。输出路径须为新文件。

```sh
python3 tools/export.py block-b02 --week 1 --day 2 -o starter.zip
python3 tools/export.py block-p01 --week 3 --ftp 280 -o week.zip
python3 tools/export.py pro-sola-v2 -o plan.zip
```

新计划 ZIP 和主课合集中预置 FIT、ZWO、MRC、CSV 和逐日 JSON。旧版 ZIP 保留 FIT、ZWO。指定个人 FTP 后导出器额外生成固定瓦数 ERG，例子中的 280 仅用作演示。ZWO 保存踏频提示，FIT 用步骤名显示转速，功率为主要目标。MRC 和 ERG 仅保留功率时间轴。不同软件对格式和提示的支持有差异。

---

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

## 原版长周期 · 33 套

33 套可逐周跟练的结构化骑行计划，涵盖入门、耐力、爬坡、冲刺、阈值、最大摄氧量、计时及比赛准备。
每套均有完整中文周表、逐日功率步骤、FIT（训练文件）、ZWO 和 JSON。

## 快速选择

先按最近几周实际可恢复训练量选择课程，不能只按 FTP 高低决定级别。职业组是研究与公开访谈启发的原创高训练量示例，不是环法选手的真实私人课表。

| 分类 | 套数 | 起步课程 |
| --- | ---: | --- |
| 基础 | 9 | [从零到一小时](plans/basic/basic-first-hour-v1/README.md) |
| 进阶 | 9 | [耐力专项](plans/advanced/advanced-endurance-v2/README.md) |
| 职业 | 15 | 高训练量、长期结构化训练基础 |

## 课程目录

### 基础

| 课程 | 侧重点 | 周期 | 首周时长 | 峰值周 TSS | 训练文件 |
| --- | --- | ---: | ---: | ---: | --- |
| [从零到一小时](plans/basic/basic-first-hour-v1/README.md) | 入门 | 8 周 | 1小时25分 | 79 | [ZIP](plans/basic/basic-first-hour-v1/GY-basic-first-hour-v1.zip) |
| [45分钟短课](plans/basic/basic-compact-v1/README.md) | 时间有限 | 8 周 | 1小时35分 | 84 | [ZIP](plans/basic/basic-compact-v1/GY-basic-compact-v1.zip) |
| [中断后恢复训练](plans/basic/basic-return-v1/README.md) | 入门 | 8 周 | 2小时20分 | 138 | [ZIP](plans/basic/basic-return-v1/GY-basic-return-v1.zip) |
| [爬坡专项](plans/basic/basic-climbing-v2/README.md) | 爬坡 | 6 周 | 3小时10分 | 167 | [ZIP](plans/basic/basic-climbing-v2/GY-basic-climbing-v2.zip) |
| [耐力专项](plans/basic/basic-endurance-v2/README.md) | 耐力 | 6 周 | 3小时10分 | 153 | [ZIP](plans/basic/basic-endurance-v2/GY-basic-endurance-v2.zip) |
| [阈值提升专项](plans/basic/basic-ftp-v2/README.md) | 阈值 | 6 周 | 3小时10分 | 174 | [ZIP](plans/basic/basic-ftp-v2/GY-basic-ftp-v2.zip) |
| [比赛准备专项](plans/basic/basic-race-v2/README.md) | 比赛 | 6 周 | 3小时10分 | 166 | [ZIP](plans/basic/basic-race-v2/GY-basic-race-v2.zip) |
| [冲刺专项](plans/basic/basic-sprint-v2/README.md) | 冲刺 | 6 周 | 3小时10分 | 155 | [ZIP](plans/basic/basic-sprint-v2/GY-basic-sprint-v2.zip) |
| [向进阶过渡](plans/basic/basic-bridge-v1/README.md) | 耐力 | 8 周 | 4小时10分 | 220 | [ZIP](plans/basic/basic-bridge-v1/GY-basic-bridge-v1.zip) |

### 进阶

| 课程 | 侧重点 | 周期 | 首周时长 | 峰值周 TSS | 训练文件 |
| --- | --- | ---: | ---: | ---: | --- |
| [时间有限 · 高效提升](plans/advanced/advanced-limited-v1/README.md) | 时间有限 | 8 周 | 3小时5分 | 208 | [ZIP](plans/advanced/advanced-limited-v1/GY-advanced-limited-v1.zip) |
| [最大摄氧量 · 长短间歇](plans/advanced/advanced-vo2-v1/README.md) | 最大摄氧量 | 8 周 | 5小时15分 | 361 | [ZIP](plans/advanced/advanced-vo2-v1/GY-advanced-vo2-v1.zip) |
| [计时赛 · 连续输出](plans/advanced/advanced-tt-v1/README.md) | 计时 | 8 周 | 5小时45分 | 385 | [ZIP](plans/advanced/advanced-tt-v1/GY-advanced-tt-v1.zip) |
| [爬坡专项](plans/advanced/advanced-climbing-v2/README.md) | 爬坡 | 8 周 | 6小时 | 467 | [ZIP](plans/advanced/advanced-climbing-v2/GY-advanced-climbing-v2.zip) |
| [阈值提升专项](plans/advanced/advanced-ftp-v2/README.md) | 阈值 | 8 周 | 6小时 | 445 | [ZIP](plans/advanced/advanced-ftp-v2/GY-advanced-ftp-v2.zip) |
| [比赛准备专项](plans/advanced/advanced-race-v2/README.md) | 比赛 | 8 周 | 6小时 | 460 | [ZIP](plans/advanced/advanced-race-v2/GY-advanced-race-v2.zip) |
| [冲刺专项](plans/advanced/advanced-sprint-v2/README.md) | 冲刺 | 8 周 | 6小时 | 404 | [ZIP](plans/advanced/advanced-sprint-v2/GY-advanced-sprint-v2.zip) |
| [耐力专项](plans/advanced/advanced-endurance-v2/README.md) | 耐力 | 8 周 | 6小时15分 | 417 | [ZIP](plans/advanced/advanced-endurance-v2/GY-advanced-endurance-v2.zip) |
| [连续长骑与抗疲劳](plans/advanced/advanced-weekend-v1/README.md) | 耐力 | 8 周 | 6小时40分 | 444 | [ZIP](plans/advanced/advanced-weekend-v1/GY-advanced-weekend-v1.zip) |

### 职业

| 课程 | 侧重点 | 周期 | 首周时长 | 峰值周 TSS | 训练文件 |
| --- | --- | ---: | ---: | ---: | --- |
| [伦内斯塔德 · 30/15短间歇](plans/professional/pro-ronnestad-v2/README.md) | 最大摄氧量 | 8 周 | 13小时 | 844 | [ZIP](plans/professional/pro-ronnestad-v2/GY-pro-ronnestad-v2.zip) |
| [圣米兰风格 · 波加查有氧基础](plans/professional/pro-san-millan-v2/README.md) | 耐力 | 8 周 | 13小时 | 825 | [ZIP](plans/professional/pro-san-millan-v2/GY-pro-san-millan-v2.zip) |
| [塞勒 · 4×16 / 4×8 / 4×4](plans/professional/pro-seiler-v2/README.md) | 最大摄氧量 | 8 周 | 13小时 | 850 | [ZIP](plans/professional/pro-seiler-v2/GY-pro-seiler-v2.zip) |
| [索拉风格 · 高强度与比赛模拟](plans/professional/pro-sola-v2/README.md) | 比赛 | 8 周 | 13小时 | 864 | [ZIP](plans/professional/pro-sola-v2/GY-pro-sola-v2.zip) |
| [爬坡专项](plans/professional/professional-climbing-v2/README.md) | 爬坡 | 8 周 | 13小时 | 853 | [ZIP](plans/professional/professional-climbing-v2/GY-professional-climbing-v2.zip) |
| [阈值提升专项](plans/professional/professional-ftp-v2/README.md) | 阈值 | 8 周 | 13小时 | 866 | [ZIP](plans/professional/professional-ftp-v2/GY-professional-ftp-v2.zip) |
| [比赛准备专项](plans/professional/professional-race-v2/README.md) | 比赛 | 8 周 | 13小时 | 871 | [ZIP](plans/professional/professional-race-v2/GY-professional-race-v2.zip) |
| [冲刺专项](plans/professional/professional-sprint-v2/README.md) | 冲刺 | 8 周 | 13小时 | 802 | [ZIP](plans/professional/professional-sprint-v2/GY-professional-sprint-v2.zip) |
| [耐力专项](plans/professional/professional-endurance-v2/README.md) | 耐力 | 8 周 | 13小时30分 | 804 | [ZIP](plans/professional/professional-endurance-v2/GY-professional-endurance-v2.zip) |
| [基特尔风格 · 末段冲刺](plans/professional/tour-kittel-v1/README.md) | 冲刺 | 8 周 | 16小时10分 | 899 | [ZIP](plans/professional/tour-kittel-v1/GY-tour-kittel-v1.zip) |
| [范德普尔风格 · 短坡爆发](plans/professional/tour-vanderpoel-v1/README.md) | 比赛 | 8 周 | 16小时15分 | 913 | [ZIP](plans/professional/tour-vanderpoel-v1/GY-tour-vanderpoel-v1.zip) |
| [弗鲁姆风格 · 反复爬坡进攻](plans/professional/tour-froome-v1/README.md) | 爬坡 | 8 周 | 16小时30分 | 964 | [ZIP](plans/professional/tour-froome-v1/GY-tour-froome-v1.zip) |
| [埃费内普尔风格 · 长坡阈值](plans/professional/tour-evenepoel-v1/README.md) | 阈值 | 8 周 | 16小时40分 | 990 | [ZIP](plans/professional/tour-evenepoel-v1/GY-tour-evenepoel-v1.zip) |
| [温格高风格 · 后程耐力](plans/professional/tour-vingegaard-v1/README.md) | 耐力 | 8 周 | 16小时50分 | 998 | [ZIP](plans/professional/tour-vingegaard-v1/GY-tour-vingegaard-v1.zip) |
| [托马斯风格 · 连续训练块](plans/professional/tour-thomas-v1/README.md) | 耐力 | 8 周 | 16小时55分 | 996 | [ZIP](plans/professional/tour-thomas-v1/GY-tour-thomas-v1.zip) |

## 使用方法

1. 下载对应课程的 ZIP 并解压。每个周目录含对应训练日文件，休息日没有文件。
2. ZWO：在支持该格式的骑行软件导入，例如 [Zwift 的 PC/Mac 自定义训练导入](https://support.zwift.com/en_us/-ryGOTVEPs)。目标按当前 FTP 自动计算。
3. FIT：这是训练指令（Workout），不是骑行活动（Activity）。支持手动导入的 Garmin Edge 可参考 [Garmin 说明](https://developer.garmin.com/fit/cookbook/encoding-workout-files/) 复制到 Garmin/NewFiles；其他品牌需要核实型号及 App 的结构化训练能力。
4. FTP 目标范围：FIT 在中心值上下各 5 个 FTP 百分点，ZWO 保留中心值；零功率仍为零。训练前核对设备中 FTP 和总时长。
5. 文件导入成功不代表设备自动控制骑行台已验证，先预览训练步骤。

## 强度与训练建议

| 区间（计划 FTP 百分比） | 用途 |
| --- | --- |
| ≤55% | 恢复 |
| 56–75% | 耐力 |
| 76–87% | 节奏 |
| 88–105% | 甜区至阈值 |
| 106–130% | 高强 |
| >130% | 短时冲刺 |

上述为本库编排区间，不是每个人的实际生理阈值。TSS 为参考计划负荷，不是完成后实测 TSS。每套课程建议独立执行，不叠加。根据近期训练基础、主观疲劳、睡眠和可恢复训练量降低强度或缩短时间；不要求力竭测试。长骑注意补给和散热。出现胸痛、明显眩晕或其他异常不适应停止训练并按情况就医。
本库仅提供一般训练参考，不是医疗建议或个人教练处方。所有公开研究、访谈或比赛资料仅用于训练原则与编排参考；原创完整周期没有进行人体试验，不代表选手本人认可或使用。

## 数据与验证

- 原版 **33 套、1,778 个日历日、1,294 个训练日、484 个休息日**，共 2,588 个可导入训练文件（FIT / ZWO 各 1,294）。
- [课程索引（JSON）](catalog.json) 可供软件读取，单套 JSON 提供每个日期、逐段秒数与 FTP 百分比。
- [格式与验证](VERIFICATION.md) · [SHA-256 校验清单](SHA256SUMS.txt)。
- 每套课程列出可查阅的公开研究和访谈依据。

资料版本：2026-12-31

# PROGRESS（通宵运行时的进度日志）
代码 src/，中间结果 work/，成品 dataset/、docs/、report/，语料 external/cm/古文原文
网页调用计数（上限 150，自设目标 ≤100）：40（朱刘14+统计12+黄12+魏书错年2）

## 阶段
- [x] 0 环境：pyswisseph、语料克隆（commit 4e746ea）
- [x] 1 查重（3 个子代理）
- [x] 2 历日换算 + 标准预先写定 + 校准
- [x] 3 提取 + 15% 盲抽重提
- [x] 4 计算分类
- [x] 5 随机对照、置换检验
- [x] 6 唱反调审查（≥2）
- [x] 7 交付：CSV / 网页 / 10 故事 / 报告 / 晨报

## 细节
- 语料分块：src/chunk.py → work/chunks/C01–C69.txt；src/chunk_benji.py → B1–B8（本纪日食 B1–B6、无志诸史行星 B7、守心专项 B8）
- 提取规则 work/extract_guide.md（15 列 TSV），输出 work/ext/<块号>.tsv；盲抽重提输出 work/reext/<块号>.tsv
- 历日库 data/calendar_months.csv（DILA，CC BY-SA）；星表 external/hygdata_v41.csv；星官 data/stellarium_chinese.json
- 查重笔记 work/lit_*.md；同类公开库在 external/peers/（FiveMillenniaEclipses、CalcEclipses）
- 判断某块是否完成：work/ext/ 里有没有对应文件；没有就重新派子代理

## 状态 A（23:35 前后）
- 计算部分已写好：src/build_eph.py（历表预计算，产物在 data/*.npy，丢了就重跑 all）、src/engine.py（判定）、src/run.py（全量判定 → work/judged.json，只要几秒）、src/validate.py（校验提取 → work/records_raw.csv）
- 日食校准：前 709、前 549、前 181、761、1275 年全食在曲阜/长安/临安都复现（src/calib.py）
- 校验例（前 7 年春荧惑守心）：火星距心宿二 46.3–64.1°，程序判“没发生”
- 提取：C 块基本完成，B 块（本纪）进行中
- 下一步：B4–B8 → 盲抽重提 → 政治事件表 → 全量判定 → 随机对照 → 置换检验 → 唱反调 → 交付

## 状态 B（00:00 前后）
- [x] 提取全部完成：9472 条 → 7941 事件（work/ext/*.tsv）；盲抽重提 13 块 1996 条完成，work/agreement.json（条目一致 99.6%，日期+天体全同 99.6%，判定类别一致 99.4%）
- [x] 政治事件表 work/events/political.csv（E 168 / M 1130 / D 358）
- [x] 随机对照 work/control.json、置换检验 work/stats.json：4 个主检验都不显著
- [x] 唱反调 3 路：结果在 work/adv/*_review.*；收到后改程序 → 重跑 run.py → dedupe.py → control.py 20 → stats.py → export_web.py
- [x] 网页 docs/index.html + stars.json + records.json + summary.json
- [x] 数据集 CSV、10 故事、报告、晨报

## 状态 C（12-25 00:22，本地时间）
- [x] 1–6 全部完成；唱反调 3 路完成（work/adv/），据此改了程序，记为 CRITERIA 变更 3，已重跑
- [x] 交付 1 数据集：dataset/*.csv + 数据说明.md，已发
- [x] 交付 2 网页：docs/，已发
- [x] 交付 3 十个故事：report/，已发
- [x] 交付 4 报告：report/方法与局限.md
- [x] 交付 5 晨报（内容并入 README.md）
- 网页调用累计 42 次
- 数字以 work/final_numbers.json、work/stats.json、docs/summary.json 为准
- 变更 5：补南史北史后，数据集、网页（第 2 版）、故事和报告都已换成新数字（7905 件）


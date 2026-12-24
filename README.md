# 正史天象核对

用现代天文计算，逐条核对二十四史里的日食和行星记录：哪些真的发生过，哪些抄错了日期，哪些当时根本看不见，哪些算不出来；再检验“没发生”的记录是否集中在皇帝去世、大臣罢免前后。

**[打开交互网页](https://ray0766.github.io/zhengshi-tianxiang/)**：按年代翻看全部天象，点开任何一件就重演当晚星空。

<p>
<a href="https://ray0766.github.io/zhengshi-tianxiang/"><img src="assets/phone.png" width="300" alt="手机上的网页：前 7 年春的荧惑守心，火星其实在角宿到翼宿一带"></a>
</p>

## 结果

9616 条原文，合并重出后是 7905 件天象。其中 460 件证据不足，不下判断。其余 7445 件：

| 判定 | 件数 | 比例 |
|---|---:|---:|
| 吻合 | 6203 | 83% |
| 改一字就吻合 | 616 | 8% |
| 当时看不见 | 187 | 3% |
| 没发生 | 439 | 6% |

- 随机换个日子，只有 1% 到 4% 能对上，所以 83% 不是碰巧。
- 没查出“没发生”的记录扎堆在政治大事前后，四项置换检验都不显著（校正后 p 最小 0.39）。
- 例外是“荧惑守心”：18 件里 9 件没发生，火星的其他记录只有 6%。黄一农早已指出过这类问题。

**“没发生”不等于伪造。** 它只表示原日期和改一处之后都算不出来，也可能是抄错两处以上，或我们认错了星。审查抽样估计，行星类里真正解释不了的只有约三成。

## 使用前要知道

- 这不是第一次有人做这件事。刘次沅 2015 年的《诸史天象记录考证》已核对过两万多条，另有 [FiveMillenniaEclipses](https://github.com/Higashimado/FiveMillenniaEclipses) 和 [CalcEclipses](https://github.com/ayoblock/CalcEclipses) 两个公开库。
- 提取、判定、审查和文稿都由 AI（Claude）在一夜之间完成，**没有天文史学者逐条复核**。引用单条记录前，请点开原文链接自己看一眼。
- 黄一农、朱文鑫、刘次沅的原书没有读到，相关数字来自转述。

发现判错的，欢迎提 issue，附上记录号和理由。

## 里面有什么

| 位置 | 内容 |
|---|---|
| [`dataset/`](dataset) | 数据集 CSV、政治事件表、[字段说明](dataset/数据说明.md)。每条带原文、出处行号和链接 |
| [`report/方法与局限.md`](report/方法与局限.md) | 查重、标准、随机对照、置换检验、自查和局限 |
| [`report/十个故事.md`](report/十个故事.md) | 十个故事，每个附原文和计算 |
| [`docs/`](docs) | [交互网页](https://ray0766.github.io/zhengshi-tianxiang/)的源文件 |
| [`CRITERIA.md`](CRITERIA.md) | 提取完成前写定的判定标准，以及之后 5 次变更和改前改后的数字 |
| [`DECISIONS.md`](DECISIONS.md)、[`PROGRESS.md`](PROGRESS.md) | 取舍理由、进度日志 |
| [`src/`](src) | 程序 |
| [`work/`](work) | 中间结果：逐块提取 `ext/`、盲抽重提 `reext/`、三路唱反调审查 `adv/`、查重笔记 `lit_*.md` |

## 看网页

线上版：https://ray0766.github.io/zhengshi-tianxiang/

也可以在本地打开：

```bash
cd docs && python3 -m http.server 8000
```

然后打开 `http://localhost:8000/#r137`，就是前 7 年春的荧惑守心。`#r` 后面的数字是网页编号，十个故事的编号见故事文档里的链接。页面要联网加载 astronomy-engine 和字体。

## 重跑

```bash
pip install -r requirements.txt
git clone https://github.com/NiuTrans/Classical-Modern external/cm
git -C external/cm checkout 4e746ea9fa99c3c0d7051c45397330bef7b0962d
# 另需 external/hygdata_v41.csv（HYG v4.1 星表），export_web.py 还需 external/npm/package（npm 包 astronomy-engine 2.1.19）
python3 src/build_eph.py all          # 历表缓存，约 160 MB，没有放进仓库
python3 src/validate.py && python3 src/run.py && python3 src/dedupe.py
python3 src/control.py 20 && python3 src/stats.py 20000
python3 src/web_stars.py && python3 src/export_web.py && python3 src/summary.py && python3 src/export_csv.py
```

`python3 src/story_calc.py` 单独复算十个故事。所有命令都在仓库根目录下运行。

## 许可

- 程序（`src/`、`work/` 里的脚本、`docs/index.html`）：[MIT](LICENSE)。运行时依赖的 pyswisseph 是 AGPL，另受它自己的许可约束。
- 数据和文稿（其余全部）：[CC BY-SA 4.0](LICENSE-DATA.md)。来源各有署名要求，见该文件。

## In English

[Interactive page](https://ray0766.github.io/zhengshi-tianxiang/) (in Chinese): browse all events by date and replay the sky for each one.

A record-by-record check of solar eclipses and planetary observations in China's twenty-four dynastic histories against modern ephemerides: 9,616 quoted records, 7,905 distinct events. Of the 7,445 that can be judged, 83% match as dated, 8% match after a one-character correction, 3% happened but were not visible, and 6% cannot be reproduced. "Cannot be reproduced" does not mean forged. Permutation tests found no significant clustering of these around emperors' deaths or ministers' dismissals; the "Mars guarding the Heart" omen is the exception, as Huang Yi-long argued earlier. Extraction, classification and writing were done by AI and have not been reviewed by a historian of astronomy. Code is MIT; data and text are CC BY-SA 4.0.

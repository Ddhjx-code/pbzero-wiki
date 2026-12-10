# pbzero Bing 索引复查 — 执行记忆

## 任务
每 3–7 天复查 Bing 是否发现/抓取 pbzero.wiki 的新页，判定上一轮改动效果。纯测量，不改站、不部署、不重推 sitemap。

## 关键经验

- **必须先跑 `bing-index-coverage.py`（187 条 GetUrlInfo，约 20 分钟，delay 1.2 不能减）**，曝光/query 在那之前看都是噪声。
- **直连 `ssl.bing.com` 会中途断**（SSL: UNEXPECTED_EOF_WHILE_READING / RemoteDisconnected）。2026-11-20 第一次运行在第 24 条整段崩，因为原脚本的 `call()` 只捕获 HTTPError，非 SystemExit 的网络异常会直穿。应对：用 `/tmp/run-cov.py` 这类同逻辑包装（except Exception 重试 + 输出同一 JSON 格式），或给原脚本补 `except Exception`。
- **基线要用修正值**：11-18 那份 `index-coverage-2026-11-18.json` 里有 10 条是节流假 error，其中 4 条其实已抓取、6 条真未知。直接拿 29 做对比会虚报 +9。修正基线 = 33 crawled / 154 unknown。
- **`DiscoveryDate` 是日粒度批量戳**（固定 08:00 UTC = 16:00 CST），会出现"发现时间晚于抓取时间"的假象，别用来算小时级时差。
- **小样本会严重低估发现速率**：11-23 09:50 用 13 条抽样得出"1.5 条/天、需 100 天"，同日全量 188 条实测为 5.8 条/天（4 批 4/4/9/6）。**速率结论只能来自全量**。
- **`GetQueryStats` 不可用于周对比**：两次快照 query_impressions 完全相同（406/15/211），且 startDate/endDate 传单日仍返回全量 211 条，日期过滤无效。query 侧只能看"词数有没有变"。
- **累计曝光涨了不代表效果**：66 天窗口每天往后延就会 +N，先核对新增是否恰好等于新两天的日值、历史是否被修订。
- **`DocumentSize` 0 不代表空页**（38 条里 26 条为 0，curl 实测 200 + 60–130KB）。
- 判断顺序固定：①六页有没有任一从 unknown 变 crawled/discovered ②crawled 总数从修正基线涨了多少 ③抓到的页晚于部署时间才算新版 ④才看曝光。

## 执行记录

- **2026-11-20 10:15–10:45**：crawled 38/187（修正基线 33 → +5），unknown 149，error 0。六页里只有 `/best-build` 进入（crawled 11-19 20:57，晚于部署 → 新版）；`/walkthrough` `/boss-list` `/boss-order` `/trophy-guide` `/map` 仍未知。排掉 URL Submission（3 提交 1 进，同批 3 条未提交）、lastmod、内链三个解释——5 条是同一次批量放行，筛选条件外部不可见。sitemap Success / 上次抓取 11-18 11:13，此后未再重读。`/weapons` 仍 11-13 旧版。流量到 11-17（延迟 3 天），11-17 单日 143 曝光为 10 天峰值但当天 19:05 才部署，不可归因。产出 `reports/2026-11-20-bing-recheck.md` + `reports/bing-snapshots/index-coverage-2026-11-20.json` + `2026-11-20.json`。
- **2026-11-23 10:10–10:30**：crawled **57/188（30%）**，unknown 131，error 0，直连未断。**通道确认通了**：3 天 +19，速率 5.8 条/天（批次 4/4/9/6），逐批上行。六页里 3 页已读新版（walkthrough 11-21 19:16、boss-list 11-21 09:29、best-build 11-19 20:57），`/boss-order` `/trophy-guide` `/map` 仍零。`/weapons` 11-22 23:30 重抓、字节数与线上一致 → 11-17 标题改动终于被读到，遗留项闭环。sitemap.xml 仍 11-18 未重读，但根 feed 11-20 被抓、11-21 批次紧跟 → 一次读取灌队列的量远大于 5 条。lastmod 第三次被否（`/map` 与 `/best-build` 同 lastmod 11-17，一零一抓）。流量到 11-21：7 天 447/9（2.01%）vs 前 7 天 407/5（1.23%），部署后 4 天日均 60 vs 前 5 天 38，但样本小 + 11-17 尖峰在部署前，不归因。query 计数器刷新：211 → 292 词，目标词仅 `walkthrough` 新出现。产出 `reports/2026-11-23-bing-recheck.md` + 两个快照。

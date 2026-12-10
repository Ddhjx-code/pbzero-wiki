# 任务：pbzero.wiki → vgsources.com 外联跟进（一次性 / 2026-12-03）

## 执行记录

- 2026-12-03 10:00 首次执行（本任务为一次性，已闭环）。
- IMAP 经 127.0.0.1:7897 proxy CONNECT + TLS 查收件箱（`scripts/check-inbox.py`），近 30 天 `FROM vgsources.com` 命中 1 封。
- 结果：**对方 2026-11-19 11:40 UTC 已回信（发信后 4 分钟），是付费报价**——明确不做免费链接，卖 brand mention（$149/月、$1,499/年、$2,499/2 年、$2,999/3 年，Dodo Payments 收款）。无后续追单。
- 页面核查：目标 builds 文章无 pbzero.wiki 链接；DataForSEO 显示 vgsources.com 给 pbzero.wiki 0 条、给 expedition33.wiki 22 条 dofollow（首见 2026-10-14）。
- 处置：按既定原则「要求付费 → 放弃」，**未发跟进信、未出草稿**。结论写入 `reports/2026-12-03-vgsources-reply.md`。

## 对后续有价值的判断

- 该 publisher 的模式是付费位（e33 那 22 条 dofollow 锚文本形态与报价单一致），不必再尝试免费互链，后续 outreach 直接跳过 vgsources.com。
- 跟进节点（原定 12-03）关闭；同一篇 builds 的内容缺口仍在，改找 Reddit / wiki 型站 / 换数据表的小站。

## 复用要点

- 读信脚本已存在：`python3 scripts/check-inbox.py --query 'FROM "x.com"' --days 30`，必须走代理，否则直连 imap 超时。
- `scripts/backlinks-audit.py --detail <domain>` 的域名列表是**按站分节打印**的，grep 时要带上节标题，否则会把 e33 的域名误读成 pbzero 的。

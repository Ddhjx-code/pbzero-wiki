# 自动化执行记忆 — vgsources 外联跟进

## 2026-11-23 10:33（首次执行）

- 首次运行，无历史记录。
- 结果：对方已于 2026-11-19 19:40 回信（发信后 4 分钟），拒绝免费外链，转为付费品牌提及报价（$149/月，$1,499/年，$2,499/2 年，$2,999/3 年），并留了口子可谈预算。
- 外链：未获得。pbzero.wiki 引荐域仅 2 个（bladezero.org + 一个垃圾站），vgsources.com 不在其中；目标文章内 pbzero 出现 0 次。
- /weapons：Bing last crawl 2026-11-22 23:30，抓取正常；AnchorCount=0。
- 新建工具脚本 `scripts/check-inbox.py`（IMAP4_SSL 走 127.0.0.1:7897 HTTP CONNECT 隧道，覆盖 _create_socket）。这是本机读 Gmail 的可用方案，后续复用。
- 结论与建议写入 `reports/2026-11-23-vgsources-outreach-check.md`。
- 未发送任何邮件（按任务要求）。

## 关键事实（后续复用）

- vgsources.com 的外链政策是纯付费，无免费编辑外链；回信模板化，4 分钟内即回。
- 竞品 metabot.gg 已在其引荐域中（rank=136，37 条，首见 2026-10-12），说明该渠道对竞品有效但需持续投入。
- vgsources 站点地图 207 个 post-sitemap，PBZ 文章 URL：
  https://vgsources.com/phantom-blade-zero-builds-how-to-adjust-your-weapons-and-tactics-for-tough-matchups/
- 直连 vgsources.com 的 `?s=` 搜索会 403，但直接抓文章页与 sitemap 用 Safari UA 可通过。

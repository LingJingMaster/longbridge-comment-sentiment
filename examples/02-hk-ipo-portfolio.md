# Example 2 — Multi-Symbol: HK IPO Subscription Portfolio

**User prompt:** 用长桥的新工具分析一下刚刚三只打新的股的情绪面

**Symbols:** `1879.HK` (曦智科技 XIZHI TECH) · `2493.HK` (迈威生物-B MABWELL-B) · `6810.HK` (商米科技-W SUNMI)

**Snapshot taken:** 2026-04-24 03:07 (UTC+8)

---

## Rendered Output

> # HK 新股打新组合 · 长桥社区情绪实时
>
> **数据窗口：** 04-20 09:27 ~ 04-24 01:10（UTC+8）
>
> ## 组合整体
> 🟢 看多 36% · 🔴 看空 19% · ⚪ 中性 45%
> （基于 74 条筛选后帖子，原始 137 条，过滤 63 条"求中签/水贴/跨标的"内容）
>
> **聚合标签：🟢 Bullish**（差 17pp，刚过 15pp 门槛）
>
> ## 组合综述
> 情绪整体偏多但**结构性分化明显**：1879（曦智）几乎一边倒的打新狂热（**0% 看空**），2493（迈威）靠 ADC 基本面 + AH 折价 35% 主导看多，6810（商米）则**多空 1:1 完全对半分**，是组合里唯一争议焦点。社区的资金分配共识已经形成——**曦智 ＞ 商米 ＞ 迈威**。
>
> ## 分标的情绪
> | 标的 | 看多 | 看空 | 中性 | 标签 | 关键信号 |
> |---|---|---|---|---|---|
> | **1879.HK 曦智** | **27%** | **0%** | 73% | 🟢 Bullish | "满仓满融十倍"、"AI 硅光第一股"、"看好 CPO"；0% 看空 |
> | **2493.HK 迈威-B** | **52%** | 19% | 29% | 🟢 Bullish | AH 折价 35%、Nectin-4 ADC 领跑、A 股已上市 |
> | **6810.HK 商米-W** | 32% | **32%** | 35% | 🟡 Mixed | **"PE 49 vs 同业 15"**、"破发股 12-15"、"无绿鞋机制" |
>
> ## Top 组合观点（按时间倒序）
> 1. **"AI 硅光概念顶级，热度拉满，全球 AI 硅光芯片第一股"** [1879] · 04-23 17:23
> 2. **"资金分配优先级：曦智 ＞ 商米 ＞ 迈威，迈威可能就不打了"** ❤11 💬2 [2493] · 04-21 21:24
> 3. **"商米成长能力超强、估值低估，冲！冲！冲！"** ❤6 💬3 🔁8 [6810] · 04-21 21:09
>
> *以上基于长桥社区公开讨论的情绪样本汇总，不构成投资建议。*
> **数据来源：Longbridge Community (`longbridge topic`)**

---

## What the skill did under the hood

1. Parsed three symbols into `symbol_list`, classified as **multi-symbol mode**
2. Ran three parallel CLI calls:
   ```bash
   longbridge topic 1879.HK --count 50 --format json --lang zh-CN  # 50 posts
   longbridge topic 2493.HK --count 50 --format json --lang zh-CN  # 39 posts
   longbridge topic 6810.HK --count 50 --format json --lang zh-CN  # 48 posts
   ```
3. Filtered aggressively to remove "求中签 / 水贴 / 跨标的 spam" — 63 of 137 dropped
4. Classified remaining 74 posts
5. Computed both **group-level** and **per-symbol** sentiment
6. Identified that 6810 is the sole driver of group disagreement
7. Picked Top 3 group opinions across all three symbols, each with different sentiment direction, to illustrate the structural split

## Why this example is interesting

- Shows how the **Mixed** label surfaces actionable intelligence (6810 is where the real debate is)
- Shows how aggressive low-quality filtering matters for IPO discussion (where "求中签" spam drowns real opinions)
- Demonstrates the skill's ability to identify **driving symbols** — not just aggregate numbers

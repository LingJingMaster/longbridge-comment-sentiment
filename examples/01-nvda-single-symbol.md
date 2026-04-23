# Example 1 — Single Symbol: NVDA.US

**User prompt:** 帮我看看 NVDA.US 的长桥社区情绪

**Snapshot taken:** 2026-04-24 03:00 (UTC+8)

---

## Rendered Output

> # NVDA.US 社区情绪 · 实时
> **数据窗口：** 04-23 22:31 ~ 04-24 03:03（UTC+8）
>
> ## 社区观点
> 🟢 看多 38% · 🔴 看空 27% · ⚪ 中性 35%
> （基于 26 条筛选后帖子，原始 30 条，过滤 4 条低质量）
>
> **聚合标签：🟡 Mixed（多空分歧）**
>
> ## 综述
> 多空分歧明显但看多略占优。**看多**集中在 AI 基础设施催化（OKLO 核电合作、"5 万亿市值"想象、大盘跌 NVDA 抗跌）；**看空**集中在短期风险（财报前 PE 回到 50 倍过高、今天带崩纳指、"买什么亏什么"的懊恼情绪）；**中性**多为观望和求教内容。核心矛盾是：**长期 AI 叙事未破 vs 短期 4/29 财报前估值已贵**。
>
> ## Top 观点
> 1. **"短期有希望上攻 7300，但财报季后需提防回调"** · 02:38
> 2. **"NVDA × OKLO × Los Alamos 核电合作，创新高只是时间问题"** · 01:43
> 3. **"反弹后科技股 PE 基本都回到正常或高估区间，财报前冲高大概率财报后杀"** · 00:12
>
> ## 信号归档
> | 类别 | 反复出现的要点 |
> |---|---|
> | 🟢 看多信号 | AI 能源基建（OKLO 核电）、抗跌性（"太硬了"）、目标 $250+/5 万亿、带跌时独立走强 |
> | 🔴 看空信号 | 前瞻 PE ≈ 50（偏高）、4/29 财报前估值透支、今天空头强带崩纳指、地缘利空（川普言论） |
> | ⚠️ 不确定性 | 海力士 +405% 关联波动、川普发言风险、4/29 财报指引 |
>
> *以上基于长桥社区公开讨论的情绪样本汇总，不构成投资建议。*
> **数据来源：Longbridge Community (`longbridge topic`)**

---

## What the skill did under the hood

1. Normalized `NVDA` → `NVDA.US`
2. Ran `longbridge topic NVDA.US --count 30 --format json --lang zh-CN`
3. Received 30 community posts spanning ~4.5 hours
4. Filtered 4 low-quality posts:
   - 1 post that was only an `@mention` with no opinion
   - 2 posts under 8 characters
   - 1 generic news-only repost
5. Classified the remaining 26 as bullish (10), bearish (7), neutral (9)
6. Applied the **Mixed** aggregate rule because `|bull_pct − bear_pct| = 11pp < 15pp` and both exceed 25%
7. Picked Top 3 by composite score (0.6 × recency + 0.4 × interaction)

---
name: longbridge-comment-sentiment
description: >-
  Aggregates real-time Longbridge community discussion topics for one or more
  user-specified symbols (HK / US / CN / SG / Crypto), filters low-quality
  posts using interaction signals, classifies sentiment as bullish, bearish,
  or neutral, and returns a structured community sentiment snapshot for a
  single stock or a multi-symbol portfolio. Use when the user asks for stock
  community sentiment, retail discussion tone, portfolio sentiment snapshot,
  bullish vs bearish discussion, or longbridge-comment-sentiment.
metadata:
  version: 0.1.0
  author: LingJingMaster
  repo: https://github.com/LingJingMaster/longbridge-comment-sentiment
  source: longbridge-cli
  requires:
    bins:
      - longbridge
      - python3
license: MIT
---

# Longbridge Comment Sentiment Skill

CLI-based **single-symbol or multi-symbol real-time community sentiment aggregation** for discussions on the Longbridge platform.

Use this skill for requests such as:

- "Check NVDA community sentiment"
- "Is Tesla community sentiment bullish or bearish lately?"
- "Analyze the community sentiment for this group of stocks"
- "Create a community sentiment summary for my HK IPO subscription list"
- "看看 01879.HK 长桥社区情绪"

The skill retrieves recent community topics per target symbol via `longbridge topic`, filters low-quality content using interaction signals and text-quality rules, computes bullish / bearish / neutral distribution, then produces:

1. single-symbol sentiment output when only one target is supplied
2. portfolio-level sentiment summary when multiple targets are supplied
3. top community opinions across the whole group
4. per-symbol sentiment breakdown for comparison

**Data source:** `longbridge topic <SYMBOL> --count <N> --format json`

**Why `longbridge topic`:** The CLI genuinely filters posts by the target symbol (unlike generic "latest feed" endpoints) and exposes interaction fields (`likes_count`, `comments_count`, `shares_count`) that enable quality-aware ranking.

---

## Positioning

This skill focuses on **community discussion tone**, not fundamental valuation, not official filings, and not price prediction.

Use when the user wants:

- retail discussion mood
- community consensus vs disagreement
- quick symbol-by-symbol sentiment comparison
- a structured portfolio sentiment snapshot

It is **not** a fit for:

- official announcements only (use `longbridge news` / `longbridge filing`)
- pure news roundup without community interpretation
- financial advice, target price, or trading execution

---

## Workflow

### 1. Parse User Input

Extract the following from the user's request:

- `symbol_list`: one or more symbols, company names, or recognizable stock aliases, normalized to `<CODE>.<MARKET>` format (e.g. `NVDA.US`, `1879.HK`, `700.HK`, `600519.SH`)
- `group_name`: optional portfolio/group display name if the user provides one
- `lang`: infer from the user's language (`zh-CN`, `zh-HK`, `en`)

Normalization rules for Longbridge symbols:

| Market         | Suffix | Examples                        |
| -------------- | ------ | ------------------------------- |
| Hong Kong      | `HK`   | `700.HK`, `9988.HK`, `1879.HK`  |
| United States  | `US`   | `TSLA.US`, `AAPL.US`, `NVDA.US` |
| China Shanghai | `SH`   | `600519.SH`                     |
| China Shenzhen | `SZ`   | `000568.SZ`                     |
| Singapore      | `SG`   | `D05.SG`                        |
| Crypto         | `HAS`  | `BTCUSD.HAS`                    |

Parsing rules:

1. If no symbol can be identified, ask the user to provide at least one target.
2. If only one symbol is identified, run **single-symbol mode**.
3. If multiple symbols are identified, run **multi-symbol mode**.
4. Ignore user-provided time windows because this skill is a real-time snapshot workflow.

### 2. Call Longbridge Topic CLI

For each symbol in `symbol_list`, run:

```bash
longbridge topic <SYMBOL> --count <size_per_symbol> --format json
```

- `<SYMBOL>` is the normalized `<CODE>.<MARKET>` string
- `<size_per_symbol>` defaults to `30`, clamped to `1-50` (CLI hard limit)
- Pass `--lang <lang>` when the user's language is `zh-CN` or `zh-HK`

Behavior:

1. The CLI returns a JSON array of topics in reverse chronological order.
2. Preserve upstream fields per post.
3. If a symbol returns empty or the CLI exits non-zero, record the failure and continue processing other symbols instead of aborting the whole batch.

### 3. Information Processing

For each symbol separately:

1. Build analysis text:
   - prefer `description` (already plain text; no HTML stripping needed)
   - if `title` is non-empty and distinct from the start of `description`, prepend it
2. Convert timestamps:
   - `published_at` is a Unix epoch value in **seconds**
   - convert to a human-readable string in the format `YYYY-MM-DD HH:mm` using UTC+8 (Asia/Shanghai) unless the user's locale implies otherwise
   - record `time_range_earliest` and `time_range_latest` from the full pre-filter batch so the header reflects the actual data window
3. Filter low-quality content:
   - drop if combined text length < 8 characters
   - drop if text is only symbols, emojis, `$TICKER$` repeats, or single words such as "buy", "hold", "to the moon"
   - drop obvious spam, ads, referral, or @-only mention posts
   - drop posts where `likes_count + comments_count + shares_count == 0` **and** text length < 30 characters
   - drop posts that are pure duplicates (same normalized text) of another post
   - drop off-symbol posts (posts clearly about a different ticker that were only tangentially mentioned)
4. Classify each retained post as:
   - `bullish`
   - `bearish`
   - `neutral`
5. Aggregate each symbol:
   - `bull_pct`, `bear_pct`, `neutral_pct`
   - `post_count` (retained count)
6. Extract representative viewpoints:
   - prefer concrete opinions, catalysts, concerns, valuation views, trading interpretations
   - merge duplicate or near-duplicate opinions before ranking
   - boost posts with higher `likes_count + 2*comments_count + shares_count` during ranking

### 4. Aggregate Analysis

If only **1 symbol**:

- output that symbol's sentiment result directly
- generate one-line summary
- extract top `3` viewpoints for that symbol

If **multiple symbols**:

1. Compute **group-level sentiment** across all retained posts from all symbols.
2. Generate one-line **group summary**.
3. Identify whether group sentiment is driven by one or several symbols.
4. Then provide **per-symbol breakdown**.
5. Extract top `3` group-level viewpoints across the combined sample.

### 5. Organize the Information

The response should always include:

1. a headline with target/group name
2. sentiment percentages
3. total retained post count
4. a concise summary sentence
5. top viewpoints
6. disclaimer

### 6. Return Structured Result

Return a normalized object so downstream callers can reliably parse the result (see Normalized Output Contract below).

### 7. Append Disclaimer

Every user-facing answer must end with a non-investment disclaimer.

---

## Retrieval Parameters

### Required Logical Inputs

- `symbol_list`: array of one or more targets

### Optional Logical Inputs

- `group_name`: optional portfolio or group label
- `lang`: optional language hint (`zh-CN`, `zh-HK`, `en`)
- `size_per_symbol`: optional retrieval count per symbol; default `30`, clamp to `1-50`

### Validation Rules

| Check | Rule |
| ----- | ---- |
| `symbol_list` missing or empty | Reject and ask for at least one symbol. |
| empty symbol after trim | Drop it and note it internally. |
| duplicate symbols | Deduplicate while preserving original order. |
| symbol not matching `<CODE>.<MARKET>` | Attempt best-effort normalization (e.g., `NVDA` → `NVDA.US`, `01879` → `1879.HK` when HK context is clear); if ambiguous, ask the user. |
| `size_per_symbol` omitted | Default to `30`. |
| `size_per_symbol < 1` | Clamp to `1`. |
| `size_per_symbol > 50` | Clamp to `50` (CLI hard limit). |

---

## Upstream Data Contract

### Command

```bash
longbridge topic <SYMBOL> --count <N> --format json [--lang zh-CN|zh-HK|en]
```

### Exit Codes

- `0` on success with a JSON array on stdout
- Non-zero indicates CLI, auth, or network failure — surface as upstream error

### Response Shape

Each element of the JSON array contains:

| Field | Type | Description |
| ----- | ---- | ----------- |
| `id` | string | Topic ID |
| `title` | string | Topic title (often empty for short community posts) |
| `description` | string | Plain-text body; **no HTML stripping required** |
| `published_at` | int64 | Unix epoch **seconds** |
| `likes_count` | int32 | Like count |
| `comments_count` | int32 | Comment count |
| `shares_count` | int32 | Share count |
| `url` | string | Deep link (e.g. `https://longbridge.cn/topics/<id>`) |

### Deeper Inspection (Optional)

When extracting top opinions and the `description` is truncated or ambiguous, optionally fetch full content:

```bash
longbridge topic detail <TOPIC_ID> --format json
```

Returns additional fields: `topic_type`, `body`, `author`, `tickers`, `hashtags`, `images`, `views_count`, `created_at`, `updated_at`, `detail_url`.

---

## Sentiment Classification Rules

Use only three labels at the **post level**:

- `bullish`
- `bearish`
- `neutral`

Use four labels at the **aggregate level** when needed:

- `bullish`
- `bearish`
- `neutral`
- `mixed`

### Bullish Cues

- expectation of rise, rebound, breakout, upside (`涨`, `反弹`, `突破`, `看多`, `加仓`, `上车`, `新高`, `up`, `rally`, `breakout`)
- confidence in earnings, product cycle, AI demand, orders, margin expansion
- supportive valuation discussion
- optimistic dip-buying or long-term holding rationale (`定投`, `持有`, `长期看好`, `DCA`, `HODL`)

### Bearish Cues

- expectation of drop, retracement, weak outlook, demand softness (`跌`, `回调`, `看空`, `减仓`, `清仓`, `高位`, `dump`, `sell`, `puts`)
- concern about earnings miss, competition, regulation, dilution, delivery issues
- negative valuation view (`估值贵`, `泡沫`, `过热`, `overvalued`, `bubble`)
- panic, capitulation, or strongly risk-off tone
- for IPOs: `破发`, `弃购`, `中签亏`, `underwater`

### Neutral Cues

- factual updates without directional opinion
- watch-and-see commentary (`观望`, `等等看`, `waiting`)
- IPO lottery hope without directional view (`希望中签`, `求中签`)
- mixed or ambiguous stance

### Mixed Aggregate Rule

If bullish and bearish shares are both meaningful and neither side has a clear edge, the aggregate result may use `mixed`.

Recommended rule:

- if `abs(bull_pct - bear_pct) < 15%`
- and both `bull_pct >= 25%` and `bear_pct >= 25%`
- aggregate label may be `mixed`

Otherwise:

- dominant bullish share → `bullish`
- dominant bearish share → `bearish`
- weak directional evidence → `neutral`

---

## Low-Quality Filtering Rules

This step is mandatory. Do not treat every retrieved post equally.

### Filter Out Or Down-Weight

- extremely short filler content (only emojis, only "buy", only "to the moon", only ticker repeats)
- pure repost markers with no view
- obvious spam, ads, referral text, or off-topic content
- repetitive slogan-style content with no incremental information
- @-only mention posts or posts that only ask for help with account/IPO without any opinion
- posts where `likes_count + comments_count + shares_count == 0` AND text length < 30 chars

### Keep Preferentially

- posts with explicit directional view
- posts with concrete reasons, catalysts, or concerns
- posts with clear disagreement that explains why the market is split
- posts with `likes_count + comments_count >= 2`

### Important Guardrail

Use interaction signals to **rank** and **down-weight**, not to absolutely exclude — a fresh high-quality post may have zero interactions simply because it is too new. Text-quality filtering takes precedence for absolute exclusion.

---

## Group-Level Aggregation Rules

When multiple symbols are provided, follow this exact order:

1. complete per-symbol filtering and sentiment counting first
2. merge all retained posts across symbols into one combined sample
3. compute `group_bull_pct`, `group_bear_pct`, `group_neutral_pct`, `group_post_count`
4. generate one-line `group_summary`
5. identify which symbols contribute most to the current group tone
6. output per-symbol breakdown after the overall result

### Group Summary Style

Good examples:

- `Overall sentiment is bullish, with optimism driven mainly by NVDA while TSLA remains more divided.`
- `Portfolio sentiment is broadly neutral to cautious, with bearish opinions focused on demand and valuation pressure.`

Avoid:

- fake precision unsupported by the data
- strong causal claims about future price
- investment recommendations

---

## Hot Opinion Extraction Rules

Extract **Top 3** viewpoints from retained posts.

Requirements:

1. Use short user-style opinion summaries, preferably quotable.
2. Merge duplicate or near-duplicate opinions before ranking.
3. Rank by a composite score: `0.6 * recency_score + 0.4 * interaction_score`
   - `recency_score`: newer posts score higher (normalized 0-1 within the batch)
   - `interaction_score`: normalized `likes_count + 2*comments_count + shares_count`
4. Avoid generic filler such as "still watching", "wait and see", "big moves today".
5. Display the final top opinions sorted by `published_at` descending.

In multi-symbol mode:

- extract top `3` **group-level** opinions first
- optionally mention the driving symbol inside the summary

---

## User-Facing Output Templates

### Single Symbol Template (Chinese)

```markdown
{{symbol}} 社区情绪 · 实时
数据窗口: {{time_range_earliest}} ~ {{time_range_latest}}

社区观点:
看多 {{bull_pct}}% · 看空 {{bear_pct}}% · 中性 {{neutral_pct}}%
(基于 {{post_count}} 条筛选后帖子)

综述:
{{summary}}

Top 观点:

1. "{{opinion_1}}" · {{opinion_1_time}}
2. "{{opinion_2}}" · {{opinion_2_time}}
3. "{{opinion_3}}" · {{opinion_3_time}}

*以上基于长桥社区公开讨论的情绪样本汇总，不构成投资建议。*
数据来源: Longbridge Community (`longbridge topic`)
```

### Multi-Symbol Template (Chinese)

```markdown
{{group_name}} 组合社区情绪 · 实时
数据窗口: {{time_range_earliest}} ~ {{time_range_latest}}

组合整体:
看多 {{group_bull_pct}}% · 看空 {{group_bear_pct}}% · 中性 {{group_neutral_pct}}%
(基于 {{group_post_count}} 条筛选后帖子)

组合综述:
{{group_summary}}

分标的情绪:

- {{symbol_1}}: 看多 {{bull_pct_1}}% · 看空 {{bear_pct_1}}% · 中性 {{neutral_pct_1}}%
- {{symbol_2}}: 看多 {{bull_pct_2}}% · 看空 {{bear_pct_2}}% · 中性 {{neutral_pct_2}}%
- {{symbol_3}}: 看多 {{bull_pct_3}}% · 看空 {{bear_pct_3}}% · 中性 {{neutral_pct_3}}%

Top 组合观点:

1. "{{opinion_1}}" · {{opinion_1_time}}
2. "{{opinion_2}}" · {{opinion_2_time}}
3. "{{opinion_3}}" · {{opinion_3_time}}

*以上基于长桥社区公开讨论的情绪样本汇总，不构成投资建议。*
数据来源: Longbridge Community (`longbridge topic`)
```

### English Variant

When user language is English, replace headers with:

- `{{symbol}} Community Sentiment · Real Time`
- `Data window:`
- `Community:` / `Bullish` / `Bearish` / `Neutral`
- `(Based on {{post_count}} retained posts)`
- `Summary:` / `Top viewpoints:`
- Footer: `This content is based on public information and does not constitute investment advice.`
- Source line: `Source: Longbridge Community (longbridge topic)`

### Display Rules

1. If only one symbol is supplied, do not show group-level wrapper fields.
2. If fewer than `3` valid opinions exist, show only the actual number available.
3. If one symbol has too little valid data after filtering (< 3 retained posts), explicitly say evidence is limited.
4. Never expose raw upstream IDs in normal user-facing output — show the clickable `url` only when the user asks to see sources.
5. In English output, use `Bullish / Bearish / Neutral / Mixed` instead of localized labels.
6. Timestamp display format for `published_at` on opinions: `MM-DD HH:mm`. Omit the date part if all opinions are from today relative to `generated_at`.
7. The `Data window` header uses `MM-DD HH:mm` on both ends. If earliest and latest are on the same calendar day, the format may be shortened to `HH:mm ~ HH:mm` with the date shown once.

---

## Normalized Output Contract

Return one structured object with the following top-level fields:

| Field | Type | Description |
| ----- | ---- | ----------- |
| `request` | object | effective request parameters |
| `generated_at` | string | ISO-8601 completion timestamp |
| `mode` | string | `single` or `multi` |
| `group` | object \| null | overall portfolio sentiment when `mode=multi` |
| `symbols` | array | per-symbol sentiment results |
| `top_opinions` | Opinion[] | top 3 overall opinions for user display |
| `disclaimer` | string | fixed disclaimer |

### `Opinion`

| Field | Type | Description |
| ----- | ---- | ----------- |
| `text` | string | opinion summary text |
| `published_at` | string | human-readable time string, `YYYY-MM-DD HH:mm` (UTC+8) |
| `url` | string \| null | optional deep link to the original topic |

### `request`

| Field | Type |
| ----- | ---- |
| `symbol_list` | string[] |
| `group_name` | string \| null |
| `lang` | string \| null |
| `size_per_symbol` | int32 |

### `group`

Only required when `mode=multi`.

| Field | Type | Description |
| ----- | ---- | ----------- |
| `label` | string | `bullish` / `bearish` / `neutral` / `mixed` |
| `bull_pct` | string | percentage string |
| `bear_pct` | string | percentage string |
| `neutral_pct` | string | percentage string |
| `post_count` | int32 | retained group post count |
| `summary` | string | one-line group summary |

### `symbols[]`

| Field | Type | Description |
| ----- | ---- | ----------- |
| `symbol` | string | target symbol in `<CODE>.<MARKET>` form |
| `status` | string | `ok` / `error` / `empty` |
| `upstream_error` | string \| null | raw CLI stderr when `status=error` |
| `label` | string | `bullish` / `bearish` / `neutral` / `mixed` |
| `bull_pct` | string | percentage string |
| `bear_pct` | string | percentage string |
| `neutral_pct` | string | percentage string |
| `post_count` | int32 | retained post count |
| `time_range` | object | `{ earliest: string, latest: string }` in `YYYY-MM-DD HH:mm` (UTC+8), from pre-filter batch |
| `summary` | string | one-line symbol summary |
| `top_opinions` | Opinion[] | top viewpoints for this symbol |
| `signals` | object | optional reasoning evidence |

### `symbols[].signals`

| Field | Type | Description |
| ----- | ---- | ----------- |
| `bullish_signals` | string[] | repeated positive cues |
| `bearish_signals` | string[] | repeated negative cues |
| `uncertainties` | string[] | weak evidence or ambiguity |

---

## Behavior Rules

1. Always parse the request into `symbol_list` first. Do not reduce a portfolio request into a single-keyword task.
2. Always apply low-quality filtering before computing percentages.
3. Base conclusions on retrieved discussion text, not prior market knowledge.
4. If the CLI fails for one symbol, keep the batch result and mark that symbol as `error`.
5. If a symbol has too few valid posts after filtering (< 3), say evidence is limited instead of over-interpreting.
6. In multi-symbol mode, output the **group result first**, then per-symbol breakdown.
7. Hot opinions should be de-duplicated summaries, not raw copied spam.
8. Never provide buy/sell advice or imply certain future price direction.
9. Prefer the user's language for the final rendering; internal JSON contract stays in English field names.

---

## Authentication

- The `longbridge` CLI reuses the token stored at `~/.longbridge/openapi/tokens/<client_id>`. Assume it is already authenticated; do not prompt for credentials.
- If the CLI returns an auth error, surface a clear message asking the user to run `longbridge auth login`, and abort the sentiment task.

---

## Security

### Requests And Data

- Treat all symbols as user input and validate against the `<CODE>.<MARKET>` pattern before passing to the CLI.
- Avoid logging large raw post bodies when not needed.
- Do not expose internal topic IDs in normal output.

### Disclaimer

- Community sentiment is only a discussion-sample summary.
- Sentiment does not equal future price direction.
- Responses are informational only and not investment advice.

---

## Quick Reference (one-liners for the agent)

Single symbol quick run:

```bash
longbridge topic 1879.HK --count 30 --format json
```

Multi-symbol batch:

```bash
for s in NVDA.US TSLA.US AAPL.US; do
  longbridge topic "$s" --count 30 --format json > "/tmp/sent_$s.json"
done
```

Deep-dive on a promising post:

```bash
longbridge topic detail <TOPIC_ID> --format json
```

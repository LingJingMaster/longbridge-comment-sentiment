# longbridge-comment-sentiment

> Real-time community sentiment analysis for any stock on the Longbridge platform —
> single-symbol or multi-symbol portfolio, driven by `longbridge topic` CLI.

An AI Skill (SKILL.md) that turns the Longbridge community discussion feed into a
structured bullish / bearish / neutral snapshot, with quality-filtered top opinions.

Works for **HK / US / CN (SH/SZ) / SG / Crypto** markets.

---

## ✨ What you get

- **Per-symbol sentiment**: `bullish %` / `bearish %` / `neutral %` + one-line summary
- **Portfolio sentiment**: group-level tone + per-symbol breakdown + driving-symbol notes
- **Top 3 opinions**: ranked by recency × interaction, de-duplicated
- **Interaction-aware filtering**: uses `likes_count`, `comments_count`, `shares_count` to down-weight low-quality posts
- **Normalized JSON contract** so the output is easy to plug into other tools

Example output for a three-stock HK IPO portfolio:

```markdown
HK 新股打新组合 组合社区情绪 · 实时
数据窗口: 04-20 09:27 ~ 04-24 01:10

组合整体:
看多 36% · 看空 19% · 中性 45%
(基于 74 条筛选后帖子)

组合综述:
情绪整体偏多但结构分化明显：1879 几乎一边倒打新狂热（0% 看空），
2493 靠 ADC 基本面 + AH 折价主导看多，6810 多空 1:1 对半分，是组合里唯一争议焦点。

分标的情绪:
- 1879.HK: 看多 27% · 看空 0% · 中性 73%
- 2493.HK: 看多 52% · 看空 19% · 中性 29%
- 6810.HK: 看多 32% · 看空 32% · 中性 35%
...
```

See [`examples/`](./examples) for full sample outputs.

---

## 📦 Installation

> This skill runs **independently** of the official `longbridge/developers` skill.
> It only needs the `longbridge` CLI binary to be installed and authenticated.
> You do **not** need to install the official skill first — though the two can
> coexist with no conflict.

### Step 1 — Install and authenticate the Longbridge CLI

Pick the installer for your platform:

**macOS (Homebrew)**
```bash
brew install --cask longbridge/tap/longbridge-terminal
```

**macOS / Linux (curl)**
```bash
curl -sSL https://open.longbridge.com/longbridge/longbridge-terminal/install | sh
```

**Windows (Scoop)**
```powershell
scoop install https://open.longbridge.com/longbridge/longbridge-terminal/longbridge.json
```

**Windows (PowerShell)**
```powershell
iwr https://open.longbridge.com/longbridge/longbridge-terminal/install.ps1 | iex
```

Then authenticate once:

```bash
longbridge auth login
```

Token is cached at `~/.longbridge/openapi/tokens/<client_id>` and reused on every call.

### Step 2 — Install Python 3.8+

Used for JSON post-processing (`python3` must be on `PATH`).

### Step 3 — Install the skill

**Option A — via `skills` CLI (recommended)**

```bash
# Node.js
npx skills add LingJingMaster/longbridge-comment-sentiment -g -y
# Bun
bunx skills add LingJingMaster/longbridge-comment-sentiment -g -y
```

**Option B — manual install**

```bash
git clone https://github.com/LingJingMaster/longbridge-comment-sentiment.git \
  ~/.agents/skills/longbridge-comment-sentiment
```

Or drop the folder into your tool's skills directory (e.g. Claude Code: `.claude/skills/`).

Skill is discovered by any SKILL.md-aware AI agent (Warp/Oz, Claude, Cursor, Codex, etc.).

### Verification

Ask your AI agent:

```
Check NVDA community sentiment
```

If the CLI is installed and authenticated, you should see a rendered bullish / bearish / neutral snapshot.

---

## 🚀 Usage

Trigger the skill by asking your AI agent any of:

- "Check NVDA community sentiment"
- "Is TSLA community sentiment bullish or bearish lately?"
- "分析 01879.HK / 02493.HK / 06810.HK 这三只新股的长桥社区情绪"
- "Create a community sentiment summary for my HK IPO list"

The agent will:

1. Normalize symbols to `<CODE>.<MARKET>` format (e.g. `NVDA` → `NVDA.US`)
2. Run `longbridge topic <SYMBOL> --count 30 --format json` for each
3. Filter low-quality / off-symbol posts
4. Classify each retained post as bullish / bearish / neutral
5. Aggregate and render the final markdown report

---

## 🔧 How it works

```
User request
     │
     ▼
┌──────────────────────┐
│ AI Agent reads       │
│ SKILL.md (this repo) │
└──────────────────────┘
     │
     ▼
┌────────────────────────────────────────┐
│ longbridge topic <SYMBOL> --format json│ ← Longbridge CLI
└────────────────────────────────────────┘
     │
     ▼
Filter low-quality ──► Classify sentiment ──► Aggregate
     │
     ▼
Single-symbol or multi-symbol markdown output + normalized JSON
```

Full workflow specification lives in [SKILL.md](./SKILL.md).

---

## 📊 Sample Coverage

From real-world testing:

| Symbol | Posts retrieved (size=50) | Time coverage | Notes |
|---|---|---|---|
| `NVDA.US` | 50 | ~4.5 hours | Hot US stock, high-frequency posting |
| `1879.HK` | 50 | ~31 hours | Active HK IPO during subscription window |
| `2493.HK` | 39 | ~3.5 days | Less active symbol |
| `6810.HK` | 48 | ~64 hours | Medium activity |

The CLI hard-caps `--count` at 50 per call; no native pagination. For longer histories,
schedule a cron job and persist de-duplicated output locally.

---

## 🧪 Limitations & known edge cases

- **No time-range filter**: `longbridge topic` returns only "most recent N". No way to request a date range.
- **Cross-ticker pollution**: Some posts tagged at one symbol genuinely reference another (e.g., a post tagged `1879.HK` that mostly discusses `6810.HK`). The skill drops these under the "off-symbol" filter rule but may miss subtle cases.
- **Sentiment classification is heuristic-based**, not a dedicated fine-tuned model. It works well in practice for Chinese+English retail vocabulary but is imperfect on sarcasm, coded language, or niche jargon.
- **Community sample ≠ market view**: Sentiment is only a discussion-sample snapshot and does not equal future price direction.

---

## 🤝 Contributing

Issues and PRs welcome — especially:

- Additional classification cue dictionaries for non-Chinese/English languages
- Edge-case examples where classification got it wrong
- Eval harness / test cases

Keep contributions focused on the SKILL.md specification; the actual execution
is done by the AI agent that loads the skill.

---

## ⚖️ Disclaimer

This project is community-built and **not affiliated with Longbridge Group**.

The skill surfaces public discussion data from the Longbridge community feed
for informational analysis only. Output should not be interpreted as investment
advice, and sentiment signals do not guarantee future price direction. Always
do your own research before making any trading decision.

---

## 📄 License

MIT — see [LICENSE](./LICENSE).

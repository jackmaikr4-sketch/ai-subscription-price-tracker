"""Auto-update README.md with live daily AI subscription price benchmarks from aibijia.top."""

from __future__ import annotations

import os
import re
import urllib.request
from datetime import datetime, timezone, timedelta

BJ_TZ = timezone(timedelta(hours=8))
USD_RATE = 7.25

PAGES = [
    ("chatgpt-plus", "ChatGPT Plus", "Personal Top-up / Account / CDK"),
    ("chatgpt-pro", "ChatGPT Pro", "100 / 200 / 500 Tiers"),
    ("codex", "OpenAI Codex", "Credits / Top-up / Ready Account"),
    ("claude-pro", "Claude Pro", "Personal Top-up / Ready Account"),
    ("claude-max", "Claude Max", "5x / 20x High-Quota Plans"),
    ("claude-code", "Claude Code", "Max 5x/20x & API Credits"),
    ("gemini-pro", "Gemini Pro (Google AI Pro)", "Monthly / Annual / Student"),
    ("gemini-ultra", "Gemini Ultra", "5x / 20x Shared & Dedicated"),
    ("antigravity", "Google Antigravity IDE", "Pro / Ultra Coding Accounts"),
    ("grok", "SuperGrok / Grok Plus", "Official Top-up / CDK / Account"),
    ("grok-premium", "Grok Premium ($30 Tier)", "US Official Top-up / 30d Warranty"),
    ("cursor", "Cursor Pro / Ultra", "AI Coding Subscription"),
    ("muse", "Muse (1B Token)", "High-Quota AI Accounts"),
    ("dreamina", "Dreamina / 即梦 AI", "AI Image & Video Credits"),
    ("capcut", "CapCut Pro / 剪映", "Pro Subscriptions & Accounts"),
    ("ai-api", "AI API 中转 / 额度", "OpenAI / Claude / Gemini API"),
    ("gmail", "Gmail / 谷歌老邮箱", "Aged / Verified Google Accounts"),
]


def cny_to_usd(price_str: str) -> str:
    m = re.search(r"([\d.]+)", price_str or "")
    if not m:
        return ""
    val = float(m.group(1))
    if val < 1:
        return ""
    usd = val / USD_RATE
    return f" (~${usd:.0f})" if usd >= 10 else f" (~${usd:.1f})"


def fetch_page(slug: str) -> dict:
    url = f"https://aibijia.top/p/{slug}/"
    req = urllib.request.Request(url, headers={"User-Agent": "ai-subscription-price-tracker/1.0"})
    try:
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "ignore")
    except Exception:
        return {"count": "-", "floor": "-", "warranty": "-"}
    m = re.search(r'<meta name="description" content="([^"]+)"', html)
    if not m:
        return {"count": "-", "floor": "-", "warranty": "-"}
    desc = m.group(1)
    cnt = (re.search(r"当前收录\s*([\d,]+)\s*条", desc) or [None, "-"])[1]
    fl = (re.search(r"最低\s*(¥[\d.]+)\s*起", desc) or [None, "-"])[1]
    wr = (re.search(r"质保起价\s*(¥[\d.]+)", desc) or [None, fl])[1]
    return {"count": cnt, "floor": fl, "warranty": wr}


def main() -> int:
    today = datetime.now(BJ_TZ).strftime("%Y-%m-%d %H:%M")
    rows = []
    for slug, name, note in PAGES:
        info = fetch_page(slug)
        floor_disp = f"{info['floor']}{cny_to_usd(info['floor'])}" if info["floor"] != "-" else "-"
        war_disp = f"{info['warranty']}{cny_to_usd(info['warranty'])}" if info["warranty"] != "-" else "-"
        rows.append(
            f"| **{name}** | {note} | {info['count']} | `{floor_disp}` | **`{war_disp}`** | [中文比价](https://aibijia.top/p/{slug}/) · [English](https://aiprice.top/p/{slug}/) |"
        )

    table = "\n".join(rows)
    readme = f"""# AI Subscription Price Tracker（全网 AI 会员每日底价追踪）

> 🕒 Last Auto-Updated: **{today} (UTC+8)** · Powered by **[AI聚合比价空间 (aibijia.top)](https://aibijia.top)** & **[AI Price Terminal (aiprice.top)](https://aiprice.top)**

Track live market prices across **2,300+ shops** and **80,000+ offers** for **ChatGPT Plus / Pro, Claude Pro / Max, Gemini Pro / Ultra, SuperGrok, Cursor Pro, AI APIs, and Gmail** — automatically updated every morning via GitHub Actions.

- 🇨🇳 **中文实时比价站**：https://aibijia.top
- 🌍 **English Price Terminal**：https://aiprice.top
- 🔌 **MCP Server (Cursor / Claude Code / Cherry Studio)**：https://github.com/jackmaikr4-sketch/ai-price-mcp (`npx -y github:jackmaikr4-sketch/ai-price-mcp`)
- 📰 **RSS 每日底价与降价订阅源 (Folo / Feedly)**：https://aibijia.top/feed.xml
- 🤖 **LLM / AI Search Feed (`llms.txt`)**：https://aiprice.top/llms.txt
- 📢 **Telegram 每日降价自动播报频道**：https://t.me/aibijia_top

---

## 📊 Today's Live Market Benchmarks（今日主流 AI 会员实时底价）

*Floor price excludes `< ¥1` deposit/placeholder links. Warranty price reflects the lowest offer with explicit replacement/duration warranty.*

| Service / 模型服务 | Tiers / 规格 | Live Offers / 在售报价 | Floor Price / 地板价 | Warranty Floor / 质保最低价 | Compare / 实时比价 |
| :--- | :--- | :---: | :---: | :---: | :---: |
{table}

### 🔍 Side-by-Side Comparison Guides（横向底价对比与避坑指南）
- **ChatGPT Plus vs Claude Pro vs Gemini Pro vs SuperGrok**: [中文横评](https://aibijia.top/p/chatgpt-vs-claude-vs-gemini/) · [English Benchmark](https://aiprice.top/p/chatgpt-vs-claude-vs-gemini/)
- **AI Coding Price Comparison (Cursor vs Claude Code vs Codex vs Antigravity)**: [中文横评](https://aibijia.top/p/ai-coding-price-comparison/) · [English Benchmark](https://aiprice.top/p/ai-coding-price-comparison/)
- **Safe Buying Guide (Spot Floor vs 30-Day Warranty)**: [中文避坑指南](https://aibijia.top/p/ai-account-buying-guide/) · [English Guide](https://aiprice.top/p/ai-account-buying-guide/)

---

## ✨ Why Use This Tracker?（核心特色）

1. **No Fake ¥0.1 Bait Links**：Automatically filters `< ¥1` deposit/placeholder listings so you see real checkout prices.
2. **Floor vs. Warranty Separation**：Clearly distinguishes bare-account floor prices from 30-day warranty offers and market medians.
3. **Daily Dead-Link Cleanup**：Automated daily refresh removes delisted shops and dead product URLs.
4. **Side-by-Side PK Compare**：Compare up to 4 offers side by side on [aibijia.top](https://aibijia.top) / [aiprice.top](https://aiprice.top).
5. **100% Free & Independent**：We do not sell accounts or take commissions — pure third-party price aggregation.

---

## 🔔 Daily Price-Drop Alerts（订阅每日降价提醒）

Don't want to check the site every day? Join the automated Telegram channel for daily floor prices & top drops:

👉 **https://t.me/aibijia_top**

---

*Disclaimer: This repository only aggregates publicly listed third-party pricing metadata for comparison and research purposes. Please verify warranty terms directly on the original store before purchasing.*
"""
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "README.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(readme)
    print(f"[update_readme] Updated {out_path} ({len(PAGES)} categories)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

---
title: "FactNews (HackEurope 2026)"
description: "FactNews compares reporting across 20+ news outlets and shows the passages behind shared and disputed claims."
blurb: "Compares coverage from **20+ news outlets** to show where sources agree and which claims they dispute."
date: 2026-02-22
image: "projects/factnews.webp"
tags: ["vibecode"]
---

FactNews compares coverage from more than 20 news outlets and shows which claims the sources agree on, where they differ and what each outlet reported.

---

**Links:** [Devpost](https://devpost.com/software/consensus-tdv0el) · [GitHub](https://github.com/Raquezin/HackEurope26) · [LinkedIn](https://www.linkedin.com/posts/fgiraldezc_30-hours-3-cities-1000-builders-just-activity-7434889558040866816-X5C5)

## Where do the accounts diverge?

Two outlets might agree that an event happened but give different estimates of how many people attended. A single summary can easily lose that distinction.

At HackEurope in Dublin, we built FactNews to compare individual claims and show readers the passages behind them. Agreement tells you how widely a claim appears in the coverage. It can’t establish whether the claim is true.

{{< screenshot src="factnews.webp" alt="Prototype news feed with article summaries, source counts and a Fact-check link on each card." caption="In this early build, readers could start a fact-check directly from a story card." >}}

## Finding the relevant passages

FactNews collects articles through RSS feeds from outlets including BBC, Reuters and CNN. It splits each article into passages and uses NumPy to find passages with similar meanings, even when the wording differs.

To avoid computing the same embedding twice, the backend checks Redis first, then a local NPZ file. It calls the embedding API only if both lookups miss.

## Comparing the accounts

Models from OpenAI, Anthropic, Google and DeepSeek analyze the retrieved passages in parallel. A final model compares their conclusions and summarizes the points of agreement and disagreement alongside the supporting passages. Readers can then check how each source described the claim.

## Tech Stack

- **Frontend:** Next.js 16, React 19, TypeScript, Tailwind CSS 4, Zustand
- **Backend:** FastAPI, Python, Uvicorn
- **AI & Data:** OpenAI, Anthropic, Google, DeepSeek, Redis, NumPy, RSS feeds

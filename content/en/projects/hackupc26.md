---
title: "Blue Lobster (HackUPC 2026)"
description: "Blue Lobster, built at HackUPC 2026: a digital twin and predictive maintenance co-pilot for the HP Metal Jet S100 3D printer."
blurb: "A digital twin of an HP Metal Jet S100 printer lets operators replay the readings leading up to a simulated failure. **Built in 36 hours.**"
date: 2026-04-26
image: "projects/blue-lobster.webp"
tags: ["vibecode"]
---

Blue Lobster simulates wear in an HP Metal Jet S100 3D printer. Operators can rewind a simulated failure and inspect the readings that led up to it.

---

**Links:** [Devpost](https://devpost.com/software/blue-lobster) · [GitHub](https://github.com/Raquezin/HackUPC26)

{{< screenshot src="blue-lobster.webp" alt="A 3D model of the HP Metal Jet S100 with a timeline below and an alerts panel on the right." caption="The timeline lets operators rewind the simulation to inspect the printer before a failure." >}}

## When should you service a printer?

Inés Dávila, Marc Altabella, Pablo Cobos and I built Blue Lobster in 36 hours at HackUPC in Barcelona. We wanted to explore a maintenance decision. Replace a part early and you lose some of its useful life. Wait too long and you risk a breakdown.

## Testing maintenance decisions

We built a digital twin in PyTorch to simulate how components wear down. That gave us a way to try different maintenance decisions without damaging a physical printer. A Deep Q-Network learned when to intervene by weighing maintenance costs against the risk of failure.

## Replaying a failure

An operator can move back through the simulation on a 3D dashboard built with React Three Fiber. Pick a point in time and you can inspect the printer’s state or ask the copilot what changed before the failure.

The FastAPI backend retrieves readings from SQLite for the selected simulation steps. We used `pytoony` to compress the time series before sending it to Gemini. That kept the prompt small while tying the explanation to the readings on screen.

## Tech Stack

- **Frontend:** Next.js 16, Tailwind CSS, React Three Fiber, Three.js
- **Backend:** FastAPI, SQLite, Google Gemini API
- **Machine Learning:** PyTorch, Deep Q-Network, tabular Q-learning

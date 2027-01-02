---
title: "Anti-Ultron (HackSpain 2026)"
description: "We built Anti-Ultron at HackSpain in Madrid to trace AI agent activity, spot risky sequences of tool calls and alert the person on duty."
blurb: "Anti-Ultron connects an AI agent’s actions across time and calls the person on duty when a sequence looks critical."
date: 2026-09-20
image: "projects/anti-ultron.webp"
---

Marc Altabella, Pablo Cobo, Jon Ortega, Carlos Eduardo Domínguez and I built **Anti-Ultron** for the HappyRobot challenge at [HackSpain 2026](https://hackspain.com/), held at UPM’s School of Telecommunications Engineering in Madrid from September 18 to 20.

---

**Links:** [GitHub](https://github.com/carlosedm10/agi-jev-containment)

{{< screenshot src="anti-ultron.webp" alt="AngryRobot dashboard with an agent activity graph on the left and four completed protective actions above the container logs on the right." caption="In this simulated incident, the dashboard shows the Atlas sandbox shutting down and the call to the on-duty responder." >}}

## What does the person on call see?

Imagine getting a call because an AI agent sent an email. The first thing you’d want to know is what it sent and where that information came from. A log entry that says “email sent” won’t get you very far.

Our dashboard lets you replay four recorded scenarios. Pick a run and you can follow the agent’s tool calls on a timeline, see how the risk level changed and trace the events that led to the alert.

## When does the phone ring?

Jev assesses the sequence of actions. At the critical level, our monitor can isolate one agent and have HappyRobot call the person on duty. Taking the whole environment offline requires that person’s approval. The demo simulates the shutdown so you can inspect the response and keep using the dashboard.

## How we tested it

We compared four models on eight sequences. Jev matched the expected severity range and escalation decision in **all eight cases**, with a mean response time of **1.85 seconds per call**. The [technical write-up]({{< relref "blog/anti-ultron" >}}) walks through the two mistakes another model made and why they matter to the person on call.

We used Python and FastAPI for the monitor, Neo4j for the event graph and React with Vite for the dashboard.

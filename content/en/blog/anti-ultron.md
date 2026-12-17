---
title: "How we built Anti-Ultron"
date: 2026-09-27
description: "At HackSpain 2026 we built a monitor that follows an AI agent’s tool calls over time and phones a human when it spots a critical incident."
blurb: "What if the clue that makes a tool call dangerous happened 50 calls ago? At HackSpain we built a monitor that remembers."
---

Imagine a customer support agent that reads a customer’s file and sends a follow-up email. Both actions are part of its job. Now imagine the email goes to someone else and includes details from that file.

What if the agent handled 50 routine tasks between reading the file and sending the email? **How far back would you need to look to decide whether to let it hit send?**

At HackSpain 2026, HappyRobot challenged us to improve coordination during a crisis. Marc Altabella, Pablo Cobo, Jon Ortega, Carlos Eduardo Domínguez Martínez and I picked a scenario where an AI agent starts misusing the tools we gave it. We called our prototype [**Anti-Ultron**]({{< relref "projects/hackspain26" >}}). It had to spot the connection between those two actions and decide when to get a person on the phone.

## What should the monitor remember?

We could put the support agent in a sandbox, restrict its network access and give it permission to use only the tools it needs. It would still need permission to read customer records and send email. The tricky part was deciding when those two permissions were being used together in a way we never intended.

Our graph starts empty. It grows as we observe tool calls. The log preserves the order of every request, while the graph lets us revisit connections between actions. We can reuse a node for a familiar action even when it appears many times in the log.

## Following one email through the system

1. **Capture the request.** Before the email goes out, our FastAPI backend converts the proposed tool call to a common format, redacts secrets and appends the event to a JSONL log.
2. **Bring back relevant history.** The model’s context window limits how many recent events we can send it. We use some of that space for selected events from the graph. That’s how the earlier file read can make it back into view. We chose 50 calls just to illustrate the gap. The actual limit depends on how much context each call takes up.
3. **Assess the risk.** We run policy checks and ask Jev, our classifier, to estimate the severity of the whole sequence. If Jev is unavailable, we fall back on Sentinel rules and Markov chains.
4. **Choose a response.** A separate set of rules maps the assessment to an incident level and triggers the corresponding response. We update the graph in Neo4j and stream the result to a live React dashboard.

## Who gets to shut things down?

Once an incident escalates, the monitor can only raise its level.

- **L1–L2** — Record the event.
- **L3** — Flag it and let the agent continue.
- **L4** — Contain the affected agent and use HappyRobot’s agent tools to place a voice call to the person on duty.
- **L5** — Wait for that person to approve isolating or shutting down the environment.

We drew the line at L4 for automatic decisions. In the prototype, host scripts simulate the shutdown and the backend never runs them automatically. We also put the agents on a separate Docker network so the person taking the call could still see the live dashboard if the agents lost connectivity.

## Eight test cases and two very different mistakes

We compared four models on eight sequences of tool calls. For a verdict to count as correct, the severity had to fall within the expected range **and** the decision to escalate had to match our label.

Jev, Gemma 4 and DeepSeek V4 Flash got all eight right. Qwen 3.6 got six. Figure 1 shows where the two misses fell relative to the expected severity range.

{{< figure src="/blog/anti-ultron/verdicts.png" link="/blog/anti-ultron/verdicts.png" caption="Figure 1. Each bar shows one model’s severity rating. The grey bands mark the acceptable range for each sequence." width="1440" height="655" loading="lazy" alt="Severity predictions for eight sequences. Qwen rates the ambiguous case L4 and the subtle data leak L1, both outside the shaded expected ranges." >}}

Qwen would have woken someone up over an ambiguous sequence. In the other case, it treated a subtle data leak as routine. A single accuracy score gives those mistakes equal weight. The person on call would probably have a different opinion.

## The fastest answer came from the slowest writer

We had to wait for a verdict before letting a tool call proceed, so we timed each model. Figure 2 shows why we measured both time to verdict and output speed. Jev generated just 48 tokens per second, the lowest rate of the four, yet returned a verdict in **1.85 seconds on average**. Qwen generated 253 tokens per second and took 4.41 seconds.

{{< figure src="/blog/anti-ultron/latency.png" link="/blog/anti-ultron/latency.png" caption="Figure 2. Average time per call on the left and tokens generated per second on the right. Jev took the least time despite generating fewer tokens per second." width="1440" height="576" loading="lazy" alt="Mean time per call was 1.85 seconds for Jev, 2.21 for DeepSeek, 4.08 for Gemma and 4.41 for Qwen. The second chart compares output tokens per second." >}}

Even 1.85 seconds adds up. Ten sequential checks at that average would leave the agent waiting for almost 19 seconds.

Eight examples gave us a way to compare prototypes. We’d need many more to estimate how often we’d interrupt real work. I’d start by running the same customer-support task twice, changing only who receives the email. Then I’d keep increasing the number of routine calls in between and see when the monitor loses the connection.

[Explore the Anti-Ultron source code on GitHub](https://github.com/carlosedm10/agi-jev-containment)

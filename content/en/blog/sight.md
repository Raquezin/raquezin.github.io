---
title: "Why we gave Sight a 16 ms loop and a 5-second escape hatch"
date: 2026-11-16
description: "At DurHack 2026 we split spoken navigation for blind and low-vision pedestrians into a local depth loop and a cloud model that drops late answers."
blurb: "What if a cloud model says “keep going” a second after someone steps in front of you? Inside Sight’s dual-speed audio architecture and latency numbers."
image: "projects/sight.webp"
---

Imagine walking down a corridor wearing headphones while an app describes the path ahead. A cloud vision model takes a full second to reply, and right before the audio starts playing, a chair or a person enters your lane.

What should happen to the sentence that’s already on the way to your ear? **And how fast does an obstacle warning need to be before it’s too late to stop?**

At DurHack 2026 at Durham University, Inés Dávila, Marc Altabella and I built [**Sight**]({{< relref "projects/durhack26" >}}) in 24 hours. A phone strapped to the chest streams video to a laptop GPU, which speaks directions back through headphones. The prototype won 1st place in the Accenture track, 3rd place in the Qube Research & Technologies × OpenAI CTF track, and reached the Marshall Wace finals (4 teams out of 90+) among 690 participants.

## Two speeds, because physics doesn’t wait for an API

In our latency budget (`docs/latency-budget.md`), we anchored the hazard loop to a **300 ms hard bound** from capture to first audio sample—20 ms below the 320 ms wearable obstacle-avoidance bound reported by Gao et al. (2025). That also ruled out Bluetooth: default SBC adds roughly 220 ms on its own (150–800 ms across A2DP), so we assumed wired headphones.

No cloud round trip fits reliably inside 300 ms, so we split Sight into two independent paths enforced by a hexagonal architecture (`tests/architecture/` checks import rules, keeps every Python file under 300 lines, and forbids comments and docstrings):

1. **Local hazard and steering loop.** Runs on an RTX 5070 Ti Laptop GPU (`da3metric-large` via `fastforks`, `mode="kernels"`, long side 504, using 0.63 GiB allocated / 0.78 GiB peak). Every frame becomes a 3×15 grid of 45 zone distances. No network calls.
2. **Async cloud guidance loop.** Sends a JPEG and the zone geometry to Gemini (`gemini-3.5-flash-lite`) for route context and object tags, then streams speech with ElevenLabs (`eleven_flash_v2_5`).

## Turning a depth map into 45 honest numbers

A naive minimum over a depth map triggers false alarms every time one noisy pixel appears on a wall edge or the floor.

In `zones.py`, Sight first fits the floor plane each frame by probing 24 rows in the bottom 55% of the image (`FLOOR_TOP = 0.45`), taking each row’s 90th-percentile depth, and voting on row pairs whose implied camera pitch (`-20°` to `40°`) and mount height (`0.75×`–`1.35×`) make physical sense. Anything beyond `90%` of the expected floor depth is treated as ground and ignored.

Inside each of the 45 zones, pixels past 10 m are dropped, zones with fewer than 25% valid pixels are flagged invalid rather than assumed clear, and the zone distance is the **5th percentile** instead of the raw minimum. Calibration mattered more than expected: with our initial `70°` horizontal field of view, every distance read 20–25% short. Switching to `58°` (the iPhone wide camera’s portrait FOV) brought tape-measure error on a handheld 480×640 phone to **+11.8% at 1 m, −3.5% at 2 m and +7.1% at 3 m**.

The hazard rule checks the central walking corridor (half-width `0.4 m`). It triggers `CAUTION` below `3.0 m` and `STOP` below `1.5 m`, but only after **2 consecutive frames** agree. When `STOP` fires, `escape()` picks left or right using the deepest and total clearance on each side, with hysteresis so it doesn’t flip-flop between directions.

## Interrupt first, discard late answers

All audio passes through `SpeechArbiter`, which ranks utterances with three integer priorities: `HAZARD (0)`, `GUIDANCE (1)` and `DESCRIPTION (2)`. Lower wins.

- **Preemption with a generation counter.** If a hazard arrives while ElevenLabs is playing or still streaming, the arbiter calls `sink.interrupt()`, increments `_generation` under a lock, and the streaming coroutine exits as soon as it sees the mismatch.
- **No TTS delay on warnings.** The 15 static phrases (`"Stop."`, `"Stop. Turn left."`, `"Road crossing ahead. Stop."`, etc.) plus `"Continue for 0..9 metres."`—25 phrases total—are pre-rendered in the phrase cache. Any newly streamed ElevenLabs sentence is also saved in memory after it plays once. Cooldowns prevent chatter (`2.0 s` for hazards, `5.0 s` for guidance).
- **Double staleness check on cloud guidance.** At most one Gemini request is in flight at a time, triggered at least `2.0 s` apart when ≥ 20% of zones shift by `1.25×` (or every `8.0 s` otherwise), and timed out after `5.0 s`. When a reply arrives, `still_valid()` drops it if ≥ 40% of zones have shifted by `1.6×` since capture, and `permits()` checks whether the *current* frame’s geometry still allows that move.
- **Road-crossing latch.** If scene tags spot a road crossing, Sight suppresses `"Keep going straight."` and `"Path is clear."` for **12 seconds**, even when the depth grid looks open.

## What our benchmarks actually showed

Everything is stamped with `time.monotonic_ns()` at frame arrival and tracked per stage in `LatencyTrace`. Here is what we measured on the RTX 5070 Ti Laptop GPU in November 2026:

| Stage | p50 | p95 | p99 / max |
| --- | --- | --- | --- |
| Perception (10-min soak, 17,779 frames, 0 skipped) | 14.99 ms | 15.45 ms | 15.66 ms |
| Perception (150 s looped walk, real cloud) | 15.32 ms | 15.90 ms | 16.25 ms |
| Hazard alert (150 s looped walk, 43 clips) | 15.91 ms | 16.37 ms | 22.10 ms |
| Hazard `age_ms` (live `phone` walk, 47 clips) | 17 ms | 18 ms | 37 ms max |
| Hazard `age_ms` (replayed `video`, 41 clips) | 16 ms | 16 ms | 22 ms max |
| ElevenLabs `eleven_flash_v2_5` (20 sentences, HTTP stream) | 192 ms | 206 ms | 206 ms |
| Gemini `gemini-3.5-flash-lite` (12 unseen frames) | 1,037 ms | 11.4 s | — |

The Gemini number taught us not to trust a looped demo. On a 10.7-second recorded walk looped for 150 seconds, Gemini returned answers in **784 ms p50 / 941 ms p95 / 1,018 ms p99**—flattering because it kept seeing the same images. On **12 unseen walk frames** (gate G2), p50 jumped to 1,037 ms and p95 blew out to **11.4 seconds**, missing our 700 ms p50 gate (only 42% finished under 1.0 s). Meanwhile, keeping an HTTP stream open to ElevenLabs beat opening a fresh WebSocket per sentence (192 / 206 / 206 ms vs 248 / 272 / 380 ms). In the 150-second looped run, the `tts` stage recorded zero samples because every spoken answer matched the 25-phrase cache.

We also ran two cloud-failure drills on the recorded walk: when Gemini returned HTTP `429` for 60 seconds, Sight delivered 17 hazard clips at ≤ 17 ms and 11 local directions with zero crashes. Started inside an empty network namespace for 45 seconds (with the phrase cache already on disk), it delivered 12 hazard clips at ≤ 20 ms and 9 local directions.

## What the clock missed

Our numbers start when a frame **arrives** on the laptop and stop when audio is **handed to the sink**. Camera exposure, phone JPEG encoding and upload, and DAC-to-ear playback all sit outside that clock. We designed a slow-motion LED-and-speaker glass-to-ear test to measure that offset and subtract it from the 300 ms deadline (`deadline_offset_ns`), though we didn’t run it during the hackathon. We also didn’t test the network dropping mid-run or evaluate Sight with blind pedestrians—this is a 24-hour prototype, not a mobility aid.

[Explore the Sight source code on GitHub](https://github.com/raquezin/durhack26)

---
title: "Sight (DurHack 2026)"
description: "Sight uses a phone camera, a laptop GPU and spoken directions to help blind and visually impaired people navigate around obstacles."
blurb: "Sight uses video from a phone to warn blind and low-vision pedestrians about obstacles by voice. **1st in the Accenture Track.**"
date: 2026-11-15
tags: ["vibecode"]
---

Sight uses a phone camera and spoken warnings to help blind and low-vision pedestrians navigate around obstacles.

---

**Links:** [Devpost](https://devpost.com/software/sight-v3qzmw) · [GitHub](https://github.com/raquezin/durhack26)

{{< screenshot src="sight.webp" alt="A classroom camera view beside a depth map and a diagram of the path around a chair." caption="Sight spots a chair ahead and tells the walker to stop and turn left." >}}

## What happens when the path changes?

Inés Dávila, Marc Altabella and I built Sight in 24 hours at DurHack 2026 at Durham University. A phone strapped to the user’s chest films the path ahead. The user hears directions through headphones.

Our prototype had to handle a timing problem. Imagine hearing “keep going” just as someone steps in front of you. Which message should play, and what should happen to the old directions?

## When a warning takes priority

**Obstacle warnings** run locally. A laptop GPU estimates distances from each frame and identifies objects in the path. If something blocks the way, Sight interrupts the current directions and plays a prerecorded warning.

**Route guidance** takes longer. When the scene changes, Gemini uses the image and depth estimates to suggest where to go. ElevenLabs turns the suggestion into speech. If the user has already moved past that scene, Sight discards the instruction.

## What we timed

We started the clock when a frame reached the laptop and stopped it when Sight sent the warning to the audio output. The median was **16 ms**. Camera capture, transmission to the laptop and playback through the headphones fall outside that measurement.

The [technical write-up]({{< relref "blog/sight" >}}) walks through the floor-plane depth grid, the priority speech arbiter and the full latency benchmarks.

## Results

DurHack brought together 690 participants. We competed in three tracks.

- **1st place** in the Accenture track.
- **3rd place** in the Qube Research & Technologies × OpenAI CTF track.
- **Marshall Wace finalist**, one of four teams selected from a field of over 90.

## Tech Stack

- **Computer vision** — Python, PyTorch, Depth Anything 3, RT-DETRv2, SAM 2.1 and DINOv2
- **Voice guidance** — Gemini and ElevenLabs
- **Dashboard and streaming** — React and WebSockets

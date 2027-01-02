---
title: "Snake Algorithms"
description: "Snake in C11 and SDL3 with an automated player that simulates eating the apple and checks for a route back to its tail."
blurb: "Play Snake or watch the algorithm check for an escape route before it eats each apple. **Built in C with SDL3.**"
date: 2026-01-20
image: "projects/snake.webp"
---

I wrote Snake in C11 so I could play it myself or watch an algorithm decide when to go after the apple.

---

**Links:** [GitHub](https://github.com/Raquezin/Snake_algorithms)

{{< screenshot src="snake.webp" alt="A green snake loops around a wide board with a red apple just beyond a bend in its body." caption="The automated player checks whether it can still reach its tail after eating the apple." >}}

## What happens after the next bite?

[This video](https://youtu.be/BCpKJrGHBJA) inspired me to build a Snake player. The interesting part was what happens when the shortest route to the apple leaves the snake boxed in by its own body.

## Looking one meal ahead

On every move, the algorithm follows these steps.

1. **Find a route.** A breadth-first search (BFS) looks for the shortest path to the apple, rejecting routes that would leave an isolated cell.
2. **Simulate the bite.** The algorithm simulates the snake following that path and growing by one cell. A second BFS checks whether the new head can still reach the tail. If it can, the algorithm takes the first step toward the apple.
3. **Buy time.** If the apple is unreachable or the escape check fails, the algorithm finds a path to the tail. It lengthens that path with two-cell detours wherever they fit. As the tail moves, it frees up space that might open a route to the apple on a later turn.

## One game, four ways to play

Both keyboard and automated play work in the terminal and in an SDL3 window. All four builds share the rules in `game.c` and the automated player in `ai.c`. The two SDL3 builds share their window code, too. I used Claude Opus to generate the frontends.

The snake’s body and the BFS frontier use the same circular queue implementation. Grid size, window dimensions and SDL3 playback speed are configurable in `const.h`.

## Tech Stack

- **Language:** C11
- **Graphics:** SDL3
- **Build:** CMake

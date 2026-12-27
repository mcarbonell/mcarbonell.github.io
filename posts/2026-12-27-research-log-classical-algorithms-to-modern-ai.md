---
title: Starting a public lab notebook: from classical algorithms to modern AI
date: 2026-12-27
tags: [notes, methodology, algorithms]
summary: Why I am turning this site into a working research notebook — bringing 30 years of chess engines, heuristic search, and low-level engineering to architectures, optimisation, agent control, and interpretability.
math: true
---

Until today this domain was a static one-page CV. Starting now, it is a **public lab notebook**: a place to publish research notes, empirical benchmarks, architecture write-ups, and — just as importantly — **negative results** when a hypothesis breaks under audit.

## Why this lens

Most of my engineering life happened before modern deep learning. I grew up reading every issue of the *ICCA Journal*, writing chess engines, programming the AI for *PC Fútbol*, and building production systems across early web infrastructure and startups.

Working on game trees and combinatorial search for decades leaves two permanent habits:

1. **Hardware reality beats paper elegance.** On a real CPU, L1 cache residency, memory bandwidth, and branch behaviour matter at least as much as asymptotic FLOP counts.
2. **Ground truth is unforgiving.** A move generator either passes `perft` or it has a bug. An endgame tablebase either matches exact minimax or it does not. You cannot talk your way around an incorrect node count.

When I moved into independent AI research, those same habits naturally pushed me toward questions where classical algorithms, control theory, and systems thinking meet modern neural networks.

## What I am working on

The [Research](../../research/index.html) tab tracks five active lines across 44 public repositories:

| Line | Core question | Representative work |
| --- | --- | --- |
| **Hardware-aware architectures** | Can we replace dense $O(L \cdot D^2)$ blocks with cache-resident or spectral $O(N)$ structures? | `cortical-microcolumns`, `dirichlet-regularization`, `delta-phase` |
| **Black-box optimisation & PEFT** | How far can zeroth-order and low-memory methods go without backprop? | `cameo-zo`, `dge-optimizer`, `smo-optimizer`, `spec-rama` |
| **Agent control** | How do we keep long-horizon LLM agents auditable and bounded without fine-tuning? | `soma`, `soma-lite`, `sentient-npc-architecture` |
| **Interpretability & alignment** | Can self-referential functional valence ($V_{1p}$) be tested with causal steering and ablation? | `consciousness-valence-experiments`, `empathy-alignment` |
| **Classical search & exact ground truth** | What do exact domains (chess tablebases, TSP, adaptive sorting) reveal about representations? | `neural-tablebases`, `chess-movegen-js`, `segment-sort` |

## The ground rules for this notebook

> Every experiment published here should state its refutation condition before the first run, report multi-seed statistics ($\ge 5$ seeds, no victory declared below $2 \cdot \text{SE}$), and link directly to the code and logs.

When an idea fails — like our 2D wavelet non-autoregressive synthesis hypothesis in `spec-wave`, which hit an entropic floor around ~337 PPL — the audit stays public rather than disappearing into a drawer.

In upcoming posts I will start unpacking individual projects in detail: the C11 AVX2 micro-kernel behind `cortical-microcolumns`, why structured low-rank subspaces stop zeroth-order variance collapse in `cameo-zo`, how somatic context pressure governs 100+ turn runs in `soma`, and causal steering results on open-weights models.

If any of this overlaps with what your team is working on, feel free to [reach out](mailto:marioraulcarbonell@gmail.com).

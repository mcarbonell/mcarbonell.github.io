---
title: "The Deep Blue to Fritz Law: Why Compute Bans Don't Hold"
date: 2027-01-01
tags: [ai-policy, algorithms, hardware, essay]
summary: In 1997 it took 480 custom IBM chips to beat Garry Kasparov. Nine years later, Deep Fritz beat Vladimir Kramnik on a consumer Intel CPU. Why algorithmic compression and hardware scaling break governance plans built on permanent compute monopolies.
---

I know computer chess from the inside. In the 1990s I co-authored a chess engine called *Killer*, competed in the Spanish Computer Chess Championship, and organized the 2nd championship in Valencia in 1994 ([Chess Programming Wiki](https://www.chessprogramming.org/Mario_Carbonell_Martinez)). Anyone who lived through that era watched a lesson unfold in real time that AI policy discussions still keep forgetting.

![Participants at the 2nd Spanish Computer Chess Championship, Valencia, 1994](../../assets/sccc1994-group.jpg)

*Participants at the 2nd Spanish Computer Chess Championship, Valencia, 1994 (that is me in the front row, second from the left).*

In May 1997, **Deep Blue** defeated Garry Kasparov. At the time, it looked like peak supercomputing: 30 IBM RS/6000 SP nodes packed with 480 custom VLSI chess chips, evaluating roughly 200 million positions per second. It was a one-off industrial monument that no individual could dream of owning.

Less than a decade later, in 2006, **Deep Fritz 10** defeated reigning world champion Vladimir Kramnik 4-2 running on a consumer Intel Core 2 Duo PC. Already by 2004, commercial engines on ordinary desktop CPUs were playing at super-grandmaster strength. Today, Stockfish with NNUE runs on a cheap smartphone and would crush Deep Blue without breaking a sweat.

Call that pattern the **Deep Blue to Fritz Law**: *frontier capability that requires a supercomputer today compresses onto consumer hardware within a few years.*

---

## Two engines of compression, not one

People often attribute this purely to Moore's law. That misses half the story. Hardware gets faster, denser, and cheaper per watt, but **algorithms and representation do at least as much of the work**.

In computer chess, Fritz and later Stockfish did not beat Deep Blue by matching its raw 200 million nodes per second on a laptop. They beat it by searching far more selectively (null-move pruning, Late Move Reductions, better move ordering), representing the board as 64-bit bitboards, and eventually co-designing sparse incremental neural evaluation (NNUE). Better algorithms shrank the compute requirement by orders of magnitude while hardware caught up from below.

The exact same double compression is happening right now in language models:

- **Distillation and data quality** let small models inherit capabilities that originally required massive pretraining runs.
- **Architectural sparsity and hybrid memory** (high-sparsity MoEs, linear/MLA attention hybrids, on-chip weight layouts) cut active FLOPs and memory bandwidth per token dramatically.
- **Quantization** (FP8, INT4, FP4, and sub-2-bit ternary formats) shrinks the VRAM footprint until frontier-class models from two years ago fit on a single gaming GPU or laptop.

Every frontier breakthrough starts expensive. None of them stays expensive for long.

---

## Why the "enriched uranium" analogy breaks down

A surprising number of AI governance and safety proposals rest on an implicit analogy to nuclear non-proliferation. The idea is simple: frontier training requires gigantic datacenters, specialized chips, and megawatts of power. Therefore, if we monitor, license, or cap large compute clusters (or centralize frontier training inside a single international "monolab" or enforce a global training ban), we can contain dangerous capabilities indefinitely.

That analogy works for **enriched uranium** because the physical barrier never shrinks. You cannot distill a centrifuge into a Python script, and Moore's law does not let a hobbyist enrich uranium-235 on a laptop nine years later.

With software and algorithms, a compute ban only regulates the **instantaneous frontier** for a narrow window of time. It cannot put discovered capabilities back in the bottle:

1. **Algorithms leak and compound.** Even if you freeze the largest training runs tomorrow, researchers and engineers will keep improving architectures, quantization, post-training, and inference harnesses on modest hardware.
2. **Consumer hardware keeps rising.** The capability level that required a billion-dollar cluster in 2024 or 2025 steadily drifts down into workstations, small local clusters, and eventually single consumer devices.
3. **Enforcement scales poorly once capability goes local.** You can inspect a 100,000-GPU facility from orbit via its power grid and cooling towers. You cannot inspect millions of local machines running open weights or distilled checkpoints.

A safety plan whose exit condition depends on permanently banning frontier AI or maintaining a global compute monopoly is fighting gravity. It assumes that today's hardware threshold will remain a permanent wall, when history shows it is a receding tide.

---

## What actually holds when capability democratizes

Pointing out that compute bans do not hold is not an argument against AI safety. It is an argument against **fragile** safety strategies that rely on permanent centralization or security through scarcity.

Computer security learned this lesson decades ago. Early cryptographic policy tried to treat strong encryption like munitions and restrict its export. That failed because math is portable. Real security arrived only when the industry stopped assuming adversaries lacked access to strong cryptography and instead built **defense in depth**: hardened systems, continuous auditing, verifiable protocols, and open defensive tools that scale with the threat.

AI safety faces the same shift. If today's frontier capabilities are guaranteed to become tomorrow's local consumer software, then resilient safety has to survive widespread deployment:

- **Harden the targets, not just the datacenters.** Critical infrastructure, software supply chains, and biosecurity need automated AI-assisted defense that stays ahead of local offense.
- **Design for verifiability and bounded control.** Favor architectures, agent harnesses, and formal/automated verification methods where safety does not depend on hoping nobody else can run a capable model.
- **Accept decentralization as a baseline condition.** Hyperscalers will always have a niche at the very top of the scale curve, just as IBM kept a mainframe niche after the PC arrived. But the center of gravity will move outward.

Deep Blue was a monument. Fritz was a program on a desktop. Any plan for the next decade of AI that forgets how quickly monuments become software is building on sand.

---

*Ideas and computer-chess background are mine; drafted and edited in dialogue with Gemini.*

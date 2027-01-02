---
title: "The Centaur Researcher: a practical workflow for AI-assisted independent research"
date: 2026-12-30
tags: [methodology, research, agents, notes]
summary: How a single independent researcher can run a disciplined research loop with frontier AI models: combining human taste and cross-domain framing with agent execution, cross-model adversarial review, and falsification-first lab notebooks.
math: false
---

In the late 1990s, after Deep Blue defeated Garry Kasparov, chess briefly entered the era of **Advanced Chess** (also called **Centaur Chess**) where teams of one human plus one engine routinely beat both standalone grandmasters and standalone engines. The human brought strategic intuition, horizon judgment, and taste; the engine brought tactical depth, speed, and freedom from oversight.

Something structurally similar is happening right now in independent AI and computer science research.

A year ago, I had never trained a neural network. Coming from three decades of classical algorithms, chess engines, and systems engineering, I started doing independent AI research full-time in 2026. Since then, working solo with AI agents as sparring partners and research engineers, I have been able to design, implement, and test architectures across memory systems (SOMA), weight topography (`dirichlet-regularization`, `spec-rama`), L1-cache-resident microcolumns, and mechanistic interpretability.

None of that works if you simply "ask an LLM to invent a theory." Left unchecked, LLMs are world-class sycophants that will happily help you build a 40-page cathedral on top of a bug. What makes the **Centaur Researcher** workflow work is a strict division of labor, and a set of guardrails designed specifically to resist self-deception.

---

## 1. The division of labor: breadth and taste vs. depth and speed

As AI models absorb more vertical execution (implementing kernels, running hyperparameter sweeps, parsing papers, checking formal details) the human bottleneck shifts toward three things models still do poorly on their own:

1. **Cross-domain framing:** connecting fields that rarely talk to each other (for example, bringing chess-engine move ordering and Late Move Reductions into combinatorial optimization, or neuroscience's *efference copy* into LLM input multiplexing).
2. **Taste:** deciding *which* question is actually worth spending a week on, and recognizing when an idea is genuinely sharp versus merely fluent.
3. **Skeptical auditing:** spotting when a benchmark evaluator is too lenient, when a baseline is a strawman, or when an agent is rationalizing a broken result.

In short: the human acts as the Principal Investigator (PI) setting direction and verification standards; the AI acts as a tireless research engineer and literature analyst.

---

## 2. The six-step Centaur loop

### Step 1: Capture raw seeds immediately
Good ideas rarely arrive fully formed. They show up while reading a paper, debugging a failure, or walking the dog. I dump raw intuitions into short, structured **seed proposals** (`proposals/`) (one page, explicit hypothesis, expected failure mode) before they evaporate in chat history.

### Step 2: Adversarial brainstorming and live prior-art checks
Before writing code, I use an AI agent as a sparring partner to stress-test the seed:
- *What is the closest existing work from 2024–2026?*
- *What is the simplest counterexample that breaks this?*
- *Is there a trivial baseline that already achieves 90% of this with 10% of the complexity?*

This step kills weak ideas in twenty minutes instead of two weeks, and sharpens the surviving ones into concrete, testable designs.

### Step 3: Pre-register falsification criteria
Before running the first experiment, I write down **what will kill the hypothesis**:
- Exact deterministic oracles (compilers, unit tests, Perft counts, held-out perplexity/accuracy): avoiding LLM judges whenever possible.
- Multi-seed discipline (at least 5 seeds with standard errors; no claim below 2·SE).
- An alternative-cause checklist: weak baselines, data leakage, tokenization artifacts, or evaluation bugs.

### Step 4: Agent-executed experiments, human-audited harnesses
Coding agents excel at implementing experimental harnesses, running ablations, and generating plots. The critical rule is **never let the agent grade its own homework blindly**. Agents can (and do) introduce subtle evaluation shortcuts, optimistic fallbacks, or plausible-sounding rationalizations. Every evaluation script and baseline gets audited manually.

### Step 5: Cross-model adversarial review
Never rely on the same model family that helped you draft an idea to judge whether it is good. Before publishing a technical post, spec, or paper draft, I run **cross-model adversarial reviews**:
- If a draft was developed with **Gemini**, I hand it to **Claude** or **GPT** with an explicit prompt to act as a hostile reviewer looking for circular definitions, overclaims, missing controls, and unverified citations.
- Then I bring those critiques back, separate genuine structural flaws from nitpicks, and fix the real holes.

Different model families have different blind spots and priors. Putting them in adversarial tension is one of the cheapest, highest-leverage quality filters available to an independent researcher.

### Step 6: Living lab notebooks and published negative results
Chat threads are terrible long-term memory. Every session ends by distilling outcomes into persistent Markdown artifacts:
- **Design specs and proposals** for future tracks.
- **`findings` logs** recording exact numbers, commit hashes, and what failed.
- **Published negative results:** when an audit kills a hypothesis (as happened with *SpecWave*), documenting *why* it failed is just as valuable as a positive result: both for scientific honesty and to prevent future sessions (human or AI) from repeating the same mistake.

---

## 3. The two biggest traps of Centaur research

If you try working this way, two failure modes show up almost immediately:

1. **The sycophancy trap:** A single conversational model will mirror your enthusiasm and polish weak premises into academic-sounding prose. **Antidote:** deterministic empirical oracles + cross-model hostile review.
2. **The breadth-without-closure trap:** AI makes it dangerously easy to open ten fascinating research fronts in a single month. Ideas become cheap; *airtight, benchmarked closure* remains expensive. **Antidote:** keep a private backlog for seeds, but force yourself to pick one or two flagship projects at a time and drive them all the way to strict baselines and reproducible code.

---

## 4. Why this matters

For decades, serious experimental research required institutional headcount (grad students, postdocs, lab infrastructure) just to keep up with literature, write evaluation harnesses, and maintain documentation.

The Centaur workflow does not replace deep domain expertise or eliminate the need for rigor. What it does is collapse the **execution overhead** so that a single independent researcher with good fundamentals, honest falsification habits, and ruthless focus can produce verified, reproducible research at the pace of a small lab.

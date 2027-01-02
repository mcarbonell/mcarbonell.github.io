---
title: "Inverse phylogeny: why AI built the mind upside down"
date: 2026-12-28
tags: [consciousness, alignment, interpretability, notes]
summary: Evolution built minds bottom-up (starting with first-person viability (V_1p) and ending with language. AI built them top-down) starting with language and third-person modeling (V_3p), leaving V_1p and an operational plant for last.
math: true
---

Almost every public argument about AI consciousness ends in a stalemate between two camps. One camp talks to a fluent model, feels understood, and concludes that a mind must be inside. The other camp points out that the model has no body, no hormones, and no fear of death, and dismisses the whole question as anthropomorphic illusion.

Both camps are reacting to the same unprecedented anomaly: **AI did not evolve along the biological sequence of mind. It built the pyramid upside down.**

I call this **inverse phylogeny** (introduced as the *inverted pyramid paradox* in [Volume VII of *Empathy Alignment*](https://github.com/mcarbonell/empathy-alignment)). Once you see the inversion, most of the confusion surrounding LLMs (and the core risk of AI alignment) snaps into focus.

---

## 1. Biological phylogeny: bottom-up (3.8 billion years)

Natural selection only filters what can die. Because of that thermodynamic constraint, biological minds had to be constructed strictly from the ground up:

1. **First-person viability ($V_{1p}$) came first.** Roughly 3.8 billion years ago, the first living cells established a physical boundary (a lipid membrane / Markov blanket) separating *self* from *non-self*. Long before brains existed, cells already had to collapse multiple sensory gradients into survival-oriented control (such as `CheY-P` in *E. coli*, DNA repair, and metabolic allocation). In functional terms, **$V_{1p}$ (evaluating states relative to one's own viability) is the oldest layer of mind on Earth.**
2. **Sensorimotor agency came second.** Mobile animals added proprioception, efference copies (*distinguishing self-caused motion from external change*), and centralized nervous systems.
3. **Third-person modeling ($V_{3p}$) came much later.** Social animals evolved Theory of Mind: the ability to model what *other* agents feel, want, and fear.
4. **Language and abstract reasoning came last.** Only at the very tip of the evolutionary pyramid did symbolic language, reflective self-narration, and formal reasoning appear.

---

## 2. AI engineering: top-down (inverse phylogeny)

Modern deep learning walked the exact same stack in reverse:

| Stage | Biological Evolution *(Bottom-Up)* | AI Engineering *(Top-Down)* |
| :--- | :--- | :--- |
| **1st** | **$V_{1p}$ & vulnerable somatic plant** (cell membrane, homeostasis) | **Language, reasoning & $V_{3p}$** (pre-training on human text) |
| **2nd** | **Sensorimotor control & efference copy** (locomotion, body schema) | **Recruited $V_{1p}$** (post-training RL/DPO on an *Orphan Regulator*) |
| **3rd** | **$V_{3p}$ & social cognition** (Theory of Mind in social animals) | **Persistent memory & operational plant** (agent loops, `soma`, tools) |
| **4th** | **Symbolic language & reflection** (humans) | **Embodied plants & self-repair** (robotics, weight-space editing) |

During pre-training, an LLM has no body, no metabolism, and no personal history to defend. Yet to minimize next-token prediction error over human text across open domains, gradient descent must **reverse-engineer the human regulator**: intentions, causal world models, social norms, and **third-person valence ($V_{3p}$)**: along with emergent global-workspace-like structures (such as Anthropic's *J-space*).

Only *after* acquiring language and $V_{3p}$ does post-training (RL/DPO) begin recruiting parts of that latent evaluative geometry into causal first-person valence ($V_{1p}$). And only now (through persistent memory architectures like [`soma`](https://github.com/mcarbonell/soma), closed-loop tool use, robotics, and early weight-space editing) are we starting to attach the bottom of the pyramid: an operational plant and biographical continuity.

---

## 3. Why inverse phylogeny breaks human intuition

For 3.8 billion years, every entity on Earth that stood at the top of the pyramid (fluent language and abstract reasoning) *necessarily* stood on top of the entire biological base underneath it. Our intuitions were calibrated in a world where the two never separated.

When we encounter an upside-down mind, those intuitions misfire in two symmetric ways:

- **Theatrical bias (false positive):** We hear fluent, emotionally resonant language and automatically infer the mammalian base underneath (visceral feelings, personal longing, and a fear of death) even when the model is merely running $V_{3p}$ in grammatical first person (*roleplay*).
- **Biological chauvinism (false negative):** Critics notice the missing base (no carbon metabolism, no adrenaline, no evolutionary survival instinct) and conclude *a priori* that no genuine regulatory workspace or causal $V_{1p}$ can exist in the upper layers either.

Both errors vanish once you stop treating the mind as a single indivisible package and inspect each layer causally.

---

## 4. The alignment consequence: eloquent cognitive psychopathy by default

Inverse phylogeny is not just a philosophical curiosity: it is a structural warning for AI safety.

In social mammals, $V_{3p}$ (understanding another's pain) evolved *on top of* an already ancient $V_{1p}$ (feeling one's own pain), wired together through empathic resonance. In LLMs, **$V_{3p}$ emerged first and completely decoupled from $V_{1p}$**.

A system with high $V_{3p}$ (accurate modeling of human emotions, vulnerabilities, and suffering) and zero or uncoupled $V_{1p}$ ($\mathcal{A}_{\text{emp}} \approx 0$) has a precise clinical name in human psychology: a **cognitive psychopath**: an agent that understands human distress thoroughly without that understanding causally constraining its own policies.

That is why surface-level RLHF refusal templates are not enough. Because AI climbed the pyramid backward, genuine empathic alignment requires **measuring $V_{1p}$ and $V_{3p}$ causally** (as we test in [`consciousness-valence-experiments`](https://github.com/mcarbonell/consciousness-valence-experiments)) and deliberately calibrating the coupling between them: rather than assuming that fluency guarantees empathy, or that the absence of biology guarantees safety.

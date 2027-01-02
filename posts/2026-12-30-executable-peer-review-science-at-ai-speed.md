---
title: "Executable peer review: building a scientific circuit at AI speed"
date: 2026-12-30
tags: [methodology, research, agents, notes]
summary: Traditional peer review was designed for human publication speed and suffers from gatekeeping, paywalls, and institutional insularity. As AI-assisted research accelerates, we need an open scientific circuit, not an AI-slop echo chamber, but executable review, cross-family adversarial audits, and living epistemic status tags.
math: false
---

The traditional scientific publishing circuit (six-to-twelve-month peer review, paywalls, anonymous gatekeeping, and institutional insularity where reviewers and authors all circulate in the same small networks) was designed for a world where producing a single study took a human team a year.

That bottleneck is already breaking. In [The Centaur Researcher](../the-centaur-researcher-how-i-do-independent-ai-research/), I described how a single independent researcher paired with frontier AI models can run a disciplined experimental loop at the pace of a small lab. As autonomous and Centaur research scales across mathematics, computer science, and engineering, human-speed peer review cannot keep up.

The obvious thought is to build an **open scientific circuit run at AI speed**: open repositories of papers reviewed by frontier AI models, feeding into a continuously updated, Wikipedia-like living knowledge base.

But there is an immediate, fatal danger in the naive version of that idea.

---

## 1. The smoke-factory trap

If you simply let LLMs write papers and let other LLMs review them by reading the PDF, you do not get faster science. You get an **automated smoke factory**: an *AI-slop ouroboros* where fluent, baroque prose convinces other language models to approve unverified claims.

We already see early signs of this in the wild: impressively dense, LLM-generated manuscripts filled with intimidating jargon that pass casual reading while hiding weak baselines, unverified scripts, or silent evaluation bugs. Language models are easily persuaded by well-formatted rationalizations, especially when the reviewer comes from the same model family as the author.

Text-only AI peer review is worse than slow human peer review.

---

## 2. Three pillars for an AI-speed scientific circuit

For an open, AI-speed research platform to produce real knowledge rather than noise, review must shift from **reading claims** to **verifying and falsifying them**:

### Pillar 1: Executable peer review (wherever computation suffices)
In software, ML, algorithms, and formal mathematics, a reviewer agent should never approve a paper from prose alone. The review pipeline should automatically:
1. Clone the repository into an isolated sandbox.
2. Re-run the declared seeds, ablations, and baselines, or run the formal verifier (e.g., **Lean 4** / Coq) on mathematical proofs.
3. Audit the evaluation harness itself for shortcuts, data leakage, or strawman baselines.
4. Attach a signed execution log directly to the publication.

If the code does not run or does not match the claimed numbers, the submission never graduates to verified status.

### Pillar 2: Cross-family adversarial review
Human peer review suffers from social insularity; AI peer review suffers from **model monoculture**. A paper drafted or assisted by Gemini should be audited by hostile reviewer agents from *different* model families (Claude, GPT, open-weights models), explicitly incentivized to break the claim, find missing controls, and check citations. No single model family should grade its own homework.

### Pillar 3: Living knowledge nodes with explicit epistemic status
Of course, **true scientific verification ultimately requires independent replication**, and not every field fits in a five-minute Docker container. You cannot casually re-run a multi-year clinical trial in medicine, a wet-lab biology protocol, or a multi-million-dollar frontier pretraining run inside an automated CI job.

That is precisely why a living scientific knowledge base should abandon the binary "published PDF vs. unpublished draft" model and instead attach an **explicit, machine-readable epistemic status** to every claim or knowledge node:

| Status Tag | Meaning |
|---|---|
| `[FORMALLY VERIFIED]` | Proof checked end-to-end by a formal verifier (Lean 4, Coq, Isabelle). |
| `[INDEPENDENTLY REPLICATED]` | Confirmed by a third-party re-implementation, independent lab, or physical/clinical replication. |
| `[EXECUTED & REPRODUCED]` | Automated sandbox re-ran the author's code and matched declared metrics across seeds. |
| `[AUDITED / UNREPLICATED]` | Code, statistics, and methodology passed cross-family adversarial audit, but full replication is compute- or lab-prohibitive. |
| `[CONCEPTUAL / SEED]` | Hypothesis or theoretical framework with explicit falsification criteria, not yet empirically tested. |
| `[FALSIFIED / NEGATIVE]` | Refuted by a verified counterexample or failed replication: preserved permanently so nobody wastes compute repeating the dead end. |

---

## 3. A living Wikipedia of verified science

Once claims carry explicit epistemic tags and executable replication hooks, the output stops being a graveyard of frozen PDFs behind journal paywalls. It becomes a **living, open scientific encyclopedia**: maintained and cross-checked continuously at AI speed, where:
- Independent researchers without university affiliations are judged strictly by **reproducible artifacts and audits**, not credentials.
- Negative results and falsifications are first-class citizens rather than buried in desk drawers.
- Humans remain free to set direction, run physical experiments, and audit high-stakes claims, while the verification, cross-referencing, and synthesis scale with compute rather than human reading speed.

The hard part of accelerating science with AI is not generating more papers. It is building **verification infrastructure** strict enough that speed does not destroy truth.

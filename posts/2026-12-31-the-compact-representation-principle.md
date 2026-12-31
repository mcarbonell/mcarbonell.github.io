---
title: "The Compact Representation Principle: representation is an algorithmic decision"
date: 2026-12-31
tags: [algorithms, foundations, architectures, essay]
summary: Every representation is a bet about what can be ignored. Why the largest discontinuities in computing often come from re-expressing state and primitives, how this interacts with Sutton's Bitter Lesson and LLM scaling, and an eight-axis diagnostic procedure.
math: true
---

> *Every representation is a bet about what can be ignored.*  
> *Scale determines how far a system travels. Representation and algorithm together determine which roads are available.*

The largest discontinuities in computing often do not come from executing an inherited procedure faster. They come from re-expressing the problem so that a previously impractical algorithm becomes viable. Call that pattern the **Compact Representation Principle**: for a fixed task, hardware substrate, data distribution, and objective, representation constrains the achievable frontier by deciding what state is maintained and which transitions are local, expensive, or invisible.

The idea sits in a long lineage: Amarel (1968) on problem reformulation, Simon (1981) on making solutions transparent through representation, Marr (1982) on separating representation from implementation, and Brooks's systems maxim, *"show me your tables."* What follows is an engineering lens built on that lineage: a clean boundary against tautology, a multi-axis view of cost, a look at how this interacts with *The Bitter Lesson*, and an eight-axis diagnostic checklist for deciding *when* to rewrite the representation instead of the inner loop.

---

## 1. The local optimization trap

We inherit representations and optimize inside them. A system is slow, so we profile it, improve cache locality, vectorize an inner loop, write a custom kernel, and recover twenty percent. That work is real and often the right call. Yet it takes for granted the decision that may constrain the result most severely: the form in which the problem was written down.

Some bottlenecks belong to the task. Others belong only to its formulation. Sorting is the elementary example: $\Omega(n \log n)$ is a lower bound for comparison sorting, not for ordering keys whose internal structure can be exploited by counting or radix sort. The problem did not change; the interface through which it was posed did.

The useful question is therefore not just, *"How can I make this cheaper?"* It is: **which part of this cost is intrinsic to the task, and which part is an artifact of how the task is represented?**

### Representation and policy

For an algorithmic task, a representation is more than a data container. It is an operational pair:

$$R = \langle S, O \rangle$$

where $S$ is the state space (what is kept as state, signal, parameter, or noise) and $O$ is the set of primitive operations available on $S$. Together, $S$ and $O$ define a weighted state graph. An **algorithm** is a control policy

$$\pi : S \to O$$

that navigates that graph from an encoded input to a decoded output.

This split makes the three leverage points immediately visible. Implementation work makes the existing primitives in $O$ cheaper on real hardware. A better algorithm changes the policy $\pi$ to take a shorter route through the same graph. **Re-representation** changes the graph itself (changing $S$ or $O$) so that a formerly global or composite transition becomes local, atomic, or cheap. (Of course, converting inputs into $S$ and reading outputs back out is not free; the gain is real only when downstream savings pay for the boundary conversion.)

**Strong form.** For a fixed task, hardware substrate, objective, and data distribution, the achievable frontier is constrained primarily by how well $R = \langle S, O \rangle$ aligns with exploitable structure. Compute and implementation move a system along its frontier; a new representation, policy, or substrate opens a different frontier.

### Compactness is task-relative

Why call it **compact** rather than merely "aligned"? Because a representation is compact for a task when it minimizes the path length and overhead between the task's real degrees of freedom and the machine's primitive operations $O$, making irrelevant variation cheap to ignore. Compactness does not mean fewer bits, fewer parameters, or fewer total FLOPs.

Information theory captures part of this: Minimum Description Length (Rissanen, 1978) and rate-distortion theory (Shannon, 1959) formalize discarding irrelevant detail, while resource-bounded measures like Levin's $K_t$ complexity and Bennett's logical depth separate short programs from fast ones (a distinction also central to resource-bounded intelligence tests; Hernández-Orallo & Dowe, 2010; Hernández-Orallo, 2017). The DFT and FFT are both short programs with radically different runtimes. The engineering rule is simpler: a representation is compact when it puts task-relevant structure in a form the available operations and hardware can act on directly.

### The Bitter Lesson and LLM scaling

A claim this broad has to be falsifiable. It would fail if, holding $R = \langle S, O \rangle$, hardware, and objective fixed, raw scale routinely erased representational plateaus and overturned which architectural families dominate the frontier.

Two famous cases test that boundary directly:
1. **Deep Blue** (Campbell, Hoane & Hsu, 2002): custom hardware and deeper search produced a leap within an established alpha-beta framework.
2. **Sutton's Bitter Lesson (2019) and LLM scaling (2019–2023):** from GPT-2 to GPT-4, the Transformer architecture, tokenization family, and next-token objective stayed broadly fixed while scale alone unlocked dramatic capability jumps.

Both clarify the scope of the claim rather than refuting it. Deep Blue's deeper search moved far along an existing frontier, which is what compute scaling does. In language modeling, Kaplan et al. (2020) provide the direct test: at matched non-embedding parameter count, LSTMs exhibit worse scaling prefactors than Transformers and plateau on late-context tokens: two representations sitting on genuinely different frontiers. At the same time, Kaplan et al. show the honest counterweight: *within* the Transformer family, architectural shape (depth vs. width) mattered far less than raw scale.

General architectures do not escape representation; they **replace brittle, hand-crafted domain priors with general, hardware-aligned representations** (parallelizable self-attention, residual paths, continuous embeddings) that let scale traverse a much higher frontier. Scaling traveled remarkably far *because* the Transformer had already opened that road. The same holds in chess (below): NNUE is still *learned*, combining general learning with a state representation co-designed for alpha-beta search.

![Conceptual schematic of compute scale vs. performance frontiers in chess](../../assets/crp-frontiers.svg)

*Figure 1: Compute scale vs. performance frontiers in chess. Compute and implementation move a system along its curve; changing the representation or co-designing it with search opens a higher frontier (HCE vs. AlphaZero/Lc0 vs. learned incremental NNUE + alpha-beta).*

---

## 2. Re-representation is not just a better algorithm

Calling every clever algorithm a representation change turns the whole idea into a tautology. Keeping $R = \langle S, O \rangle$ distinct from the control policy $\pi : S \to O$ draws a clean line:

| Change | State $S$ and primitives $O$ | Policy $\pi : S \to O$ | Source of improvement |
|---|---|---|---|
| **Implementation** | Unchanged (cheaper on hardware) | Unchanged | Compiler scheduling, fusion, vectorization |
| **Algorithm** | Unchanged | Changed | A shorter route, ordering, or composition through the same graph |
| **Re-representation** | Changed | May change | A formerly global or composite transition becomes local, atomic, or cheap |
| **Co-design** | Changed | Changed to exploit it | A new state makes a strategy viable, and the strategy realizes its benefit |

Two quick sanity checks keep the categories honest:
- **Did the graph change, or only the route?** If $S$ and $O$ stayed the same and we only traversed them smarter, that is a better policy $\pi$.
- **Does the new state persist across queries or transitions?** When state persists and amortizes its setup cost (like bitboards or NNUE accumulators), it is a clean data representation. When the representation and schedule only make sense together (like the FFT's factorized operator or reverse-mode automatic differentiation's computational graph), **co-design** is the honest label.

Physical memory-layout changes sit right on this seam. Pure *loop tiling* leaves main-memory layout untouched and belongs under implementation. **Blocked or tiled memory layouts**, columnar storage, and bit-packing leave the *logical* state unchanged, yet cross into data re-representation whenever they expose new hardware primitives in $O$ (such as bitwise attack masks or vectorized SIMD column scans).

---

## 3. Big-O is not one-dimensional

Operation count is only one cost axis. Real systems are just as often bottlenecked by memory footprint, data movement, sequential depth, information distance, sample complexity, trainability, or human comprehension.

The shift to attention (Vaswani et al., 2017) is the cleanest example. Recurrent networks do $O(N)$ total work over a sequence, but carry an $O(N)$ sequential dependency path: information has to be stored, protected, routed, and recovered through a fixed-width state. LSTMs and GRUs *can* model long-range dependencies (the caricature that recurrence cannot is false), but the fixed-width bottleneck and lack of sequence parallelism made reliable long-range learning hard at scale.

Attention pays $O(N^2)$ arithmetic during training to buy $O(1)$ information distance between any two positions and full sequence parallelism. It is worse on one axis and better on two others that proved far more binding. Its success does not mean "quadratic is compact"; it means compactness is relative to the failing resource.

Once attention broke the sequential training bottleneck, a new one surfaced at inference: autoregressive decoding pays $O(N)$ work and memory bandwidth per token to stream the growing KV cache. Modern state-space models (S4, Mamba) restore constant-in-$N$ decode work (proportional to state size) and $O(\log N)$ parallel scan depth, while linear-attention models like DeltaNet (Yang et al., 2024) achieve linear-time parallel training via chunkwise delta-rule updates. Yet there is no free lunch here either: compressing history back into a fixed-size state re-introduces a hard **exact-recall ceiling** on dense associative copying (Arora et al., 2024; Jelassi et al., 2024). That multi-axis trade-off is why production systems increasingly combine both in hybrid architectures such as Jamba (Lieber et al., 2025).

![Multi-axis complexity trade-offs comparing Classic RNNs, Softmax Transformers, and SSM / Delta-Rule architectures](../../assets/crp-multiaxis-cost.svg)

*Figure 2: Multi-axis sequence-modeling trade-offs across training FLOPs, parallel depth, decode bandwidth, and exact recall capacity. Every architecture pays on at least one axis.*

---

## 4. Four classic cases

- **Bitboards.** Representing a chessboard as 64-bit masks maps board geometry onto CPU machine words. Attacks and move generation become bitwise primitives rather than repeated 2D array scans. Clean data re-representation: the same game state, encoded so that geometric relations map directly to cheap primitives in $O$.
- **Fast Fourier Transform.** Cooley and Tukey's FFT (1965) cuts the DFT from $O(N^2)$ to $O(N \log N)$ by exposing a recursive sparse factorization in roots of unity. Canonical co-design: the factorized representation makes the schedule legible, and the schedule realizes the speedup.
- **Reverse-mode automatic differentiation.** Re-expressing a scalar-valued differentiable program as a computational graph whose intermediates and adjoints are tracked during execution (Linnainmaa, 1970; Baur & Strassen, 1983) yields the full gradient in a small constant multiple of a forward pass, regardless of parameter count. Textbook multi-axis trade-off: reverse-mode AD wins dramatically on FLOPs by paying in **memory footprint** to store intermediates (which is why large-scale training trades back via activation checkpointing).
- **NNUE.** Introduced for shogi (Nasu, 2018) and adopted in Stockfish in 2020, NNUE pairs sparse king-relative features with a first-layer accumulator updated incrementally on make/unmake. Update cost is independent of total active-feature count and search depth (scaling only with hidden width and the few features touched by a move), while accepting a concrete trade-off: moving the king invalidates the king-relative coordinates and forces a full accumulator refresh (a cost Stockfish later mitigated by iterating on the representation again with accumulator caches known as *Finny tables*). It is not just "adding a neural net"; it is co-designing an incremental state representation for alpha-beta search.

The pattern is never that one format wins everywhere. Gains arrive when a representation exposes locality, sparsity, symmetry, factorization, hierarchy, incrementality, or an invariant that the task actually has.

---

## 5. Where the principle fails

Representation does not conjure structure out of thin air. A change fails when the assumed regularity is absent, when conversion eats the savings, or when its primitives clash with the hardware.

- **Cryptography.** AES and SHA-256 have short descriptions; their security is not a lack of short code, but the absence of a known representational or algorithmic shortcut under standard hardness assumptions.
- **Lower bounds.** If every input element independently affects an output, each must be inspected: no encoding defeats an $\Omega(N)$ information requirement of that form.
- **Conversion overhead.** If encoding inputs into $S$ and decoding outputs back out costs more than the downstream work saved, the new representation is a net loss.
- **No Free Lunch.** No representation wins averaged over all possible problems (Wolpert & Macready, 1997). Every representation is a prior, and it pays only when the task distribution matches it.
- **The hardware lottery.** A representation can expose real structure and still lose because its primitives map poorly onto current accelerators (Hooker, 2021).
- **The denominator matters.** Japan's Fifth Generation logic-programming effort, object-oriented databases, Lisp machines, and capsule networks all show that an elegant representation can still lose economically or computationally. A winning representation must expose real structure *and* make it cheaply actionable on real hardware.

---

## 6. The diagnostic procedure

Before optimizing an inner loop, name the failing cost axis. Then ask whether the candidate change lowers hardware cost, improves the policy $\pi$, or changes the representation $R = \langle S, O \rangle$ itself.

| Failing axis | Structural regularity to seek | Representational move |
|---|---|---|
| **Arithmetic / FLOPs** | Factorization, symmetry, low rank | FFT, low-rank factors, multipole expansions |
| **Memory footprint & data movement** | Locality, reuse, sparsity, bounded state | Blocked/tiled layouts, columnar storage, bit-packing, quantization, checkpointing |
| **Sequential depth** | Associativity, prefix structure, direct access | Parallel scan, attention, selective state-space models |
| **Recomputation** | Incrementality | Accumulators, memoization, delta encoding, incremental views |
| **Sample complexity** | Invariance, equivariance, compositionality | Convolution, equivariant networks, augmentation |
| **Trainability** | Identity as default, well-scaled signal | Residual parameterization, normalization, initialization |
| **Search-space size / topology** | Invariants, abstraction, symmetry | Canonical forms, symmetry breaking, state abstraction |
| **Human comprehension** | Notational leverage | Diagrams, DSLs, algebraic notation (Larkin & Simon, 1987) |

Two questions before any rewrite:
1. *Which portion of this cost belongs to the problem, and which belongs only to its representation?*
2. *What assumptions about $S$ and $O$ were inherited rather than chosen?*

### Changing the mental model: three notes from practice

A representation change is rarely just picking a clever `struct`. More often, it is changing the mental model of the problem: specifically, **inverting what is held fixed and what is allowed to move**. Three examples from my own work illustrate the pattern:

- **Non-convex optimization: move the terrain, not the particle.** In classical non-convex optimization, the loss landscape is treated as fixed and the algorithm makes the particle smarter by adding momentum, noise, temperature schedules, or random restarts to jump out of local minima. In [SeismicDescent](https://github.com/mcarbonell/seismic-descent), the particle keeps doing the simplest thing possible (rolling downhill), while the landscape itself is temporarily deformed by spatially correlated seismic waves so narrow traps open up without losing global structure.
- **Combinatorial search: search decisions, not finished solutions.** In standard local search for NP-hard problems like TSP, the state $S$ is a completed tour and the primitives $O$ are local edge swaps. An alternative framing, in the spirit of Limited Discrepancy Search (Harvey & Ginsberg, 1995), introduces a new primitive: the **alternative**, a deliberate deviation from a greedy constructor. The search state becomes the decision path itself, and good global solutions feed back to update local move preferences for the next pass ([companion note](../searching-in-decision-space-k-alternatives-and-ripple-insertion/)).
- **Agent harnesses: stop hardcoding memory heuristics.** Most agent frameworks treat the LLM as a stateless engine trapped inside a programmer-managed buffer, relying on hardcoded truncation, forced summaries, or rigid retrieval rules. Applying *The Bitter Lesson* to the harness itself flips the roles: expose memory operations (evict, archive, recall) as primitives in $O$, and let the model act as the control policy $\pi : S \to O$ over its own working state ([SOMA](https://github.com/mcarbonell/soma)).

None of these is a claim of universal dominance; each is a concrete example of refusing the inherited split between "what is fixed" and "what the algorithm is allowed to touch."

---

## 7. Using this lens with generative models

Generative coding models have made implementation, profiling, and local optimization dramatically cheaper. That shifts where leverage lives. A typical prompt silently freezes $R = \langle S, O \rangle$ (the schema, types, APIs, and input format) and asks the model to optimize the policy $\pi$ *inside* that graph.

The practical habit is simple: **do not only ask an LLM to speed up the current loop.** Before generating code, hand it the failing cost axis from Section 6 and ask for two or three alternative $R' = \langle S', O' \rangle$ formulations, along with their conversion costs and hardware trade-offs. Let the model materialize and benchmark candidates; keep the choice of representation an explicit decision rather than an inherited default.

---

## Conclusion

The Compact Representation Principle is not a promise that every hard problem hides a clever encoding. It is a discipline of suspicion toward inherited formulations. When progress stalls, do not ask only how to execute the current procedure faster. Ask whether the procedure exists because the task demands it, or because the representation has made it appear necessary.

**Every representation is someone else's compression bet. Notice the bet before optimizing inside it.**

---

## Selected References

- Amarel, S. (1968). On representations of problems of reasoning about actions. *Machine Intelligence*, 3, 131–171.
- Arora, S., Eyuboglu, S., Timalsina, A., Johnson, I., Poli, M., Zou, J., Rudra, A., & Ré, C. (2024). Zoology: Measuring and improving recall in efficient language models. *ICLR 2024*.
- Baur, W., & Strassen, V. (1983). The complexity of partial derivatives. *Theoretical Computer Science*, 22(3), 317–330.
- Bennett, C. H. (1988). Logical depth and physical complexity. In R. Herken (Ed.), *The Universal Turing Machine: A Half-Century Survey*.
- Brooks, F. P. (1975). *The Mythical Man-Month*. Addison-Wesley.
- Campbell, M., Hoane, A. J., & Hsu, F.-h. (2002). Deep Blue. *Artificial Intelligence*, 134(1–2), 57–83.
- Cooley, J. W., & Tukey, J. W. (1965). An algorithm for the machine calculation of complex Fourier series. *Mathematics of Computation*, 19(90), 297–301.
- Gu, A., Goel, K., & Ré, C. (2022). Efficiently modeling long sequences with structured state spaces. *ICLR 2022*.
- Gu, A., & Dao, T. (2024). Mamba: Linear-time sequence modeling with selective state spaces. *COLM 2024*.
- Harvey, W. D., & Ginsberg, M. L. (1995). Limited discrepancy search. *IJCAI*, 607–615.
- Hernández-Orallo, J., & Dowe, D. L. (2010). Measuring universal intelligence: Towards an anytime intelligence test. *Artificial Intelligence*, 174(18), 1508–1539.
- Hernández-Orallo, J. (2017). *The Measure of All Minds: Evaluating Natural and Artificial Intelligence*. Cambridge University Press.
- Hooker, S. (2021). The hardware lottery. *Communications of the ACM*, 64(12), 58–65.
- Jelassi, S., Brandfonbrener, D., Kakade, S. M., & Malach, E. (2024). Repeat after me: Transformers are better than state space models at copying. *ICML 2024*.
- Kaplan, J., et al. (2020). Scaling laws for neural language models. `arXiv:2001.08361`.
- Larkin, J. H., & Simon, H. A. (1987). Why a diagram is (sometimes) worth ten thousand words. *Cognitive Science*, 11(1), 65–100.
- Levin, L. A. (1973). Universal sequential search problems. *Problems of Information Transmission*, 9(3), 265–266.
- Lieber, O., et al. (2025). Jamba: A hybrid Transformer-Mamba language model. *ICLR 2025*.
- Linnainmaa, S. (1970). *The representation of the cumulative rounding error of an algorithm as a Taylor expansion of the local rounding errors*. Master's thesis, University of Helsinki.
- Marr, D. (1982). *Vision: A Computational Investigation into the Human Representation and Processing of Visual Information*. W. H. Freeman.
- Nasu, Y. (2018). Efficiently updatable neural-network-based evaluation functions for computer shogi. Ziosoft Computer Shogi Club.
- Rissanen, J. (1978). Modeling by shortest data description. *Automatica*, 14(5), 465–471.
- Shannon, C. E. (1959). Coding theorems for a discrete source with a fidelity criterion. *IRE National Convention Record*, 4, 142–163.
- Simon, H. A. (1981). *The Sciences of the Artificial* (2nd ed.). MIT Press.
- Sutton, R. (2019). The bitter lesson. *Incomplete Ideas*.
- Vaswani, A., et al. (2017). Attention is all you need. *NeurIPS 2017*.
- Wolpert, D. H., & Macready, W. G. (1997). No free lunch theorems for optimization. *IEEE Transactions on Evolutionary Computation*, 1(1), 67–82.
- Yang, S., Wang, B., Zhang, Y., Shen, Y., & Kim, Y. (2024). Parallelizing linear transformers with the delta rule over sequence length. *NeurIPS 2024*.

---

*Originally written as a companion essay for my seminar at VRAIN (UPV), September 2026. Ideas, examples, and structure are mine; drafted and stress-tested in dialogue with frontier LLMs (Gemini, Claude Opus).*

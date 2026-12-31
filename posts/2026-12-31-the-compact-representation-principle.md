---
title: "The Compact Representation Principle: representation is an algorithmic decision"
date: 2026-12-31
tags: [algorithms, foundations, architectures, essay]
summary: Every representation is a bet about what can be ignored. Why the largest discontinuities in computing often come from re-expressing state and primitives, how this interacts with Sutton's Bitter Lesson and LLM scaling, and an eight-axis diagnostic procedure.
math: true
---

> *Every representation is a bet about what can be ignored.*  
> *Scale determines how far a system travels. Representation and algorithm together determine which roads are available.*

The largest discontinuities in computing often do not come from executing an inherited procedure faster. They arise when a system is re-expressed so that a previously impractical algorithm becomes viable. This essay calls that pattern the **Compact Representation Principle**: for a fixed task, substrate, data distribution, and objective, representation constrains the achievable frontier by deciding what state is maintained and which transitions are local, expensive, or invisible.

The idea has a long lineage: Amarel (1968) on problem reformulation, Simon (1981) on making solutions transparent through representation, Marr's (1982) level of representation and algorithm, and systems maxims like Brooks's *"show me your tables."* What this essay adds is an explicit boundary against tautology, a multi-axis view of cost, and a practical eight-axis diagnostic procedure for deciding *when* a rewrite should target the representation rather than the inner loop.

---

## 1. The local optimization trap

We inherit representations and optimize inside them. A system is slow, so we profile it, improve cache locality, vectorize an inner loop, write a custom kernel, and recover twenty percent. That work is real and often appropriate. Yet it takes for granted the decision that may constrain the result most severely: the form in which the problem was written down.

Some bottlenecks belong to the task. Others belong only to its formulation. The sorting lower bound is the elementary example: $\Omega(n \log n)$ is a lower bound for comparison sorting, not for ordering keys whose internal structure can be exploited by counting or radix sort. The problem did not change; the interface through which it was posed did.

The useful question is therefore not merely, *"How can I make this cheaper?"* It is: **which part of this cost is intrinsic to the task, and which part is an artifact of how the task is represented?**

### Representation as an operational triple

For an algorithmic task, a representation is more than a data container. It is an operational triple:

$$R = \langle S, O, \varphi \rangle$$

where $S$ is the state space (what is treated as state, signal, parameter, or noise), $O = \{o_i : S \to S\}$ is the set of admissible operations (or transitions parameterized by inputs and queries) with their operational costs, and $\varphi : X \to S$ is the encoding map that translates problem instances into $S$.

Together they induce a directed, weighted graph. An algorithm is a policy for navigating that graph from $\varphi(x)$ toward an output or objective.

This definition makes the leverage point explicit. A representation chooses which degrees of freedom are visible, which transitions are atomic, which require long compositions, and which are excluded by an invariant. Implementation optimization lowers the physical cost of edges. An algorithm finds a better route through the graph. Re-representation changes the graph itself: it removes spurious branches, maintains a summary, makes a dependency local, or exposes a factorization (at the cost of computing $\varphi$).

**Strong form.** For a fixed task, computational substrate, training objective, and data distribution, the achievable performance frontier is constrained primarily by how well the representation aligns with exploitable structure. Compute and implementation move a design along its frontier; a different representation, algorithm, or substrate opens a different frontier.

### The Bitter Lesson and LLM scaling

This is a strong claim, not a theorem, and it faces two serious counterweights:
1. **Deep Blue** (Campbell, Hoane & Hsu, 2002): custom hardware and deeper search produced a discontinuity within a largely established alpha-beta evaluation framework.
2. **Sutton's Bitter Lesson (2019) and LLM scaling (2019–2023):** from GPT-2 to GPT-4, the Transformer architecture, tokenization family, and next-token objective remained broadly fixed while scale alone unlocked dramatic capability jumps.

Does LLM scaling—or Deep Blue—falsify the principle? No, both show its exact boundary, and we can check that empirically. Deep Blue's deeper search moved far along an existing frontier, exactly as the principle expects for compute scaling. In Kaplan et al. (2020), when LSTMs and Transformers are compared at matched non-embedding parameter count, LSTMs plateau on late-context tokens: the two representations sit on genuinely different frontiers. At the same time, Kaplan et al. show the honest counterweight to my thesis: *within* the Transformer family, architectural shape (depth vs. width) mattered far less than raw scale. General architectures do not escape representation; they **replace brittle, hand-crafted domain priors with general, substrate-aligned representations** (parallelizable self-attention, residual parameterization, continuous embeddings) that allow massive compute to traverse a much higher frontier. Scaling traveled remarkably far *because* the Transformer representation had already opened that road. And the same reconciliation holds in chess (illustrated below): NNUE is still *learned*, combining general learning with a representation co-designed for alpha-beta search.

![Conceptual schematic of compute scale vs. performance frontiers across representations](../../assets/crp-frontiers.svg)

### Compactness is task-relative

Why call it **compact** rather than merely "aligned"? Because a representation is compact with respect to a task when it minimizes the **representational overhead and path length** between the task's true degrees of freedom and the machine's primitive operations $O$, making irrelevant variation cheap to ignore. Compactness does not mean fewer bits, fewer parameters, or fewer total FLOPs.

Information-theoretic tools capture part of this: Minimum Description Length (Rissanen, 1978) prefers shorter combined codes for model and residuals, and rate–distortion theory (Shannon, 1959) formalizes discarding irrelevant detail. Yet classical Kolmogorov complexity cannot explain speedups: the DFT and FFT are both short programs with radically different runtimes. Resource-bounded measures such as Levin's $K_t$ complexity and Bennett's logical depth separate short descriptions from cheap unfolding, a framing also used in resource-bounded universal intelligence tests (Hernández-Orallo & Dowe, 2010; Hernández-Orallo, 2017). The engineering rule is simpler: a representation is good when it exposes task-relevant structure in a form the available operations and hardware can directly exploit.

---

## 2. Re-representation is not just a better algorithm

Calling every clever algorithm a representation change makes the principle tautological. The distinction must be made relative to a fixed task, correctness criterion, and physical substrate.

| Change | State, encoding $\varphi$, and primitives $O$ | Execution policy | Source of improvement |
|---|---|---|---|
| **Implementation** | Unchanged | Unchanged | Lower physical cost: compiler scheduling, fusion, hardware utilization |
| **Algorithm** | Unchanged | Changed | A shorter route, ordering, or composition through the same graph |
| **Re-representation** | Coordinates, maintained state, layout, encoding $\varphi$, or primitives $O$ change | May change | A formerly global or composite transition becomes local, atomic, or cheap |
| **Representation–algorithm co-design** | Changes | Changes to exploit it | A new state makes a strategy viable, and the strategy realizes its benefit |

Two practical heuristics separate an algorithm from a re-representation:
1. **Graph test:** Did we find a better route through the same state graph, or did we change the graph by changing what is stored, visible, or primitive?
2. **Persistence test:** Does the newly introduced state *persist* across queries or transitions so that other algorithms can reuse it? By this heuristic, bitboards and NNUE accumulators clearly qualify as persistent data representations. In reverse-mode automatic differentiation, what persists is the *program-level abstraction* of a computational graph (even when eager-mode frameworks rebuild the tape per forward pass); and the FFT's transient butterfly intermediates sit on the boundary as co-design.

Similarly, physical memory-layout changes (such as columnar storage, cache tiling, or bit-packing) leave the *semantic* state unchanged, yet cross from pure implementation into data re-representation whenever they change which hardware operations (SIMD column scans, bitwise masks) become primitive in $O$.

---

## 3. Big-O is not one-dimensional

Operation count is only one cost axis. Real systems are often limited by data movement, sequential depth, information distance, sample complexity, trainability, or human comprehensibility rather than raw FLOPs.

The transition to attention makes this clear. Recurrent networks have $O(N)$ total sequence work, but also an $O(N)$ sequential dependency path: information must be stored, protected, routed, and recovered through a fixed-width state. LSTMs and GRUs can model long-range dependencies; the simplistic claim that recurrence cannot is false. Yet the fixed-width bottleneck and lack of training parallelism across sequence positions made reliable long-range learning difficult at scale.

Attention pays $O(N^2)$ quadratic arithmetic cost during training to buy $O(1)$ information distance between any two positions and full sequence parallelism. It is worse on one axis and better on two others that proved far more binding. Its success does not mean "quadratic is compact"; it means compactness is relative to the failing resource.

Attention is best classified as representation–algorithm co-design. Once it solved sequential training depth, a new bottleneck emerged at inference: autoregressive decoding pays $O(N)$ work and memory bandwidth per token via the growing KV cache. Modern state-space and linear-attention models (S4, Mamba, DeltaNet; Yang et al., 2024) are the next representational move against inference data movement, restoring $O(1)$ decode bandwidth and $O(\log N)$ parallel scan depth. Yet there is no free lunch here either: by compressing history back into a fixed-size matrix state, they re-introduce a hard **exact-recall / state-capacity ceiling** on dense associative copying (Arora et al., 2023; Jelassi et al., 2024). That multi-axis trade-off is precisely why production systems increasingly combine both in hybrid SSM + Attention architectures such as Jamba (Lieber et al., 2024).

![Multi-axis complexity trade-offs comparing Classic RNNs, Softmax Transformers, and SSM / Delta-Rule architectures](../../assets/crp-multiaxis-cost.svg)

---

## 4. Four classic cases

- **Bitboards.** Representing a chessboard as 64-bit masks maps board geometry onto CPU machine words. Attacks and move generation become bitwise primitives rather than repeated 2D array scans. This is a clean data re-representation: the same game state is encoded via $\varphi$ so that geometric relations map directly to cheap primitives in $O$.
- **Fast Fourier Transform.** Cooley and Tukey's FFT (1965) reduces the DFT from $O(N^2)$ to $O(N \log N)$ by exposing a recursive sparse factorization. Because its butterfly intermediates are transient rather than persistent state, "co-design" is more accurate than claiming pure re-representation.
- **Reverse-mode automatic differentiation.** A differentiable program with a scalar-valued output can be re-expressed as a computational graph whose intermediate activations and adjoints are maintained (Linnainmaa, 1970; Baur & Strassen, 1983). A reverse pass then computes the full gradient at a small constant multiple of a forward pass, independent of the number of parameters. Notice the classic multi-axis trade-off: reverse-mode AD wins dramatically on FLOPs by paying in **memory** to store intermediates.
- **NNUE.** Introduced for shogi (Nasu, 2018) and adopted in Stockfish (2020), NNUE combines sparse king-relative features with a first-layer accumulator updated incrementally on make/unmake. Its update cost is independent of total piece or active-feature count and search depth (scaling only with hidden width and the few changed features), while accepting a concrete representational trade-off: moving the king invalidates the king-relative coordinates and forces a full accumulator refresh (a cost Stockfish later mitigated by iterating on the representation again with accumulator caches known as *Finny tables*). It is not merely "adding a neural net"; it is co-designing an incremental state representation for alpha-beta search.

The recurring pattern is not that one format is universally superior. Gains arrive when a representation exposes locality, sparsity, symmetry, factorization, hierarchy, incrementality, or an invariant that the task actually possesses.

---

## 5. Where the principle fails

Representation does not create structure out of thin air. A change fails when the assumed regularity is absent, when conversion costs exceed the savings, or when its operations clash with the hardware.

- **Cryptography.** AES and SHA-256 have short descriptions; their security is not an absence of compact description, but the absence of a known efficient representational or algorithmic shortcut under standard hardness assumptions.
- **Lower bounds.** If every input element independently affects an output, each must be inspected: no encoding defeats an $\Omega(N)$ information requirement of that form.
- **Conversion overhead.** If computing $\varphi : X \to S$ costs more than the downstream work it saves, the new representation is a net loss.
- **No Free Lunch.** No representation wins averaged over all possible problems (Wolpert & Macready, 1997). A representation is a prior, and it pays only when the task distribution matches it.
- **The hardware lottery.** A representation can expose real structure and still lose because its primitives are poorly served by current accelerators (Hooker, 2020).
- **The denominator matters.** Japan's Fifth Generation logic-programming effort, object-oriented databases, Lisp machines, and capsule networks show that an elegant representation can still fail economically or computationally. A winning representation must expose real structure *and* make it cheaply actionable on available hardware.

---

## 6. The diagnostic procedure

Before optimizing an inner loop, identify the failing cost axis. Then ask whether the candidate change improves implementation, navigation, or the representation itself.

| Failing axis | Structural regularity to seek | Representational move |
|---|---|---|
| **Arithmetic / FLOPs** | Factorization, symmetry, low rank | FFT, low-rank factors, multipole expansions |
| **Data movement** | Locality, reuse, sparsity | Tiling, columnar layouts, bit-parallel encodings, quantization |
| **Sequential depth** | Associativity, prefix structure, direct access | Parallel scan, attention, selective state-space models |
| **Recomputation** | Incrementality | Accumulators, memoization, delta encoding, incremental views |
| **Sample complexity** | Invariance, equivariance, compositionality | Convolution, equivariant networks, augmentation |
| **Trainability** | Identity as default, well-scaled signal | Residual parameterization, normalization, initialization |
| **Search-space size / topology** | Invariants, abstraction, symmetry | Canonical forms, symmetry breaking, state abstraction |
| **Human comprehension** | Notational leverage | Diagrams, DSLs, algebraic notation (Larkin & Simon, 1987) |

Two questions should precede any rewrite:
1. *Which portion of this cost belongs to the problem, and which belongs only to its representation?*
2. *What assumptions about $S$, $O$, or $\varphi$ were inherited rather than chosen?*

### A worked example: reframing TSP search

Changing a representation does not only mean changing a data structure; it can change how we frame what a "move" is. In standard 2-opt or 3-opt local search for the Traveling Salesperson Problem, the state $S$ is a completed tour and the primitives $O$ are local edge swaps. The failing axis is **search-space topology**: escaping a deep local minimum requires mutating many edges simultaneously. Classic TSP solvers (such as Lin–Kernighan, LKH, and ejection chains) attack this by chaining increasingly complex edge-swap sequences inside edge space.

Applying the diagnostic procedure asks whether the bottleneck is the problem or the edge-swap framing itself. Instead of editing finished tours, we can re-represent a candidate solution as a **sequence of constructive decisions** over a greedy neighbor ordering, explored via Limited Discrepancy Search (Harvey & Ginsberg, 1995): allow at most $K$ deviations from the greedy choice during tour construction, and whenever a better tour is found, move its edges to the front of each city's neighbor list. Under Section 2's criteria, this is **representation–algorithm co-design**: $\varphi$ precomputes sorted neighbor lists in $O(N^2 \log N)$ setup time, decoding a decision path constructs the tour, the updated neighbor ordering persists across search passes, and a single early deviation ($K=1$) cascades through the greedy builder to produce a globally different tour. On standard TSPLIB instances (`berlin52`, `kroA100`), this lightweight reformulation achieves average gaps of 1.6–2.3% from optimal with a single integer parameter $K$ and no cooling schedules—not competitive with LKH, which solves these instances to optimality in milliseconds, but reached with a far simpler move set (detailed in [a companion note](../searching-in-decision-space-k-alternatives-and-ripple-insertion/)).

---

## 7. Using the procedure with generative models

Generative coding models have made implementation, profiling, and local optimization dramatically cheaper. That shifts where careful framing pays off. A typical prompt silently freezes $\langle S, O, \varphi \rangle$ (the schema, types, APIs, and input format) and asks the model to optimize *inside* that graph.

The practical takeaway is straightforward: **do not only ask an LLM to speed up the current loop.** Before generating code, hand it the failing cost axis from Section 6 and explicitly ask for two or three alternative $\langle S', O', \varphi' \rangle$ formulations, along with their conversion costs and hardware trade-offs. Let the model materialize and benchmark candidates; keep the choice of representation an explicit decision rather than an inherited default.

---

## Conclusion

The Compact Representation Principle is not a promise that every hard problem hides a clever encoding. It is a discipline of suspicion toward inherited formulations. When progress stalls, do not ask only how to execute the current procedure faster. Ask whether the procedure exists because the task demands it, or because the representation has made it appear necessary.

**Every representation is someone else's compression bet. Notice the bet before optimizing inside it.**

---

## Selected References

- Amarel, S. (1968). On representations of problems of reasoning about actions. *Machine Intelligence*, 3, 131–171.
- Arora, S., Eyuboglu, S., Timalsina, A., Johnson, I., Poli, M., Zou, J., Rudra, A., & Ré, C. (2023). Zoology: Measuring and improving recall in efficient language models. `arXiv:2312.04927`.
- Baur, W., & Strassen, V. (1983). The complexity of partial derivatives. *Theoretical Computer Science*, 22(3), 317–330.
- Bennett, C. H. (1988). Logical depth and physical complexity. In R. Herken (Ed.), *The Universal Turing Machine: A Half-Century Survey*.
- Brooks, F. P. (1975). *The Mythical Man-Month*. Addison-Wesley.
- Campbell, M., Hoane, A. J., & Hsu, F.-h. (2002). Deep Blue. *Artificial Intelligence*, 134(1–2), 57–83.
- Cooley, J. W., & Tukey, J. W. (1965). An algorithm for the machine calculation of complex Fourier series. *Mathematics of Computation*, 19(90), 297–301.
- Gu, A., Goel, K., & Ré, C. (2021). Efficiently modeling long sequences with structured state spaces. `arXiv:2111.00396`.
- Gu, A., & Dao, T. (2023). Mamba: Linear-time sequence modeling with selective state spaces. `arXiv:2312.00752`.
- Harvey, W. D., & Ginsberg, M. L. (1995). Limited discrepancy search. *IJCAI*, 607–615.
- Hernández-Orallo, J., & Dowe, D. L. (2010). Measuring universal intelligence: Towards an anytime intelligence test. *Artificial Intelligence*, 174(18), 1508–1539.
- Hernández-Orallo, J. (2017). *The Measure of All Minds: Evaluating Natural and Artificial Intelligence*. Cambridge University Press.
- Hooker, S. (2020). The hardware lottery. `arXiv:2009.06489`.
- Jelassi, S., Brandfonbrener, D., Kakade, S. M., & Malach, E. (2024). Repeat after me: Transformers are better than state space models at copying. *ICML*.
- Kaplan, J., et al. (2020). Scaling laws for neural language models. `arXiv:2001.08361`.
- Larkin, J. H., & Simon, H. A. (1987). Why a diagram is (sometimes) worth ten thousand words. *Cognitive Science*, 11(1), 65–100.
- Levin, L. A. (1973). Universal sequential search problems. *Problems of Information Transmission*, 9(3), 265–266.
- Lieber, O., Lenz, B., Bata, H., Cohen, G., Osin, J., Dalmedigos, I., Safahi, E., Meirom, S., Belinkov, Y., Shalev-Shwartz, S., Abend, O., Alon, R., Asida, T., Bergman, A., Glozman, R., Gokhman, M., Manevich, A., Ratner, N., Rozen, N., Shwartz, E., Zusman, M., & Shoham, Y. (2024). Jamba: A hybrid Transformer-Mamba language model. `arXiv:2403.19887`.
- Linnainmaa, S. (1970). *The representation of the cumulative rounding error of an algorithm as a Taylor expansion of the local rounding errors*. Master's thesis, University of Helsinki.
- Marr, D. (1982). *Vision: A Computational Investigation into the Human Representation and Processing of Visual Information*. W. H. Freeman.
- Nasu, Y. (2018). Efficiently updatable neural-network-based evaluation functions for computer shogi. Ziosoft Computer Shogi Club.
- Rissanen, J. (1978). Modeling by shortest data description. *Automatica*, 14(5), 465–471.
- Shannon, C. E. (1959). Coding theorems for a discrete source with a fidelity criterion. *IRE National Convention Record*, 4, 142–163.
- Simon, H. A. (1981). *The Sciences of the Artificial* (2nd ed.). MIT Press.
- Sutton, R. (2019). The bitter lesson. *Incomplete Ideas*.
- Vaswani, A., et al. (2017). Attention is all you need. *NeurIPS*.
- Wolpert, D. H., & Macready, W. G. (1997). No free lunch theorems for optimization. *IEEE Transactions on Evolutionary Computation*, 1(1), 67–82.
- Yang, S., Wang, B., Zhang, Y., Shen, Y., & Kim, Y. (2024). Parallelizing linear transformers with the delta rule over sequence length. *NeurIPS*.

---

*Originally written as a companion essay for my seminar at VRAIN (UPV), September 2026.*

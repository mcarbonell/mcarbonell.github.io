---
title: "The Compact Representation Principle: representation is an algorithmic decision"
date: 2026-12-31
tags: [algorithms, foundations, architectures, essay]
summary: Every representation is a bet about what can be ignored. Why the largest discontinuities in computing come from re-expressing state and primitives—distinguishing implementation, algorithm, re-representation, and co-design, with an eight-axis diagnostic procedure.
math: true
---

> *Every representation is a bet about what can be ignored.*  
> *Scale determines how far a system travels. Representation and algorithm together determine which roads are available.*

The largest discontinuities in computing often do not come from executing an inherited procedure faster. They arise when a system is re-expressed so that a previously impractical algorithm becomes viable. This essay calls that pattern the **Compact Representation Principle**: for a fixed task, substrate, data distribution, and objective, representation constrains the performance frontier by deciding what state is maintained and which transitions are local, expensive, or invisible.

The claim is not that all fast algorithms are representation changes, nor that every problem has a shortcut. It distinguishes implementation improvement, algorithmic improvement, re-representation, and their common hybrid, representation–algorithm co-design. Attention, bitboards, FFTs, reverse-mode automatic differentiation, and NNUE illustrate the distinction. The practical result is a diagnostic procedure: identify the failing cost axis, then look for the structural regularity that a different representation could expose.

---

## 1. The local optimization trap

We inherit representations and optimize inside them. A system is slow, so we profile it, improve cache locality, vectorize an inner loop, write a custom kernel, and recover twenty percent. That work is real and often appropriate. But it takes for granted the decision that may constrain the result most severely: the form in which the problem was written down.

Some bottlenecks belong to the task. Others belong only to its formulation. The sorting lower bound is the elementary example: $\Omega(n \log n)$ is a lower bound for comparison sorting, not for ordering keys whose internal structure may be used by counting or radix sort. The problem did not change; the interface through which it was posed did.

The useful question is therefore not merely, *"How can I make this cheaper?"* It is: **which part of this cost is intrinsic to the task, and which part is an artifact of how the task is represented?**

### Representation as an operational pair

For an algorithmic task, a representation is more than a data container. It is an operational pair:

$$R = \langle S, O \rangle$$

where $S$ is the state space—what is treated as state, signal, parameter, or noise—and $O = \{o_i : S \to S\}$ is the set of admissible operations with their operational costs.

Together they induce a directed, weighted graph. An algorithm is a policy for navigating that graph from an initial state toward an output or objective.

This definition makes the leverage point explicit. A representation chooses which degrees of freedom are visible, which transitions are atomic, which require long compositions, and which are excluded by an invariant. Implementation optimization changes the physical cost of edges. An algorithm may find a better route through the graph. Re-representation can change the graph itself: it can remove spurious branches, introduce a maintained summary, make a dependency local, or expose a factorization.

**Strong form.** For a fixed task, computational substrate, training objective, and data distribution, the achievable performance frontier is constrained primarily by how well the representation aligns with exploitable structure. Compute and implementation move a particular design along its frontier; a different representation, algorithm, or substrate may make another frontier accessible.

This is a strong claim, not a theorem. Deep Blue is an honest counterweight: custom hardware and deeper search produced a discontinuity within a broadly established evaluation framework. The principle would be wrong as a general guide if large capability jumps routinely came from scaling while state variables, input encoding, parameterization, semantic operators, and cost model genuinely remained fixed.

### Compactness is task-relative

Compactness does not mean fewer bits, fewer parameters, or lower total operation count. A representation is compact with respect to a task when it expresses the degrees of freedom the task needs directly and constrains, factors out, or makes cheap to ignore the variation it does not need. It is therefore relative to both an objective and a cost axis.

Description-length theory supplies an important but incomplete intuition. Minimum Description Length says to prefer a model that shortens the combined code for model and residuals; rate–distortion theory says that a useful abstraction can discard information irrelevant to a specified objective. Both explain why invariance, low rank, hierarchy, and sufficient statistics can be valuable. But classical Kolmogorov complexity alone cannot explain a speedup: the DFT and FFT are both short programs, while their execution times differ radically. Nor does a short program imply cheap execution.

Resource-bounded notions such as Levin's $K_t$ complexity and Bennett's logical depth supply the missing distinction between a concise description and the work required to unfold it. Hernández-Orallo and Dowe (2010; Hernández-Orallo, 2017) operationalized this bridge for cognitive systems: universal intelligence is not unconstrained compression, but an agent's ability to extract compact, predictive representations under finite temporal and computational budgets. They should be treated here as framing, not as a proof that a particular architecture is optimal. The engineering claim is simpler: a representation is good when it exposes the structure relevant to the task in a form that the available operations and substrate can exploit.

---

## 2. Re-representation is not just a better algorithm

Calling every successful algorithm a representation change makes the principle tautological. The distinction must be made relative to a fixed task, correctness criterion, and physical substrate.

| Change | State and semantic operations | Execution policy | Source of improvement |
|---|---|---|---|
| **Implementation** | Unchanged | Unchanged | Lower physical cost: locality, fusion, code generation, hardware utilization |
| **Algorithm** | Unchanged | Changed | A shorter route, ordering, or composition through the same graph |
| **Re-representation** | Coordinates, maintained state, abstraction, factorization, or primitives change | May change | A formerly global or composite transition becomes local, atomic, or cheap |
| **Representation–algorithm co-design** | Changes | Changes to exploit it | A new state makes a strategy viable, and the strategy realizes its benefit |

The test is simple: **did we find a better route through the same state graph, or did we change the graph by changing what is stored, visible, or primitive?** If the same semantic states, invariants, and operations are retained but visited in a better order, the advance is algorithmic. If progress requires a different coordinate system, a maintained sufficient statistic, or an encoding that turns a long composition into a local update, it is re-representation.

The boundary is not absolute, and it should not be forced into one. Many of the important examples below are co-designs. That label is useful precisely because it prevents a false choice between "only algorithm" and "only representation."

---

## 3. Big-O is not one-dimensional

Operation count is only one cost axis. Real systems are often limited by data movement, sequential depth, information distance, sample complexity, trainability, or human comprehensibility rather than raw FLOPs.

The attention transition makes this clear. Recurrent networks have $O(N)$ total sequence work, but also an $O(N)$ sequential dependency path: information must be stored, protected, routed, and recovered through a fixed-width state. LSTMs and GRUs can model long-range dependencies; the stronger claim that recurrence cannot is false. But the fixed-width bottleneck and the inability to parallelize sequence positions made reliable long-range use difficult at scale.

Attention pays $O(N^2)$ quadratic arithmetic cost to buy $O(1)$ information distance between any two positions and full parallelism during training. It is therefore worse on one axis and better on two others that proved more binding. Its success does not mean "quadratic is compact." It means compactness must be relative to the task and the failing resource: an architecture can express direct long-range relations with little additional mechanism even while its execution is expensive.

Attention is best classified as representation–algorithm co-design: a direct relational state representation, a mixing operator over it, and an execution strategy that parallelizes that operator. State-space models such as S4 and Mamba ask the question again under a different constraint: can one retain useful long-range mixing while reducing attention's compute and KV-cache costs? This is not a return to the original RNN frame. It is another move against a new bottleneck.

---

## 4. A few cases

- **Bitboards.** A chessboard represented as 64-bit masks maps its geometry onto machine words. Attacks and move generation become bitwise operations rather than repeated scans of a two-dimensional array. This is a clear data representation change: the same game state is encoded so that task-relevant geometric relations map to cheap primitives.
- **Fast Fourier Transform.** Cooley and Tukey's FFT reduces the DFT from $O(N^2)$ to $O(N \log N)$ by exposing a recursive sparse factorization. It is a boundary case. The algorithm is a new schedule of arithmetic, but the transform is also expressed through butterfly intermediates rather than dense pairwise interactions. The factorized representation makes the efficient schedule legible; the schedule realizes its value. "Co-design" is more accurate than claiming a pure change of representation.
- **Reverse-mode automatic differentiation.** A differentiable program can be re-expressed as a computational graph whose intermediate values and adjoints are maintained. A reverse traversal then computes the full gradient at a small constant multiple of the cost of evaluating the original function, independent of the number of parameters. This is not merely new notation: the graph and its accumulated adjoints are a program representation, and the reverse pass is the algorithm designed to exploit it.
- **NNUE.** Stockfish's NNUE evaluation combines sparse king-relative features with a first-layer accumulator that is updated on make/unmake rather than recomputed. The accumulator is a maintained state representation; alpha-beta search supplies the transition sequence that makes incremental updates valuable. Its update is constant with respect to board size and search depth, though still proportional to hidden width and changed features. It is not "adding a neural network"; it is co-designing an evaluative representation for a search procedure.

These examples intervene at different levels: data layout, state-space abstraction, hypothesis-space parameterization, program representation, or notation for human thought. The recurring pattern is not that a particular format is universally superior. It is that gains arrive when a format exposes locality, sparsity, symmetry, factorization, hierarchy, incrementality, or an invariant that the task actually possesses.

---

## 5. Where the principle fails

Representation does not create structure out of thin air. A change fails when the regularity it assumes is absent, when conversion costs exceed the saved work, or when its operations do not map efficiently to the available substrate.

- **Cryptography.** AES and SHA-256 have short descriptions; their security is not an absence of compact description. It is the absence of a known efficient representational or algorithmic shortcut under the relevant security assumptions.
- **Lower bounds.** If every input element independently affects an output, each must be inspected: no encoding defeats an $\Omega(N)$ requirement of that form.
- **Conversion overhead.** If translation to $R'$ costs more than the evaluation it saves, the new representation is a net loss.
- **No Free Lunch.** No representation wins when averaged over all possible problems. A representation is a prior, and it pays only when the actual task distribution has matching structure.
- **The hardware lottery.** A representation can expose real structure and still lose because its operations are poorly served by current accelerators. Good ideas do not automatically receive a viable substrate.
- **The denominator matters.** Logic programming for Japan's Fifth Generation project, object-oriented databases, Lisp machines, capsule networks, and many neuromorphic designs show that a theoretically appealing representation can fail economically or computationally. A successful representation must expose real structure and make it cheaply actionable on an available machine.

---

## 6. The diagnostic procedure

Before optimizing an inner loop, first identify the failing axis. Then ask whether the contemplated change improves implementation, navigation, or the representation itself.

| Failing axis | Structural regularity to seek | Representational move |
|---|---|---|
| **Arithmetic / FLOPs** | Factorization, symmetry, low rank | FFT, low-rank factors, multipole expansions |
| **Data movement** | Locality, reuse, sparsity | Tiling, columnar layouts, bit-parallel encodings, quantization |
| **Sequential depth** | Associativity, prefix structure, direct access | Parallel scan, attention, selective state-space models |
| **Recomputation** | Incrementality | Accumulators, memoization, delta encoding, incremental views |
| **Sample complexity** | Invariance, equivariance, compositionality | Convolution, equivariant networks, augmentation |
| **Trainability** | Identity as default, well-scaled signal | Residual parameterization, normalization, initialization |
| **Search-space size** | Invariants, abstraction, symmetry | Canonical forms, symmetry breaking, state abstraction |
| **Human comprehension** | Notational leverage | Diagrams, DSLs, algebraic notation |

Two questions should precede a rewrite:
1. *Which portion of this cost belongs to the problem, and which belongs only to its representation?*
2. *What assumptions about the state, interface, or cost model were inherited rather than chosen?*

---

## 7. The metacognitive horizon

Generative models lower the cost of implementation, profiling, translation, and local optimization. That makes the distinction above more valuable, not less. An LLM can often improve a routine inside the frame supplied by a prompt; it has less reason to question whether the prompt's state variables, abstractions, or input format are themselves the bottleneck. Recent empirical evaluations underscore this vulnerability: as language models grow in scale and instructability, their metacognitive calibration often degrades, exhibiting unwarranted confidence on difficult or deceptively framed problems (Zhou et al., 2024). They optimize fluently within the inherited framing of the prompt while remaining blind to structural representational mismatches. This is a tendency, not a categorical limitation, and it can be mitigated by deliberately asking for alternative formulations.

The emerging division of labor is therefore not "human insight versus machine execution." Both can participate in discovery. It is a practical division between **metacognitive work**—challenging inherited problem formulations and proposing invariants—and **operational work**—materializing, testing, and optimizing candidate formulations. The latter becomes cheaper as code generation improves; the former becomes more valuable because it determines what should be implemented at all.

---

## Conclusion

The Compact Representation Principle is not a promise that every hard problem conceals a clever encoding. It is a discipline of suspicion toward inherited formulations. When progress stalls, do not ask only how to execute the current procedure faster. Ask whether the procedure exists because the task demands it, or because the representation has made it appear necessary.

**Every representation is someone else's compression bet. Notice the bet before optimizing inside it.**

---

## Selected References

- Amarel, S. (1968). On representations of problems of reasoning about actions. *Machine Intelligence*, 3, 131–171.
- Baur, W., & Strassen, V. (1983). The complexity of partial derivatives. *Theoretical Computer Science*, 22(3), 317–330.
- Bennett, C. H. (1988). Logical depth and physical complexity. In R. Herken (Ed.), *The Universal Turing Machine: A Half-Century Survey*.
- Cooley, J. W., & Tukey, J. W. (1965). An algorithm for the machine calculation of complex Fourier series. *Mathematics of Computation*, 19(90), 297–301.
- Gu, A., Goel, K., & Ré, C. (2021). Efficiently modeling long sequences with structured state spaces. `arXiv:2111.00396`.
- Gu, A., & Dao, T. (2023). Mamba: Linear-time sequence modeling with selective state spaces. `arXiv:2312.00752`.
- Hernández-Orallo, J., & Dowe, D. L. (2010). Measuring universal intelligence: Towards an anytime intelligence test. *Artificial Intelligence*, 174(18), 1508–1539.
- Hernández-Orallo, J. (2017). *The Measure of All Minds: Evaluating Natural and Artificial Intelligence*. Cambridge University Press.
- Hooker, S. (2020). The hardware lottery. `arXiv:2009.06489`.
- Larkin, J. H., & Simon, H. A. (1987). Why a diagram is (sometimes) worth ten thousand words. *Cognitive Science*, 11(1), 65–100.
- Levin, L. A. (1973). Universal sequential search problems. *Problems of Information Transmission*, 9(3), 265–266.
- Linnainmaa, S. (1970). *The representation of the cumulative rounding error of an algorithm as a Taylor expansion of the local rounding errors*. Master's thesis, University of Helsinki.
- Nasu, Y. (2018). Efficiently updatable neural-network-based evaluation functions for computer shogi. Ziosoft Computer Shogi Club.
- Rissanen, J. (1978). Modeling by shortest data description. *Automatica*, 14(5), 465–471.
- Shannon, C. E. (1959). Coding theorems for a discrete source with a fidelity criterion. *IRE National Convention Record*, 4, 142–163.
- Sutton, R. (2019). The bitter lesson. *Incomplete Ideas*.
- Vaswani, A., et al. (2017). Attention is all you need. *NeurIPS*.
- Wolpert, D. H., & Macready, W. G. (1997). No free lunch theorems for optimization. *IEEE Transactions on Evolutionary Computation*, 1(1), 67–82.
- Zhou, L., Schellaert, W., Martínez-Plumed, F., Moros-Daval, Y., Ferri, C., & Hernández-Orallo, J. (2024). Larger and more instructable language models become less reliable. *Nature*, 634, 61–68.

---

*Originally written as a companion essay for my seminar at VRAIN (UPV), September 2026.*

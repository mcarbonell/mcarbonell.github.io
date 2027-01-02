---
title: "Searching in decision space: k-Alternatives, discrete policy updates, and Ripple Insertion"
date: 2026-12-29
tags: [algorithms, optimization, tsp, notes]
summary: Classical local search for TSP thinks in edge swaps. Searching in constructive decision space (k-Alternatives) changes the geometry of local minima, behaves like zero-parameter episodic RL when paired with heuristic updates, and pairs naturally with O(N log N) Ripple Insertion for dynamic routes.
math: true
---

Most intuition about combinatorial optimization (especially the Traveling Salesperson Problem (TSP)) is quietly shaped by **edge-space local search**. When people picture a local minimum in TSP, they imagine a tour where swapping 2 or 3 edges (2-opt, 3-opt) makes the route worse, and escaping requires mutating many edges at once.

That picture is accurate for edge-swap neighborhoods. It is much less accurate when you search in **constructive decision space**.

This note summarizes the core ideas, empirical results, and complexity boundaries behind [k-alternatives-meta-algorithm](https://github.com/mcarbonell/k-alternatives-meta-algorithm), a lightweight JavaScript/Node.js optimization framework I built for TSP, 0/1 Knapsack, and dynamic routing.

---

## 1. Edge space vs. decision space

**k-Alternatives** combines **Limited Discrepancy Search (LDS)** with **Multi-Start Construction**:

1. Start from a fast greedy heuristic (Nearest Neighbor for TSP, Value/Weight ratio for Knapsack).
2. Allow at most $K$ rank-weighted deviations from the heuristic during construction: picking the 1st greedy choice costs $0$, the 2nd costs $1$, the 3rd costs $2$, and so on.
3. Repeat across starting seeds (multi-start).

The key difference from 2-opt is **cascading reconfiguration**. A single deviation ($K = 1$) taken early in construction does not change one edge: it shifts which nodes remain unvisited, causing the greedy heuristic to re-route the entire remainder of the tour automatically. A jump of distance $K = 1$ in *decision space* can cross a valley of dozens of edges in *edge space*.

![Solution Space vs Decision Space (k-Alternatives + MTF)](../../assets/k-alternatives-decision-space.svg)

---

## 2. Heuristic updates as zero-parameter episodic RL

In the TSP implementation (`tsp-solver.js`), whenever the search finds a strictly better tour, it calls `updateHeuristics(improvedRoute)`:

```js
for (let i = 0; i < improvedRoute.length - 1; i++) {
  const city1 = improvedRoute[i];
  const city2 = improvedRoute[i + 1];
  // Promote edges of the best tour to rank 0 in each city's preference list
  if (this.localHeuristics[city1][0] !== city2) {
    this.localHeuristics[city1] = [
      city2,
      ...this.localHeuristics[city1].filter(c => c !== city2)
    ];
  }
  if (this.localHeuristics[city2][0] !== city1) {
    this.localHeuristics[city2] = [
      city1,
      ...this.localHeuristics[city2].filter(c => c !== city1)
    ];
  }
}
```

This simple rule has a strong echo of **episodic reinforcement learning** (and a discrete, zero-hyperparameter cousin of ant-colony pheromone reinforcement): a global episode return (total tour length) feeds back into the local decision policy (`localHeuristics`) of every state visited along the trajectory.

Crucially, this changes how traps behave:
- If an instance contains $M$ **separable traps** (where fixing any single trap improves the total tour), fixing trap 1 costs $K = 1$, after which `updateHeuristics` promotes that fix to rank 0 ($K = 0$). On the next pass, $K = 1$ fixes trap 2, and so on: sweeping all $M$ traps sequentially without ever increasing $K$.
- Unlike Simulated Annealing or Genetic Algorithms, there are **no temperatures, cooling schedules, or mutation rates** to tune: only $K$.

If you have ever written a chess engine, this mechanism is immediately familiar: `localHeuristics` plays the role of **move ordering**, the rank-weighted budget $K$ behaves like **Late Move Reductions (LMR)** (the top move searches at full budget, while 2nd, 3rd, and 4th choices spend progressively more budget and discard bad lines fast), and `updateHeuristics` acts as the **killer-move / history heuristic**, promoting whichever quiet move produced a breakthrough to the front of the list for subsequent searches.

---

## 3. What this says (and does not say) about complexity

With a fixed heuristic and budget $K$ over $N$ choices, `systematicSearch` explores $\binom{N + K - 1}{K} = \Theta(N^K)$ paths per start ($\Theta(N^{K+1})$ with multi-start):
- For constant $K$, the search is polynomial, and in Euclidean 2D TSP (which exhibits the **Big Valley** phenomenon, where good local minima cluster near the global optimum and respect the convex hull), small $K$ values ($K \sim \log N$ or $\sqrt{N}$) empirically reach the optimum or stay within ~1–3% of it.
- That does **not** collapse NP-hard problems to P. While separable traps fall sequentially at $K = 1$, a worst-case adversary can construct **globally coupled gadgets** where deviating in fewer than $m = \Theta(N)$ blocks leaves a large global closing penalty intact, so `bestValue` never improves and `updateHeuristics` never fires until $K \ge m$.

The practical takeaway is cleaner than a worst-case claim: **classical local-search intuitions overestimate how hard structured instances are when you switch from edge-swap neighborhoods to constructive decision-space neighborhoods with policy updates.**

---

## 4. Empirical snapshots (TSP & Knapsack)

On standard **TSPLIB** instances (pure JavaScript, zero tuning):
- `berlin52` ($N=52$, $K=3$): **30% exact optimal rate** in ~3s; average gap **2.27%**.
- `st70` ($N=70$, $K=3$): average gap **2.36%**.
- `kroA100` ($N=100$, $K=2$): **10% exact optimal rate** in ~4s; average gap **1.62%**.
- `ch130` ($N=130$, $K=2$): average gap **3.17%** within 10s.

On **0/1 Knapsack** (adapting the same `KDeviationOptimizer` base class to a global value/weight ratio heuristic), deterministic multi-start (`K = 0`, trying each item as seed) already hits **exact optimal** on Pisinger's hard **Strongly Correlated** instances (`knapPI_3_100_1000_1`, `knapPI_3_200_1000_1`).

---

## 5. Bonus: Ripple Insertion for dynamic TSP in $O(N \log N)$

Alongside `k-Alternatives`, I developed a dedicated second algorithm built for **dynamic TSP** (inserting new stops into a live route): **[Ripple Insertion](https://github.com/mcarbonell/ripple-insertion)** (also included in the `k-alternatives-meta-algorithm` benchmark suite).

1. Insert the new point using **KD-Tree–accelerated Cheapest Insertion** ($O(\log N)$ neighbor lookup).
2. Propagate a bounded **"ripple" of local re-optimization** outward from the insertion site, like an elastic band settling into equilibrium, using the KD-Tree to restrict candidate checks.

Even though it processes cities incrementally rather than optimizing statically, Ripple Insertion achieves a **~4% average gap** across TSPLIB benchmarks in $O(N \log N)$ time:

| Instance | $N$ | Optimal | Ripple Insertion | Gap |
|---|---:|---:|---:|---:|
| `eil51` | 51 | 426 | 445 | 4.4% |
| `berlin52` | 52 | 7,542 | 7,783 | 3.2% |
| `st70` | 70 | 675 | 701 | 3.8% |
| `kroA100` | 100 | 21,282 | 21,393 | **0.5%** |
| `eil101` | 101 | 629 | 660 | 4.9% |
| `ch130` | 130 | 6,110 | 6,369 | 4.2% |
| `ch150` | 150 | 6,528 | 6,693 | 2.5% |

---

Code, TSPLIB benchmarks, Pisinger Knapsack tests, and interactive browser visualizers are all open source at [github.com/mcarbonell/k-alternatives-meta-algorithm](https://github.com/mcarbonell/k-alternatives-meta-algorithm) and [github.com/mcarbonell/ripple-insertion](https://github.com/mcarbonell/ripple-insertion).

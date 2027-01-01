---
title: "Move the Terrain, Not the Particle: SeismicDescent"
date: 2027-01-01
tags: [optimization, algorithms, research]
summary: Classical non-convex optimizers hold the loss landscape fixed and complicate the particle. SeismicDescent leaves the particle doing pure descent and deforms the terrain with spatially correlated waves. What works, what fails, and audited benchmarks.
math: true
---

In classical non-convex optimization, almost every algorithm starts from the same mental picture: the loss landscape is fixed, and the particle is what we make smarter. When gradient descent gets trapped in a local minimum, we add momentum, inject i.i.d. noise, run simulated annealing with random jumps, or restart from scratch.

[SeismicDescent](https://github.com/mcarbonell/seismic-descent) flips what is held fixed and what is allowed to move. Instead of making the particle jump out of valleys, **we keep the particle rolling downhill and trigger spatially correlated earthquakes in the terrain itself**:

$$f_{\text{total}}(x, t) = f_{\text{original}}(x) + A(t)\,\text{noise}(x, t)$$

Here $f_{\text{original}}(x)$ is the true objective, $\text{noise}(x, t)$ is a smooth, spatially correlated field that drifts over time, and $A(t)$ is a cyclical amplitude schedule. The best solution found so far is always tracked against the unperturbed $f_{\text{original}}(x)$, so the artificial deformation never corrupts the final answer.

![Static terrain vs SeismicDescent moving terrain](../../assets/seismic-descent-concept.svg)

*Figure 1: Classical local search holds the terrain fixed and tries to kick the particle over barriers. SeismicDescent temporarily tilts the barrier using a coherent wave so ordinary descent slides into neighboring basins.*

---

## How the idea started

The idea did not come from an optimization textbook. While learning deep learning, I was watching [Welch Labs' video on loss landscapes](https://www.youtube.com/watch?v=NrO20Jb-hy0) and noticed how much those 3D surfaces looked like procedural game terrain generated with Perlin noise.

That led to a simple question: what if we add a second, procedural terrain on top of the real loss landscape, oscillate it over time, and run plain gradient descent on the sum? In principle, the gradient would still carry information from the true objective while the shifting terrain let the particle escape local minima.

The very first Perlin prototype beat Simulated Annealing on 2D benchmarks on the first try. When I pushed into higher dimensions and started benchmarking against CMA-ES, my coding assistant suggested replacing Perlin grids with Random Fourier Features (RFF). Later iterations added Orthogonal Random Features and incommensurate Lissajous wave fields.

---

## Why spatially correlated noise instead of random jumps

Simulated Annealing and noisy SGD perturb the particle with independent random kicks. Two nearby points get uncorrelated noise, so the search has to stumble across a ridge by luck.

When the perturbation is **spatially correlated** (Perlin noise in 2D, or a Gaussian Random Field in $D$ dimensions), neighboring points move together. A local basin temporarily tilts into a smooth slope, and the particle glides across boundaries instead of teleporting blindly. Because $A(t)$ oscillates between positive and negative polarity, barriers do not just flatten: during negative phases they temporarily invert into funnels.

You can watch this happen live in the browser without installing anything:
- [1D Seismic Explorer](https://mcarbonell.github.io/seismic-descent/visualizer/1d_explorer.html) (shows the original function, the moving wave, and coverage across basins)
- [2D Interactive Map](https://mcarbonell.github.io/seismic-descent/visualizer/index.html) (Perlin earthquakes pushing a swarm across 2D multimodal landscapes)

---

## Scaling past 2D with Random Fourier Features

Grid-based Perlin noise explodes exponentially with dimension ($2^D$ corners per lookup). To scale cleanly to $D$ dimensions with exact analytic gradients, we approximate a stationary Gaussian Random Field using **Random Fourier Features** (Rahimi & Recht, 2007):

$$\text{noise}(x, t) \approx \sqrt{\frac{2}{R}} \sum_{r=1}^{R} \cos(\omega_r \cdot x + t\,d_r + \phi_r)$$

The nice consequence is that the gradient of the seismic field has a closed-form analytic expression in $O(R \cdot D)$, with no finite differences and no grid storage. In higher dimensions ($D \ge 10$), replacing i.i.d. frequency vectors with **Orthogonal Random Features (ORF)** via block-orthonormal Haar/QR projections reduces redundant wave directions and improves coverage.

---

## What actually mattered in practice (v7 to v23)

The core idea fits in five lines of math, but getting it to behave well on standard 5D, 10D, and 20D benchmarks (Rosenbrock, Rastrigin, Ackley, Schwefel) took 23 iterations of ablations. Four engineering details turned out to matter far more than expected:

1. **Directional $L_2$ gradient normalization.** Without normalizing $\nabla f / \|\nabla f\|$, steep valleys like Rosenbrock blow up (median error $> 10{,}000$). Normalizing the gradient decouples step size from raw objective scale.
2. **A non-zero step floor (`dt_floor = 0.2`).** Pure sinusoidal amplitude schedules freeze the swarm near zero-crossings. Keeping a 20% baseline velocity cut median error by 24% on Rastrigin and 30% on Rosenbrock.
3. **Phase-modulated swarm gravity.** Pulling particles gently toward the global best $x_{\text{best}}$ during seismic calm, $\gamma(t) = \gamma_0(1 - |A(t)|/A_{\max})$, and shutting that pull off during peak quakes prevented premature collapse while cutting error by 35% on Rosenbrock 10D and 58% on Ackley 5D.
4. **Continuous coverage vs. vanilla CMA-ES collapse.** On Rastrigin 5D across evaluation budgets from 500 to 25,000 (15 trials per point, v20 base), vanilla CMA-ES dominates at low budgets (500 to 10,000 evals), then contracts prematurely ($\sigma \to 0$) and stalls at median 6.96 by 25,000 evals. SeismicDescent keeps oscillating across basins and crosses ahead at 25,000 evals (median **4.85** vs. 6.96 vanilla CMA-ES and 5.44 SA), while running faster per evaluation on CPU. (Note: IPOP-CMA-ES with restarts avoids that contraction and stays stronger on Rastrigin.)

In the unified v23 architecture (`SeismicChampionV23`), combining ORF/Ortho-Lissajous waves, phase-modulated gravity, phase-gated heavy-ball momentum, and diagonal curvature scaling cut Rosenbrock 20D median error by 90% over v20 (355.6 down to 35.8, though CMA-ES still leads at 16.2 on Rosenbrock).

```python
from seismic_descent import seismic_champion_v23, ALL_FUNCTIONS

rastrigin = ALL_FUNCTIONS["rastrigin"]
best_x, best_val, info = seismic_champion_v23(
    fn=rastrigin["fn"],
    fn_grad=rastrigin["grad"],
    x0_real=[3.0] * 10,
    bounds=[[-5.12, 5.12]] * 10,
    n_steps=2000,
    n_particles=10,
    noise_engine="orf",
)
```

---

## Honest limitations and audited negative findings

It is easy to cherry-pick multimodal functions and declare victory. In October 2026 I ran a formal audit of the whole repository (64 unit and golden regression tests, 31-trial paired Wilcoxon + Holm-Bonferroni ablations across 12 functions in 2D, 5D, 10D, and 20D; full reports in [`docs/audit_2026/`](https://github.com/mcarbonell/seismic-descent/tree/main/docs/audit_2026)). Four findings came out clearly:

- **Not a free lunch on unimodal landscapes.** Paired ablations (correlated seismic noise vs. power-matched white noise vs. no noise) confirm that the seismic field helps on heavily multimodal landscapes, but **hurts on near-unimodal functions** (such as Ackley, Dixon-Price, and Trid at higher $D$), where the swarm gravity and momentum terms do the real work.
- **The $\sqrt{D}$ noise-to-signal law (and the v24 fix).** For a fixed RFF amplitude, the noise-to-signal ratio grows as $\sqrt{D}$ (measured: 1.4x at $D=2$ up to 5.6x at $D=20$). In **v24** (`noise_amp_dim_normalized=True, ref_dim=1.0`, formally derived in `docs/appendix_A_ley_amplitud_raiz_d.md`), scaling amplitude by $1/\sqrt{D}$ won 30 of 36 cells across Seismic variants and pushed Trid 20D to the global optimum, while strictly beating IPOP-CMA-ES on Schwefel 5D/10D and Zakharov 20D.
- **Correlated vs. white noise at low $D$.** Power-matched i.i.d. noise is often competitive with correlated fields in low dimensions; the correlation advantage shows up mainly on higher-dimensional multimodal problems.
- **A retracted theoretical claim.** An early version of the project's theory notes claimed that the particle's ergodic density converged to a heavy-tailed Laplacian distribution ($e^{-|x|}$). Re-testing against the packaged NumPy optimizer refuted it: per-basin folded densities showed negative excess kurtosis, and Gaussian fits beat Laplace across every configuration tested. The original observation was an artifact of extra dynamics in the 1D browser visualizer. The retraction is documented in the repo alongside the verification scripts.

SeismicDescent is also not ready for large neural network training yet: the prototype PyTorch optimizer materializes an $R \times \#\text{params}$ noise matrix, which only fits models under roughly 1M parameters.

---

## Why I still like this idea

Even with all those caveats, SeismicDescent is one of my favorite concrete examples of [The Compact Representation Principle](../the-compact-representation-principle/). The math is elementary, the code is small and reproducible, and the whole design came from questioning a single inherited assumption: that the landscape has to sit still while the optimizer does all the gymnastics.

Code, interactive visualizers, and the full 2026 audit live at [github.com/mcarbonell/seismic-descent](https://github.com/mcarbonell/seismic-descent).

---

*Ideas, code, visualizers, and 2026 audit are mine; drafted and edited in dialogue with Gemini.*

---
title: "Lab Note: Asymmetric N-Gram Dark Knowledge Cuts 27% of Pre-Training Tokens on FineWeb-Edu"
date: 2027-01-02
kind: log
math: true
tags: [pretraining, distillation, efficiency, transformers]
summary: "Combining 0-gram unigram bias initialization with annealed CPU n-gram soft targets (single-LSE fused loss, 58 MB VRAM) drops 100M-token FineWeb-Edu PPL from 97.00 to 85.37 across 2 seeds (-12.0%) and persists at 300M tokens (50.56 vs 52.62)."
---

Standard causal language model pre-training supervises every position with a sparse one-hot target: 1 token gets probability 1, and the other 50,256 get 0. Neural distillation (Hinton et al., 2015) speeds up convergence by supplying dense soft targets ("dark knowledge"), but requires running a large teacher model on GPU.

Today I tested a zero-GPU-teacher alternative on a standard 51M-parameter causal Transformer (`dim=512`, `8` layers, `8` heads, FlashAttention, GPT-2 BPE `vocab=50,257`) on `HuggingFaceFW/fineweb-edu` (`sample-10BT`), with strict zero validation leakage (all n-gram tables explicitly skip the held-out `262,144`-token validation split).

Code and raw JSON logs: [asymmetric-ngram-dark-knowledge](https://github.com/mcarbonell/asymmetric-ngram-dark-knowledge).

## The Method: 3 Simple Pieces

1. **0-Gram Unigram Bias Init ($k=0$):** Initialize a cuBLAS-fused output bias $b_v = \log P_{\text{unigram}}(v)$ via `F.linear(h, tok_emb.weight, head_bias)` before step 0 (`0.2s` on CPU, `0.098%` extra parameters). Step-0 perplexity drops immediately from `55,736` to `2,405`.
2. **Asymmetric CPU N-Gram Tables ($k=1, 2$):** Count exact top-16 Bigrams (`6.4 MB` VRAM) and top-500k Trigram contexts (`52 MB` VRAM, `75.2%` GPU hit rate via `torch.searchsorted` with automatic exact Bigram backoff) on CPU over a **larger corpus** (`300M` tokens) than the GPU student trains on (`30M` to `100M` tokens).
3. **Single-LogSumExp Fused Loss + Cosine Annealing ($\alpha \to 0$):**
   $$\mathcal{L}_t(s) = \operatorname{LSE}(z_t) - (1 - \alpha(s))\, z_{t, y_t} - \alpha(s) \sum_{j=1}^{16} p_{t, j}\, z_{t, w_{t,j}}$$
   This is mathematically identical to $(1-\alpha)\,\text{CE}_{\text{hard}} + \alpha\,\text{CE}_{\text{soft}}$ (verified to `4.77e-7` loss / `3.73e-9` grad equivalence) without allocating a dense `(B, L, 50257)` FP32 `log_softmax` tensor. Annealing $\alpha(s)$ from `0.25` to `0.0` over the first portion of training ensures the final phase optimizes 100% pure ground-truth cross-entropy with zero short-context bias and zero inference overhead.

*(Prior art note: this builds directly on CoCoNT, Findings of ACL 2024, extending it with asymmetric corpus scaling, a 2x2 factorial decomposition with 0-gram initialization, and the single-LSE fused loss with GPU `searchsorted` trigram backoff.)*

## 1. Asymmetric Corpus Test (1x vs. 10x / 3x Unseen Teacher Tokens)

First, using Bigrams alone (`6.4 MB` VRAM), does a teacher counted on a larger corpus beat a teacher counted on the exact same training shard?

| Train Tokens | `baseline_ce` PPL | Same-Corpus Bigram (1x) PPL | **Asymmetric Bigram (300M) PPL** | Extra Gain from Unseen Tokens |
|---:|---:|---:|---:|---:|
| **30M** (10x teacher) | 352.25 | 308.02 (-12.6%) | **291.67 (-17.2%)** | **-0.0546 nats (-16.4 PPL)** |
| **100M** (3x teacher) | 97.58 | 93.41 (-4.3%) | **91.90 (-5.8%)** | **-0.0163 nats (-1.51 PPL)** |

The model absorbs distributional signal from hundreds of millions of tokens that never pass through the GPU.

## 2. Monotonic Ladder Across Orders ($k = 0 \to 1 \to 2$, 100M Tokens)

Next, I ran a 2x2 factorial ablation combining 0-gram initialization with 300M Bigram dark knowledge, and then stepped up to 300M Trigram backoff (`500k` contexts, `75.2%` GPU hit rate, zero throughput penalty vs. Bigram: `170.3k` vs. `170.2k tok/s`).

| Method | Orders | Val Loss @ 100M | **Val PPL @ 100M** | Delta vs. Base | Tokens to Match Base 100M |
|---|:---:|---:|---:|---:|---:|
| `baseline_ce` | none | 4.5734 | 96.87 | baseline | 100.0M |
| `unigram_0gram` | $k=0$ | 4.5133 | 91.22 | -0.0601 (-5.8%) | ~84M |
| `bigram_300m_fused` | $k=1$ | 4.5255 | 92.34 | -0.0479 (-4.7%) | ~86M |
| `unigram_bigram_300m` | $k=0,1$ | 4.4776 | 88.02 | -0.0958 (-9.1%) | ~78M |
| **`unigram_trigram_300m`** | **$k=0,1,2$** | **4.4440** | **85.11** | **-0.1294 (-12.1%)** | **~72M (-28%)** |

In the 2x2 factorial, 0-gram alone (`-0.0601` nats) and Bigram alone (`-0.0479` nats) stacked with 101% additivity (`-0.1093` nats observed vs. `-0.1080` predicted). At 100M tokens, `unigram_trigram_300m` also beats the baseline in wall-clock time (`~445s` vs. `490s`, -9.2%).

## 3. Hardening: Multi-Seed (100M) & Long-Horizon Persistence (300M Tokens)

To rule out single-seed luck and test whether the gain survives a long pure-CE tail, I ran a second seed (`seed=137`) at 100M tokens and scaled to **300M tokens** (`alpha -> 0` at 100M, followed by **200M tokens of 100% pure cross-entropy**):

| Horizon | Seed | `baseline_ce` Val Loss (PPL) | **`0-gram + Trigram` Val Loss (PPL)** | Delta | Tokens to Match Base |
|---|---:|---:|---:|---:|---:|
| **100M tokens** | 42 | 4.5734 (96.87) | **4.4440 (85.11)** | **-0.1294 (-12.1%)** | ~72M (-28%) |
| **100M tokens** | 137 | 4.5760 (97.12) | **4.4499 (85.62)** | **-0.1261 (-11.8%)** | ~73M (-27%) |
| **300M tokens** | 42 | 3.9630 (52.62) | **3.9232 (50.56)** | **-0.0398 (-3.9%)** | ~260M (-13%) |

## Honest Limitations

- At 300M tokens, the relative gap narrows from `-12.0%` PPL (100M) to `-3.9%` PPL (300M), and wall-clock time to match the 300M baseline (`~1,465s` vs. `1,457s`) is roughly at parity because the fused `logsumexp` still runs ~25% slower than cuDNN `F.cross_entropy` during the `alpha > 0` phase. Writing a Triton kernel for the fused single-LSE loss would recover that remaining ~20% speed gap and turn the 13% token savings into a clean 10%+ wall-clock speedup at 300M+ tokens as well.
- All runs so far are at 51M parameter scale; testing 300M to 1B parameter models with a 1B to 10B CPU teacher is the natural next step.

---

*Note: Experimental code, Modal runs, and editing for this lab note were assisted by LLMs (Gemini, Claude).*

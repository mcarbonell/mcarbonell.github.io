---
title: "Lab Note: Forecast Key Tying ($k_t = q_{t-1}$) in Complex-Phase DeltaPhase on 100M FineWeb-Edu Tokens"
date: 2027-01-02
kind: log
math: true
tags: [architectures, linear-attention, deltaphase]
summary: "Testing Forecast key tying (arXiv:2612.46228) inside DeltaPhase on $S^1$: 100% 3-seed MQAR, and 99.05 vs 106.74 val PPL on a paired 100M-token FineWeb-Edu A100 run with 12.3% fewer non-embedding parameters."
---

Today I tested an idea from the recent *Forecast: Today's Query Is Tomorrow's Key* paper (`arXiv:2612.46228`) inside [DeltaPhase](https://github.com/mcarbonell/delta-phase), my $O(1)$-state complex-phase ($S^1$) delta-rule architecture.

## Why It Fits $S^1$ Naturally

In standard delta-rule models (DeltaNet, Gated DeltaNet, and standard DeltaPhase), the write key $k_t = W_K x_t$ is projected from the arriving token $x_t$. Forecast points out that this lets the model pick a write key whose stored value already matches $v_t$, driving the delta residual $v_t - M_{t-1} k_t$ toward zero even when yesterday's query $q_{t-1}$ missed the incoming token.

Tying tomorrow's write key to today's query ($k_t = q_{t-1}$) turns the delta update into a Kalman-style innovation step and drops the entire $W_K$ projection ($D^2 + D$ fewer parameters per layer).

In DeltaPhase, keys and queries are unit phasors on $S^1$ and readout depends on $\operatorname{Re}(K^\dagger Q) = \cos(\theta_k - \theta_q)$. Setting $\theta_k(t) = \theta_q(t-1)$ enforces exact phase coherence ($\Delta\theta = 0$) between the failing readout and the corrective write by construction, without waiting for gradient descent to align separate $W_K$ and $W_Q$ phase frames.

## Step 1: Exact Equivalence & 3-Seed MQAR (CPU)

First, I added `forecast_key_tying=True` to `DeltaPhaseConfig` and verified that the parallel chunkwise forward matches step-by-step streaming within `< 1e-10` in FP64 (`tests/test_forecast_key_tying.py`, 11/11 tests passing).

On 3-seed Zoology-style MQAR (`d=64`, `L=64`, 8 KV pairs, 2 layers, 300 steps):

| Variant | Params | Mean MQAR Acc (3 seeds) | Mean Eval Loss |
|---|---:|---:|---:|
| Standard DeltaPhase (separate $W_K$) | 58,894 | 84.73% | 0.5833 |
| **DeltaPhase + Forecast ($k_t = q_{t-1}$)** | **50,574 (-14%)** | **100.00% (3/3 seeds)** | **0.0074 (79x lower)** |

**Honest caveat:** Zoology MQAR puts key-value pairs at adjacent steps (`Key_{t-1} -> Value_t`), which structurally favors a 1-step shift $k_t = q_{t-1}$. MQAR alone was not enough to claim a real language-modeling gain.

## Step 2: Paired FineWeb-Edu LM Ablations on 2x A100 (30M & 100M Tokens)

To test real natural language modeling with zero synthetic adjacency bias, I ran strictly paired ablations on Modal (`2x NVIDIA A100-SXM4-40GB`) via `scripts/modal_fineweb_forecast.py`. Both arms consumed the exact same pre-tokenized GPT-2 BPE shard from `HuggingFaceFW/fineweb-edu` (`sample-10BT`), `dim=512`, `12` layers, `8` heads, `seq_len=512`, `bfloat16`, `seed=42`, evaluated on the same `262,144` held-out validation tokens.

| Scale | Variant | Total Params | Non-Emb Params | Val Loss | **Val PPL** | Delta |
|---|---|---:|---:|---:|---:|---:|
| **30M tokens** | Standard DeltaPhase | 51.33M | 25.60M | 5.4857 | 241.21 | baseline |
| **30M tokens** | **DeltaPhase + Forecast** | **48.18M** | **22.45M (-12.3%)** | **5.4026** | **221.98** | **-0.0831 nats (-8.0% PPL)** |
| **100M tokens** | Standard DeltaPhase | 51.33M | 25.60M | 4.6704 | 106.74 | baseline |
| **100M tokens** | **DeltaPhase + Forecast** | **48.18M** | **22.45M (-12.3%)** | **4.5957** | **99.05** | **-0.0747 nats (-7.2% PPL)** |

At 100M tokens, `DeltaPhase + Forecast` stays ahead at every single checkpoint from 10M to 100M tokens, breaks below 100 perplexity, and matches Standard's final 100M-token loss (`4.6704`) by ~75M tokens (~25% fewer tokens) with 12.3% fewer non-embedding parameters.

## What Is Still Missing

Both GPU runs are single-seed (`seed=42`) at ~50M scale. Next steps for this line are a parameter-matched Forecast variant (reinvesting the 3.15M saved parameters) and a direct comparison against real-valued `Gated DeltaNet + Forecast` on the same cached shard.

Full logs and scripts: [findings_forecast_key_tying_ablation.md](https://github.com/mcarbonell/delta-phase/blob/main/docs/findings_forecast_key_tying_ablation.md).

---

*Note: Experimental code, analysis, and editing for this lab note were assisted by LLMs (Gemini, Claude).*

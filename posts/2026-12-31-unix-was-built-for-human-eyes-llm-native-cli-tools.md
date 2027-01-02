---
title: "Unix Was Built for Human Eyes: Designing LLM-Native CLI Tools"
date: 2026-12-31
tags: [agents, cli, systems, architecture]
summary: Classic terminal tools assume a human reader who can visually skim 500 lines in half a second. AI coding agents have finite attention, token budgets, and context rot. Here is a deterministic set of Unix pipes designed for how LLMs actually read.
---

Classic Unix tools were built for human eyes and human keyboards. `cat`, `ls`, `grep`, `less`, `make`, `pytest`, and `git diff` all share an implicit assumption: a person is sitting in front of a screen, able to visually scan 500 lines in half a second, ignore progress bars and ANSI color codes, and scroll back when something looks off.

An AI coding agent does not read like that.

Every wasted byte written to `stdout` becomes tokens in the model's working context. Progress bars, repeated compiler warnings, and 400 lines of passing test output do not merely cost money: they dilute attention, accelerate context rot, and push earlier architectural decisions out of view. Right now, most agent setups expect the LLM to adapt to human-oriented interfaces. When a command dumps 12,000 lines, the harness usually falls back to `head` or `tail`, blindly slicing off the middle of the output where the actual root cause often lives.

There is a missing layer between Unix and coding agents: **small, 100% deterministic CLI filters built around the strengths and limits of LLM context**. No extra LLM calls, no hidden summarization agents, sub-10 ms latency, and zero irreversible information loss.

> *Note: This is a design note, not a released tool yet. The commands and examples below are a concrete proposal for an interface I have not implemented yet (and plan to prototype alongside SOMA).*

![Deterministic LLM-Native Pipe Layer: Raw stdout to L1 + L2 handle](../../assets/llm-shell-pipes.svg)

---

## Why existing Unix tools fall short for agents

- **`less` is interactive.** Paging with a keyboard is useless to a stateless tool call.
- **`head` and `tail` are blind.** Truncating by line count keeps boilerplate headers or trailing summary noise while dropping the first failing assertion in the middle.
- **`grep` requires knowing what you are looking for.** On an unfamiliar build failure or noisy log, the agent often does not yet know the right regex.
- **Repeated runs repeat everything.** During a debugging loop, an agent may run `pytest` or `g++` fifteen times in a row. Each run re-emits the same 98% unchanged output into the transcript.

The goal is not to replace Unix, but to add a handful of composable pipes designed for token-bounded readers.

---

## Six deterministic primitives for an LLM-native shell

### 1. `| digest` (structural deduplication)

Before an output ever touches the model's context, strip ANSI escape codes and carriage-return progress bars (`\r`), then collapse repetitive lines by normalizing timestamps, memory addresses, and line numbers:

```text
# Raw build/test output: 1,840 lines (~18,000 tokens)
# After `cargo test 2>&1 | digest`: 14 lines (~220 tokens)

[x412] Compiling crate <NAME> ...
[x87]  WARNING: deprecated call at line <N>
PASS: 143 tests
FAIL: parser::test_nested_templates (src/parser.rs:214)
  assertion `left == right` failed
  left:  AstNode::Ident("T")
  right: AstNode::Generic("T", [Int])
```

On real `pytest`, `cargo`, `npm`, `make`, and `docker build` logs, simple deterministic normalization cuts 90% to 98% of tokens while preserving every unique error verbatim.

### 2. `| delta` (diff against the previous run)

In iterative edit-test-debug loops, the agent rarely needs the full test report again. It needs the **derivative** relative to the last execution of the same command:

```text
$ pytest | delta
FIXED:     test_parser_generics (+1)
NEW FAIL:  test_type_inference (-1)  [tests/test_types.py:88]
UNCHANGED: 142 pass, 2 fail
```

Now a 15-turn debugging session stops paying 15x the context cost of the test suite.

### 3. `@out_<id>` (stateless `less` via addressable handles)

When a command produces a large output, the shell layer should not dump 14,000 lines into working memory, and it should not throw them away either. Instead, it persists the raw output to an ephemeral handle (`@out_42`) and returns a compact 8-line index card:

```text
@out_42 | exit=1 | 14,210 lines (~135K tokens) | saved to buffer
errors: 3 unique (first at L4102: TypeError in src/eval.py)
warnings: 94 collapsed into 2 patterns
hint: inspect @out_42 --grep "TypeError" --ctx 3 | --lines 4095:4130
```

The agent can then query `@out_42` selectively without re-running an expensive build or test command. In [SOMA](https://github.com/mcarbonell/soma) (my four-layer bounded-memory agent architecture), this maps directly onto the split between **working attention (L1)** and an **immutable episodic ledger (L2)**: L1 stays clean and bounded while L2 keeps every raw byte auditable on demand.

### 4. `| root` (root-cause extraction for traces and compilers)

Stack traces and C++/Rust/TypeScript compiler cascades bury the first real mistake under dozens of frames from `node_modules`, `site-packages`, or STL headers. A deterministic `| root` filter drops external library frames by default, isolates the first non-cascading error, and attaches 3 to 5 lines of surrounding workspace source code.

### 5. `| outline` and `| schema` (skeletons instead of `cat`)

Agents constantly `cat` entire 800-line files or 50 KB JSON dumps just to locate one function or field name.

- **`outline src/solver.py`** returns a symbol map with exact line ranges (`class TSPSolver [L18-L254]: update_heuristics [L160-L174]`) so the next read is surgical.
- **`schema data/results.csv`** returns column names, inferred types, null counts, row count, and two sample rows.

### 6. `| budget <N>` (token-aware pipe)

A hard upper bound on output size, enforced by a deterministic cascade rather than blind truncation:

```bash
make test 2>&1 | budget 600
```

If the raw output already fits within 600 tokens, pass it through untouched. Otherwise, automatically apply: strip noise, deduplicate (`digest`), prioritize `stderr` and unique failures (`root`), and spill the full raw log to `@out_<id>` with an index card.

---

## What about the web?

Terminal text browsers like `lynx` and `w3m` were built for a pre-JavaScript web and break on modern SPAs. Agents browsing documentation or web apps face the same problem as terminal logs: raw HTML is mostly layout noise, scripts, and navigation chrome.

The same design philosophy applies to a `web <url>` command backed by a headless browser that emits either clean Markdown (via Readability) or a compact accessibility tree with numeric element IDs, composable directly with `| outline`, `| budget <N>`, and `@out_<id>`.

---

## Dumb pipes, sharp tools, and The Bitter Lesson

Notice what these primitives deliberately do **not** do: they do not use a secondary LLM to summarize stdout, and they do not silently decide what the agent is allowed to forget.

Hidden summarization inside an agent harness is fragile. It loses exact line numbers, hides subtle edge cases, and puts brittle programmer heuristics between the model and reality. In contrast, deterministic pipes follow the same principle behind [SOMA](https://github.com/mcarbonell/soma) and [The Compact Representation Principle](../the-compact-representation-principle/): **expose sharp, lossless primitives in the environment, keep raw state addressable, and let the model act as the control policy over what it inspects.**

Early signs of this category are already starting to appear (for example, local multimodal CLI filters that turn folders of images into compact JSON or labeled contact sheets before touching a Vision LLM's context). The broader opportunity is much larger: rebuilding the everyday Unix filter layer around token budgets, attention geometry, and iterative agent loops.

And unlike vague agent benchmarks, a toolkit like this has a clean, unforgiving evaluation metric: **percentage of context tokens saved across real multi-turn coding sessions (SWE-bench, Terminal-Bench, long refactors) while maintaining or improving task pass rate.**

---

*Ideas, design, and SOMA framing are mine; drafted and edited in dialogue with Gemini.*

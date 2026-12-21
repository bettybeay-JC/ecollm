# EcoLLM Router - Design Document

Version: 0.1
Date: 2026-12-21

## 1. Goal

A router that chooses the smallest adequate model (Qwen2.5 0.5B / 1.5B / 3B) for each query, saving J/token compared to always using the largest model.

The router is a **policy**, not intelligence. The research question is: how much energy can be saved by choosing the smallest model that does not fail?

## 2. Design decisions

### 2.1 Classification: heuristic (zero-cost)

The router classifies queries using a simple heuristic on:
- length (number of words)
- presence of keywords (math, code, reasoning markers)
- question type (factual vs open-ended)

Rationale: classification must be **free** (zero J/token). A ML classifier or an LLM-as-judge would add routing energy that must be subtracted from the savings. Heuristic is fragile but zero-cost.

### 2.2 Classes: 3 (one per model)

| Class | Model | Heuristic signal |
|---|---|---|
| simple | Qwen2.5-0.5B | short query, no code/math, factual |
| medium | Qwen2.5-1.5B | medium length, some reasoning |
| complex | Qwen2.5-3B | long, code, math, multi-step reasoning |

### 2.3 Quality evaluation: automatic + manual

- **Automatic**: 20-30 queries with expected answer (factual, simple math, code). Score = exact match or contains expected substring.
- **Manual**: 10 open-ended queries, human evaluation (0/1/2).

The report declares: automatic evaluation on N closed queries, manual on M open queries.

## 3. What the router does NOT do (honest limits)

- It does NOT understand the query semantically. It uses surface features.
- It does NOT guarantee the chosen model is adequate. Misclassification is possible and must be measured.
- It does NOT include the energy cost of classification (heuristic = ~0 J; if we switch to ML classifier, this cost must be added).

## 4. Metrics

1. **Energy saving**: J/token of router policy vs always-3B baseline, on the same query set.
2. **Quality loss**: % of queries where the router's chosen model gives a wrong answer, vs the 3B baseline.
3. **Misclassification rate**: % of queries where the heuristic assigns a class different from the 'correct' class (defined by which model actually produces a correct answer).

## 5. Architecture (planned)

1. Load query from dataset
2. Heuristic classifier -> class (simple/medium/complex)
3. Select model (0.5B/1.5B/3B)
4. Generate answer via llama-cli (or llama-server)
5. Log: query, class, model, answer, time
6. Evaluate answer against expected (if closed query)

## 6. Open questions (to resolve in implementation)

- llama-cli vs llama-server: llama-cli is simpler for batch; llama-server is better for repeated queries. Start with llama-cli.
- How to measure J/token of the router run: reuse HWiNFO + correlate_bench.py, but the benchmark window is now the full query set (not a fixed -n 512). Need a new correlation script or adapt the existing one.
- How to handle the 3 different models in one benchmark: separate runs (one per model) or interleaved? Separate runs are simpler and comparable to existing data.


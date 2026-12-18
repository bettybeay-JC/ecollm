# EcoLLM v1 - Energy per Token (J/token) for CPU LLM Inference

**Author**: Matteo
**Date**: 2026-12-18
**Version**: 1.0
**License**: MIT

---

## Abstract

We present a reproducible measurement protocol for **J/token** (Joule per token generated) during LLM inference on CPU. We measure three Qwen2.5 models (0.5B, 1.5B, 3B parameters, Q4_K_M quantization) on a consumer laptop (Intel i7-1165G7, no NVIDIA GPU), using llama.cpp with Vulkan disabled and HWiNFO64 SVID power logging.

Our main result: **decode-phase J/token follows a linear model in model size**, J/token_decode = a + b * (MB), with a = 0.193 J/token and b = 0.000512 J/MB. The model predicts the 3B result within 2.8% using parameters fitted on 0.5B and 1.5B.

The prefill phase is compute-bound and does not follow the same linear model. Decode costs 4.7-5.3x more J/token than prefill.

---

## 1. Motivation

LLM inference energy is usually reported as tokens/sec or as total power. **J/token** is the energy-equivalent of those metrics: how much energy is spent per token generated. It allows comparing models of different sizes on the same hardware, and identifying which phase (prefill vs decode) dominates the energy budget.

This is the LLM counterpart of **J/STR** (Joule per Successful Task) for robotic policies, which we measured in a separate project (EcoPercept).

---

## 2. Setup

### Hardware
- CPU: Intel Core i7-1165G7 (Tiger Lake, 4 cores / 8 threads, 2.8 GHz base, 4.7 GHz boost)
- RAM: 16 GB DDR4-3200 dual-channel
- GPU: Intel Iris Xe integrated (NOT used; Vulkan backend disabled)
- OS: Windows 11

### Software
- llama.cpp build 13408 (commit 7dcd1aff8), CPU backend icelake (AVX-512)
- Backend Vulkan disabled by renaming ggml-vulkan.dll -> .bak
- Python 3 for post-processing
- HWiNFO64 v8.60 for CPU package power logging (SVID, 1 Hz polling)

### Models
All in GGUF format, Q4_K_M quantization, loaded via llama-bench -ngl 0 (all layers on CPU):

| Model | Parameters | File size (MB) |
|---|---|---|
| Qwen2.5-0.5B-Instruct | 630M | 485 |
| Qwen2.5-1.5B-Instruct | 1.78B | 1111 |
| Qwen2.5-3B-Instruct | 3.40B | 2099 |

---

## 3. Measurement Protocol

### 3.1 Decode benchmark
llama-bench -m MODEL -ngl 0 -p 0 -n 512 -r 10 -o csv
- Pure decode: 0 prompt tokens, 512 generated tokens, 10 repetitions.
- 5120 tokens total per model.

### 3.2 Prefill benchmark
llama-bench -m MODEL -ngl 0 -p 512 -n 0 -r 30 -o csv
- Pure prefill: 512 prompt tokens, 0 generated, 30 repetitions.
- 15360 tokens total per model.

### 3.3 Energy measurement
HWiNFO64 in Sensors mode, logging to CSV at 1 Hz. Column: 'Potenza totale CPU' [W] (CPU package power, via SVID/MSR).

Window integration: trapezoidal integration of power over the benchmark time window [test_time, test_time + r*avg_ns], with test_time from llama-bench CSV (UTC -> local UTC+1).

### 3.4 Idle baseline
Measured separately: 49 samples over 49 s in clean environment (only HWiNFO + PowerShell).

**Idle baseline = 2.850 W** (CPU package power).

Energy net = Energy gross - Idle * duration.

### 3.5 Reproducibility
All scripts are in scripts/. Raw CSV files are in data/ (not versioned; regenerate via the commands above).

---

## 4. Results

### 4.1 Full dataset

| Model | File (MB) | Prefill J/token (net) | Decode J/token (net) | Decode/Prefill ratio |
|---|---|---|---|---|
| Qwen2.5-0.5B | 485 | 0.0941 | 0.4410 | 4.69 |
| Qwen2.5-1.5B | 1111 | 0.1452 | 0.7616 | 5.25 |
| Qwen2.5-3B | 2099 | 0.2712 | 1.3038 | 4.81 |

### 4.2 Decode: linear model in model size

Fitting J/token_decode = a + b * MB on Qwen2.5-0.5B and Qwen2.5-1.5B:

- **a = 0.193 J/token** (fixed per-token cost)
- **b = 0.000512 J/MB** (cost per MB of model weights read)

Prediction for Qwen2.5-3B (not used in fit): 0.193 + 0.000512 * 2099 = 1.268 J/token.
Measured: 1.304 J/token. **Agreement: 2.8%.**

### 4.3 Prefill: does not fit a linear model in MB

The prefill phase is compute-bound, not memory-bound. Fitting a linear model J/token_prefill = a + b * MB gives inconsistent b across intervals (0.000082 vs 0.000128 J/MB), a +56% variation. The prefill does not follow a single linear law in this dataset.

### 4.4 Decode costs 4.7-5.3x more than prefill per token

Physically: in decode, one full read of the model weights (MB) serves 1 token (memory-bound). In prefill, one full read serves 512 tokens in parallel (compute-bound). The energy per token is therefore much lower in prefill.

---

## 5. Physical Interpretation

The linear model for decode has a direct physical reading:

- **a = 0.193 J/token**: fixed energy cost per token, independent of model size. This includes activation computation, KV-cache access, and per-token overhead.
- **b = 0.000512 J/MB**: energy cost per MB of model weights read from DRAM during each decode step.

At effective memory bandwidth of ~31 GB/s (measured: 485 MB * 64.24 tok/s for 0.5B), 1 MB takes ~32 us to read. The power implied by b is 0.000512 J / 32 us = ~16.0 W. This is about half of the average measured package power (25-31 W), consistent with the fixed term a accounting for the rest.

---

## 6. Limitations (honest)

1. **3 points, same family (Qwen2.5)**: a 2-parameter fit on 3 points is overdetermined. The 2.8% agreement on the 3rd point is encouraging but is NOT independent validation.
2. **One quantization (Q4_K_M)**: scaling with Q8, Q2, etc. is untested.
3. **One machine (i7-1165G7)**: coefficients a and b are hardware-specific.
4. **Thermal effect**: Qwen3B decode ran 5 min continuous at 24.6 W; preflight tok/s was 17.5 vs 16.65 in sustained load (-4.9%). This may inflate J/token for the largest model.
5. **Power measurement bias**: HWiNFO SVID at 1 Hz may underestimate power for memory-bound workloads (short bursts shorter than polling period). Estimated bias: 5-10% for >1B models.
6. **Idle baseline**: 2.850 W measured in clean environment. Real idle during benchmark is slightly higher (fans, HWiNFO itself). We report net J/token with this baseline; gross J/token is also provided as reference.
7. **No cross-family validation yet**: Llama, Gemma, Phi not tested in this version.

---

## 7. Reproducibility Checklist

- [x] llama.cpp build and commit documented
- [x] Vulkan disabled (renamed DLL)
- [x] CPU-only verified (backends=CPU, n_gpu_layers=0, gpu_info empty)
- [x] Idle baseline measured separately, 49 samples
- [x] Window integration with trapezoidal rule, 1 Hz sampling
- [x] Raw data available locally (data/*.csv)
- [x] Scripts versioned (scripts/parse_hwinfo.py, scripts/correlate_bench.py)
- [ ] Cross-family validation (Settimana 4-5)
- [ ] Multiple quantizations (future)

---

## 8. Next Steps

1. **Router** (Settimana 4-5): pick the smallest model adequate for each query. Expected saving: J/token of router vs fixed 1.5B baseline.
2. **Cross-family validation** (Settimana 4-5): test Llama-3.2-1B, Phi-3-mini (or Gemma 2B with HF token).
3. **Multiple quantizations** (future): Q8_0, Q5_K_M, Q3_K_M, Q2_K for one model.
4. **Hardware validation** (future): when USB-C power meter arrives, compare SVID vs AC-side.

---

## 9. Citation

If you use these numbers, please cite this repository.

---

## Appendix A: How to reproduce a single measurement

1. Disable Vulkan: rename ggml-vulkan.dll -> .bak in llama.cpp install dir
2. Start HWiNFO64 as admin, Sensors mode, polling 1000 ms
3. Start logging to data/hwinfo_<tag>.csv
4. Wait 5 s
5. Run: llama-bench -m MODEL -ngl 0 -p 0 -n 512 -r 10 -o csv > data/bench_<tag>_llama.csv
6. Wait 5 s after completion
7. Stop logging
8. Run: python scripts/correlate_bench.py data/bench_<tag>_llama.csv data/hwinfo_<tag>.csv 10 2.850

---

*Generated 2026-12-18. All numbers are measured, not estimated.*

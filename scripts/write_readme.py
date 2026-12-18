content = '''# EcoLLM

**Energy per Token (J/token) for LLM inference on CPU.**

Measuring how much energy (Joule) is spent per token generated when running small LLMs (0.5B-3B) on a consumer laptop with no NVIDIA GPU.

![J/token vs model size](figures/j_per_token_vs_size.png)

## Main results (v1)

| Model | Parameters | File (MB) | Prefill J/token | Decode J/token |
|---|---|---|---|---|
| Qwen2.5-0.5B | 630M | 485 | 0.0941 | 0.4410 |
| Qwen2.5-1.5B | 1.78B | 1111 | 0.1452 | 0.7616 |
| Qwen2.5-3B | 3.40B | 2099 | 0.2712 | 1.3038 |

**Decode-phase J/token follows a linear model in model size:**

    J/token_decode = 0.193 + 0.000512 * (model_size_MB)

The model predicts the 3B result within **2.8%** using parameters fitted only on 0.5B and 1.5B.

Decode costs **4.7-5.3x more** J/token than prefill, because decode is memory-bound (one full weight read serves 1 token) while prefill is compute-bound (one full weight read serves 512 tokens).

## Hardware and software

- Windows 11, Intel i7-1165G7 (Tiger Lake, 4c/8t), 16 GB RAM, no NVIDIA GPU
- llama.cpp build 13408, CPU backend (AVX-512), Vulkan disabled
- HWiNFO64 v8.60 for CPU package power (SVID, 1 Hz)
- Idle baseline: 2.850 W (measured separately)

## How to reproduce

1. Disable Vulkan: rename ggml-vulkan.dll to .bak
2. Start HWiNFO64 (admin), Sensors mode, polling 1000 ms, Start Logging
3. Wait 5 s
4. Run: llama-bench -m MODEL -ngl 0 -p 0 -n 512 -r 10 -o csv > data/bench_<tag>_llama.csv
5. Wait 5 s after completion, Stop Logging
6. Run: python scripts/correlate_bench.py data/bench_<tag>_llama.csv data/hwinfo_<tag>.csv 10 2.850

Full protocol in docs/measurement_protocol.md. Technical report in docs/report_v1.md.

## Status

- [x] Setup (llama.cpp, CPU-only, HWiNFO)
- [x] 3 Qwen2.5 models, prefill + decode
- [x] Physical model for decode
- [ ] Router (next)
- [ ] Cross-family validation (Llama, Phi, Gemma)
- [ ] Multiple quantizations (Q8, Q5, Q3, Q2)
- [ ] AC-side power measurement (when USB-C meter arrives)

## Limitations (honest)

- 3 points, same family (Qwen2.5): a 2-parameter fit on 3 points is overdetermined, not independent validation.
- One quantization (Q4_K_M).
- One machine (i7-1165G7).
- HWiNFO SVID at 1 Hz may underestimate power for memory-bound workloads (5-10% for >1B).

## License

MIT. See LICENSE.

---

*Part of a two-project portfolio: EcoPercept (J/STR for robot control) + EcoLLM (J/token for LLM inference).*'''

with open('README.md', 'w', encoding='utf-8') as f:
    f.write(content)
print('README.md written, length:', len(content))

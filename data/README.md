# Data files (not tracked in git)

I file CSV in questa cartella non sono versionati (vedi .gitignore).
Per rigenerarli, segui il protocollo in docs/measurement_protocol.md.

## File presenti (locale, non nel repo)

- hwinfo_idle_test.csv: primo test idle (sporco, 62 campioni, media 2.617 W)
- hwinfo_idle_clean.csv: idle pulito (49 campioni, media 2.850 W) -> BASELINE UFFICIALE
- hwinfo_bench1.csv: primo benchmark (n=128, r=5) con log HWiNFO
- bench1_decode_llama.csv: output llama-bench del primo benchmark
- hwinfo_bench_qwen05b_decode.csv: tentativo fallito (log fermato prima del benchmark)
- bench_qwen05b_decode_llama.csv: output llama-bench tentativo fallito
- hwinfo_bench_qwen05b_decode_v2.csv: benchmark ufficiale decode (107 campioni, ~106 s)
- bench_qwen05b_decode_v2_llama.csv: output llama-bench ufficiale decode
- hwinfo_bench_qwen05b_prefill.csv: benchmark ufficiale prefill
- bench_qwen05b_prefill_llama.csv: output llama-bench ufficiale prefill

## Risultati chiave (v1) - Qwen2.5-0.5B-Instruct Q4_K_M, CPU-only

| Fase | n token | Durata | Potenza media | Energia netta | J/token netto | J/token lordo |
|---|---|---|---|---|---|---|
| Prefill | 15360 | 44.14 s | 35.58 W | 1445.0 J | 0.0941 | 0.1023 |
| Decode | 5120 | 79.19 s | 31.36 W | 2258.0 J | 0.4410 | 0.4851 |

Idle baseline ufficiale: 2.850 W (misurato separatamente in condizioni controllate).

Osservazione: il decode costa ~4.7x piu del prefill per token (fisica: prefill e compute-bound e ammortizza la lettura dei pesi su 512 token; decode e memory-bound e legge tutto il modello per 1 token).


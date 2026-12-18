# Data files (not tracked in git)

I file CSV in questa cartella non sono versionati (vedi .gitignore).
Per rigenerarli, segui il protocollo in docs/measurement_protocol.md.

## File presenti (locale, non nel repo)

### Idle baseline
- hwinfo_idle_test.csv: primo test idle (sporco, 62 campioni, media 2.617 W)
- hwinfo_idle_clean.csv: idle pulito (49 campioni, media 2.850 W) -> BASELINE UFFICIALE

### Qwen2.5-0.5B-Instruct Q4_K_M (485 MB, 630M param)
- bench_qwen05b_decode_v2_llama.csv + hwinfo_bench_qwen05b_decode_v2.csv: decode ufficiale
- bench_qwen05b_prefill_llama.csv + hwinfo_bench_qwen05b_prefill.csv: prefill ufficiale

### Qwen2.5-1.5B-Instruct Q4_K_M (1111 MB, 1.78B param)
- bench_qwen15b_decode_llama.csv + hwinfo_bench_qwen15b_decode.csv: decode ufficiale
- bench_qwen15b_prefill_llama.csv + hwinfo_bench_qwen15b_prefill.csv: prefill ufficiale

### Qwen2.5-3B-Instruct Q4_K_M (2099 MB, 3.40B param)
- bench_qwen3b_decode_llama.csv + hwinfo_bench_qwen3b_decode.csv: decode ufficiale
- bench_qwen3b_prefill_llama.csv + hwinfo_bench_qwen3b_prefill.csv: prefill ufficiale

### Preflight (non ufficiali, solo download/verifica)
- _preflight_qwen15b.csv, _preflight_qwen3b.csv

### Tentativi falliti (per documentazione)
- hwinfo_bench_qwen05b_decode.csv + bench_qwen05b_decode_llama.csv: log fermato prima del benchmark
- bench1_decode_llama.csv + hwinfo_bench1.csv: primo test con n=128, r=5 (non ufficiale)

## Risultati ufficiali (v1)

| Modello | File (MB) | Prefill J/token | Decode J/token |
|---|---|---|---|
| Qwen2.5-0.5B | 485 | 0.0941 | 0.4410 |
| Qwen2.5-1.5B | 1111 | 0.1452 | 0.7616 |
| Qwen2.5-3B | 2099 | 0.2712 | 1.3038 |

Idle baseline ufficiale: 2.850 W.
Protocollo: decode -p 0 -n 512 -r 10; prefill -p 512 -n 0 -r 30; CPU-only (Vulkan disabilitato).

## Modello fisico (decode)

J/token_decode ≈ 0.184 + 0.00053 * MB

- a = 0.184 J/token (costo fisso per token)
- b = 0.00053 J/MB (costo per byte letto)
- Accordo su Qwen3B (non usato per il fit): predetto 1.296 vs misurato 1.304 (0.6%)

## Limiti dichiarati

- 3 punti, stessa family (Qwen2.5): il fit con 2 parametri e' sovradeterminato, non e' validazione indipendente
- Una sola quantizzazione (Q4_K_M)
- Una sola macchina (i7-1165G7)
- Effetto termico non quantificato sistematicamente (sustained load ~5 min per 3B)

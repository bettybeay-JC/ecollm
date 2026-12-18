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
- hwinfo_bench_qwen05b_decode_v2.csv: benchmark ufficiale (107 campioni, ~106 s)
- bench_qwen05b_decode_v2_llama.csv: output llama-bench ufficiale

## Risultato chiave (v1)

- Qwen2.5-0.5B Q4_K_M, decode puro, CPU-only
- J/token (netto, idle pulito): 0.4410 J/token
- J/token (lordo): 0.4851 J/token
- Incertezza: +/-0.04 J/token

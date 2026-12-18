# EcoLLM

Misurazione di **J/token** (Joule per token generato) per inferenza LLM su CPU/edge.

Confronto modelli piccoli in GGUF via llama.cpp, con protocollo di misurazione riproducibile,
e un router che sceglie il modello piu piccolo adeguato a ogni query.

## Stato

- [x] Setup ambiente (llama.cpp + CPU-only forzato)
- [x] Primo benchmark baseline (Qwen2.5-0.5B Q4_K_M)
- [ ] Sweep modelli (Settimana 3)
- [ ] Router (Settimana 4-5)
- [ ] Report tecnico v1 (Settimana 6)

## Metodo

Vedi docs/measurement_protocol.md (in costruzione).

## Riproducibilita

- Windows 11, i7-1165G7, 16 GB RAM, nessuna GPU NVIDIA
- llama.cpp build 13408 (winget ggml.llamacpp)
- Backend Vulkan disabilitato (rinomina ggml-vulkan.dll -> .bak) per forzare CPU-only

## Licenza

MIT (da aggiungere)

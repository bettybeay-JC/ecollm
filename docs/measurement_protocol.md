# EcoLLM - Measurement Protocol

Versione: 0.1 (scheletro, da raffinare in Settimana 2)

## 1. Cosa misuriamo

- **J/token**: energia consumata per generare un token in decode.
- **J/token prefill**: energia consumata per processare un token di prompt.
- Le due fasi sono separate perche hanno fisica diversa:
  - prefill = compute-bound (matmul parallele)
  - decode = memory-bandwidth-bound (si legge tutto il modello per ogni token)

## 2. Cosa NON misuriamo (limiti dichiarati)

- Il consumo totale del sistema (monitor, periferiche, alimentatore).
  Misuriamo solo il package CPU (via HWiNFO) o il muro AC (via wattmetro USB-C, quando arrivera).
- L'energia di raffreddamento (fan, dissipazione).
- Il consumo di rete (download modelli, chiamate HF).
- L'energia di training (fuori scope: parliamo di inferenza).

## 3. Come misuriamo l'energia

### Fase A: HWiNFO (fallback software, disponibile subito)

- HWiNFO64 in modalita logging CSV, polling 1000 ms.
- Colonne rilevanti: CPU Package Power [W].
- Integrazione: E = somma(P_i * dt_i) sull'intervallo del benchmark.
- **Limite**: misura il package CPU, non il muro. Sottostima il consumo reale.

### Fase B: wattmetro USB-C (misura AC-side, quando arriva hardware)

- YOJOCK o Pimoroni USB-C power meter, logging a 1 Hz.
- Misura il consumo reale del sistema al muro (o almeno della porta USB-C).
- **Limite**: include inefficienze dell'alimentatore (~85-90% efficienza tipica).

### Fase C: stima da letteratura (solo per confronto, non per dataset)

- TDP stimato x tempo non e una misura. Non usiamo questa stima nel dataset.

## 4. Come misuriamo i token

- llama-bench con output CSV (-o csv).
- Due righe per ogni modello: prefill (-p N -n 0) e decode (-p 0 -n N).
- Ripetizioni: -r 5 minimo per il dataset ufficiale (default), -r 10 per i punti principali.
- Thread fissi: -t 4 (baseline). Sweep -t 2,4,6,8 in Settimana 3.
- Backend: **CPU-only forzato**. Procedura: rinomina ggml-vulkan.dll in .bak.
  Verifica: colonna ackends in output CSV deve dire CPU, gpu_info vuoto, 
_gpu_layers = 0.

## 5. Ambiente di misurazione

- Macchina: Windows 11, Intel i7-1165G7 (4 core / 8 thread, Tiger Lake), 16 GB RAM.
- GPU: Intel Iris Xe integrata (usata solo come sanity check, mai nel dataset principale).
- llama.cpp: build 13408, commit 7dcd1aff8, backend CPU icelake (AVX-512).
- Modelli: GGUF, quantizzazione Q4_K_M (default), varianti in Settimana 3.

## 6. Riproducibilita

- Tutti i comandi sono in scripts/.
- Tutti i risultati grezzi (CSV) sono in data/ (esclusi dal repo via .gitignore, ma rigenerabili).
- Il protocollo e versionato: cambiamenti sostanziali incrementano la versione.

## 7. Incertezze e onesta

- Riportiamo sempre media + deviazione standard su >= 5 ripetizioni.
- Se la deviazione standard > 10% della media, il dato e marcato come 'instabile'.
- I numeri di J/token sono **stime**, non misure di laboratorio calibrate.
- Il report finale dichiarera esplicitamente il metodo usato (A, B o C) per ogni dato.

## 8. Cosa manca (da fare in Settimana 2)

- [ ] Script scripts/measure_energy.py per integrare HWiNFO CSV + llama-bench CSV.
- [ ] Test HWiNFO: verificare che il polling a 1000 ms sia sufficiente.
- [ ] Calibrazione: misurare consumo a idle per 60 s, sottrarre baseline.
- [ ] Documentare varianza tra run consecutive (stabilita della macchina).

import csv
import sys
from datetime import datetime

def parse_hwinfo_csv(path):
    with open(path, 'r', encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)

    # Trova indici per nome colonna
    idx_power = None
    idx_cpu_use = None
    idx_temp = None
    for i, h in enumerate(header):
        h_clean = h.strip().strip(chr(34))
        if 'Potenza totale CPU' in h_clean:
            idx_power = i
        elif 'Uso totale CPU' in h_clean and idx_cpu_use is None:
            idx_cpu_use = i
        elif 'Package CPU' in h_clean and 'C' in h_clean:
            idx_temp = i

    if idx_power is None:
        print('ERROR: colonna Potenza totale CPU non trovata')
        sys.exit(1)

    data = []
    for r in rows:
        if len(r) <= idx_power:
            continue
        try:
            power = float(r[idx_power].replace(',', '.'))
            cpu_use = float(r[idx_cpu_use].replace(',', '.')) if idx_cpu_use else None
            temp = float(r[idx_temp].replace(',', '.')) if idx_temp else None
            data.append((power, cpu_use, temp))
        except (ValueError, IndexError):
            continue

    return data

def integrate_energy(data, dt=1.0):
    # Trapezoidal integration: E = sum((P_i + P_{i+1})/2 * dt)
    if len(data) < 2:
        return 0.0
    energy = 0.0
    for i in range(len(data) - 1):
        p_avg = (data[i][0] + data[i+1][0]) / 2.0
        energy += p_avg * dt
    return energy

def stats(values):
    n = len(values)
    mean = sum(values) / n
    var = sum((v - mean) ** 2 for v in values) / n
    std = var ** 0.5
    return mean, std, min(values), max(values), n

if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else 'data/hwinfo_idle_test.csv'
    data = parse_hwinfo_csv(path)
    if not data:
        print('ERROR: nessun dato valido')
        sys.exit(1)

    powers = [d[0] for d in data]
    cpu_uses = [d[1] for d in data if d[1] is not None]
    temps = [d[2] for d in data if d[2] is not None]

    mean_p, std_p, min_p, max_p, n = stats(powers)
    energy = integrate_energy(data, dt=1.0)
    duration = len(data) * 1.0

    print('=== HWiNFO Idle Analysis ===')
    print(f'File: {path}')
    print(f'Campioni: {n}')
    print(f'Durata: {duration:.1f} s (assumendo dt=1.0 s)')
    print(f'Potenza media: {mean_p:.3f} W')
    print(f'Potenza stddev: {std_p:.3f} W')
    print(f'Potenza min/max: {min_p:.3f} / {max_p:.3f} W')
    print(f'Energia integrata: {energy:.1f} J')
    if cpu_uses:
        m, s, mn, mx, nc = stats(cpu_uses)
        print(f'Uso CPU medio: {m:.1f}% (std {s:.1f}, min {mn:.1f}, max {mx:.1f})')
    if temps:
        m, s, mn, mx, nt = stats(temps)
        print(f'Temperatura media: {m:.1f} C (min {mn:.1f}, max {mx:.1f})')


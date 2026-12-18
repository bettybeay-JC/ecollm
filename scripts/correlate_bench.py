import csv
import sys
from datetime import datetime, timedelta

def parse_hwinfo(path):
    with open(path, 'r', encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)
    idx_time = header.index('Time')
    idx_power = None
    for i, h in enumerate(header):
        if 'Potenza totale CPU' in h:
            idx_power = i
            break
    if idx_power is None:
        raise ValueError('Colonna Potenza totale CPU non trovata')
    data = []
    for r in rows:
        if len(r) <= idx_power:
            continue
        if r[0].count('.') != 2 or not r[0][:2].isdigit():
            continue
        try:
            date_str = r[0]
            time_str = r[idx_time]
            ts = datetime.strptime(date_str + ' ' + time_str.split('.')[0], '%d.%m.%Y %H:%M:%S')
            if '.' in time_str:
                ms = int(time_str.split('.')[1].ljust(3, '0')[:3])
                ts = ts.replace(microsecond=ms * 1000)
            p = float(r[idx_power].replace(',', '.'))
            data.append((ts, p))
        except (ValueError, IndexError):
            continue
    return data

def parse_llamabench(path):
    with open(path, 'r', encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    return rows

def integrate_trapezoid(data, t_start, t_end):
    in_window = [(t, p) for t, p in data if t_start <= t <= t_end]
    if len(in_window) < 2:
        return 0.0, 0.0, len(in_window), in_window
    energy = 0.0
    for i in range(len(in_window) - 1):
        dt = (in_window[i+1][0] - in_window[i][0]).total_seconds()
        p_avg = (in_window[i][1] + in_window[i+1][1]) / 2.0
        energy += p_avg * dt
    duration = (in_window[-1][0] - in_window[0][0]).total_seconds()
    return energy, duration, len(in_window), in_window

def estimate_idle(data, t_start, t_end):
    pre = [p for t, p in data if t < t_start and (t_start - t).total_seconds() <= 10]
    post = [p for t, p in data if t > t_end and (t - t_end).total_seconds() <= 10]
    idle_samples = pre + post
    if not idle_samples:
        return None, 0
    return sum(idle_samples) / len(idle_samples), len(idle_samples)

if __name__ == '__main__':
    bench_file = sys.argv[1] if len(sys.argv) > 1 else 'data/bench1_decode_llama.csv'
    hw_file = sys.argv[2] if len(sys.argv) > 2 else 'data/hwinfo_bench1.csv'
    n_rep = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    idle_external_w = float(sys.argv[4]) if len(sys.argv) > 4 else None

    hw_data = parse_hwinfo(hw_file)
    ll = parse_llamabench(bench_file)
    if len(ll) < 1:
        print('ERROR: llama-bench CSV vuoto')
        sys.exit(1)
    row = ll[0]
    test_time_utc = datetime.strptime(row['test_time'], '%Y-%m-%dT%H:%M:%SZ')
    test_time_local = test_time_utc + timedelta(hours=1)
    avg_ns = float(row['avg_ns'])
    n_gen = int(row['n_gen'])
    n_prompt = int(row['n_prompt'])
    avg_ts = float(row['avg_ts'])
    n_token_tot = (n_gen if n_gen > 0 else n_prompt) * n_rep
    bench_duration_s = (avg_ns * n_rep) / 1e9
    t_start = test_time_local
    t_end = t_start + timedelta(seconds=bench_duration_s)

    print('=== Correlation Report ===')
    print(f'Test time (UTC):   {test_time_utc}')
    print(f'Test time (local): {test_time_local}')
    print(f'Ripetizioni: {n_rep}')
    print(f'Durata stimata benchmark: {bench_duration_s:.2f} s')
    print(f'Finestra: [{t_start} -> {t_end}]')
    print(f'avg_ts: {avg_ts:.2f} tok/s, n_gen={n_gen}')

    e_lorda, durata_eff, n_camp, _ = integrate_trapezoid(hw_data, t_start, t_end)
    print(f'')
    print(f'--- Integrale energia (finestra benchmark) ---')
    print(f'Campioni nella finestra: {n_camp}')
    print(f'Durata effettiva: {durata_eff:.2f} s')
    print(f'Energia lorda: {e_lorda:.2f} J')
    if durata_eff > 0:
        print(f'Potenza media finestra: {e_lorda/durata_eff:.2f} W')

    j_per_token_lord = e_lorda / n_token_tot

    print(f'')
    print(f'--- Idle baseline ---')
    idle_rate, n_idle = estimate_idle(hw_data, t_start, t_end)
    if idle_external_w is not None:
        print(f'Idle esterno (dichiarato): {idle_external_w:.3f} W')
        idle_to_use = idle_external_w
        source = 'esterno'
    elif idle_rate is not None:
        print(f'Campioni idle (pre+post 10s): {n_idle}')
        print(f'Potenza idle stimata: {idle_rate:.3f} W')
        idle_to_use = idle_rate
        source = 'bordi'
    else:
        idle_to_use = None
        source = None

    if idle_to_use is not None and durata_eff > 0:
        e_idle = idle_to_use * durata_eff
        e_netta = e_lorda - e_idle
        j_per_token_net = e_netta / n_token_tot
        print(f'Fonte idle: {source}')
        print(f'Energia idle nella finestra: {e_idle:.2f} J')
        print(f'')
        print(f'--- Risultati ---')
        print(f'Token totali: {n_token_tot}')
        print(f'Energia netta: {e_netta:.2f} J')
        print(f'J/token (netto): {j_per_token_net:.4f} J/token')
        print(f'J/token (lordo): {j_per_token_lord:.4f} J/token')
        print(f'')
        print(f'Consiglio: usare J/token netto con idle esterno (pulito) come valore ufficiale')



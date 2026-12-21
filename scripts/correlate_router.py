import csv
import json
import sys
from datetime import datetime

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

def integrate_trapezoid(data, t_start, t_end):
    in_window = [(t, p) for t, p in data if t_start <= t <= t_end]
    if len(in_window) < 2:
        return 0.0, 0.0, len(in_window)
    energy = 0.0
    for i in range(len(in_window) - 1):
        dt = (in_window[i+1][0] - in_window[i][0]).total_seconds()
        p_avg = (in_window[i][1] + in_window[i+1][1]) / 2.0
        energy += p_avg * dt
    duration = (in_window[-1][0] - in_window[0][0]).total_seconds()
    return energy, duration, len(in_window)

def main():
    router_json = sys.argv[1] if len(sys.argv) > 1 else 'data/router_server_results.json'
    hw_csv = sys.argv[2] if len(sys.argv) > 2 else 'data/hwinfo_router_server.csv'
    idle_w = float(sys.argv[3]) if len(sys.argv) > 3 else 2.850
    with open(router_json, 'r', encoding='utf-8') as f:
        d = json.load(f)
    t_start = datetime.fromtimestamp(d['timing']['t_run_start_epoch'])
    t_end = datetime.fromtimestamp(d['timing']['t_run_end_epoch'])
    total_tokens = d['summary']['total_tokens']
    tokens_by_model = d['summary'].get('tokens_by_model', {})
    hw_data = parse_hwinfo(hw_csv)
    e_lorda, durata_eff, n_camp = integrate_trapezoid(hw_data, t_start, t_end)
    print('=== Router Energy Analysis ===')
    print('Router JSON: ' + router_json)
    print('HWiNFO CSV: ' + hw_csv)
    print('')
    print('Run window: [' + str(t_start) + ' -> ' + str(t_end) + ']')
    print('Duration (from router timing): ' + str(d['timing']['duration_s']) + ' s')
    print('Samples in window: ' + str(n_camp))
    print('Effective duration (integrated): ' + str(round(durata_eff, 2)) + ' s')
    print('')
    print('Gross energy: ' + str(round(e_lorda, 2)) + ' J')
    if durata_eff > 0:
        print('Average power in window: ' + str(round(e_lorda / durata_eff, 2)) + ' W')
    e_idle = idle_w * durata_eff
    e_netta = e_lorda - e_idle
    print('Idle baseline: ' + str(idle_w) + ' W')
    print('Idle energy in window: ' + str(round(e_idle, 2)) + ' J')
    print('Net energy: ' + str(round(e_netta, 2)) + ' J')
    print('')
    print('Total tokens: ' + str(total_tokens))
    print('Tokens by model: ' + str(tokens_by_model))
    if total_tokens > 0:
        j_net = e_netta / total_tokens
        j_gross = e_lorda / total_tokens
        print('J/token (net): ' + str(round(j_net, 4)))
        print('J/token (gross): ' + str(round(j_gross, 4)))
    print('')
    print('=== Interpretation ===')
    print('The router used 0.5B for simple, 1.5B for medium, 3B for complex queries.')
    print('J/token net is the weighted average across the 3 models, weighted by tokens per batch.')
    print('Compare with 3B-only baseline to see energy savings.')

if __name__ == '__main__':
    main()

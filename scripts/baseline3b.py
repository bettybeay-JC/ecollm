import json
import subprocess
import sys
import time
import urllib.request
import urllib.error

MODEL_3B = r'C:\Users\matte\.cache\huggingface\hub\models--Qwen--Qwen2.5-3B-Instruct-GGUF\snapshots\7dabda4d13d513e3e842b20f0d435c732f172cbe\qwen2.5-3b-instruct-q4_k_m.gguf'
PORT = 9931
HOST = '127.0.0.1'

def wait_for_server(timeout=90):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen('http://' + HOST + ':' + str(PORT) + '/health', timeout=2) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(0.5)
    return False

def query_server(prompt, n_predict=300, timeout=180):
    payload = json.dumps({'prompt': prompt, 'n_predict': n_predict, 'temperature': 0.0}).encode('utf-8')
    req = urllib.request.Request('http://' + HOST + ':' + str(PORT) + '/completion', data=payload, headers={'Content-Type': 'application/json'})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode('utf-8', errors='replace')
            data = json.loads(raw)
            content = data.get('content', '')
            return {'ok': True, 'answer': content.strip(), 'elapsed_s': time.time() - t0, 'tokens_predicted': data.get('tokens_predicted', 0), 'error': None}
    except Exception as e:
        return {'ok': False, 'answer': '', 'elapsed_s': time.time() - t0, 'tokens_predicted': 0, 'error': str(e)}

def evaluate(query_item, answer):
    eval_type = query_item.get('eval', 'manual')
    expected = query_item.get('expected_answer', '')
    if eval_type == 'manual':
        return 'manual'
    if eval_type == 'contains':
        return 'correct' if expected.lower() in answer.lower() else 'wrong'
    return 'unknown'

def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    queries_file = 'data/router_queries.json'
    output_file = 'data/baseline3b_results.json'
    with open(queries_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    queries = data['queries'][:limit]
    print('Baseline 3B on ' + str(len(queries)) + ' queries')
    print('Starting llama-server...')
    cmd = ['llama-server', '-m', MODEL_3B, '-ngl', '0', '--port', str(PORT), '--host', HOST, '-c', '2048']
    server = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t_run_start = time.time()
    ready = wait_for_server(timeout=90)
    load_time = time.time() - t_run_start
    if not ready:
        print('ERROR: server not ready after ' + str(load_time) + 's')
        server.terminate()
        sys.exit(1)
    print('Server ready in ' + str(round(load_time, 1)) + 's')
    results = []
    for i, q in enumerate(queries):
        prompt = q['query']
        r = query_server(prompt, n_predict=300)
        eval_result = evaluate(q, r['answer']) if r['ok'] else 'error'
        rec = {
            'id': q['id'],
            'category': q['category'],
            'expected_class': q['expected_class'],
            'model_used': 'complex',
            'query': prompt,
            'ok': r['ok'],
            'elapsed_s': round(r['elapsed_s'], 2),
            'tokens_predicted': r['tokens_predicted'],
            'answer_preview': r['answer'][:200],
            'answer_len_chars': len(r['answer']),
            'eval': eval_result,
            'error': r['error']
        }
        results.append(rec)
        print('  [' + str(i+1) + '/' + str(len(queries)) + '] ' + q['id'] + ' -> ' + str(round(r['elapsed_s'], 1)) + 's, tokens=' + str(r['tokens_predicted']) + ', eval=' + eval_result)
    server.terminate()
    try:
        server.wait(timeout=10)
    except subprocess.TimeoutExpired:
        server.kill()
    t_run_end = time.time()
    total_tokens = sum(r['tokens_predicted'] for r in results)
    n = len(results)
    n_ok = sum(1 for r in results if r['ok'])
    n_correct = sum(1 for r in results if r['eval'] == 'correct')
    n_wrong = sum(1 for r in results if r['eval'] == 'wrong')
    n_manual = sum(1 for r in results if r['eval'] == 'manual')
    print('')
    print('=== BASELINE 3B SUMMARY ===')
    print('Queries: ' + str(n))
    print('OK: ' + str(n_ok) + '/' + str(n))
    print('Automatic eval: ' + str(n_correct) + ' correct, ' + str(n_wrong) + ' wrong, ' + str(n_manual) + ' manual')
    print('Total tokens: ' + str(total_tokens))
    print('Run duration: ' + str(round(t_run_end - t_run_start, 1)) + ' s')
    out = {'results': results, 'summary': {'n': n, 'n_ok': n_ok, 'n_correct': n_correct, 'n_wrong': n_wrong, 'n_manual': n_manual, 'total_tokens': total_tokens}, 'timing': {'t_run_start_epoch': t_run_start, 't_run_end_epoch': t_run_end, 'duration_s': round(t_run_end - t_run_start, 2)}}
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print('')
    print('Results saved to ' + output_file)

if __name__ == '__main__':
    main()

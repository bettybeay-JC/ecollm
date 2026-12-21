import json
import subprocess
import sys
import time
import urllib.request
import urllib.error
import os

MODELS = {
    'simple': r'C:\Users\matte\.cache\huggingface\hub\models--Qwen--Qwen2.5-0.5B-Instruct-GGUF\snapshots\9217f5db79a29953eb74d5343926648285ec7e67\qwen2.5-0.5b-instruct-q4_k_m.gguf',
    'medium': r'C:\Users\matte\.cache\huggingface\hub\models--Qwen--Qwen2.5-1.5B-Instruct-GGUF\snapshots\91cad51170dc346986eccefdc2dd33a9da36ead9\qwen2.5-1.5b-instruct-q4_k_m.gguf',
    'complex': r'C:\Users\matte\.cache\huggingface\hub\models--Qwen--Qwen2.5-3B-Instruct-GGUF\snapshots\7dabda4d13d513e3e842b20f0d435c732f172cbe\qwen2.5-3b-instruct-q4_k_m.gguf'
}

PORT = 9931
HOST = '127.0.0.1'

CODE_KEYWORDS = ['def ', 'function', 'write a python', 'code', 'implement', 'algorithm', 'sort', 'search', 'class ']
MATH_KEYWORDS = ['calculate', 'solve', 'sum of', 'what is', 'times', 'plus', 'divided', 'percent', 'square root', 'equation', 'average', 'speed', 'perimeter', 'area']
REASONING_KEYWORDS = ['explain', 'why', 'how', 'step by step', 'if ', 'then ', 'therefore', 'reason', 'because']

def classify_heuristic(query):
    q = query.lower()
    n_words = len(query.split())
    has_code = any(k in q for k in CODE_KEYWORDS)
    has_math = any(k in q for k in MATH_KEYWORDS)
    has_reasoning = any(k in q for k in REASONING_KEYWORDS)
    score = 0
    if n_words > 15: score += 2
    elif n_words > 8: score += 1
    if has_code: score += 2
    if has_math: score += 1
    if has_reasoning: score += 1
    if 'step by step' in q or 'explain' in q: score += 1
    if score >= 4: return 'complex'
    if score >= 2: return 'medium'
    return 'simple'

def wait_for_server(timeout=60):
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

def query_server(prompt, n_predict=100, timeout=120):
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

def run_batch(model_class, model_path, queries):
    print('')
    print('=== Batch: ' + model_class + ' (' + str(len(queries)) + ' queries) ===')
    print('Starting llama-server...')
    cmd = ['llama-server', '-m', model_path, '-ngl', '0', '--port', str(PORT), '--host', HOST, '-c', '2048']
    server = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t_start = time.time()
    ready = wait_for_server(timeout=90)
    load_time = time.time() - t_start
    if not ready:
        print('ERROR: server not ready after ' + str(load_time) + 's')
        server.terminate()
        return [], 0
    print('Server ready in ' + str(round(load_time, 1)) + 's')
    results = []
    for i, q in enumerate(queries):
        prompt = q['query']
        r = query_server(prompt, n_predict=100)
        eval_result = evaluate(q, r['answer']) if r['ok'] else 'error'
        rec = {
            'id': q['id'],
            'category': q['category'],
            'expected_class': q['expected_class'],
            'predicted_class': model_class,
            'match': q['expected_class'] == model_class,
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
    print('Server stopped.')
    total_tokens = sum(r['tokens_predicted'] for r in results)
    return results, total_tokens

def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    queries_file = 'data/router_queries.json'
    output_file = 'data/router_server_results.json'
    with open(queries_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    queries = data['queries'][:limit]
    batches = {'simple': [], 'medium': [], 'complex': []}
    for q in queries:
        cls = classify_heuristic(q['query'])
        batches[cls].append(q)
    print('Classification: simple=' + str(len(batches['simple'])) + ', medium=' + str(len(batches['medium'])) + ', complex=' + str(len(batches['complex'])))
    t_run_start = time.time()
    all_results = []
    totals = {'simple': 0, 'medium': 0, 'complex': 0}
    for cls in ['simple', 'medium', 'complex']:
        if not batches[cls]:
            continue
        res, tok = run_batch(cls, MODELS[cls], batches[cls])
        all_results.extend(res)
        totals[cls] = tok
    t_run_end = time.time()
    total_tokens = sum(totals.values())
    n = len(all_results)
    n_ok = sum(1 for r in all_results if r['ok'])
    n_match = sum(1 for r in all_results if r['match'])
    n_correct = sum(1 for r in all_results if r['eval'] == 'correct')
    n_wrong = sum(1 for r in all_results if r['eval'] == 'wrong')
    n_manual = sum(1 for r in all_results if r['eval'] == 'manual')
    print('')
    print('=== SUMMARY ===')
    print('Queries: ' + str(n))
    print('OK: ' + str(n_ok) + '/' + str(n))
    print('Classification match: ' + str(n_match) + '/' + str(n))
    print('Automatic eval: ' + str(n_correct) + ' correct, ' + str(n_wrong) + ' wrong, ' + str(n_manual) + ' manual')
    print('Tokens by model: simple=' + str(totals['simple']) + ', medium=' + str(totals['medium']) + ', complex=' + str(totals['complex']))
    print('Total tokens generated: ' + str(total_tokens))
    print('Run duration: ' + str(round(t_run_end - t_run_start, 1)) + ' s')
    out = {'results': all_results, 'summary': {'n': n, 'n_ok': n_ok, 'n_match': n_match, 'n_correct': n_correct, 'n_wrong': n_wrong, 'n_manual': n_manual, 'tokens_by_model': totals, 'total_tokens': total_tokens}, 'timing': {'t_run_start_epoch': t_run_start, 't_run_end_epoch': t_run_end, 'duration_s': round(t_run_end - t_run_start, 2)}}
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print('')
    print('Results saved to ' + output_file)

if __name__ == '__main__':
    main()

import json
import subprocess
import sys
import time

MODELS = {
    'simple': r'C:\Users\matte\.cache\huggingface\hub\models--Qwen--Qwen2.5-0.5B-Instruct-GGUF\snapshots\9217f5db79a29953eb74d5343926648285ec7e67\qwen2.5-0.5b-instruct-q4_k_m.gguf',
    'medium': r'C:\Users\matte\.cache\huggingface\hub\models--Qwen--Qwen2.5-1.5B-Instruct-GGUF\snapshots\91cad51170dc346986eccefdc2dd33a9da36ead9\qwen2.5-1.5b-instruct-q4_k_m.gguf',
    'complex': r'C:\Users\matte\.cache\huggingface\hub\models--Qwen--Qwen2.5-3B-Instruct-GGUF\snapshots\7dabda4d13d513e3e842b20f0d435c732f172cbe\qwen2.5-3b-instruct-q4_k_m.gguf'
}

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

def clean_output(text):
    nl = chr(10)
    prompt_marker = nl + '> '
    idx = text.rfind(prompt_marker)
    if idx == -1:
        return text.strip()
    after_prompt = text[idx + len(prompt_marker):]
    first_nl = after_prompt.find(nl)
    if first_nl == -1:
        return after_prompt.strip()
    answer = after_prompt[first_nl + 1:]
    stats_marker = nl + '[ Prompt:'
    sidx = answer.find(stats_marker)
    if sidx != -1:
        answer = answer[:sidx]
    exiting_marker = nl + 'Exiting...'
    eidx = answer.find(exiting_marker)
    if eidx != -1:
        answer = answer[:eidx]
    return answer.strip()

def generate(model_path, query, max_tokens=100, timeout=120):
    cmd = ['llama-cli', '-m', model_path, '-ngl', '0', '-n', str(max_tokens), '-p', query, '--temp', '0.0', '--single-turn', '--no-display-prompt', '--log-disable']
    t0 = time.time()
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding='utf-8', errors='replace')
        elapsed = time.time() - t0
        if result.returncode != 0:
            return {'ok': False, 'answer': '', 'elapsed_s': elapsed, 'error': result.stderr[:500]}
        answer = clean_output(result.stdout)
        return {'ok': True, 'answer': answer, 'elapsed_s': elapsed, 'error': None}
    except subprocess.TimeoutExpired:
        return {'ok': False, 'answer': '', 'elapsed_s': time.time() - t0, 'error': 'timeout'}
    except Exception as e:
        return {'ok': False, 'answer': '', 'elapsed_s': time.time() - t0, 'error': str(e)}

def evaluate(query_item, answer):
    eval_type = query_item.get('eval', 'manual')
    expected = query_item.get('expected_answer', '')
    if eval_type == 'manual':
        return 'manual'
    if eval_type == 'contains':
        ans_lower = answer.lower()
        exp_lower = expected.lower()
        return 'correct' if exp_lower in ans_lower else 'wrong'
    return 'unknown'

def main():
    queries_file = 'data/router_queries.json'
    output_file = 'data/router_results.json'
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    with open(queries_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    queries = data['queries'][:limit]
    results = []
    print('Running router on ' + str(len(queries)) + ' queries...')
    for i, q in enumerate(queries):
        query_text = q['query']
        expected_class = q.get('expected_class', '')
        predicted_class = classify_heuristic(query_text)
        model_path = MODELS[predicted_class]
        print('[' + str(i+1) + '/' + str(len(queries)) + '] ' + q['id'] + ' | expected=' + expected_class + ' predicted=' + predicted_class)
        gen = generate(model_path, query_text, max_tokens=100)
        eval_result = evaluate(q, gen['answer']) if gen['ok'] else 'error'
        rec = {
            'id': q['id'],
            'category': q['category'],
            'expected_class': expected_class,
            'predicted_class': predicted_class,
            'match': predicted_class == expected_class,
            'query': query_text,
            'model_used': predicted_class,
            'ok': gen['ok'],
            'elapsed_s': round(gen['elapsed_s'], 2),
            'answer_preview': gen['answer'][:200],
            'answer_len_chars': len(gen['answer']),
            'eval': eval_result,
            'error': gen['error']
        }
        results.append(rec)
        status = 'OK' if gen['ok'] else 'ERR: ' + str(gen['error'])[:60]
        print('    -> ' + predicted_class + ', ' + str(round(gen['elapsed_s'], 1)) + 's, eval=' + eval_result + ', ' + status)
    n = len(results)
    n_match = sum(1 for r in results if r['match'])
    n_ok = sum(1 for r in results if r['ok'])
    n_correct = sum(1 for r in results if r['eval'] == 'correct')
    n_wrong = sum(1 for r in results if r['eval'] == 'wrong')
    n_manual = sum(1 for r in results if r['eval'] == 'manual')
    print('')
    print('=== Summary ===')
    print('Queries: ' + str(n))
    print('Model responses OK: ' + str(n_ok) + '/' + str(n))
    print('Classification match: ' + str(n_match) + '/' + str(n) + ' (' + str(round(100*n_match/n, 1)) + '%)')
    print('Automatic eval: ' + str(n_correct) + ' correct, ' + str(n_wrong) + ' wrong, ' + str(n_manual) + ' manual')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({'results': results, 'summary': {'n': n, 'n_ok': n_ok, 'n_match': n_match, 'n_correct': n_correct, 'n_wrong': n_wrong, 'n_manual': n_manual}}, f, indent=2, ensure_ascii=False)
    print('')
    print('Results saved to ' + output_file)

if __name__ == '__main__':
    main()

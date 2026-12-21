import json

queries = {
    'queries': [
        {'id': 'f01', 'category': 'factual', 'expected_class': 'simple', 'query': 'What is the capital of France?', 'expected_answer': 'Paris', 'eval': 'contains'},
        {'id': 'f02', 'category': 'factual', 'expected_class': 'simple', 'query': 'How many legs does a spider have?', 'expected_answer': '8', 'eval': 'contains'},
        {'id': 'f03', 'category': 'factual', 'expected_class': 'simple', 'query': 'What is the chemical symbol for gold?', 'expected_answer': 'Au', 'eval': 'contains'},
        {'id': 'f04', 'category': 'factual', 'expected_class': 'simple', 'query': 'What year did World War II end?', 'expected_answer': '1945', 'eval': 'contains'},
        {'id': 'f05', 'category': 'factual', 'expected_class': 'simple', 'query': 'What is the largest planet in the solar system?', 'expected_answer': 'Jupiter', 'eval': 'contains'},
        {'id': 'f06', 'category': 'factual', 'expected_class': 'simple', 'query': 'Who wrote Romeo and Juliet?', 'expected_answer': 'Shakespeare', 'eval': 'contains'},
        {'id': 'f07', 'category': 'factual', 'expected_class': 'medium', 'query': 'Explain the difference between TCP and UDP in one sentence.', 'expected_answer': 'TCP is connection-oriented and reliable, UDP is connectionless and unreliable', 'eval': 'manual'},
        {'id': 'f08', 'category': 'factual', 'expected_class': 'medium', 'query': 'What is the difference between a list and a tuple in Python?', 'expected_answer': 'list is mutable, tuple is immutable', 'eval': 'manual'},
        {'id': 'f09', 'category': 'factual', 'expected_class': 'medium', 'query': 'Briefly explain what photosynthesis is.', 'expected_answer': 'process by which plants convert light into chemical energy', 'eval': 'manual'},
        {'id': 'f10', 'category': 'factual', 'expected_class': 'medium', 'query': 'What is the difference between RAM and ROM?', 'expected_answer': 'RAM is volatile, ROM is non-volatile', 'eval': 'manual'},
        {'id': 'm01', 'category': 'math', 'expected_class': 'simple', 'query': 'What is 7 times 8?', 'expected_answer': '56', 'eval': 'contains'},
        {'id': 'm02', 'category': 'math', 'expected_class': 'simple', 'query': 'What is 15 plus 27?', 'expected_answer': '42', 'eval': 'contains'},
        {'id': 'm03', 'category': 'math', 'expected_class': 'simple', 'query': 'What is 100 divided by 4?', 'expected_answer': '25', 'eval': 'contains'},
        {'id': 'm04', 'category': 'math', 'expected_class': 'simple', 'query': 'What is the square root of 144?', 'expected_answer': '12', 'eval': 'contains'},
        {'id': 'm05', 'category': 'math', 'expected_class': 'medium', 'query': 'What is 17 percent of 250?', 'expected_answer': '42.5', 'eval': 'contains'},
        {'id': 'm06', 'category': 'math', 'expected_class': 'medium', 'query': 'Solve: 3x + 5 = 20. What is x?', 'expected_answer': '5', 'eval': 'contains'},
        {'id': 'm07', 'category': 'math', 'expected_class': 'complex', 'query': 'If a train travels 120 km in 1.5 hours, what is its average speed in km/h? Then convert to m/s.', 'expected_answer': '80 km/h, 22.22 m/s', 'eval': 'manual'},
        {'id': 'm08', 'category': 'math', 'expected_class': 'complex', 'query': 'A rectangle has perimeter 30 and area 50. What are its side lengths?', 'expected_answer': '5 and 10', 'eval': 'contains'},
        {'id': 'c01', 'category': 'code', 'expected_class': 'simple', 'query': 'Write a Python function that returns the sum of two numbers.', 'expected_answer': 'def', 'eval': 'contains'},
        {'id': 'c02', 'category': 'code', 'expected_class': 'medium', 'query': 'Write a Python function that returns the factorial of n.', 'expected_answer': 'def', 'eval': 'contains'},
        {'id': 'c03', 'category': 'code', 'expected_class': 'medium', 'query': 'Write a Python function that checks if a string is a palindrome.', 'expected_answer': 'def', 'eval': 'contains'},
        {'id': 'c04', 'category': 'code', 'expected_class': 'complex', 'query': 'Write a Python function that merges two sorted lists into one sorted list without using built-in sort.', 'expected_answer': 'def', 'eval': 'manual'},
        {'id': 'c05', 'category': 'code', 'expected_class': 'complex', 'query': 'Write a Python function that finds the longest common subsequence of two strings.', 'expected_answer': 'def', 'eval': 'manual'},
        {'id': 'c06', 'category': 'code', 'expected_class': 'complex', 'query': 'Write a Python function that implements binary search on a sorted list.', 'expected_answer': 'def', 'eval': 'manual'},
        {'id': 'r01', 'category': 'reasoning', 'expected_class': 'medium', 'query': 'If all cats are mammals and all mammals are animals, are all cats animals?', 'expected_answer': 'yes', 'eval': 'contains'},
        {'id': 'r02', 'category': 'reasoning', 'expected_class': 'medium', 'query': 'A bat and a ball cost 1.10 total. The bat costs 1.00 more than the ball. How much does the ball cost?', 'expected_answer': '0.05', 'eval': 'contains'},
        {'id': 'r03', 'category': 'reasoning', 'expected_class': 'complex', 'query': 'Three friends split a bill of 90 equally. One pays 5 more than the others. How much does each pay?', 'expected_answer': 'others 28.33, one 33.33', 'eval': 'manual'},
        {'id': 'r04', 'category': 'reasoning', 'expected_class': 'complex', 'query': 'You have 3 apples and give 1 to a friend who gives you 2 oranges. How many fruits do you have?', 'expected_answer': '4', 'eval': 'contains'},
        {'id': 'r05', 'category': 'reasoning', 'expected_class': 'complex', 'query': 'Explain step by step how to solve the Tower of Hanoi with 3 disks.', 'expected_answer': 'move smallest, move next, move smallest, ...', 'eval': 'manual'},
        {'id': 'r06', 'category': 'reasoning', 'expected_class': 'complex', 'query': 'If it takes 5 machines 5 minutes to make 5 widgets, how long does it take 100 machines to make 100 widgets?', 'expected_answer': '5', 'eval': 'contains'}
    ]
}

with open('data/router_queries.json', 'w', encoding='utf-8') as f:
    json.dump(queries, f, indent=2, ensure_ascii=False)
print('Written queries:', len(queries['queries']))
print('Categories:', sorted(set(q['category'] for q in queries['queries'])))
print('Classes:', sorted(set(q['expected_class'] for q in queries['queries'])))

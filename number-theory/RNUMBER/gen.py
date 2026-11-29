#!/usr/bin/env python3
from itertools import combinations_with_replacement
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent


def sequence_counts(max_value, length):
    counts = [0] * (max_value + 2)
    for value in range(length, max_value + 1):
        counts[value] = 1
    for position in range(length - 1, 0, -1):
        for value in range(max_value - 1, position - 1, -1):
            counts[value] += counts[value + 1]
    return counts


def decode_integer(max_value, length, binary_digits):
    counts = sequence_counts(max_value, length)
    low, high = 1, sum(counts[1:max_value + 1])
    for digit in binary_digits:
        if low == high:
            break
        if digit == '0':
            high = (low + high) // 2
        else:
            low = (low + high) // 2 + 1
    rank = low
    answer = []
    current = 1
    for position in range(1, length + 1):
        cumulative = 0
        current -= 1
        while rank > cumulative:
            current += 1
            cumulative += counts[current]
        answer.append(current)
        cumulative -= counts[current]
        rank -= cumulative
        for value in range(position, max_value):
            counts[value] -= counts[value + 1]
    return answer


def oracle(text):
    tokens = text.split()
    position = 0
    dataset_count = int(tokens[position])
    position += 1
    results = []
    for _ in range(dataset_count):
        max_value = int(tokens[position])
        length = int(tokens[position + 1])
        position += 2
        binary = tokens[position].split('.')[1]
        position += 1
        sequence = decode_integer(max_value, length, binary)
        lines = []
        for start in range(0, length, 20):
            lines.append(' '.join('%3d' % value for value in sequence[start:start + 20]))
        results.append('\n'.join(lines))
    return '\n'.join(results) + '\n'


def brute_sequences(max_value, length):
    return [list(candidate) for candidate in
            combinations_with_replacement(range(1, max_value + 1), length)
            if all(candidate[index] >= index + 1 for index in range(length))]


SAMPLE_IN = """1
4 3
0.01101101011110010001101010001011010
"""
SAMPLE_OUT = "  2   2   4\n"
assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert len(brute_sequences(4, 3)) == 14

rng = random.Random(20261129)
for max_value in range(2, 7):
    for length in range(1, min(5, max_value + 1)):
        sequences = brute_sequences(max_value, length)
        produced = set()
        for bits_value in range(256):
            bits = format(bits_value, '08b')
            got = oracle("1\n%d %d\n0.%s\n" % (max_value, length, bits))
            produced.add(tuple(int(value) for value in got.split()))
        assert produced == set(tuple(seq) for seq in sequences), (max_value, length)


def write(name, datasets, input_text=None, output_text=None):
    if input_text is None:
        input_text = str(len(datasets)) + '\n' + ''.join(
            '%d %d\n0.%s\n' % dataset for dataset in datasets)
    if output_text is None:
        output_text = oracle(input_text)
    (ROOT / 'in' / (name + '.txt')).write_text(input_text)
    (ROOT / 'out' / (name + '.out')).write_text(output_text)


(ROOT / 'in').mkdir(exist_ok=True)
(ROOT / 'out').mkdir(exist_ok=True)

write('1_sample', [], SAMPLE_IN, SAMPLE_OUT)
write('2_edges', [
    (1, 1, '0' * 400),
    (200, 1, '0' * 400),
    (200, 200, '1' * 400),
    (4, 3, '0' * 400),
    (4, 3, '1' * 400),
    (10, 9, '0101010101'),
])
write('3_wide', [
    (200, 100, '0' * 400),
    (200, 100, '1' * 400),
    (200, 200, '0' * 400),
    (200, 200, '1' * 400),
    (199, 100, '1010101010' * 40),
])
write('4_random', [
    (lambda max_value: (max_value, rng.randint(1, min(20, max_value)),
     ''.join(rng.choice('01') for _ in range(400))))(rng.randint(1, 200))
    for _ in range(10)
])

long_binary = ''.join(rng.choice('01') for _ in range(400))
write('5_io', [(200, rng.choice([20, 50, 100, 150, 200]), long_binary) for _ in range(40)])

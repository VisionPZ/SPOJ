#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = ("6\n1 16\n4 8\n1 10\n4 8\n2 64\n13 21 34 55\n"
          "2 27\n13 21 7 1\n3 1000000007\n32 16 8 4 2 1\n2 64\n13 21 34 56\n")
SAMPLE_OUT = "0\n6\n25\n8\n500000004\n40\n"


def parse_cases(text):
    values = [int(token) for token in text.split()]
    case_count = values[0]
    position = 1
    cases = []
    for _ in range(case_count):
        order = values[position]
        modulus = values[position + 1]
        position += 2
        terms = values[position:position + 2 * order]
        position += 2 * order
        cases.append((order, modulus, terms))
    return cases


def brute_answer(order, modulus, terms):
    predictions = set()
    for coefficients in itertools.product(range(modulus), repeat=order):
        fits = True
        for equation in range(order, 2 * order):
            total = 0
            for index in range(order):
                total += coefficients[index] * terms[equation - 1 - index]
            if total % modulus != terms[equation] % modulus:
                fits = False
                break
        if fits:
            total = 0
            for index in range(order):
                total += coefficients[index] * terms[2 * order - 1 - index]
            predictions.add(total % modulus)
    assert predictions, (order, modulus, terms)
    assert len(predictions) == 1, (order, modulus, predictions)
    return predictions.pop()


def oracle(text):
    answers = []
    for order, modulus, terms in parse_cases(text):
        assert modulus ** order <= 300000, ("large case needs expected output", order, modulus)
        answers.append(brute_answer(order, modulus, terms))
    return "\n".join(str(value) for value in answers) + ("\n" if answers else "")


def simulate(order, modulus, coefficients, initial):
    sequence = list(initial)
    while len(sequence) < 2 * order + 1:
        total = 0
        for index in range(order):
            total += coefficients[index] * sequence[-index - 1]
        sequence.append(total % modulus)
    return sequence


def make_case(order, modulus, coefficients, initial):
    sequence = simulate(order, modulus, coefficients, initial)
    return order, modulus, sequence[:2 * order], sequence[2 * order]


def block_text(cases):
    lines = [str(len(cases))]
    for order, modulus, terms, _ in cases:
        lines.append(f"{order} {modulus}")
        lines.append(" ".join(str(value) for value in terms))
    return "\n".join(lines) + "\n"


def block_output(cases):
    return "\n".join(str(case[3]) for case in cases) + ("\n" if cases else "")


def can_brute(case):
    order, modulus, _, _ = case
    return modulus ** order <= 300000


def add_block(suite, cls, label, cases, seed="", check=False):
    text = block_text(cases)
    expected = block_output(cases)
    if check:
        assert all(can_brute(case) for case in cases), (cls, label)
        assert oracle(text) == expected, (cls, label)
    suite.add(cls, label, text, seed=seed, expected=expected)


def random_block(seed, count):
    rng = random.Random(20261203 + seed * 7919)
    small_moduli = [2, 3, 4, 5, 7, 8, 9, 11, 16, 25, 27, 32, 49, 64, 81,
                    121, 125, 128, 169, 243, 256, 625, 729, 1024, 2048, 3125,
                    4096, 16384, 65536, 2 ** 20, 3 ** 12, 2 ** 30, 3 ** 19]
    large_primes = [1000000007, 2147483647, 999999937, 1000000009]
    cases = []
    for _ in range(count):
        draw = rng.random()
        if draw < 0.4:
            modulus = rng.choice(small_moduli)
        elif draw < 0.75:
            modulus = rng.choice(large_primes)
        else:
            chosen = rng.sample([2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31], rng.randint(2, 5))
            modulus = 1
            for value in chosen:
                modulus *= value
        order = rng.randint(1, 50)
        coefficients = [rng.randrange(modulus) for _ in range(order)]
        initial = [rng.randrange(modulus) for _ in range(order)]
        cases.append(make_case(order, modulus, coefficients, initial))
    return cases


def max_block(seed, modulus, count, order, low=0):
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        coefficients = [rng.randrange(modulus) for _ in range(order)]
        initial = [rng.randrange(low, modulus) for _ in range(order)]
        cases.append(make_case(order, modulus, coefficients, initial))
    return cases


def exhaustive_batches():
    combinations = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
                    (2, 2), (2, 3), (2, 4), (3, 2)]
    batch = []
    batch_number = 0
    for order, modulus in combinations:
        for terms in itertools.product(range(modulus), repeat=2 * order):
            predictions = set()
            for coefficients in itertools.product(range(modulus), repeat=order):
                fits = True
                for equation in range(order, 2 * order):
                    total = 0
                    for index in range(order):
                        total += coefficients[index] * terms[equation - 1 - index]
                    if total % modulus != terms[equation] % modulus:
                        fits = False
                        break
                if fits:
                    total = 0
                    for index in range(order):
                        total += coefficients[index] * terms[2 * order - 1 - index]
                    predictions.add(total % modulus)
            if not predictions:
                continue
            assert len(predictions) == 1
            batch.append((order, modulus, list(terms), predictions.pop()))
            if len(batch) == 64:
                yield f"b{batch_number:03d}", block_text(batch)
                batch = []
                batch_number += 1
    if batch:
        yield f"b{batch_number:03d}", block_text(batch)


assert brute_answer(1, 16, [4, 8]) == 0
assert brute_answer(1, 10, [4, 8]) == 6
assert brute_answer(2, 64, [13, 21, 34, 56]) == 40
assert brute_answer(2, 27, [13, 21, 7, 1]) == 8
assert make_case(2, 1000000007, [1, 1], [0, 1])[3] == 3
assert make_case(1, 2147483647, [2147483646], [2147483646])[3] == 2147483646
assert make_case(50, 1, [0] * 50, [0] * 50)[3] == 0

sample_cases = parse_cases(SAMPLE)
sample_expected = [int(value) for value in SAMPLE_OUT.split()]
for sample_case, expected_value in zip(sample_cases, sample_expected):
    order, modulus, terms = sample_case
    if modulus ** order <= 300000:
        assert brute_answer(order, modulus, terms) == expected_value

suite = Suite("FINDLR", oracle, ROOT)

suite.add("01_sample", "sample", SAMPLE, expected=SAMPLE_OUT)

tiny = [
    make_case(1, 1, [0], [0]),
    make_case(1, 2, [0], [0]),
    make_case(1, 2, [1], [1]),
    make_case(1, 3, [2], [1]),
    make_case(2, 2, [0, 0], [0, 0]),
    make_case(2, 2, [1, 1], [1, 0]),
    make_case(2, 3, [1, 2], [0, 1]),
    make_case(50, 1, [0] * 50, [0] * 50),
    make_case(50, 2, [0] * 50, [0] * 50),
    make_case(1, 2147483647, [0], [12345]),
]
add_block(suite, "02_tiny", "tiny", tiny)

boundary = [
    make_case(1, 2, [1], [1]),
    make_case(1, 2, [0], [0]),
    make_case(1, 3, [2], [2]),
    make_case(1, 2147483647, [2147483646], [2147483646]),
    make_case(2, 4, [1, 2], [3, 1]),
    make_case(50, 1, [0] * 50, [0] * 50),
    make_case(50, 2, [1] * 50, [1] * 50),
    make_case(50, 2147483647, [2147483646] * 50, [2147483646] * 50),
    make_case(49, 2147483647, [1073741823] * 49, [2147483646] * 49),
]
add_block(suite, "03_boundary", "boundary", boundary)

structured = [
    make_case(1, 1000000007, [1], [5]),
    make_case(2, 1000000007, [1, 1], [0, 1]),
    make_case(2, 1000000007, [2, 1000000006], [0, 1]),
    make_case(3, 1000000007, [1, 1, 1], [1, 2, 4]),
    make_case(2, 64, [0, 0], [3, 7]),
    make_case(50, 1000000007, [0] * 50, [123456789] * 50),
    make_case(50, 1000000007, [1] + [0] * 49, [987654321] * 50),
    make_case(2, 1000000007, [0, 1000000006], [1, 0]),
    make_case(50, 2, [1] * 50, [0] * 50),
]
add_block(suite, "04_structured", "structured", structured)

for case in tiny + boundary + structured:
    if can_brute(case):
        assert brute_answer(case[0], case[1], case[2]) == case[3]

worst9 = max_block(501, 223092870, 4000, 50)
pp6 = max_block(502, 901800900, 3000, 50)
prime_max = max_block(503, 2147483647, 4000, 50)
bigpower = max_block(504, 1073741824, 4000, 50, low=10 ** 9)
add_block(suite, "05_adversarial", "worst9", worst9)
add_block(suite, "05_adversarial", "pp6", pp6)
add_block(suite, "05_adversarial", "prime", prime_max)
add_block(suite, "05_adversarial", "bigpower", bigpower)

for seed in range(16):
    cases = random_block(seed, 60)
    add_block(suite, "06_random", f"s{seed:02d}", cases, seed=seed)

suite.exhaustive_cases(exhaustive_batches)

max_input = max_block(808, 2147483647, 4000, 50, low=10 ** 9)
add_block(suite, "08_max_input", "maxinput", max_input)

max_output_cases = []
for index in range(4000):
    rng = random.Random(9000 + index)
    first = rng.randrange(10 ** 9, 2000000000)
    max_output_cases.append(make_case(1, 2147483647, [2147483646], [first]))
add_block(suite, "09_max_output", "maxoutput", max_output_cases)

spaced = SAMPLE.replace(" ", "   ")
crlf = SAMPLE.replace("\n", "\r\n")
trailing = SAMPLE + "\n"
suite.add("10_format", "spaces", spaced, expected=SAMPLE_OUT)
suite.add("10_format", "crlf", crlf, expected=SAMPLE_OUT)
suite.add("10_format", "trailing", trailing, expected=SAMPLE_OUT)

repeat_base = [
    make_case(1, 16, [2], [4]),
    make_case(2, 64, [14, 44], [13, 21]),
    make_case(2, 27, [14, 4], [13, 21]),
]
state_repeat = repeat_base * 40
add_block(suite, "11_state", "repeat", state_repeat, check=True)
zero_case = make_case(1, 2147483647, [0], [987654321])
prime_case = make_case(2, 1000000007, [1, 1], [0, 1])
state_mix = [zero_case, prime_case] * 50
add_block(suite, "11_state", "mix", state_mix)
heavy_case = make_case(50, 901800900, [123456789] * 50, [987654321] * 50)
state_block = [heavy_case] * 10
add_block(suite, "11_state", "block", state_block)

numeric = [
    make_case(50, 2147483647, [2147483646] * 50, [2147483646] * 50),
    make_case(50, 1073741824, [1073741823] * 50, [1073741823] * 50),
    make_case(50, 1162261467, [1162261466] * 50, [1162261466] * 50),
    make_case(1, 2147483647, [2147483646], [2147483645]),
    make_case(2, 2147483647, [2147483646, 2147483646], [2147483646, 2147483645]),
    make_case(50, 1, [0] * 50, [0] * 50),
    make_case(50, 2, [1] * 50, [1] * 50),
    make_case(25, 2147117569, [2147117568] * 25, [2147117568] * 25),
    make_case(50, 1073741824, [2147483646] * 50, [123456789] * 50),
]
add_block(suite, "12_numeric", "extremes", numeric)

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")

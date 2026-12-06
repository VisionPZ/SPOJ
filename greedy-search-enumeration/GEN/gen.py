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

try:
    import numpy
except ImportError:
    numpy = None

MODULO = 10007
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
STEP_LIMIT = 60 if numpy is not None else 400
POWER_BITS = 20


def build_transitions(words):
    max_length = max(len(word) for word in words)
    prefixes = set()
    for word in words:
        for length in range(1, len(word) + 1):
            prefixes.add(word[:length])
    states = [""]
    state_index = {"": 0}
    rows = []
    cursor = 0
    while cursor < len(states):
        state = states[cursor]
        row = []
        for letter in ALPHABET:
            candidate = state + letter
            if len(candidate) > max_length:
                candidate = candidate[-max_length:]
            while candidate and candidate not in prefixes:
                candidate = candidate[1:]
            if any(word in candidate for word in words):
                row.append(-1)
                continue
            if candidate not in state_index:
                state_index[candidate] = len(states)
                states.append(candidate)
            row.append(state_index[candidate])
        rows.append(row)
        cursor += 1
    absorbing = len(states)
    rows.append([absorbing] * len(ALPHABET))
    return rows, absorbing


def step_sequence(rows, absorbing, max_length):
    size = len(rows)
    destinations = [[absorbing if target == -1 else target for target in row] for row in rows]
    counts = [0] * size
    counts[0] = 1
    answers = [0] * (max_length + 1)
    for length in range(1, max_length + 1):
        updated = [0] * size
        for state in range(size):
            count = counts[state]
            if count == 0:
                continue
            for target in destinations[state]:
                updated[target] += count
        counts = [value % MODULO for value in updated]
        answers[length] = counts[absorbing] % MODULO
    return answers


def matrix_multiply(left, right):
    size = len(left)
    product = [[0] * size for _ in range(size)]
    for row in range(size):
        product_row = product[row]
        for middle in range(size):
            value = left[row][middle]
            if value == 0:
                continue
            right_row = right[middle]
            for column in range(size):
                product_row[column] += value * right_row[column]
        for column in range(size):
            product_row[column] %= MODULO
    return product


class OracleModel:
    def __init__(self, words):
        self.rows, self.absorbing = build_transitions(words)
        self.size = len(self.rows)
        self.matrix_powers = None
        self.numpy_powers = None
        self.answer_cache = {}

    def sequence(self, max_length):
        return step_sequence(self.rows, self.absorbing, max_length)

    def base_matrix(self):
        size = self.size
        matrix = [[0] * size for _ in range(size)]
        for state in range(size):
            if state == self.absorbing:
                matrix[state][self.absorbing] = len(ALPHABET)
                continue
            for target in self.rows[state]:
                destination = self.absorbing if target == -1 else target
                matrix[state][destination] += 1
        return matrix

    def build_numpy_powers(self):
        matrix = numpy.zeros((self.size, self.size), dtype=numpy.int64)
        for state in range(self.size):
            if state == self.absorbing:
                matrix[state][self.absorbing] = len(ALPHABET)
                continue
            for target in self.rows[state]:
                destination = self.absorbing if target == -1 else target
                matrix[state][destination] += 1
        powers = [matrix]
        for _ in range(1, POWER_BITS):
            powers.append((powers[-1] @ powers[-1]) % MODULO)
        self.numpy_powers = powers

    def build_list_powers(self):
        powers = [self.base_matrix()]
        for _ in range(1, POWER_BITS):
            powers.append(matrix_multiply(powers[-1], powers[-1]))
        self.matrix_powers = powers

    def matrix_answer(self, length):
        if length in self.answer_cache:
            return self.answer_cache[length]
        if numpy is not None:
            if self.numpy_powers is None:
                self.build_numpy_powers()
            vector = numpy.zeros(self.size, dtype=numpy.int64)
            vector[0] = 1
            powers = self.numpy_powers
        else:
            if self.matrix_powers is None:
                self.build_list_powers()
            vector = [0] * self.size
            vector[0] = 1
            powers = self.matrix_powers
        remaining = length
        bit = 0
        while remaining:
            if remaining & 1:
                if numpy is not None:
                    vector = (vector @ powers[bit]) % MODULO
                else:
                    vector = [
                        sum(vector[row] * powers[bit][row][column] for row in range(self.size)) % MODULO
                        for column in range(self.size)
                    ]
            remaining >>= 1
            bit += 1
        answer = int(vector[self.absorbing])
        self.answer_cache[length] = answer
        return answer


def oracle(text):
    tokens = text.split()
    cases = []
    position = 0
    while position + 1 < len(tokens):
        word_count = int(tokens[position])
        article_length = int(tokens[position + 1])
        position += 2
        words = tuple(tokens[position:position + word_count])
        position += word_count
        cases.append((words, article_length))
    groups = {}
    for index, (words, length) in enumerate(cases):
        groups.setdefault(words, []).append((index, length))
    answers = [0] * len(cases)
    for words, items in groups.items():
        model = OracleModel(words)
        max_length = max(length for _, length in items)
        if max_length <= STEP_LIMIT:
            sequence = model.sequence(max_length)
            for index, length in items:
                answers[index] = sequence[length]
        else:
            for index, length in items:
                answers[index] = model.matrix_answer(length)
    return "\n".join(str(answer) for answer in answers) + "\n"


def brute_force(words, length):
    total = 0
    for letters in itertools.product(ALPHABET, repeat=length):
        article = "".join(letters)
        if any(word in article for word in words):
            total += 1
    return total % MODULO


def block(cases):
    parts = []
    for words, length in cases:
        parts.append(f"{len(words)} {length}\n")
        for word in words:
            parts.append(word + "\n")
    return "".join(parts)


def random_words(rng, count, low=1, high=6):
    words = []
    seen = set()
    while len(words) < count:
        word = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(low, high)))
        if word not in seen:
            seen.add(word)
            words.append(word)
    return words


def disjoint_words(rng, count=10):
    letters = list(ALPHABET)
    rng.shuffle(letters)
    return [letters[index] + "".join(rng.choice(ALPHABET) for _ in range(5))
            for index in range(count)]


SAMPLE = """2 2
A
B
2 10000
ABC
B
"""
SAMPLE_OUT = """100
5960
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1 1\nA\n") == "1\n"
assert oracle("1 2\nA\n") == "51\n"
assert oracle("2 3\nA\nB\n") == "3752\n"
assert oracle("1 1\nABCDEF\n") == "0\n"
assert oracle("1 6\nABCDEF\n") == "1\n"
assert oracle("2 3\nAB\nBC\n") == f"{brute_force(['AB', 'BC'], 3)}\n"

suite = Suite("GEN", oracle, ROOT, level=2,
              max_input_bytes=1944000, max_output_bytes=1000000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1 1\nA\n",
    "1 1\nZ\n",
    "1 2\nA\n",
    "1 3\nAB\n",
    "1 1\nABCDEF\n",
    "1 6\nABCDEF\n",
    "2 1\nA\nB\n",
    "3 2\nA\nB\nC\n",
    "1 2\nZ\n",
    "10 1\nA\nB\nC\nD\nE\nF\nG\nH\nI\nJ\n",
])

boundary_rng = random.Random(301)
boundary_words = disjoint_words(boundary_rng)
suite.add_many("03_boundary", [
    block([(["M"], 1), (["M"], 999999), (["M"], 1000000)]),
    block([(["M"], 1000000), (boundary_words, 1000000)]),
    block([(["ABCDEF"], 6), (["ABCDEF"], 5), (["ABCDEF"], 1)]),
    block([(list("KLMNOPQRST"), 1), (list("KLMNOPQRST"), 1000000)]),
    block([(["A"], 999983), (["A"], 1000000)]),
    block([(boundary_words, 1), (boundary_words[:5], 1000000), (boundary_words[5:], 2)]),
])

structured_rng = random.Random(401)
suite.add_many("04_structured", [
    block([(["XYZ"] * 10, 1000), (["XYZ"] * 10, 1000000)]),
    block([(["A", "AA", "AAA", "AAAA", "AAAAA", "AAAAAA"], length)
           for length in (1, 2, 3, 100)]),
    block([(["ABCDEF", "ABCDEA", "ABCDEB", "ABCDEC", "ABCDED",
             "ABCDEE", "ABCDEF"[:5] + "X", "ABCDEG", "ABCDEH", "ABCDEI"], 50)]),
    block([(["ZYXWVU", "UTSVWX", "PONMLK", "KJIHGF"], 200),
           (["KJIHGF", "PONMLK", "UTSVWX", "ZYXWVU"], 200)]),
    block([(["XAB", "YAB", "ZAB", "WAB", "VAB", "UAB", "TAB", "SAB", "RAB", "QAB"], 90)]),
    block([(["QA", "QB", "QC", "QD", "QE", "QF", "QG", "QH", "QI", "QJ"], 120)]),
    block([(["A", "BB", "CCC", "DDDD", "EEEEE", "FFFFFF", "G", "HH", "III", "JJJJ"], 70)]),
    block([(random_words(structured_rng, 10), 300),
           (sorted(random_words(structured_rng, 10)), 300)]),
])

adversarial_rng = random.Random(501)
adversarial_sets = [disjoint_words(adversarial_rng) for _ in range(500)]
adversarial_cases = [(words, 1000000) for words in adversarial_sets]
adversarial_cases += [(adversarial_sets[index], 999999) for index in range(300)]
suite.add("05_adversarial", "max_states_800", block(adversarial_cases))
suite.add_many("05_adversarial", [
    block([(["AAAAA" + letter for letter in ALPHABET[:10]], 1000000) for _ in range(100)]),
    block([(["ABCDEF", "ABCEFD", "ABCDFE", "ABCFDE", "ABCEDF",
             "ABCFED", "ABDECF", "ABDFCE", "ABEDCF", "ABFCDE"], length)
           for length in (1000000, 999999, 524288, 123456, 1000)]),
    block([(["A"], 1000000)] * 500),
    block([(disjoint_words(adversarial_rng), length)
           for length in (1, 2, 3, 61, 1000, 65536, 524288, 999999, 1000000)] * 20),
])


def random_block(rng, per_seed):
    words = random_words(rng, rng.randint(1, 10))
    cases = []
    for index in range(per_seed):
        if index < 40:
            length = rng.randint(1, 300)
        else:
            length = rng.choice([1, 2, 61, 1024, 65536, 262144, 999983, 1000000])
        cases.append((words, length))
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=50)

exhaustive_words = ["A", "B", "AA", "AB", "BA", "BB"]
exhaustive_sets = [[word] for word in exhaustive_words]
exhaustive_sets += [list(pair) for pair in itertools.combinations(exhaustive_words, 2)]
for index, words in enumerate(exhaustive_sets):
    suite.add("07_exhaustive", f"set{index:02d}",
              block([(words, length) for length in range(1, 5)]))

max_input_rng = random.Random(801)
max_input_sets = [disjoint_words(max_input_rng) for _ in range(100)]
max_input_cases = []
for index in range(24000):
    words = max_input_sets[index % 100]
    max_input_cases.append((words, 1000000))
suite.add("08_max_input", "cases24000", block(max_input_cases))

max_output_cases = [(["A"], 1000) for _ in range(200000)]
suite.add("09_max_output", "lines200000", block(max_output_cases))

suite.add_many("10_format", [
    "2 2\r\nA\r\nB\r\n2 10000\r\nABC\r\nB\r\n",
    "  2   2 \nA\nB\n\n2 10000\nABC\nB\n",
    "2\t2\nA\nB\n2 10000\nABC\nB\n",
    "2 2   \nA   \nB\n2 10000\nABC\nB\n",
])

state_words = (["ABCDEF", "GHIJKL"], 1000)
other_words = (["M", "N"], 500)
suite.add_many("11_state", [
    block([state_words] * 40),
    block([case for _ in range(30) for case in (state_words, other_words)]),
    block([(["ABCDEF", "GHIJKL"], length) for length in range(1, 121)]),
    block([(["A"] * 10, 500)] * 20),
    block([(["A"] * 10, length) for length in (1, 2, 3, 10, 100, 1000, 1000000)]),
])

numeric_rng = random.Random(1201)
numeric_words = disjoint_words(numeric_rng)
suite.add_many("12_numeric", [
    block([(["A"], 1000000), (["A"], 999999), (["A"], 1)]),
    block([(list("ABCDEFGHIJ"), 1000000), (list("ABCDEFGHIJ"), 999999)]),
    block([(numeric_words, 1000000), (numeric_words, 1)]),
    block([(["ZZZZZZ"], 1000000), (["AAAAAA"] * 10, 1000000)]),
    block([(["ABCDEF"], 999983), (["ABCDEF", "FEDCBA"], 1000000)]),
])

long_words = disjoint_words(random.Random(1001))
suite.add("13_long_run", "max_length_repeated",
          block([(long_words, 1000000) for _ in range(2000)]))
extreme_words = disjoint_words(random.Random(1002))
suite.add("14_extreme", "max_words_max_length",
          block([(extreme_words, 1000000) for _ in range(2000)]))
suite.add("15_envelope", "no_newline", "2 2\nA\nB\n2 10000\nABC\nB", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0002 0002\nA\nB\n0002 00010000\nABC\nB\n", raw=True)
suite.add("15_envelope", "tabs", "2\t2\nA\nB\n2\t10000\nABC\nB\n", raw=True)
suite.add("15_envelope", "crlf", "1 6\r\nABCDEF\r\n", raw=True)
shared_prefix_words = ["ABCDEF", "ABCDEG", "ABCDEH", "ABCDEI",
                       "ABCDEJ", "ABCDEK", "ABCDEL", "ABCDEM",
                       "ABCDEN", "ABCDEO"]
suite.add("17_memory", "max_state_table",
          block([(shared_prefix_words, 1000000) for _ in range(100)]))
permutation_rng = random.Random(1203)
collision_words = ["ABCDEF", "ABCDEG", "ABCDEH", "FEDCBA", "GFEDCB",
                   "HGFEDC", "AAAAAA", "BBBBBB", "CCCCCC", "DDDDDD"]
collision_cases = []
for _ in range(1000):
    ordering = collision_words[:]
    permutation_rng.shuffle(ordering)
    collision_cases.append((ordering + ["ABCDEF", "AAAAAA"], 777))
suite.add("19_collision", "reordered_duplicate_sets", block(collision_cases))
suite.skip("16_recursion", "The Aho-Corasick automaton is built with an explicit queue array and no recursion.")
suite.skip("18_precision", "Every count is an exact integer reduced modulo 10007; the statement has no floating-point values.")
suite.skip("20_heuristic_trap", "The statement asks for an exact count; the solution uses a full automaton and recurrence, not a heuristic.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")

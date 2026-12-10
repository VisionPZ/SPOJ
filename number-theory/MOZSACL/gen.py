#!/usr/bin/env python3
import random
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite

MAX_STRING = 100000
MAX_UPDATE_VALUE = 10000000
SIEVE_LIMIT = 3163
FLUSH_LIMIT = None


def prime_list(limit):
    is_prime = bytearray(b"\x01") * (limit + 1)
    is_prime[0] = is_prime[1] = 0
    for candidate in range(2, int(limit ** 0.5) + 1):
        if is_prime[candidate]:
            is_prime[candidate * candidate::candidate] = b"\x00" * (
                (limit - candidate * candidate) // candidate + 1)
    return [value for value in range(2, limit + 1) if is_prime[value]]


PRIMES = prime_list(SIEVE_LIMIT)
UPDATE_PRIMES = prime_list(MAX_STRING)
DIVISOR_CACHE = {}


def smallest_divisor(value):
    cached = DIVISOR_CACHE.get(value)
    if cached is not None:
        return cached
    answer = value
    for prime in PRIMES:
        if prime * prime > value:
            break
        if value % prime == 0:
            answer = prime
            break
    DIVISOR_CACHE[value] = answer
    return answer


class RangeCounter:
    def __init__(self, size):
        self.size = size
        width = 1
        while width < size + 1:
            width <<= 1
        self.width = width
        self.trees = [array("i", [0]) * (2 * width) for _ in range(26)]

    def add(self, position, letter, delta):
        tree = self.trees[letter]
        index = self.width + position
        while index >= 1:
            tree[index] += delta
            index >>= 1

    def prefix(self, position, letter):
        tree = self.trees[letter]
        left = self.width + 1
        right = self.width + position + 1
        total = 0
        while left < right:
            if left & 1:
                total += tree[left]
                left += 1
            if right & 1:
                right -= 1
                total += tree[right]
            left >>= 1
            right >>= 1
        return total

    def count(self, left, right, letter):
        if right < left:
            return 0
        return self.prefix(right, letter) - self.prefix(left - 1, letter)


def oracle(text):
    tokens = text.split()
    cursor = 0
    initial = tokens[cursor]
    cursor += 1
    length = len(initial)
    query_count = int(tokens[cursor])
    cursor += 1
    counter = RangeCounter(length)
    cell_letter = [-1] * (length + 1)
    answers = []
    for _ in range(query_count):
        command = tokens[cursor]
        cursor += 1
        if command == "Update":
            value = int(tokens[cursor])
            letter = ord(tokens[cursor + 1]) - 97
            cursor += 2
            divisor = smallest_divisor(value)
            position = divisor
            while position <= length:
                if cell_letter[position] >= 0:
                    counter.add(position, cell_letter[position], -1)
                cell_letter[position] = letter
                counter.add(position, letter, 1)
                if divisor > length // position:
                    break
                position *= divisor
        else:
            left = int(tokens[cursor])
            right = int(tokens[cursor + 1])
            letter = ord(tokens[cursor + 2]) - 97
            cursor += 3
            answers.append(str(counter.count(left, right, letter)))
    return "\n".join(answers) + "\n" if answers else ""


def case_text(length, commands):
    return "#" * length + "\n" + str(len(commands)) + "\n" + "\n".join(commands) + "\n"


def query(left, right, letter):
    return f"Query {left} {right} {letter}"


def update(value, letter):
    return f"Update {value} {letter}"


SAMPLE = """##########
4
Query 1 5 a
Update 2 a
Query 1 5 a
Query 8 8 a
"""
SAMPLE_OUT = "0\n2\n1\n"

assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("#\n2\nQuery 1 1 a\nUpdate 2 a\n") == "0\n"
assert smallest_divisor(2) == 2
assert smallest_divisor(9) == 3
assert smallest_divisor(97) == 97
assert smallest_divisor(10000000) == 2
assert oracle("######\n4\nUpdate 4 z\nQuery 1 6 z\nUpdate 9 b\nQuery 3 3 z\n") == "2\n0\n"


def build_max_input():
    length = MAX_STRING
    commands = [query(MAX_STRING - 1, MAX_STRING, "z") for _ in range(MAX_STRING)]
    return case_text(length, commands)


def build_max_output():
    length = MAX_STRING
    commands = []
    used = 0
    for prime in UPDATE_PRIMES:
        commands.append(update(prime, "a"))
        used += 1
    while len(commands) < MAX_STRING:
        commands.append(query(2, length, "a"))
    return case_text(length, commands)


def build_long_run():
    length = MAX_STRING
    commands = []
    for index in range(MAX_STRING):
        if index % 2 == 0:
            commands.append(update(2, chr(97 + (index // 2) % 26)))
        else:
            commands.append(query(2, length, chr(97 + (index // 2) % 26)))
    return case_text(length, commands)


def build_adversarial():
    length = MAX_STRING
    values = []
    candidate = 9999991
    step = 0
    while len(values) < 20000:
        value = candidate - step * 2
        if value < 2:
            break
        values.append(value)
        step += 1
    commands = []
    for index, value in enumerate(values):
        commands.append(update(value, chr(97 + index % 26)))
    while len(commands) < 40000:
        commands.append(query(1, length, chr(97 + len(commands) % 26)))
    return case_text(length, commands)


def build_extreme():
    length = MAX_STRING
    commands = []
    for index in range(30000):
        commands.append(update(MAX_UPDATE_VALUE, chr(97 + index % 26)))
    for index in range(70000):
        commands.append(query(2, length, chr(97 + index % 26)))
    return case_text(length, commands)


def build_random_case(rng, operation_count):
    length = rng.randint(1, 2000)
    commands = []
    for _ in range(operation_count):
        if rng.random() < 0.5:
            commands.append(update(rng.randint(2, MAX_UPDATE_VALUE),
                                   chr(97 + rng.randrange(26))))
        else:
            left = rng.randint(1, length)
            right = rng.randint(left, length)
            commands.append(query(left, right, chr(97 + rng.randrange(26))))
    return case_text(length, commands)


def build_exhaustive():
    cases = []
    for length in range(1, 5):
        for letter in ("a", "b"):
            for value in range(2, 13):
                cases.append((f"l{length}_{letter}_u{value}",
                              case_text(length, [update(value, letter)])))
            for left in range(1, length + 1):
                for right in range(left, length + 1):
                    cases.append((f"l{length}_{letter}_q{left}_{right}",
                                  case_text(length, [query(left, right, letter)])))
    return cases


def build():
    suite = Suite("MOZSACL", oracle, ROOT, level=2,
                  max_input_bytes=2200000, max_output_bytes=500000)
    suite.sample(SAMPLE)

    suite.add("02_tiny", "empty", case_text(3, [query(1, 2, "q")]))
    suite.add("02_tiny", "all_queries", case_text(1, [query(1, 1, "a"),
                                                      update(2, "a"),
                                                      query(1, 1, "a")]))
    suite.add("02_tiny", "out_of_range_update", case_text(2, [update(97, "z"),
                                                              query(1, 2, "z")]))

    suite.add("03_boundary", "prime_update", case_text(
        100000, [update(2, "a"), update(9999991, "b"),
                 query(1, 100000, "a"), query(1, 100000, "b"),
                 query(99999, 100000, "a")]))
    suite.add("03_boundary", "single_position", case_text(
        1, [update(2, "z"), query(1, 1, "z"), update(10000000, "z"),
            query(1, 1, "z")]))

    suite.add("04_structured", "prime_powers", case_text(
        64, [update(value, chr(97 + value % 26)) for value in range(2, 30)] +
            [query(1, 64, chr(97 + value % 26)) for value in range(2, 30)]))
    suite.add("04_structured", "duplicates", case_text(
        40, [update(4, "a"), update(4, "b"), update(4, "c"),
             query(1, 40, "a"), query(1, 40, "b"), query(1, 40, "c"),
             update(2, "a"), query(1, 40, "a"), query(1, 40, "c")]))

    suite.add("05_adversarial", "large_primes", build_adversarial())

    suite.random_cases(lambda rng, count: build_random_case(rng, 200),
                       seeds=32, per_seed=200)

    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "max_queries", build_max_input())
    suite.add("09_max_output", "prime_power_queries", build_max_output())

    suite.add("10_format", "crlf_tabs", "#" * 20 + "\r\n\r\n"
              + "4\r\n" + "Update\t02\ta\r\n" + "Query  1   20   a\r\n"
              + "Update 0009 b\r\n" + "Query 3 9 b\r\n")
    suite.add("10_format", "blank_separators", "#" * 10 + "\n\n3\n\n"
              + "Update 2 a\n\nQuery 1 10 a\n\nUpdate 10000000 a\n")

    suite.add("11_state", "repeated_updates", case_text(
        50, [update(2, "a"), update(2, "b"), update(2, "c")] * 10 +
            [query(1, 50, "a"), query(1, 50, "b"), query(1, 50, "c")] * 10))
    suite.add("11_state", "alternating_letters", case_text(
        30, [update(3, chr(97 + index % 2)) for index in range(30)] +
            [query(3, 27, chr(97 + index % 2)) for index in range(10)]))

    suite.add("12_numeric", "largest_value", case_text(
        100000, [update(10000000, "a"), update(9999991, "b"),
                 update(8388608, "c"), query(1, 100000, "a"),
                 query(1, 100000, "b"), query(1, 100000, "c")]))
    suite.add("12_numeric", "largest_power", case_text(
        100000, [update(2, "a"), query(65536, 65536, "a"),
                 query(100000, 100000, "a"), query(2, 2, "a")]))

    suite.add("13_long_run", "full_operations", build_long_run())
    suite.add("14_extreme", "combined_maxima", build_extreme())

    suite.add("15_envelope", "no_trailing_newline", ("###\n3\n"
              + "Update 2 a\nQuery 1 3 a\nUpdate 9 b").rstrip("\n"), raw=True)
    suite.add("15_envelope", "tabs_crlf", "#####\r\n\t5\r\n"
              + "Update\t3\tz\r\nQuery\t1\t5\tz\r\nUpdate 02 x\r\n"
              + "Query 1 5 x\r\n\r\nQuery 1 1 z\r\n")

    suite.skip("16_recursion", "the input is a flat command stream with no nested or recursive structure")
    suite.add("17_memory", "maximum_string", case_text(
        100000, [update(2, "a"), query(1, 100000, "a")]))
    suite.skip("18_precision", "all values are integers and the answers are exact counts, so no floating point exists")
    suite.skip("19_collision", "the statement has no hash container and no keyed lookup that can collide")
    suite.skip("20_heuristic_trap", "the smallest divisor is exact and no greedy or approximate choice exists")

    report = suite.write()
    print(f"MOZSACL suite cases={report['case_count']} classes={len(report['classes'])}")


if __name__ == "__main__":
    build()

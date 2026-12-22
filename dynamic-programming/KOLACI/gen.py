#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MOD = 10007
MAX_INPUT_BYTES = 79
MAX_OUTPUT_BYTES = 6


def brute(types):
    n = len(types)

    @lru_cache(maxsize=None)
    def rec(alive):
        k = len(alive)
        if k <= 2:
            return 1
        total = 0
        for pos in range(k):
            left = (pos - 1) % k
            right = (pos + 1) % k
            if types[alive[left]] == types[alive[right]]:
                removed = {left, right}
                total += rec(tuple(alive[j] for j in range(k) if j not in removed))
        return total

    return rec(tuple(range(n))) % MOD


def interval_dp(types):
    n = len(types)

    def nxt(index):
        return index + 1 if index + 1 < n else 0

    def prv(index):
        return index - 1 if index - 1 >= 0 else n - 1

    def size(start, finish):
        if finish >= start:
            return finish - start + 1
        return finish + n - start + 1

    @lru_cache(maxsize=None)
    def mix(a, b, c):
        if a + b + c == 0:
            return 1
        total = 0
        if a:
            total += mix(a - 1, b, c)
        if b:
            total += mix(a, b - 1, c)
        if c:
            total += mix(a, b, c - 1)
        return total % MOD

    @lru_cache(maxsize=None)
    def reduce_ways(lo, mid, hi):
        total_size = size(lo, hi)
        if total_size == 1:
            return 1
        total = 0
        left_end = lo
        while left_end != mid:
            left_size = size(lo, left_end)
            if left_size % 2 == 1:
                right_start = hi
                while right_start != mid:
                    right_size = size(right_start, hi)
                    if right_size % 2 == 1:
                        middle_ops = (total_size - left_size - right_size) // 2
                        ways = mix(middle_ops, left_size // 2, right_size // 2)
                        ways = ways * reduce_ways(nxt(left_end), mid, prv(right_start)) % MOD
                        ways = ways * match_ways(lo, left_end, right_start, hi) % MOD
                        total = (total + ways) % MOD
                    right_start = prv(right_start)
            left_end = nxt(left_end)
        return total

    @lru_cache(maxsize=None)
    def match_ways(a, b, c, d):
        total = 0
        for color in range(26):
            total += color_ways(a, b, color) * color_ways(c, d, color)
        return total % MOD

    @lru_cache(maxsize=None)
    def color_ways(start, finish, color):
        total = 0
        root = start
        stop = nxt(finish)
        while root != stop:
            if types[root] == color:
                total += reduce_ways(start, root, finish)
            root = nxt(root)
        return total % MOD

    if n % 2 == 0:
        answer = 0
        for left_cut in range(n):
            for right_cut in range(n):
                if left_cut % 2 == right_cut % 2:
                    continue
                left_finish = prv(right_cut)
                right_finish = prv(left_cut)
                left_root = left_cut
                while left_root != right_cut:
                    right_root = right_cut
                    while right_root != left_cut:
                        if left_root <= right_root:
                            ways = reduce_ways(left_cut, left_root, left_finish)
                            ways = ways * reduce_ways(right_cut, right_root, right_finish) % MOD
                            ways = ways * mix(0, size(left_cut, left_finish) // 2,
                                              size(right_cut, right_finish) // 2) % MOD
                            answer = (answer + ways) % MOD
                        right_root = nxt(right_root)
                    left_root = nxt(left_root)
        return answer
    answer = 0
    for start in range(n):
        for mid in range(n):
            answer += reduce_ways(start, mid, prv(start))
    return answer % MOD


def all_same_answer(n):
    product = 1
    step = n
    while step > 2:
        product = product * step % MOD
        step -= 2
    return product


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    types = [ord(ch) - 97 for ch in tokens[1]]
    if len(set(types)) == 1:
        answer = all_same_answer(n)
    elif n <= 12:
        answer = brute(types)
    else:
        answer = interval_dp(types)
    return str(answer % MOD) + "\n"


assert oracle("8\ncibaboca\n") == "4\n"
assert oracle("5\naabab\n") == "5\n"
assert oracle("11\nfffffffffff\n") == "388\n"

check_rng = random.Random(12345)
for _ in range(80):
    length = check_rng.randint(3, 10)
    colors = [check_rng.randrange(3) for _ in range(length)]
    assert brute(colors) == interval_dp(colors), colors
for length in range(3, 22):
    assert all_same_answer(length) == interval_dp([0] * length), length

suite = Suite("KOLACI", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
SEEN = set()


def body_of(text, raw):
    if raw:
        return text
    return text if text.endswith("\n") else text + "\n"


def add_unique(cls, label, text, raw=False, seed=""):
    body = body_of(text, raw)
    if body in SEEN:
        return False
    SEEN.add(body)
    suite.add(cls, label, text, raw=raw, seed=seed)
    return True


def case_text(word):
    return str(len(word)) + "\n" + word + "\n"


suite.add("01_sample", "example1", case_text("cibaboca"))
suite.add("01_sample", "example2", case_text("aabab"))
suite.add("01_sample", "example3", case_text("f" * 11))
SEEN.update({case_text("cibaboca"), case_text("aabab"), case_text("f" * 11)})

for length in range(3, 7):
    for value in range(1 << length):
        word = "".join("ab"[(value >> bit) & 1] for bit in range(length))
        add_unique("07_exhaustive", f"n{length}_{value:03d}", case_text(word))

for index, word in enumerate(["ccc", "acb", "cba", "abca", "abcab", "zzzz"]):
    add_unique("02_tiny", f"c{index:02d}", case_text(word))

alphabet = "abcdefghijklmnopqrstuvwxyz"
add_unique("03_boundary", "min_three", case_text("abc"))
add_unique("03_boundary", "max_cycle", case_text((alphabet * 3)[:75]))

add_unique("04_structured", "two_blocks", case_text("a" * 30 + "b" * 30))
add_unique("04_structured", "period_three", case_text("abc" * 20))

add_unique("05_adversarial", "all_equal_max", case_text("a" * 73))
add_unique("05_adversarial", "one_odd_color", case_text("a" * 74 + "b"))

random_seeds = 32
random_parts = 8
for seed in range(random_seeds):
    generator = random.Random(20260000 + seed * 7919)
    part = 0
    while part < random_parts:
        length = generator.randint(3, 12)
        alphabet_size = generator.choice([2, 2, 3, 3, 4, 5])
        word = "".join(chr(97 + generator.randrange(alphabet_size))
                       for _ in range(length))
        if add_unique("06_random", f"s{seed:02d}_{part:02d}", case_text(word), seed=seed):
            part += 1

add_unique("08_max_input", "all_equal_max", case_text("a" * 75))
add_unique("09_max_output", "five_digits",
           case_text("abbabbbabbaaaaabbbabbaabbabbbbbabaabbbbabbbabaaaaabaa"))

add_unique("10_format", "blank_lines", "\n8\ncibaboca\n\n")
add_unique("10_format", "spaces", " 8 \n cibaboca \n")
add_unique("10_format", "carriage_returns", "8\r\ncibaboca\r\n")
add_unique("10_format", "leading_zero_count", "08\ncibaboca\n")
add_unique("10_format", "trailing_blank_lines", "8\ncibaboca\n\n\n")

add_unique("11_state", "period_five", case_text("abcde" * 10))
add_unique("11_state", "period_four", case_text("aabb" * 6))
add_unique("11_state", "period_two", case_text("ab" * 15))

add_unique("12_numeric", "two_colors_max", case_text("a" * 37 + "b" * 38))
add_unique("12_numeric", "mod_edge_near", case_text("ab" * 9 + "a" * 6))

add_unique("13_long_run", "all_equal_long", case_text("b" * 75))

add_unique("14_extreme", "combined_max", case_text("ab" * 37 + "b"))

add_unique("15_envelope", "no_final_newline", "8\ncibaboca", raw=True)
add_unique("15_envelope", "tabs", "8\tcibaboca\t\n", raw=True)
add_unique("15_envelope", "leading_zeros", "0008\ncibaboca\n", raw=True)
add_unique("15_envelope", "blank_separators", "\n\n8\n\ncibaboca\n\n", raw=True)
add_unique("15_envelope", "spaces_around", " 8 \n cibaboca \n", raw=True)

add_unique("16_recursion", "nested_max", case_text("aabbcc" * 8 + "aabb"))

add_unique("17_memory", "largest_tables", case_text(("abc" * 25)[:75]))

suite.skip("18_precision",
           "The statement counts cookie sequences with exact integers modulo 10007; no floating-point values appear.")
suite.skip("19_collision",
           "The solution indexes flat arrays by interval endpoints; no hash container or keyed lookup is used.")
suite.skip("20_heuristic_trap",
           "The interval count is exact; the statement offers no greedy or approximate choice to trap.")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")

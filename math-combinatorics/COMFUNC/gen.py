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

CODE = "COMFUNC"
SAMPLE = "2\n10\n1 2 3 4 5 6 7 8 9 10\n10\n2 3 4 5 6 7 8 1 9 10\n"
MAX_N = 200000
MAX_INPUT_BYTES = 1300000
MAX_OUTPUT_BYTES = 1300000


def cycle_lengths(f):
    n = len(f) - 1
    length = [0] * (n + 1)
    cycles = []
    seen = [False] * (n + 1)
    for start in range(1, n + 1):
        if not seen[start]:
            block = []
            cur = start
            while not seen[cur]:
                seen[cur] = True
                block.append(cur)
                cur = f[cur]
            for x in block:
                length[x] = len(block)
            cycles.append(block)
    return length, cycles


def divisors(k):
    found = []
    d = 1
    while d * d <= k:
        if k % d == 0:
            found.append(d)
            if d != k // d:
                found.append(k // d)
        d += 1
    return found


def construct(f):
    n = len(f) - 1
    length, cycles = cycle_lengths(f)
    smallest = {}
    for block in cycles:
        L = len(block)
        low = min(block)
        if L not in smallest or low < smallest[L]:
            smallest[L] = low
    g = [0] * (n + 1)
    for block in cycles:
        L = len(block)
        target = min(smallest[d] for d in divisors(L) if d in smallest)
        cur = min(block)
        value = target
        for _ in range(L):
            g[cur] = value
            cur = f[cur]
            value = f[value]
    return g


def brute(f):
    n = len(f) - 1
    for g in itertools.product(range(1, n + 1), repeat=n):
        good = True
        for x in range(1, n + 1):
            if f[g[x - 1]] != g[f[x] - 1]:
                good = False
                break
        if good:
            return [0] + list(g)
    return None


def render(f):
    return f"{len(f) - 1}\n" + " ".join(str(v) for v in f[1:]) + "\n"


def render_tests(tests):
    return f"{len(tests)}\n" + "".join(render(f) for f in tests)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    cursor = 1
    lines = []
    for _ in range(count):
        n = int(tokens[cursor])
        cursor += 1
        f = [0] + [int(tokens[cursor + i]) for i in range(n)]
        cursor += n
        g = construct(f)
        lines.append(" ".join(str(v) for v in g[1:]))
    return "\n".join(lines) + "\n"


def identity(n):
    return list(range(n + 1))


def single_cycle(n):
    return [0] + [(i % n) + 1 for i in range(1, n + 1)]


def inverse_cycle(n):
    return [0] + [((i - 2) % n) + 1 for i in range(1, n + 1)]


def reverse_permutation(n):
    return [0] + [n + 1 - i for i in range(1, n + 1)]


def random_permutation(rng, n):
    values = list(range(1, n + 1))
    rng.shuffle(values)
    return [0] + values


def permutation_from_lengths(lengths):
    total = sum(lengths)
    f = [0] * (total + 1)
    base = 0
    for L in lengths:
        block = list(range(base + 1, base + L + 1))
        for i in range(L):
            f[block[i]] = block[(i + 1) % L]
        base += L
    return f


def adversarial(n):
    lengths = []
    total = 0
    L = 1
    while total + L <= n:
        lengths.append(L)
        total += L
        L += 1
    if total < n:
        lengths.append(n - total)
    return permutation_from_lengths(lengths)


def near_identity(n):
    f = identity(n)
    f[1] = 2
    f[2] = 1
    return f


def random_tests(rng, per_seed):
    tests = []
    parts = rng.randint(1, 4)
    cuts = sorted(rng.randint(0, per_seed) for _ in range(parts - 1))
    sizes = []
    last = 0
    for cut in cuts:
        sizes.append(cut - last)
        last = cut
    sizes.append(per_seed - last)
    for size in sizes:
        size = max(1, size)
        mode = rng.randint(0, 4)
        if mode == 0:
            tests.append(random_permutation(rng, size))
        elif mode == 1:
            tests.append(identity(size))
        elif mode == 2:
            tests.append(single_cycle(size))
        elif mode == 3:
            lengths = []
            total = 0
            while total < size:
                L = min(rng.randint(1, 7), size - total)
                lengths.append(L)
                total += L
            tests.append(permutation_from_lengths(lengths))
        else:
            tests.append(reverse_permutation(size))
    return tests


def exhaustive_tests():
    tests = []
    for n in range(1, 6):
        for perm in itertools.permutations(range(1, n + 1)):
            tests.append([0] + list(perm))
    return [("all_permutations_up_to_five", render_tests(tests))]


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES,
                  max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "1 1 1 1 1 1 1 1 1 1\n1 2 3 4 5 6 7 8 9 9\n"
    for n in range(1, 6):
        for perm in itertools.permutations(range(1, n + 1)):
            f = [0] + list(perm)
            assert construct(f) == brute(f), f

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single", render_tests([identity(1)]))
    suite.add("02_tiny", "pair_identity", render_tests([identity(2)]))
    suite.add("02_tiny", "pair_swap", render_tests([[0, 2, 1]]))
    suite.add("02_tiny", "three_fixed", render_tests([identity(3)]))
    suite.add("02_tiny", "three_cycle", render_tests([[0, 2, 3, 1]]))

    suite.add("03_boundary", "one", render_tests([identity(1)] + [[0, 2, 1]]))
    suite.add("03_boundary", "small_mix",
              render_tests([identity(2), [0, 2, 1], identity(3), [0, 2, 3, 1]]))
    suite.add("03_boundary", "max_all_fixed_one_pair", render_tests([near_identity(MAX_N)]))
    suite.add("03_boundary", "max_reverse", render_tests([reverse_permutation(MAX_N)]))

    suite.add("04_structured", "identity", render_tests([identity(2000)]))
    suite.add("04_structured", "reverse", render_tests([reverse_permutation(2000)]))
    suite.add("04_structured", "one_big_cycle", render_tests([single_cycle(2000)]))
    suite.add("04_structured", "inverse_cycle", render_tests([inverse_cycle(2000)]))
    suite.add("04_structured", "pairs", render_tests([permutation_from_lengths([2] * 1000)]))
    suite.add("04_structured", "increasing_lengths",
              render_tests([permutation_from_lengths(list(range(1, 63)))]))
    suite.add("04_structured", "clustered",
              render_tests([permutation_from_lengths([1] * 500 + [7] * 100 + [13] * 50)]))

    suite.add("05_adversarial", "distinct_lengths", render_tests([adversarial(MAX_N)]))
    suite.add("05_adversarial", "single_length_half",
              render_tests([permutation_from_lengths([2] * (MAX_N // 2))]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        tests = [permutation_from_lengths([seed + 1])] + random_tests(rng, 200)
        suite.add("06_random", f"s{seed:02d}", render_tests(tests), seed=seed)

    suite.exhaustive_cases(exhaustive_tests)

    suite.add("08_max_input", "identity_full", render_tests([identity(MAX_N)]))
    suite.add("09_max_output", "single_cycle_full", render_tests([single_cycle(MAX_N)]))

    suite.add("10_format", "spaces", " 1 \n 3 \n 1 2 3 \n", raw=True)
    suite.add("10_format", "tabs", "1\t\n\t3\n1\t2\t3\n", raw=True)
    suite.add("10_format", "carriage_returns", "1\r\n3\r\n1 2 3\r\n", raw=True)
    suite.add("10_format", "blank_lines", "\n1\n\n3\n\n1 2 3\n\n", raw=True)
    suite.add("10_format", "repeated_cases", render_tests([identity(4)] * 5))

    suite.add("11_state", "same_twice", render_tests([single_cycle(500), single_cycle(500)]))
    suite.add("11_state", "mixed_blocks",
              render_tests([single_cycle(300), identity(300), single_cycle(300), identity(300)]))
    suite.add("11_state", "repeat_many", render_tests([adversarial(1000)] * 8))

    suite.add("12_numeric", "max_value_cycle", render_tests([inverse_cycle(MAX_N)]))
    suite.add("12_numeric", "max_value_reverse", render_tests([reverse_permutation(MAX_N - 1)]))
    suite.add("12_numeric", "mixed_extremes",
              render_tests([identity(1), [0, 2, 1], single_cycle(MAX_N - 2)]))

    suite.add("13_long_run", "repeated_adversarial",
              render_tests([adversarial(MAX_N)] * 4))

    suite.add("14_extreme", "combined_maxima",
              render_tests([identity(MAX_N), inverse_cycle(MAX_N), adversarial(MAX_N)]))

    suite.add("15_envelope", "no_trailing_newline", "1\n3\n1 2 3", raw=True)
    suite.add("15_envelope", "leading_zeros", "1\n00003\n0001 0002 0003\n", raw=True)
    suite.add("15_envelope", "crlf_tabs", "1\r\n3\r\n1\t2\t3\r\n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "\n\n\n1\n\n3\n\n1 2 3\n\n\n", raw=True)
    suite.add("15_envelope", "huge_token", "1\n" + "0" * 200 + "3\n1 2 3\n", raw=True)

    suite.add("17_memory", "max_random", render_tests([random_permutation(random.Random(424242), MAX_N)]))
    suite.add("20_heuristic_trap", "coprime_cycles",
              render_tests([permutation_from_lengths([2, 3])]))

    suite.skip("16_recursion",
               "the statement defines a permutation with no recursive structure; cycles are walked iteratively")
    suite.skip("18_precision",
               "the statement asks for an integer permutation function; there is no floating point")
    suite.skip("19_collision",
               "the solution indexes plain arrays by element and cycle length; no hash container exists")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()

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

CODE = "JZPSTA"
SAMPLE = "2\n4\n1 3 4 2\n4\n2 3 4 1\n"
SAMPLE_OUT = "a b a c a b b d\n0\n"
BRUTE_LIMIT = 7
EXACT_LIMIT = 900
MAX_INPUT_BYTES = 1180000
MAX_OUTPUT_BYTES = 800000


def brute_best(perm):
    n = len(perm)
    best = [None]

    def dfs(ai, stack_b, stack_c, ops, needed):
        if best[0] is not None and ops >= best[0]:
            return
        if ai == n and not stack_b and not stack_c:
            best[0] = ops
            return
        if ai < n and (not stack_b or stack_b[-1] > perm[ai]):
            dfs(ai + 1, stack_b + (perm[ai],), stack_c, ops + ("a",), needed)
        if stack_b and stack_b[-1] == needed:
            dfs(ai, stack_b[:-1], stack_c, ops + ("b",), needed + 1)
        if ai < n and (not stack_c or stack_c[-1] > perm[ai]):
            dfs(ai + 1, stack_b, stack_c + (perm[ai],), ops + ("c",), needed)
        if stack_c and stack_c[-1] == needed:
            dfs(ai, stack_b, stack_c[:-1], ops + ("d",), needed + 1)

    dfs(0, (), (), (), 1)
    return best[0]


def exact_best(perm):
    n = len(perm)
    suffix_min = [0] * (n + 1)
    suffix_min[n] = 1 << 29
    for j in range(n - 1, -1, -1):
        suffix_min[j] = min(perm[j], suffix_min[j + 1])
    parent = list(range(n))
    size = [1] * n
    parity = [0] * n

    def find(x):
        if parent[x] == x:
            return x, 0
        root, up = find(parent[x])
        parent[x] = root
        parity[x] ^= up
        return parent[x], parity[x]

    def union(x, y, want):
        rx, px = find(x)
        ry, py = find(y)
        if rx == ry:
            return (px ^ py) == want
        if size[rx] < size[ry]:
            rx, ry = ry, rx
            px, py = py, px
        parent[ry] = rx
        parity[ry] = px ^ py ^ want
        size[rx] += size[ry]
        return True

    for j in range(n):
        low = suffix_min[j + 1]
        for i in range(j):
            if low <= perm[i] < perm[j]:
                if not union(i, j, 1):
                    return None
    base = {}
    color = [0] * n
    for i in range(n):
        root, p = find(i)
        if root not in base:
            base[root] = p
        color[i] = p ^ base[root]
    pos_of_value = [0] * (n + 1)
    for i, v in enumerate(perm):
        pos_of_value[v] = i
    stack_b = []
    stack_c = []
    ops = []
    pushed = 0
    needed = 1
    while len(ops) < 2 * n:
        if pushed < n and (not stack_b or stack_b[-1] > perm[pushed]) and color[pushed] == 0:
            stack_b.append(perm[pushed])
            pushed += 1
            ops.append("a")
        elif stack_b and stack_b[-1] == needed:
            stack_b.pop()
            needed += 1
            ops.append("b")
        elif pushed < n and (not stack_c or stack_c[-1] > perm[pushed]) and color[pushed] == 1:
            stack_c.append(perm[pushed])
            pushed += 1
            ops.append("c")
        elif stack_c and stack_c[-1] == needed:
            stack_c.pop()
            needed += 1
            ops.append("d")
        else:
            return None
    return tuple(ops)


def family_best(perm):
    n = len(perm)
    k = perm[-1]
    if perm == list(range(n, k, -1)) + list(range(1, k + 1)):
        return tuple(["a"] * (n - k) + ["a", "b"] * k + ["b"] * (n - k))
    k = perm[-1] - 1
    if perm == list(range(1, k + 1)) + list(range(n, k, -1)):
        return tuple(["a", "b"] * k + ["a"] * (n - k) + ["b"] * (n - k))
    return None


def answer_for(perm):
    if len(perm) <= BRUTE_LIMIT:
        return brute_best(perm)
    known = family_best(perm)
    if known is not None:
        return known
    assert len(perm) <= EXACT_LIMIT, len(perm)
    return exact_best(perm)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    at = 1
    lines = []
    for _ in range(case_count):
        n = int(tokens[at])
        perm = [int(v) for v in tokens[at + 1:at + 1 + n]]
        at += n + 1
        best = answer_for(perm)
        lines.append(" ".join(best) if best else "0")
    return "\n".join(lines) + "\n"


def case_text(perms):
    return f"{len(perms)}\n" + "".join(
        f"{len(p)}\n{' '.join(map(str, p))}\n" for p in perms)


def decreasing(n):
    return list(range(n, 0, -1))


def increasing(n):
    return list(range(1, n + 1))


def high_then_low(n, k):
    return list(range(n, k, -1)) + list(range(1, k + 1))


def low_then_high(n, k):
    return list(range(1, k + 1)) + list(range(n, k, -1))


def random_feasible(rng, n):
    stacks = [[], []]
    remaining = set(range(1, n + 1))
    needed = 1
    order = []
    while remaining or stacks[0] or stacks[1]:
        options = []
        for side in (0, 1):
            if stacks[side] and stacks[side][-1] == needed:
                options.append(("pop", side, 0))
        for value in remaining:
            for side in (0, 1):
                if not stacks[side] or stacks[side][-1] > value:
                    options.append(("push", side, value))
        move = rng.choice(options)
        if move[0] == "push":
            stacks[move[1]].append(move[2])
            remaining.discard(move[2])
            order.append(move[2])
        else:
            stacks[move[1]].pop()
            needed += 1
    return order


def random_block(rng, per_seed):
    plain = list(range(1, per_seed + 1))
    rng.shuffle(plain)
    feasible = random_feasible(rng, per_seed)
    return case_text([plain, feasible])


def exhaustive_inputs():
    perms = []
    for length in range(1, 6):
        for p in itertools.permutations(range(1, length + 1)):
            perms.append(list(p))
    return [("all_permutations_up_to_five", case_text(perms))]


def main():
    assert oracle(SAMPLE) == SAMPLE_OUT
    assert brute_best((1, 3, 4, 2)) == ("a", "b", "a", "c", "a", "b", "b", "d")
    assert brute_best((2, 3, 4, 1)) is None
    for p in ((3, 2, 1), (2, 1, 3), (1, 3, 2), (3, 1, 2)):
        assert brute_best(p) == exact_best(p), p
        assert brute_best(p) == answer_for(list(p)), p
    assert family_best(decreasing(9)) == exact_best(decreasing(9))
    assert family_best(high_then_low(9, 4)) == exact_best(high_then_low(9, 4))
    assert family_best(low_then_high(9, 4)) == exact_best(low_then_high(9, 4))

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES,
                  max_output_bytes=MAX_OUTPUT_BYTES)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single", case_text([[1]]))
    suite.add("02_tiny", "pair_up", case_text([[1, 2]]))
    suite.add("02_tiny", "pair_down", case_text([[2, 1]]))
    suite.add("02_tiny", "triple_down", case_text([[3, 2, 1]]))

    suite.add("03_boundary", "max_single_stack", case_text([decreasing(100000)]))
    suite.add("03_boundary", "n_one_repeated", case_text([[1], [1], [1]]))
    suite.add("03_boundary", "n_two_shapes", case_text([[2, 1], [1, 2]]))

    suite.add("04_structured", "increasing", case_text([increasing(30)]))
    suite.add("04_structured", "decreasing", case_text([decreasing(30)]))
    suite.add("04_structured", "mountain", case_text([increasing(15) + decreasing(15)]))
    suite.add("04_structured", "valley", case_text([decreasing(15) + increasing(15)]))
    suite.add("04_structured", "rotation", case_text([increasing(30)[10:] + increasing(30)[:10]]))
    suite.add("04_structured", "interleaved_halves",
              case_text([[v for pair in zip(increasing(15), decreasing(15)) for v in pair]]))

    rng = random.Random(20261222)
    suite.add("05_adversarial", "random_feasible_big", case_text([random_feasible(rng, 900)]))
    suite.add("05_adversarial", "split_halves", case_text([decreasing(400) + increasing(400)]))
    suite.add("05_adversarial", "high_low_half", case_text([high_then_low(900, 450)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "two_full_cases", case_text([decreasing(100000), decreasing(100000)]))

    suite.add("09_max_output", "two_full_answers",
              case_text([high_then_low(100000, 50000), high_then_low(100000, 50000)]))

    suite.add("10_format", "extra_spaces",
              "2\n 3 \n 1 2 3 \n 2\n 2 1 \n")
    suite.add("10_format", "tabs_between",
              "2\n3\n1\t2\t3\n2\n2\t1\n")
    suite.add("10_format", "carriage_returns",
              "2\r\n3\r\n1 2 3\r\n2\r\n2 1\r\n")
    suite.add("10_format", "blank_lines",
              "\n2\n\n3\n1 2 3\n\n2\n2 1\n\n")

    suite.add("11_state", "same_block_four", case_text([high_then_low(50, 20)] * 4))
    suite.add("11_state", "alternating_blocks",
              case_text([high_then_low(50, 20), low_then_high(50, 20)] * 2))
    suite.add("11_state", "repeated_down", case_text([decreasing(30)] * 6))

    suite.add("12_numeric", "max_value_first", case_text([high_then_low(100000, 99998)]))
    suite.add("12_numeric", "max_value_last", case_text([low_then_high(100000, 99998)]))

    long_cases = []
    for index in range(1000):
        long_cases.append(high_then_low(200, index % 200))
    suite.add("13_long_run", "thousand_cases", case_text(long_cases))

    suite.add("14_extreme", "combined_maxima",
              case_text([high_then_low(100000, 50000), low_then_high(100000, 50000)]))

    suite.add("15_envelope", "no_trailing_newline", "1\n3\n2 1 3", raw=True)
    suite.add("15_envelope", "crlf_only", "1\r\n3\r\n3 2 1\r\n")
    suite.add("15_envelope", "tabs_and_spaces", "1\n\t3\t\n  1   3  2 \n")
    suite.add("15_envelope", "leading_zeros", "2\n3\n001 003 002\n2\n02 01\n")
    suite.add("15_envelope", "blank_separators", "\n\n1\n\n3\n\n2 1 3\n\n")

    suite.add("17_memory", "one_full_stack", case_text([low_then_high(100000, 50000)]))

    suite.skip("16_recursion",
               "the algorithm iterates over elements and the segment tree recursion is bounded by log n depth")
    suite.skip("18_precision",
               "all arithmetic is integer indices and xor parity bits, there is no floating point")
    suite.skip("19_collision",
               "no hash container is used; the disjoint set arrays are indexed directly")
    suite.skip("20_heuristic_trap",
               "the greedy is exact because every choice is checked for extendability, it has no heuristic")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()

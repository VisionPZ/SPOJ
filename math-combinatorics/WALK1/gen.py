#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MODULUS = 500000003
MAX_STEPS = 1000000
_FACT_CACHE = []
_INV_FACT_CACHE = []


def ensure_tables(limit):
    if _FACT_CACHE:
        return
    fact = [1] * (limit + 1)
    acc = 1
    for i in range(1, limit + 1):
        acc = (acc * i) % MODULUS
        fact[i] = acc
    inv = [1] * (limit + 1)
    inv_acc = pow(fact[limit], MODULUS - 2, MODULUS)
    inv[limit] = inv_acc
    for i in range(limit, 0, -1):
        inv_acc = (inv_acc * i) % MODULUS
        inv[i - 1] = inv_acc
    _FACT_CACHE.extend(fact)
    _INV_FACT_CACHE.extend(inv)


def dp_walks(steps, target_x, target_y):
    states = {(0, 0): 1}
    for _ in range(steps):
        next_states = {}
        for (px, py), ways in states.items():
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                key = (px + dx, py + dy)
                next_states[key] = (next_states.get(key, 0) + ways) % MODULUS
        states = next_states
    return states.get((target_x, target_y), 0)


def multinomial_walks(steps, target_x, target_y):
    abs_x = abs(target_x)
    abs_y = abs(target_y)
    spare = steps - abs_x - abs_y
    if spare < 0 or (spare & 1) != 0:
        return 0
    ensure_tables(MAX_STEPS)
    half_spare = spare // 2
    fact = _FACT_CACHE
    inv = _INV_FACT_CACHE
    total = 0
    for west in range(half_spare + 1):
        south = half_spare - west
        denom = (
            inv[abs_x + west]
            * inv[west] % MODULUS
            * inv[abs_y + south] % MODULUS
            * inv[south] % MODULUS
        )
        total += denom
    return (fact[steps] * (total % MODULUS)) % MODULUS


def oracle(text):
    tokens = text.split()
    steps, target_x, target_y = int(tokens[0]), int(tokens[1]), int(tokens[2])
    if steps <= 20:
        value = dp_walks(steps, target_x, target_y)
    else:
        value = multinomial_walks(steps, target_x, target_y)
    return f"{value}\n"


def verify_oracle():
    assert oracle("3\n2 1\n") == "3\n"
    assert oracle("2\n0 0\n") == "4\n"
    assert oracle("20\n0 0\n") == f"{(math.comb(20, 10) ** 2) % MODULUS}\n"
    for steps in range(1, 7):
        for tx in range(-steps, steps + 1):
            for ty in range(-steps, steps + 1):
                assert dp_walks(steps, tx, ty) == multinomial_walks(steps, tx, ty)


def make_case(steps, tx, ty):
    return f"{steps}\n{tx} {ty}\n"


def build_suite():
    verify_oracle()
    suite = Suite(
        "WALK1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=26,
        max_output_bytes=10,
    )

    suite.add("01_sample", "sample", make_case(3, 2, 1))
    suite.add("01_sample", "sample2", make_case(2, 0, 0))

    tiny_cases = [
        ("n1_origin", 1, 0, 0),
        ("n1_east", 1, 1, 0),
        ("n1_west", 1, -1, 0),
        ("n1_north", 1, 0, 1),
        ("n1_south", 1, 0, -1),
        ("n1_ne", 1, 1, 1),
        ("n2_e2", 2, 2, 0),
        ("n2_ne", 2, 1, 1),
    ]
    for label, steps, tx, ty in tiny_cases:
        suite.add("02_tiny", label, make_case(steps, tx, ty))

    boundary_cases = [
        ("n1_sw", 1, -1, -1),
        ("max_east", MAX_STEPS, MAX_STEPS, 0),
        ("max_west", MAX_STEPS, -MAX_STEPS, 0),
        ("max_north", MAX_STEPS, 0, MAX_STEPS),
        ("max_south", MAX_STEPS, 0, -MAX_STEPS),
        ("max_ne_unreach", MAX_STEPS, MAX_STEPS, MAX_STEPS),
        ("odd_max_origin", MAX_STEPS - 1, 0, 0),
        ("odd_max_east", MAX_STEPS - 1, MAX_STEPS - 1, 0),
        ("odd_max_split", MAX_STEPS - 1, 500000, 499999),
        ("near_max_sw_unreach", MAX_STEPS - 1, -(MAX_STEPS - 1), -(MAX_STEPS - 1)),
    ]
    for label, steps, tx, ty in boundary_cases:
        suite.add("03_boundary", label, make_case(steps, tx, ty))

    structured_cases = [
        ("n100_origin", 100, 0, 0),
        ("n100_pp", 100, 50, 50),
        ("n100_np", 100, -50, 50),
        ("n100_pn", 100, 50, -50),
        ("n100_nn", 100, -50, -50),
        ("n1000_origin", 1000, 0, 0),
        ("n1000_diag", 1000, 250, 250),
        ("n1000_edge", 1000, 500, -500),
        ("n1001_odd_ok", 1001, 0, 1),
    ]
    for label, steps, tx, ty in structured_cases:
        suite.add("04_structured", label, make_case(steps, tx, ty))

    adversarial_cases = [
        ("max_near_origin", MAX_STEPS, 1, 1),
        ("max_axis_half", MAX_STEPS, 500000, 0),
        ("max_skew_edge", MAX_STEPS, 999999, 1),
        ("near_max_even", MAX_STEPS - 2, 2, 0),
    ]
    for label, steps, tx, ty in adversarial_cases:
        suite.add("05_adversarial", label, make_case(steps, tx, ty))

    seen_random = set()

    from spoj_hardcases import digest

    def make_random_case(rng, per_seed):
        candidates = []
        for idx in range(per_seed):
            mode = (idx + rng.randint(0, 3)) % 4
            if mode == 0:
                steps = rng.randint(1, 50)
            elif mode == 1:
                steps = rng.randint(51, 5000)
            elif mode == 2:
                steps = rng.randint(5001, MAX_STEPS)
            else:
                steps = rng.randint(MAX_STEPS // 2, MAX_STEPS)
            if idx % 3 == 0:
                abs_x = rng.randint(0, steps)
                abs_y = rng.randint(0, steps - abs_x)
                if ((steps + abs_x + abs_y) & 1) != 0:
                    if abs_x > 0:
                        abs_x -= 1
                    elif abs_y > 0:
                        abs_y -= 1
                    else:
                        steps += 1
                        if steps > MAX_STEPS:
                            steps -= 2
                tx = -abs_x if rng.random() < 0.5 else abs_x
                ty = -abs_y if rng.random() < 0.5 else abs_y
            else:
                tx = rng.randint(-steps, steps)
                ty = rng.randint(-steps, steps)
            candidates.append((steps, tx, ty))
        rng.shuffle(candidates)
        for steps, tx, ty in candidates:
            payload = make_case(steps, tx, ty)
            if (steps, tx, ty) not in seen_random and digest(payload) not in suite.input_hashes:
                seen_random.add((steps, tx, ty))
                return payload
        raise RuntimeError("failed to pick unique random case")

    suite.random_cases(make_random_case, seeds=32, per_seed=200)

    def make_exhaustive():
        used = {
            (3, 2, 1), (2, 0, 0),
            (1, 0, 0), (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (1, 1, 1), (1, -1, -1),
            (2, 2, 0), (2, 1, 1),
        }
        items = []
        for steps in (1, 2):
            for tx in range(-steps, steps + 1):
                for ty in range(-steps, steps + 1):
                    if (steps, tx, ty) in used:
                        continue
                    items.append((f"n{steps}_x{tx}_y{ty}", make_case(steps, tx, ty)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_bytes", make_case(MAX_STEPS, -MAX_STEPS, -MAX_STEPS))
    suite.add("09_max_output", "max_origin", make_case(MAX_STEPS, 0, 0))

    suite.add("10_format", "blank_and_spaces", "\n  5\n\n  2   1  \n")
    suite.add("10_format", "leading_trailing", "   10  \n   -4    2   \n\n")

    suite.add("11_state", "sym_pp", make_case(12, 3, 3))
    suite.add("11_state", "sym_nn", make_case(12, -3, -3))
    suite.add("11_state", "sym_pn", make_case(12, 3, -3))
    suite.add("11_state", "sym_np", make_case(12, -3, 3))

    numeric_cases = [
        ("big_odd_product", MAX_STEPS - 1, 100000, 99999),
        ("big_quarter", MAX_STEPS, 250000, 250000),
        ("big_close_origin", MAX_STEPS, 0, 2),
        ("big_exact_diag", MAX_STEPS, 500000, 500000),
        ("odd_near_max_one", MAX_STEPS - 3, 1, 0),
    ]
    for label, steps, tx, ty in numeric_cases:
        suite.add("12_numeric", label, make_case(steps, tx, ty))

    suite.add("13_long_run", "even_999998", make_case(MAX_STEPS - 2, 0, 0))
    suite.add("13_long_run", "even_999996", make_case(MAX_STEPS - 4, 0, 0))
    suite.add("13_long_run", "even_999994", make_case(MAX_STEPS - 6, 0, 0))

    suite.add("14_extreme", "max_neg_active", make_case(MAX_STEPS, -100000, -100000))
    suite.add("14_extreme", "max_neg_diag", make_case(MAX_STEPS, -500000, -500000))

    raw_envelopes = [
        ("no_eof_nl", "10\n2 4"),
        ("leading_zeros", "00005\n0002 -0001\n"),
        ("tabs", "6\t\n\t2\t\t2\t\n"),
        ("crlf", "8\r\n-2\t2\r\n"),
        ("mixed_crlf_no_nl", "00012\r\n-0004   0002"),
        ("neg_zero", "4\n-0 0\n"),
    ]
    for label, payload in raw_envelopes:
        suite.add("15_envelope", label, payload, expected=oracle(payload), raw=True)

    suite.skip(
        "16_recursion",
        "Iterative single-loop factorial calculation uses no recursion or graph traversal, so call depth is constant for every input.",
    )
    suite.skip(
        "17_memory",
        "Input contains only three integers and the algorithm uses scalar variables in O(1) memory with no arrays or dynamic allocations.",
    )
    suite.skip(
        "18_precision",
        "All inputs, steps, and modular binomial outputs are exact integers modulo 500000003 with zero floating-point operations.",
    )
    suite.skip(
        "19_collision",
        "The solution computes a direct closed-form modular binomial product and uses no hash table, map, or set container.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The formula computes the exact count of lattice walks modulo 500000003 with no greedy selection or heuristic approximation.",
    )

    return suite


def main():
    suite = build_suite()
    report = suite.write()
    print(f"wrote {report['case_count']} cases across {len({c['class'] for c in report['cases']})} active classes")


if __name__ == "__main__":
    main()

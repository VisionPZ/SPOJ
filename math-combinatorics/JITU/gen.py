#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def simulate(species, whistle_count):
    values = []
    for step in range(whistle_count + 1):
        total = 0
        for legs, count in species:
            if legs > step:
                total += count * (legs - step)
        values.append(total)
    return values


def brute_tail(kind_count, animal_count, leg_sum):
    solutions = []

    def search(prev_rem, rem_kinds, rem_animals, rem_legs, chosen):
        if len(solutions) >= 2:
            return
        if rem_kinds == 0:
            if rem_animals == 0 and rem_legs == 0:
                solutions.append(list(chosen))
            return
        if rem_animals < rem_kinds:
            return
        min_rem = prev_rem + 1
        lower_bound = min_rem * rem_animals + rem_kinds * (rem_kinds - 1) // 2
        if rem_legs < lower_bound:
            return
        max_rem = (rem_legs - rem_kinds * (rem_kinds - 1) // 2) // rem_animals
        for rem in range(min_rem, max_rem + 1):
            max_count = rem_animals - (rem_kinds - 1)
            for count in range(1, max_count + 1):
                left = rem_legs - count * rem
                if left < 0:
                    break
                chosen.append((rem, count))
                search(rem, rem_kinds - 1, rem_animals - count, left, chosen)
                chosen.pop()
                if len(solutions) >= 2:
                    return

    search(-1, kind_count, animal_count, leg_sum, [])
    return solutions


def count_divisors_up_to(value, limit):
    found = []
    divisor = 1
    while divisor * divisor <= value:
        if value % divisor == 0:
            if 1 <= divisor <= limit:
                found.append(divisor)
            other = value // divisor
            if other != divisor and 1 <= other <= limit:
                found.append(other)
        divisor += 1
    return found


def verify_species(species, whistle_count, expected_values):
    seen = set()
    for legs, count in species:
        assert legs >= 1 and count >= 1
        assert legs not in seen
        seen.add(legs)
    assert simulate(species, whistle_count) == expected_values


def solve_case(species_count, whistle_count, values):
    drops = [values[i] - values[i + 1] for i in range(whistle_count)]
    if any(value < 0 for value in values) or any(drop < 0 for drop in drops):
        return ("No Solution", [])
    fixed = []
    for i in range(whistle_count - 1):
        diff = drops[i] - drops[i + 1]
        if diff < 0:
            return ("No Solution", [])
        if diff > 0:
            fixed.append((i + 1, diff))
    rem_kinds = species_count - len(fixed)
    rem_animals = drops[-1]
    rem_legs = values[-1]
    if rem_kinds < 0:
        return ("No Solution", [])
    if rem_kinds == 0:
        if rem_animals == 0 and rem_legs == 0:
            verify_species(fixed, whistle_count, values)
            return ("Unique Solution", fixed)
        return ("No Solution", [])
    if rem_kinds <= 4 and rem_animals <= 14 and rem_legs <= 24:
        found = brute_tail(rem_kinds, rem_animals, rem_legs)
        if not found:
            return ("No Solution", [])
        if len(found) == 1:
            result = fixed + [(whistle_count + rem, cnt) for rem, cnt in found[0]]
            verify_species(result, whistle_count, values)
            return ("Unique Solution", result)
        for witness in found:
            verify_species(fixed + [(whistle_count + rem, cnt) for rem, cnt in witness], whistle_count, values)
        return ("Multiple Solutions", [])
    if rem_kinds == 1:
        if rem_animals >= 1 and rem_legs % rem_animals == 0:
            result = fixed + [(whistle_count + rem_legs // rem_animals, rem_animals)]
            verify_species(result, whistle_count, values)
            return ("Unique Solution", result)
        return ("No Solution", [])
    if rem_kinds == 2:
        if rem_animals < 2 or rem_legs < 1:
            return ("No Solution", [])
        if rem_legs > rem_animals:
            w1 = fixed + [(whistle_count, rem_animals - 1), (whistle_count + rem_legs, 1)]
            w2 = fixed + [(whistle_count + 1, rem_animals - 1), (whistle_count + rem_legs - rem_animals + 1, 1)]
            verify_species(w1, whistle_count, values)
            verify_species(w2, whistle_count, values)
            return ("Multiple Solutions", [])
        divs = count_divisors_up_to(rem_legs, rem_animals - 1)
        if len(divs) == 1:
            q2 = divs[0]
            result = fixed + [(whistle_count, rem_animals - q2), (whistle_count + rem_legs // q2, q2)]
            verify_species(result, whistle_count, values)
            return ("Unique Solution", result)
        w1 = fixed + [(whistle_count, rem_animals - divs[0]), (whistle_count + rem_legs // divs[0], divs[0])]
        w2 = fixed + [(whistle_count, rem_animals - divs[1]), (whistle_count + rem_legs // divs[1], divs[1])]
        verify_species(w1, whistle_count, values)
        verify_species(w2, whistle_count, values)
        return ("Multiple Solutions", [])
    min_legs = rem_kinds * (rem_kinds - 1) // 2
    if rem_animals < rem_kinds or rem_legs < min_legs:
        return ("No Solution", [])
    if rem_legs == min_legs:
        tail = [(whistle_count, rem_animals - rem_kinds + 1)]
        tail.extend((whistle_count + offset, 1) for offset in range(1, rem_kinds))
        result = fixed + tail
        verify_species(result, whistle_count, values)
        return ("Unique Solution", result)
    delta = rem_legs - min_legs
    if delta == 1 and rem_animals == rem_kinds:
        tail = [(whistle_count + offset, 1) for offset in range(rem_kinds - 1)]
        tail.append((whistle_count + rem_kinds, 1))
        result = fixed + tail
        verify_species(result, whistle_count, values)
        return ("Unique Solution", result)
    if delta == 1:
        w1 = fixed + [(whistle_count, rem_animals - rem_kinds + 1)] + [(whistle_count + offset, 1) for offset in range(1, rem_kinds - 1)] + [(whistle_count + rem_kinds, 1)]
        w2 = fixed + [(whistle_count, rem_animals - rem_kinds), (whistle_count + 1, 2)] + [(whistle_count + offset, 1) for offset in range(2, rem_kinds)]
        verify_species(w1, whistle_count, values)
        verify_species(w2, whistle_count, values)
        return ("Multiple Solutions", [])
    w1 = fixed + [(whistle_count, rem_animals - rem_kinds + 1)] + [(whistle_count + offset, 1) for offset in range(1, rem_kinds - 1)] + [(whistle_count + rem_kinds - 1 + delta, 1)]
    w2 = fixed + [(whistle_count, rem_animals - rem_kinds + 1)] + [(whistle_count + offset, 1) for offset in range(1, rem_kinds - 2)] + [(whistle_count + rem_kinds - 1, 1), (whistle_count + rem_kinds - 2 + delta, 1)]
    verify_species(w1, whistle_count, values)
    verify_species(w2, whistle_count, values)
    return ("Multiple Solutions", [])


def oracle(text):
    tokens = text.split()
    pos = 0
    total_cases = int(tokens[pos])
    pos += 1
    lines = []
    for case_idx in range(1, total_cases + 1):
        species_count = int(tokens[pos])
        whistle_count = int(tokens[pos + 1])
        pos += 2
        values = [int(tokens[pos + i]) for i in range(whistle_count + 1)]
        pos += whistle_count + 1
        verdict, species = solve_case(species_count, whistle_count, values)
        lines.append(f"Case #{case_idx}:")
        lines.append(verdict)
        if verdict == "Unique Solution":
            for legs, count in species:
                lines.append(f"{legs} {count}")
    return "\n".join(lines) + "\n"


def format_cases(cases):
    out = [str(len(cases))]
    for species_count, whistle_count, values in cases:
        out.append(f"{species_count} {whistle_count}")
        out.append(" ".join(str(value) for value in values))
    return "\n".join(out) + "\n"


def make_tail_case(fixed, rem_kinds, rem_animals, rem_legs, whistle_count):
    species_count = len(fixed) + rem_kinds
    drops = [0] * whistle_count
    drops[whistle_count - 1] = rem_animals
    fixed_map = dict(fixed)
    for step in range(whistle_count - 2, -1, -1):
        drops[step] = drops[step + 1] + fixed_map.get(step + 1, 0)
    values = [0] * (whistle_count + 1)
    values[whistle_count] = rem_legs
    for step in range(whistle_count - 1, -1, -1):
        values[step] = values[step + 1] + drops[step]
    assert values[0] <= 10000
    return (species_count, whistle_count, values)


def max_output_case(whistle_count=140):
    species = [(legs, 10 if legs <= 4 else 1) for legs in range(1, 141)]
    values = simulate(species, whistle_count)
    assert values[0] == 9960
    return (140, whistle_count, values)


def make_random_block(rng, per_seed):
    cases = []
    target = min(per_seed, 100)
    for idx in range(target):
        mode = idx % 5
        if mode == 0:
            whistle_count = rng.randint(1, 20)
            species = []
            budget = rng.randint(20, 10000)
            legs = rng.randint(1, 4)
            while len(species) < rng.randint(1, 10) and budget >= legs:
                max_cnt = min(50, budget // legs)
                cnt = rng.randint(1, max_cnt)
                species.append((legs, cnt))
                budget -= legs * cnt
                legs += rng.randint(1, 5)
            values = simulate(species, whistle_count)
            cases.append((len(species), whistle_count, values))
        elif mode == 1:
            whistle_count = rng.randint(1, 12)
            fixed = []
            budget = 4000
            for leg in range(1, whistle_count):
                if rng.random() < 0.45:
                    cnt = rng.randint(1, 20)
                    if cnt * leg <= budget:
                        fixed.append((leg, cnt))
                        budget -= cnt * leg
            rem_kinds = rng.randint(0, 5)
            if rem_kinds == 0:
                rem_animals, rem_legs = 0, 0
            elif rem_kinds == 1:
                rem_animals = rng.randint(1, 40)
                rem_legs = rem_animals * rng.randint(0, 10)
            elif rem_kinds == 2:
                choice = rng.randint(0, 3)
                if choice == 0:
                    rem_animals = rng.randint(2, 40)
                    rem_legs = 1
                elif choice == 1:
                    rem_animals = rng.choice([2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 97, 101, 499, 997])
                    rem_legs = rem_animals
                else:
                    rem_animals = rng.randint(2, 40)
                    rem_legs = rng.randint(1, 60)
            else:
                min_legs = rem_kinds * (rem_kinds - 1) // 2
                rem_animals = rem_kinds + rng.randint(0, 5)
                rem_legs = min_legs + rng.randint(0, 4)
            species_count = len(fixed) + rem_kinds
            case = None
            try:
                drops = [0] * whistle_count
                drops[whistle_count - 1] = rem_animals
                fixed_map = dict(fixed)
                for step in range(whistle_count - 2, -1, -1):
                    drops[step] = drops[step + 1] + fixed_map.get(step + 1, 0)
                values = [0] * (whistle_count + 1)
                values[whistle_count] = rem_legs
                for step in range(whistle_count - 1, -1, -1):
                    values[step] = values[step + 1] + drops[step]
                if values[0] <= 10000 and species_count >= 1:
                    case = (species_count, whistle_count, values)
            except Exception:
                case = None
            if case is None:
                cases.append((1, 1, [2, 0]))
            else:
                cases.append(case)
        elif mode == 2:
            whistle_count = rng.randint(1, 15)
            species_count = rng.randint(1, 12)
            values = [rng.randint(0, 10000) for _ in range(whistle_count + 1)]
            cases.append((species_count, whistle_count, values))
        elif mode == 3:
            whistle_count = rng.randint(1, 15)
            fixed = []
            max_leg = min(whistle_count, 10)
            for leg in range(1, max_leg):
                if rng.random() < 0.5:
                    fixed.append((leg, rng.randint(1, 8)))
            species = list(fixed) + [(whistle_count + rng.randint(0, 6), rng.randint(1, 5))]
            values = simulate(species, whistle_count)
            if rng.random() < 0.5:
                pos = rng.randint(0, whistle_count)
                values[pos] = max(0, min(10000, values[pos] + rng.choice([-2, -1, 1, 2])))
            species_count = max(1, len(species) + rng.choice([-1, 0, 1]))
            cases.append((species_count, whistle_count, values))
        else:
            whistle_count = rng.randint(1, 10)
            rem_kinds = rng.randint(0, 4)
            rem_animals = rng.randint(0, 8)
            rem_legs = rng.randint(0, 14)
            cases.append(make_tail_case([], rem_kinds, rem_animals, rem_legs, whistle_count))
    return format_cases(cases)


def main():
    assert solve_case(2, 3, [14, 9, 6, 3]) == ("Unique Solution", [(1, 2), (4, 3)])
    assert solve_case(2, 2, [8, 5, 3]) == ("No Solution", [])
    assert solve_case(3, 2, [20, 13, 8]) == ("Multiple Solutions", [])
    assert solve_case(2, 1, [10, 5]) == ("Unique Solution", [(1, 4), (6, 1)])

    sample_text = "3\n2 3\n14 9 6 3\n2 2\n8 5 3\n3 2\n20 13 8\n"
    max_in_bytes = len("100\n") + 100 * (len("1000 1000\n") + 1001 * 5 + 1000 + 1)
    max_out_bytes = len(oracle(format_cases([max_output_case(140) for _ in range(100)]).rstrip("\n") + "\n").encode("utf-8"))

    suite = Suite(
        "JITU",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    suite.sample(sample_text)

    suite.add("02_tiny", "min_all", format_cases([
        (1, 1, [0, 0]),
        (1, 1, [1, 0]),
        (1, 1, [2, 0]),
        (1, 1, [2, 1]),
        (1, 1, [3, 1]),
        (1, 1, [3, 2]),
        (1, 1, [4, 2]),
        (1, 1, [5, 2]),
        (2, 1, [3, 1]),
        (2, 1, [4, 2]),
        (2, 1, [6, 3]),
        (2, 1, [8, 4]),
        (1, 2, [1, 0, 0]),
        (1, 2, [2, 1, 0]),
        (1, 2, [3, 2, 1]),
        (1, 2, [0, 0, 0]),
        (2, 2, [3, 1, 0]),
        (2, 2, [4, 1, 0]),
    ]))
    suite.add("02_tiny", "single_and_zero_tail", format_cases([
        (1, 1, [6, 3]),
        (1, 1, [7, 3]),
        (1, 1, [10, 5]),
        (2, 2, [2, 0, 0]),
        (2, 2, [5, 2, 0]),
        (2, 3, [5, 2, 0, 0]),
        (3, 3, [6, 3, 1, 0]),
        (3, 2, [6, 3, 1]),
        (3, 1, [6, 3]),
    ]))

    boundary = [
        make_tail_case([], 0, 0, 0, 1),
        make_tail_case([], 0, 1, 0, 1),
        make_tail_case([], 0, 0, 1, 1),
        make_tail_case([(1, 1)], 0, 0, 0, 2),
        make_tail_case([(1, 1)], 0, 1, 0, 2),
        make_tail_case([(1, 1)], 0, 0, 1, 2),
        make_tail_case([], 1, 0, 0, 1),
        make_tail_case([], 1, 1, 0, 1),
        make_tail_case([], 1, 1, 1, 1),
        make_tail_case([], 1, 2, 1, 1),
        make_tail_case([], 1, 2, 2, 1),
        make_tail_case([], 1, 3, 9, 1),
        make_tail_case([], 1, 3, 10, 1),
        make_tail_case([], 2, 1, 1, 1),
        make_tail_case([], 2, 2, 0, 1),
        make_tail_case([], 2, 2, 1, 1),
        make_tail_case([], 2, 2, 2, 1),
        make_tail_case([], 2, 2, 3, 1),
        make_tail_case([], 2, 3, 1, 1),
        make_tail_case([], 2, 3, 2, 1),
        make_tail_case([], 2, 3, 3, 1),
        make_tail_case([], 2, 3, 4, 1),
        make_tail_case([], 2, 4, 4, 1),
        make_tail_case([], 2, 5, 5, 1),
        make_tail_case([], 2, 6, 6, 1),
        make_tail_case([], 2, 7, 7, 1),
        make_tail_case([], 2, 9, 9, 1),
        make_tail_case([], 2, 25, 25, 1),
        make_tail_case([], 2, 49, 49, 1),
        make_tail_case([], 3, 2, 3, 1),
        make_tail_case([], 3, 3, 2, 1),
        make_tail_case([], 3, 3, 3, 1),
        make_tail_case([], 3, 3, 4, 1),
        make_tail_case([], 3, 3, 5, 1),
        make_tail_case([], 3, 4, 3, 1),
        make_tail_case([], 3, 4, 4, 1),
        make_tail_case([], 3, 4, 5, 1),
        make_tail_case([], 4, 3, 6, 1),
        make_tail_case([], 4, 4, 5, 1),
        make_tail_case([], 4, 4, 6, 1),
        make_tail_case([], 4, 4, 7, 1),
        make_tail_case([], 4, 4, 8, 1),
        make_tail_case([], 4, 5, 6, 1),
        make_tail_case([], 4, 5, 7, 1),
        make_tail_case([], 4, 5, 8, 1),
        (1, 3, simulate([(1, 1), (2, 1)], 3)),
        (1, 1000, [0] * 1001),
        (1000, 1, [10000, 0]),
        (1, 1, [10000, 0]),
        (1, 1, [10000, 10000]),
    ]
    suite.add("03_boundary", "all_branches", format_cases(boundary))
    suite.add("03_boundary", "whistle_vs_max_leg", format_cases([
        (3, 4, simulate([(2, 3), (4, 2), (5, 1)], 4)),
        (3, 5, simulate([(2, 3), (4, 2), (5, 1)], 5)),
        (3, 6, simulate([(2, 3), (4, 2), (5, 1)], 6)),
        (3, 3, simulate([(2, 3), (4, 2), (5, 1)], 3)),
        (3, 2, simulate([(2, 3), (4, 2), (5, 1)], 2)),
        (2, 1, simulate([(1, 1), (9999, 1)], 1)),
        (2, 2, simulate([(1, 1), (9999, 1)], 2)),
        (1, 1000, simulate([(1001, 1)], 1000)),
        (1, 1000, simulate([(1000, 1)], 1000)),
        (1, 1000, simulate([(999, 1)], 1000)),
    ]))

    structured = [
        (1, 10, [100] * 11),
        (1, 10, list(range(10, -1, -1))),
        (1, 10, list(range(0, 11))),
        (2, 10, simulate([(1, 100), (10, 100)], 10)),
        (2, 10, simulate([(1, 100), (11, 100)], 10)),
        (2, 10, simulate([(1, 100), (12, 100)], 10)),
        (10, 10, simulate([(i, 1) for i in range(1, 11)], 10)),
        (10, 11, simulate([(i, 1) for i in range(1, 11)], 11)),
        (10, 9, simulate([(i, 1) for i in range(1, 11)], 9)),
        (10, 8, simulate([(i, 1) for i in range(1, 11)], 8)),
        (1, 5, [15, 10, 6, 3, 1, 0]),
        (1, 5, [15, 14, 12, 9, 5, 0]),
        (5, 5, [15, 10, 6, 3, 1, 0]),
        (5, 6, [15, 10, 6, 3, 1, 0, 0]),
        (4, 5, [15, 10, 6, 3, 1, 0]),
        (6, 5, [15, 10, 6, 3, 1, 0]),
        (1, 5, simulate([(5, 1000)], 5)),
        (1, 4, simulate([(5, 1000)], 4)),
        (1, 3, simulate([(5, 1000)], 3)),
        (2, 2, [10, 7, 3]),
        (2, 3, [10, 7, 5, 1]),
    ]
    suite.add("04_structured", "shapes", format_cases(structured))
    alt_cases = [
        (10, 12, simulate([(i * 2, 1 + (i % 3)) for i in range(1, 11)], 12)),
        (10, 18, simulate([(i * 2, 1 + (i % 3)) for i in range(1, 11)], 18)),
        (10, 20, simulate([(i * 2, 1 + (i % 3)) for i in range(1, 11)], 20)),
        (10, 21, simulate([(i * 2, 1 + (i % 3)) for i in range(1, 11)], 21)),
        (12, 12, simulate([(i, 10 if i % 2 == 0 else 1) for i in range(1, 13)], 12)),
        (12, 10, simulate([(i, 10 if i % 2 == 0 else 1) for i in range(1, 13)], 10)),
        (12, 9, simulate([(i, 10 if i % 2 == 0 else 1) for i in range(1, 13)], 9)),
    ]
    suite.add("04_structured", "alternating_gaps", format_cases(alt_cases))

    primes_up_to_5000 = [2, 3, 5, 7, 11, 13, 29, 31, 97, 101, 251, 997, 1999, 3989, 4993, 4999]
    composites_up_to_5000 = [4, 6, 8, 9, 15, 25, 49, 121, 169, 289, 841, 961, 1369, 1681, 2209, 3481, 4489, 4995, 5000]
    adversarial = []
    for prime in primes_up_to_5000:
        adversarial.append(make_tail_case([], 2, prime, prime, 1))
    for comp in composites_up_to_5000:
        adversarial.append(make_tail_case([], 2, comp, comp, 1))
    adversarial.append(make_tail_case([(1, 1), (2, 1)], 2, 2209, 2209, 3))
    adversarial.append(make_tail_case([(1, 1), (2, 1)], 2, 2477, 2477, 3))
    bad_first = [100, 90, 80, 70, 60, 61]
    adversarial.append((1, 5, bad_first))
    bad_second = [100, 90, 80, 70, 59, 48]
    adversarial.append((1, 5, bad_second))
    adversarial.append((1, 5, [10, 11, 9, 7, 5, 3]))
    adversarial.append((2, 1000, simulate([(999, 2), (1000, 3)], 1000)))
    adversarial.append((2, 999, simulate([(999, 2), (1000, 3)], 999)))
    adversarial.append((2, 998, simulate([(999, 2), (1000, 3)], 998)))
    suite.add("05_adversarial", "primes_and_traps", format_cases(adversarial))
    carmichael = [561, 1105, 1729, 2465, 2821, 341, 645, 1387, 1905, 2047, 2701, 3277, 4033, 4369, 4681]
    suite.add("05_adversarial", "carmichael_and_pseudoprimes", format_cases([
        make_tail_case([], 2, value, value, 1) for value in carmichael
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=100)

    exhaustive_batches = []
    cur = []
    for rem_kinds in range(0, 5):
        for rem_animals in range(0, 9):
            for rem_legs in range(0, 11):
                cur.append(make_tail_case([], rem_kinds, rem_animals, rem_legs, 1))
                if len(cur) == 100:
                    exhaustive_batches.append(cur)
                    cur = []
    if cur:
        exhaustive_batches.append(cur)
    for idx, batch in enumerate(exhaustive_batches):
        suite.add("07_exhaustive", f"tail_{idx:02d}", format_cases(batch))

    max_in_cases = [(1000, 1000, [10000] * 1001) for _ in range(100)]
    suite.add("08_max_input", "all_10000", format_cases(max_in_cases))

    dec_in = [10000 - i for i in range(1001)]
    suite.add("08_max_input", "decreasing_1000", format_cases([(1000, 1000, dec_in) for _ in range(100)]))

    max_out_cases = [max_output_case(140) for _ in range(100)]
    suite.add("09_max_output", "unique_140", format_cases(max_out_cases))

    format_raw = (
        "\n  3 \t \r\n"
        "  2   3  \r\n"
        "\t14   9\t6   3 \r\n"
        "\r\n"
        "  2  2\r\n"
        "8  5  3\r\n"
        "   3\t2\r\n"
        "20 13 8   \r\n"
    )
    suite.add("10_format", "spaces_crlf_tabs", format_raw, raw=True, expected=oracle(format_raw))
    format_zeros = "\n\n003\n\n0002 0003\n00014  0009  0006  0003\n\n0002 0002\n0008 0005 0003\n\n0003 0002\n0020 0013 0008\n\n"
    suite.add("10_format", "leading_zeros_blanks", format_zeros, raw=True, expected=oracle(format_zeros))

    state_cases = []
    big_species = [(legs, 10 if legs <= 4 else 1) for legs in range(1, 141)]
    big_vals = simulate(big_species, 140)
    for idx in range(25):
        state_cases.append((140, 140, big_vals))
        state_cases.append((1, 2, [5, 10, 0]))
        state_cases.append((3, 2, [20, 13, 8]))
        state_cases.append(make_tail_case([(1, 2)], 2, 7, 7, 2))
    suite.add("11_state", "mixed_reset", format_cases(state_cases))
    rev_state = []
    for idx in range(20):
        rev_state.append(make_tail_case([(1, 1)], 2, 11, 11, 2))
        rev_state.append((1, 2, [5, 2, 4]))
        rev_state.append((140, 140, big_vals))
        rev_state.append((2, 1, [4, 1]))
        rev_state.append((1, 1, [0, 0]))
    suite.add("11_state", "reverse_reset", format_cases(rev_state))

    numeric_cases = [
        (1, 1, [10000, 0]),
        (1, 1, [10000, 10000]),
        (1, 1, [0, 0]),
        (1, 2, [10000, 5000, 0]),
        (1, 2, [10000, 4999, 0]),
        (1, 1000, simulate([(10000, 1)], 1000)),
        (1, 1000, simulate([(1000, 10)], 1000)),
        make_tail_case([], 2, 4999, 4999, 1),
        make_tail_case([], 2, 4489, 4489, 1),
        make_tail_case([], 2, 4999, 4998, 1),
        make_tail_case([], 2, 4999, 5000, 1),
        make_tail_case([], 2, 5000, 5000, 1),
        make_tail_case([], 2, 5000, 1, 1),
        make_tail_case([], 140, 140, 9730, 1),
        make_tail_case([], 140, 140, 9731, 1),
        make_tail_case([], 140, 140, 9732, 1),
        make_tail_case([], 140, 141, 9730, 1),
        make_tail_case([], 140, 141, 9731, 1),
        make_tail_case([], 1, 9999, 0, 1),
        make_tail_case([], 1, 10000, 0, 1),
        make_tail_case([], 1, 3333, 3333, 1),
        make_tail_case([], 1, 3333, 3334, 1),
    ]
    suite.add("12_numeric", "limits_and_squares", format_cases(numeric_cases))
    m_edges = []
    for rem_kinds in range(5, 13):
        min_legs = rem_kinds * (rem_kinds - 1) // 2
        for extra_animals in (0, 1):
            for delta in (-1, 0, 1, 2):
                m_edges.append(make_tail_case([], rem_kinds, rem_kinds + extra_animals, min_legs + delta, 1))
    suite.add("12_numeric", "tail_m5_to_m12", format_cases(m_edges))

    long_run_cases = [max_output_case(1000) for _ in range(100)]
    suite.add("13_long_run", "max_k_and_output", format_cases(long_run_cases))

    long_prime_cases = [make_tail_case([], 2, 7, 7, 1000) for _ in range(100)]
    suite.add("13_long_run", "prime_max_k", format_cases(long_prime_cases))

    extreme_cases = []
    for idx in range(100):
        if idx % 2 == 0:
            extreme_cases.append(max_output_case(1000))
        else:
            species = [(legs, 20 if legs == 4 else (10 if legs <= 3 else 1)) for legs in range(1, 141)]
            values = simulate(species, 1000)
            assert values[0] == 10000
            extreme_cases.append((140, 1000, values))
    suite.add("14_extreme", "max_t_k_a0_out", format_cases(extreme_cases))

    env_no_nl = "2\n2 3\n14 9 6 3\n1 1\n0005 0002"
    suite.add("15_envelope", "no_newline_leading_zeros", env_no_nl, raw=True, expected=oracle(env_no_nl))

    env_crlf = "0002\r\n\r\n0002\t0003\r\n00014 0009 0006 0003   \r\n  \r\n0003 0002\r\n20\t13\t8"
    suite.add("15_envelope", "crlf_tabs_blank_eof", env_crlf, raw=True, expected=oracle(env_crlf))

    mem_cases = [(1000, 1000, [10000 - (i % 2) for i in range(1001)]) for _ in range(100)]
    suite.add("17_memory", "max_buffer_and_kinds", format_cases(mem_cases))

    trap_cases = [
        make_tail_case([], 2, 3, 3, 1),
        make_tail_case([], 2, 4, 4, 1),
        make_tail_case([], 2, 5, 2, 1),
        make_tail_case([], 2, 5, 5, 1),
        make_tail_case([], 2, 9, 9, 1),
        make_tail_case([], 2, 49, 49, 1),
        make_tail_case([], 2, 121, 121, 1),
        make_tail_case([], 2, 1, 1, 1),
        make_tail_case([], 2, 2, 2, 1),
        make_tail_case([], 2, 2, 3, 1),
        make_tail_case([], 3, 3, 4, 1),
        make_tail_case([], 3, 4, 4, 1),
        make_tail_case([], 3, 3, 5, 1),
        make_tail_case([], 3, 4, 5, 1),
        make_tail_case([], 1, 5, 0, 1),
        make_tail_case([], 1, 5, 0, 3),
        make_tail_case([(1, 1), (2, 1), (3, 1)], -1, 0, 0, 4),
        make_tail_case([(1, 2), (3, 1)], 1, 4, 0, 5),
        make_tail_case([(1, 2), (3, 1)], 1, 4, 3, 5),
        make_tail_case([(1, 2), (3, 1)], 1, 4, 4, 5),
    ]
    suite.add("20_heuristic_trap", "uniqueness_edge_cases", format_cases(trap_cases))
    trap_extra = [
        make_tail_case([], 4, 4, 6, 1),
        make_tail_case([], 4, 4, 7, 1),
        make_tail_case([], 4, 4, 8, 1),
        make_tail_case([], 4, 5, 6, 1),
        make_tail_case([], 4, 5, 7, 1),
        make_tail_case([], 4, 5, 8, 1),
        make_tail_case([], 2, 561, 561, 1),
        make_tail_case([], 2, 1729, 1729, 1),
        make_tail_case([], 2, 2821, 2821, 1),
        make_tail_case([], 2, 4999, 4999, 1),
    ]
    suite.add("20_heuristic_trap", "m4_and_carmichael", format_cases(trap_extra))

    suite.skip(
        "16_recursion",
        "The algorithm is purely iterative over K whistles with zero recursion, and the statement has no tree or graph structure.",
    )
    suite.skip(
        "18_precision",
        "All inputs, differences, leg counts, and animal quantities are exact integers with no floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "The solution stores data only in flat sequential arrays indexed by whistle step with no hash table or key lookup container.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, {report['unique_inputs']} unique, "
        f"seeds={report['random_seed_count']}, max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    main()

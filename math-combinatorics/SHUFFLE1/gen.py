#!/usr/bin/env python3
import math
import random
import sys
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "SHUFFLE1"
MAX_CARDS = 520
MAX_INPUT_TARGET = 100000
MAX_OUTPUT_TARGET = 100000
BRUTE_ORDER_CAP = 200000
SAMPLE = """4
2 3 4 1
3 4 1 2
4
2 3 4 1
1 3 2 4
10
2 1 3 5 6 7 8 9 10 4
1 2 3 9 10 4 5 6 7 8
0
"""


def order_of(perm):
    n = len(perm) - 1
    seen = [False] * (n + 1)
    order = 1
    for start in range(1, n + 1):
        if not seen[start]:
            length = 0
            node = start
            while not seen[node]:
                seen[node] = True
                node = perm[node]
                length += 1
            order = math.lcm(order, length)
    return order


def brute_answer(perm, target):
    n = len(perm) - 1
    total = order_of(perm)
    if total > BRUTE_ORDER_CAP:
        raise ValueError("permutation order too large for brute force")
    current = list(range(n + 1))
    for step in range(total):
        if current == target:
            return step
        following = [0] * (n + 1)
        for card in range(1, n + 1):
            following[card] = current[perm[card]]
        current = following
    return -1


def exact_answer(perm, target):
    n = len(perm) - 1
    seen = [False] * (n + 1)
    residue = 0
    modulus = 1
    for start in range(1, n + 1):
        if seen[start]:
            continue
        nodes = []
        node = start
        while not seen[node]:
            seen[node] = True
            nodes.append(node)
            node = perm[node]
        length = len(nodes)
        position = {value: offset for offset, value in enumerate(nodes)}
        if target[nodes[0]] not in position:
            return -1
        rotation = position[target[nodes[0]]]
        for offset in range(length):
            if target[nodes[offset]] != nodes[(offset + rotation) % length]:
                return -1
        common = math.gcd(modulus, length)
        if (rotation - residue) % common != 0:
            return -1
        reduced_length = length // common
        if reduced_length != 1:
            reduced_modulus = modulus // common
            inverse = pow(reduced_modulus % reduced_length, -1, reduced_length)
            step = ((rotation - residue) // common * inverse) % reduced_length
            residue = residue + modulus * step
        modulus = modulus * reduced_length
    return residue


def solve(perm, target):
    if order_of(perm) <= BRUTE_ORDER_CAP:
        return brute_answer(perm, target)
    return exact_answer(perm, target)


def oracle(text):
    tokens = text.split()
    cursor = 0
    answers = []
    while cursor < len(tokens):
        card_count = int(tokens[cursor])
        cursor += 1
        if card_count == 0:
            break
        perm = [0] + [int(tokens[cursor + index]) for index in range(card_count)]
        cursor += card_count
        target = [0] + [int(tokens[cursor + index]) for index in range(card_count)]
        cursor += card_count
        answers.append(str(solve(perm, target)))
    return "\n".join(answers) + ("\n" if answers else "")


def render_case(perm, target):
    n = len(perm) - 1
    return (str(n) + "\n" + " ".join(map(str, perm[1:])) + "\n"
            + " ".join(map(str, target[1:])) + "\n")


def case_text(pairs):
    return "".join(render_case(perm, target) for perm, target in pairs) + "0\n"


def cycle_perm(lengths):
    total = sum(lengths)
    perm = list(range(total + 1))
    start = 1
    for length in lengths:
        nodes = list(range(start, start + length))
        for offset in range(length):
            perm[nodes[offset]] = nodes[(offset + 1) % length]
        start += length
    return perm


def power_fast(perm, exponent):
    n = len(perm) - 1
    target = [0] * (n + 1)
    seen = [False] * (n + 1)
    for start in range(1, n + 1):
        if seen[start]:
            continue
        nodes = []
        node = start
        while not seen[node]:
            seen[node] = True
            nodes.append(node)
            node = perm[node]
        length = len(nodes)
        for offset in range(length):
            target[nodes[offset]] = nodes[(offset + exponent) % length]
    return target


def random_perm(rng, n):
    values = list(range(1, n + 1))
    rng.shuffle(values)
    return [0] + values


def random_block(rng, per_seed):
    pairs = []
    for _ in range(per_seed):
        n = rng.randint(1, 10)
        perm = random_perm(rng, n)
        order = order_of(perm)
        roll = rng.random()
        if roll < 0.55:
            target = power_fast(perm, rng.randrange(order))
        elif roll < 0.75:
            target = random_perm(rng, n)
        else:
            target = power_fast(perm, rng.randrange(order))
            if n >= 2:
                left = rng.randint(1, n)
                right = rng.randint(1, n)
                while right == left:
                    right = rng.randint(1, n)
                target[left], target[right] = target[right], target[left]
        pairs.append((perm, target))
    return case_text(pairs)


def exhaustive_inputs():
    for n in range(1, 5):
        pairs = []
        for perm_values in permutations(range(1, n + 1)):
            perm = [0] + list(perm_values)
            for target_values in permutations(range(1, n + 1)):
                pairs.append((perm, [0] + list(target_values)))
        yield f"all_pairs_n{n}", case_text(pairs)


def envelope_variants(perm, target):
    base = render_case(perm, target) * 2 + "0\n"
    return {
        "no_trailing_newline": base[:-1],
        "leading_zeros": ("000" + str(len(perm) - 1) + "\n"
                          + " ".join("00" + str(value) for value in perm[1:]) + "\n"
                          + " ".join("000" + str(value) for value in target[1:]) + "\n0\n"),
        "tabs": base.replace(" ", "\t"),
        "carriage_returns": base.replace("\n", "\r\n"),
        "trailing_spaces": base.replace("\n", " \n"),
        "blank_lines": "\n" + base.replace("\n", "\n\n"),
    }


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_TARGET,
                  max_output_bytes=MAX_OUTPUT_TARGET)

    assert oracle(SAMPLE) == "2\n-1\n12\n"
    assert oracle("1\n1\n1\n0\n") == "0\n"
    assert oracle("2\n2 1\n2 1\n0\n") == "1\n"
    assert oracle("0\n") == ""

    suite.sample(SAMPLE)

    suite.add("02_tiny", "terminator_only", "0\n")
    suite.add("02_tiny", "single_card_twice", "1\n1\n1\n1\n1\n1\n0\n")
    suite.add("02_tiny", "swap_pair", "2\n2 1\n2 1\n0\n")
    suite.add("02_tiny", "identity_pair", "2\n1 2\n1 2\n0\n")
    suite.add("02_tiny", "three_cycle", "3\n2 3 1\n3 1 2\n0\n")

    suite.add("03_boundary", "max_cards_one_cycle_last_power",
              case_text([(cycle_perm([MAX_CARDS]),
                          power_fast(cycle_perm([MAX_CARDS]), MAX_CARDS - 1))]))
    suite.add("03_boundary", "max_cards_identity",
              case_text([(cycle_perm([MAX_CARDS]), list(range(MAX_CARDS + 1)))]))
    suite.add("03_boundary", "pair_zero_power",
              case_text([([0, 2, 1], [0, 1, 2])]))

    structured = [
        ("identity_block", [(list(range(33)), list(range(33)))]),
        ("all_two_cycles", [(cycle_perm([2] * 16), power_fast(cycle_perm([2] * 16), 1))]),
        ("one_long_cycle", [(cycle_perm([64]), power_fast(cycle_perm([64]), 37))]),
        ("many_equal_cycles", [(cycle_perm([7] * 20), power_fast(cycle_perm([7] * 20), 5))]),
        ("mixed_cycle_lengths", [(cycle_perm([2, 3, 4, 5, 6, 7, 8, 9, 10]),
                                  power_fast(cycle_perm([2, 3, 4, 5, 6, 7, 8, 9, 10]), 1001))]),
    ]
    for label, pairs in structured:
        suite.add("04_structured", label, case_text(pairs))

    big_cycle = cycle_perm([MAX_CARDS])
    inconsistent = [0, 1, 2, 4, 3]
    suite.add("05_adversarial", "max_single_cycle_half_power",
              case_text([(big_cycle, power_fast(big_cycle, MAX_CARDS // 2))]))
    suite.add("05_adversarial", "inconsistent_two_cycles",
              case_text([([0, 2, 1, 4, 3], inconsistent)]))
    swap_cycles = cycle_perm([5] * 104)
    swapped_target = power_fast(swap_cycles, 2)
    swapped_target[1], swapped_target[2] = swapped_target[2], swapped_target[1]
    suite.add("05_adversarial", "nearly_a_power",
              case_text([(swap_cycles, swapped_target)]))
    suite.add("05_adversarial", "max_cards_two_cycles",
              case_text([(cycle_perm([2] * 260), power_fast(cycle_perm([2] * 260), 1))]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    big_input_pairs = []
    for copy in range(24):
        perm = cycle_perm([5] * 104)
        big_input_pairs.append((perm, power_fast(perm, copy % 5)))
    suite.add("08_max_input", "twenty_four_full_decks", case_text(big_input_pairs))

    small_perm = [0, 2, 1]
    small_target = [0, 2, 1]
    suite.add("09_max_output", "fifty_thousand_answers",
              case_text([(small_perm, small_target)] * 50000))

    suite.add("10_format", "extra_spaces",
              " 4 \n 2  3  4  1 \n 3 4 1 2 \n 0 \n")
    suite.add("10_format", "tabs",
              "4\n2\t3\t4\t1\n3\t4\t1\t2\n0\n")
    suite.add("10_format", "carriage_returns",
              "4\r\n2 3 4 1\r\n3 4 1 2\r\n0\r\n")
    suite.add("10_format", "blank_lines",
              "\n4\n\n2 3 4 1\n\n3 4 1 2\n\n0\n\n")

    repeated = case_text([(cycle_perm([3, 4]), power_fast(cycle_perm([3, 4]), 5))])
    suite.add("11_state", "same_block_thrice", repeated * 3)
    block_left = case_text([(cycle_perm([2]), power_fast(cycle_perm([2]), 1))])
    block_right = case_text([(cycle_perm([5]), power_fast(cycle_perm([5]), 3))])
    suite.add("11_state", "alternating_blocks", block_left + block_right + block_left + block_right)
    suite.add("11_state", "many_repeats", block_left * 50)

    prime_lengths = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    prime_perm = cycle_perm(prime_lengths)
    suite.add("12_numeric", "huge_order_zero_answer",
              case_text([(prime_perm, list(range(len(prime_perm))))]))
    suite.add("12_numeric", "huge_order_near_int_max",
              case_text([(prime_perm, power_fast(prime_perm, 2147483646))]))
    suite.add("12_numeric", "huge_order_exact_int_max",
              case_text([(prime_perm, power_fast(prime_perm, 2147483647))]))
    medium_perm = cycle_perm([2, 3, 5, 7, 11, 13, 17, 19, 23])
    suite.add("12_numeric", "medium_order_top_answer",
              case_text([(medium_perm, power_fast(medium_perm, 223092869))]))
    suite.add("12_numeric", "huge_order_impossible",
              case_text([(prime_perm, random_perm(random.Random(12), len(prime_perm) - 1))]))

    long_run_pairs = []
    for copy in range(60):
        perm = cycle_perm([8] * 65)
        long_run_pairs.append((perm, power_fast(perm, copy % 8)))
    suite.add("13_long_run", "sixty_full_decks", case_text(long_run_pairs))

    extreme_pairs = []
    extreme_rng = random.Random(777)
    for copy in range(80):
        lengths = [4] * 130
        perm = cycle_perm(lengths)
        roll = extreme_rng.random()
        if roll < 0.5:
            target = power_fast(perm, extreme_rng.randrange(4))
        elif roll < 0.8:
            target = random_perm(extreme_rng, MAX_CARDS)
        else:
            target = power_fast(perm, extreme_rng.randrange(4))
            target[1], target[2] = target[2], target[1]
        extreme_pairs.append((perm, target))
    suite.add("14_extreme", "eighty_full_decks_mixed", case_text(extreme_pairs))

    envelope_texts = envelope_variants(cycle_perm([4, 3, 2]), power_fast(cycle_perm([4, 3, 2]), 6))
    for label, text in envelope_texts.items():
        suite.add("15_envelope", label, text, raw=(label == "no_trailing_newline"))

    suite.add("17_memory", "max_cards_many_cycles",
              case_text([(cycle_perm([13] * 40), power_fast(cycle_perm([13] * 40), 7))]))

    suite.skip("16_recursion",
               "the solution walks each permutation cycle with an explicit while loop, so there is no recursive call")
    suite.skip("18_precision",
               "the solution works with exact integers from a permutation and a modular inverse, with no floating point")
    suite.skip("19_collision",
               "the solution indexes plain arrays by card number and never uses a hash container")
    suite.skip("20_heuristic_trap",
               "the solution solves the congruence system exactly, so no greedy or approximate choice exists")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()

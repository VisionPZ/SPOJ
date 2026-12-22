#!/usr/bin/env python3
import itertools
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 1000000007
MAX_N = 10 ** 18
MAX_T = 10000
PISANO = 2000000016
BASE_MATRIX = (1, 1, 1, 0, 1, 1, 0, 1, 0)
ORACLE_CACHE = {}


def multiply_3x3(left, right):
    a0, a1, a2, a3, a4, a5, a6, a7, a8 = left
    b0, b1, b2, b3, b4, b5, b6, b7, b8 = right
    return (
        (a0 * b0 + a1 * b3 + a2 * b6) % MOD,
        (a0 * b1 + a1 * b4 + a2 * b7) % MOD,
        (a0 * b2 + a1 * b5 + a2 * b8) % MOD,
        (a3 * b0 + a4 * b3 + a5 * b6) % MOD,
        (a3 * b1 + a4 * b4 + a5 * b7) % MOD,
        (a3 * b2 + a4 * b5 + a5 * b8) % MOD,
        (a6 * b0 + a7 * b3 + a8 * b6) % MOD,
        (a6 * b1 + a7 * b4 + a8 * b7) % MOD,
        (a6 * b2 + a7 * b5 + a8 * b8) % MOD,
    )


def oracle_single(intern_count):
    cached = ORACLE_CACHE.get(intern_count)
    if cached is not None:
        return cached
    exponent = intern_count - 1
    result_mat = (1, 0, 0, 0, 1, 0, 0, 0, 1)
    power_mat = BASE_MATRIX
    while exponent > 0:
        if exponent & 1:
            result_mat = multiply_3x3(result_mat, power_mat)
        power_mat = multiply_3x3(power_mat, power_mat)
        exponent >>= 1
    answer = (result_mat[0] + result_mat[1] + result_mat[2]) % MOD
    ORACLE_CACHE[intern_count] = answer
    return answer


def brute_force_single(intern_count):
    total = 0
    for chosen_count in range(1, intern_count + 1):
        for perm in itertools.permutations(range(chosen_count)):
            if all(abs(perm[pos] - pos) <= 1 for pos in range(chosen_count)):
                total += 1
    return total % MOD


def oracle(text):
    tokens = text.split()
    test_count = int(tokens[0].lstrip("0") or "0")
    answers = []
    for idx in range(1, test_count + 1):
        answers.append(str(oracle_single(int(tokens[idx].lstrip("0") or "0"))))
    return "\n".join(answers) + "\n"


def format_case(values):
    lines = [str(len(values))]
    lines.extend(str(value) for value in values)
    return "\n".join(lines) + "\n"


def main():
    assert oracle_single(1) == 1
    assert oracle_single(2) == 3
    assert oracle_single(5) == 19
    assert oracle_single(8) == 87
    assert oracle_single(10) == 231
    for small_n in range(1, 9):
        assert oracle_single(small_n) == brute_force_single(small_n)

    max_input_bytes = len(str(MAX_T)) + 1 + MAX_T * (len(str(MAX_N)) + 1)
    max_output_bytes = MAX_T * 10
    suite = Suite(
        "BUZZOFF",
        oracle,
        HERE,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("5\n1\n2\n5\n8\n10\n")

    suite.add("02_tiny", "pair_11", format_case([1, 1]))
    suite.add("02_tiny", "pair_22", format_case([2, 2]))
    suite.add("02_tiny", "pair_12", format_case([1, 2]))
    suite.add("02_tiny", "triple_123", format_case([1, 2, 3]))
    suite.add("02_tiny", "all_ones_4", format_case([1, 1, 1, 1]))

    power_ten_vals = []
    for exp in range(0, 19):
        val = 10 ** exp
        for delta in (-3, -2, -1, 0, 1, 2, 3):
            cand = val + delta
            if 1 <= cand <= MAX_N:
                power_ten_vals.append(cand)
    power_ten_vals = sorted(set(power_ten_vals))
    suite.add("03_boundary", "powers_of_10", format_case(power_ten_vals))

    power_two_vals = []
    for bit in range(1, 61):
        val = 1 << bit
        for delta in (-4, -3, -2, -1, 0, 1):
            cand = val + delta
            if 1 <= cand <= MAX_N:
                power_two_vals.append(cand)
    power_two_vals = sorted(set(power_two_vals))
    suite.add("03_boundary", "powers_of_2", format_case(power_two_vals))
    suite.add("03_boundary", "single_max", format_case([MAX_N]))
    suite.add("03_boundary", "mod_edges", format_case([MOD - 3, MOD - 2, MOD - 1, MOD, MOD + 1, PISANO - 3, PISANO - 2, PISANO - 1, PISANO, PISANO + 1]))

    suite.add("04_structured", "ascending_200", format_case(list(range(1, 201))))
    suite.add("04_structured", "descending_200", format_case(list(range(200, 0, -1))))
    suite.add("04_structured", "all_max_200", format_case([MAX_N] * 200))
    suite.add("04_structured", "all_one_200", format_case([1] * 200))
    suite.add("04_structured", "alternating_minmax", format_case([1 if idx % 2 == 0 else MAX_N for idx in range(200)]))
    suite.add("04_structured", "geometric_2", format_case([1 << bit for bit in range(60)]))
    suite.add("04_structured", "arithmetic_step", format_case([1 + idx * (MAX_N // 200) for idx in range(200)]))

    dense_bits = [(1 << bit) - 1 for bit in range(1, 60)] + [(1 << bit) - 4 for bit in range(3, 61)]
    dense_bits = [val for val in dense_bits if 1 <= val <= MAX_N]
    suite.add("05_adversarial", "dense_bits", format_case(dense_bits))
    sparse_bits = [1 << bit for bit in range(0, 60)] + [(1 << bit) - 3 for bit in range(3, 61)]
    sparse_bits = [val for val in sparse_bits if 1 <= val <= MAX_N]
    suite.add("05_adversarial", "sparse_bits", format_case(sparse_bits))
    suite.add("05_adversarial", "max_alt_full", format_case([(MAX_N - idx) if idx % 2 == 0 else ((1 << 59) + idx) for idx in range(MAX_T)]))

    def make_random_block(rng, count):
        values = []
        for idx in range(count):
            bucket = idx % 4
            if bucket == 0:
                values.append(rng.randint(1, MAX_N))
            elif bucket == 1:
                values.append(rng.randint(1, 10 ** 9))
            elif bucket == 2:
                values.append(rng.randint(1, 1000))
            else:
                values.append(rng.randint(MAX_N - 10 ** 12, MAX_N))
        return format_case(values)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for small_n in range(1, 17):
            items.append((f"single_{small_n:02d}", format_case([small_n])))
        items.append(("range_1_to_128", format_case(list(range(1, 129)))))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "all_max_10000", format_case([MAX_N] * MAX_T))

    nine_digit_vals = []
    candidate = MAX_N - 1
    while len(nine_digit_vals) < MAX_T:
        if oracle_single(candidate) >= 100000000:
            nine_digit_vals.append(candidate)
        candidate -= 1
    suite.add("09_max_output", "nine_digit_10000", format_case(nine_digit_vals))

    suite.add("10_format", "blank_and_spaces", "\n  5  \n\n  1\n   2   \n\n5\n8   \n\n\n  10  \n\n", raw=True)

    state_block = [MAX_N, 1, PISANO - 3, 2, 10, (1 << 59) - 1, 5, 8]
    suite.add("11_state", "repeated_mixed_blocks", format_case(state_block * 50))

    numeric_vals = []
    for mult in range(1, 10):
        base = mult * PISANO
        for delta in (-4, -3, -2, -1, 0, 1, 2):
            val = base + delta
            if 1 <= val <= MAX_N:
                numeric_vals.append(val)
    top_mult = (MAX_N // PISANO) * PISANO
    for delta in (-4, -3, -2, -1, 0, 1, 2):
        val = top_mult + delta
        if 1 <= val <= MAX_N:
            numeric_vals.append(val)
    numeric_vals.extend([MAX_N - 3, MAX_N - 2, MAX_N - 1, MAX_N, (1 << 59) - 4, (1 << 59) - 3, (1 << 59) - 2, (1 << 59) - 1])
    suite.add("12_numeric", "pisano_and_wrap_edges", format_case(sorted(set(numeric_vals))))

    suite.add("13_long_run", "distinct_top_10000", format_case([MAX_N - idx for idx in range(MAX_T)]))
    suite.add("13_long_run", "all_dense_59bits_10000", format_case([(1 << 59) - 1] * MAX_T))

    extreme_vals = []
    edge_seed = [MAX_N, MAX_N - 1, (1 << 59) - 1, PISANO - 3, PISANO - 2, PISANO, 1, 2, 5, 8]
    extreme_vals.extend(edge_seed)
    idx = 0
    while len(extreme_vals) < MAX_T:
        val = MAX_N - 20000 - idx
        if oracle_single(val) >= 100000000:
            extreme_vals.append(val)
        idx += 1
    suite.add("14_extreme", "combined_max_10000", format_case(extreme_vals))

    suite.add("15_envelope", "no_trailing_newline", "5\n1\n2\n5\n8\n10", raw=True)
    suite.add("15_envelope", "crlf_lines", "5\r\n1\r\n2\r\n5\r\n8\r\n10\r\n", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs", "00005\t \r\n\t000001 \r\n00000000000000000000000002\t\r\n   \r\n0005\r\n00008  \r\n0000000010\r\n", raw=True)
    suite.add("15_envelope", "long_leading_zeros_token", "2\n" + ("0" * 5000) + "1\n" + ("0" * 5000) + "10\n", raw=True)
    suite.add("15_envelope", "huge_blank_separators", "\n\t \n  \n3\n\t\n1\n   \t  \n" + (" " * 200) + "\n100\n\n" + str(MAX_N) + "\t \n", raw=True)

    suite.skip("16_recursion", "Purely iterative fast doubling over fixed 60-bit integer; the problem has no graph, tree, or recursive structure.")
    suite.skip("17_memory", "Constant O(1) algorithm state plus bounded I/O buffers; the statement has no array, table, or graph to allocate.")
    suite.skip("18_precision", "Exact integer count modulo 1000000007; the statement involves no floating-point input, division, rounding, or tolerance.")
    suite.skip("19_collision", "No hash map, hash set, or key lookup is needed; each query N is answered independently by arithmetic fast doubling.")
    suite.skip("20_heuristic_trap", "Exact closed-form Fibonacci identity with no optimization, greedy choice, or approximation in the problem statement.")

    suite.write()


if __name__ == "__main__":
    main()

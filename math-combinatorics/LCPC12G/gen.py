#!/usr/bin/env python3
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 1000000007
MAX_G = 10 ** 18 - 1
MAX_N = 100
MAX_T = 20
MAX_GENE = MOD - 1


def step_once(deps, state):
    return [sum(state[idx] for idx in row) % MOD for row in deps]


def simulate_direct(generations, deps, init_state):
    state = [val % MOD for val in init_state]
    for _ in range(generations):
        state = step_once(deps, state)
    return state


def poly_mul_mod(left, right, mod_poly):
    degree = len(mod_poly) - 1
    product = [0] * (len(left) + len(right) - 1)
    for left_idx, left_val in enumerate(left):
        if left_val == 0:
            continue
        for right_idx, right_val in enumerate(right):
            if right_val:
                product[left_idx + right_idx] = (
                    product[left_idx + right_idx] + left_val * right_val
                ) % MOD
    for pos in range(len(product) - 1, degree - 1, -1):
        coeff = product[pos]
        if coeff == 0:
            continue
        shift = pos - degree
        for k in range(degree):
            sub_val = mod_poly[k]
            if sub_val:
                product[shift + k] = (product[shift + k] - coeff * sub_val) % MOD
    return product[:degree]


def poly_pow_x(exponent, mod_poly):
    degree = len(mod_poly) - 1
    result_poly = [1] + [0] * (degree - 1)
    base_poly = [0, 1] + [0] * (degree - 2) if degree > 1 else [(-mod_poly[0]) % MOD]
    rem = exponent
    while rem > 0:
        if rem & 1:
            result_poly = poly_mul_mod(result_poly, base_poly, mod_poly)
        rem >>= 1
        if rem > 0:
            base_poly = poly_mul_mod(base_poly, base_poly, mod_poly)
    return result_poly


def krylov_oracle(generations, deps, init_state):
    gene_count = len(init_state)
    state = [val % MOD for val in init_state]
    if generations == 0 or all(val == 0 for val in state):
        return state

    history = [state]
    basis_rows = []
    basis_combos = []
    basis_pivots = []
    recurrence = None

    while True:
        cur_vec = history[-1]
        if len(history) - 1 == generations:
            return cur_vec

        step_idx = len(history) - 1
        work = list(cur_vec)
        combo = [0] * (step_idx + 1)
        combo[step_idx] = 1

        for row, row_combo, pivot_col in zip(basis_rows, basis_combos, basis_pivots):
            factor = work[pivot_col]
            if factor == 0:
                continue
            for col in range(pivot_col, gene_count):
                if row[col]:
                    work[col] = (work[col] - factor * row[col]) % MOD
            for k in range(len(row_combo)):
                if row_combo[k]:
                    combo[k] = (combo[k] - factor * row_combo[k]) % MOD

        pivot_col = -1
        for col in range(gene_count):
            if work[col] != 0:
                pivot_col = col
                break

        if pivot_col == -1:
            recurrence = combo
            break

        inv_pivot = pow(work[pivot_col], MOD - 2, MOD)
        for col in range(pivot_col, gene_count):
            if work[col]:
                work[col] = (work[col] * inv_pivot) % MOD
        for k in range(len(combo)):
            if combo[k]:
                combo[k] = (combo[k] * inv_pivot) % MOD

        basis_rows.append(work)
        basis_combos.append(combo)
        basis_pivots.append(pivot_col)
        history.append(step_once(deps, cur_vec))

    degree = len(recurrence) - 1
    if generations < degree:
        return history[generations]

    inv_lead = pow(recurrence[degree], MOD - 2, MOD)
    mod_poly = [(val * inv_lead) % MOD for val in recurrence]
    coeffs = poly_pow_x(generations, mod_poly)

    answer = [0] * gene_count
    for term_idx, term_coeff in enumerate(coeffs):
        if term_coeff == 0:
            continue
        vec = history[term_idx]
        for gene_idx in range(gene_count):
            if vec[gene_idx]:
                answer[gene_idx] = (answer[gene_idx] + term_coeff * vec[gene_idx]) % MOD
    return answer


def oracle(text):
    tokens = text.split()
    pos = 0
    test_count = int(tokens[pos].lstrip("0") or "0")
    pos += 1
    lines = []
    for case_idx in range(1, test_count + 1):
        generations = int(tokens[pos].lstrip("0") or "0")
        gene_count = int(tokens[pos + 1].lstrip("0") or "0")
        pos += 2
        init_state = [int(tokens[pos + i].lstrip("0") or "0") for i in range(gene_count)]
        pos += gene_count
        deps = []
        for _ in range(gene_count):
            dep_count = int(tokens[pos].lstrip("0") or "0")
            pos += 1
            deps.append([int(tokens[pos + j].lstrip("0") or "0") for j in range(dep_count)])
            pos += dep_count
        answer = krylov_oracle(generations, deps, init_state)
        lines.append(f"{case_idx}. " + " ".join(str(val) for val in answer))
    return "\n".join(lines) + "\n"


def format_one(generations, init_state, deps):
    rows = [f"{generations} {len(init_state)}"]
    rows.append(" ".join(str(val) for val in init_state))
    for row in deps:
        if row:
            rows.append(f"{len(row)} " + " ".join(str(idx) for idx in row))
        else:
            rows.append("0")
    return "\n".join(rows)


def format_suite(cases):
    return str(len(cases)) + "\n" + "\n".join(
        format_one(gen, state, deps) for gen, state, deps in cases
    ) + "\n"


def make_full_dense(gene_count=MAX_N):
    full_row = list(range(gene_count))
    return [full_row[:] for _ in range(gene_count)]


def make_cycle_deps(gene_count, shift=1):
    return [[(idx + shift) % gene_count] for idx in range(gene_count)]


def make_chain_deps(gene_count):
    return [[idx + 1] if idx + 1 < gene_count else [] for idx in range(gene_count)]


def make_random_case(rng, max_genes=10, max_gen=MAX_G, allow_dup=True, max_deg=None):
    gene_count = rng.randint(1, max_genes)
    mode = rng.randrange(5)
    if mode == 0:
        generations = rng.randint(0, 20)
    elif mode == 1:
        generations = rng.randint(0, 10 ** 6)
    elif mode == 2:
        generations = 1 << rng.randint(0, 59)
    else:
        generations = rng.randint(0, max_gen)
    init_state = [rng.randint(0, MAX_GENE) for _ in range(gene_count)]
    deg_cap = gene_count if max_deg is None else max_deg
    deps = []
    for _ in range(gene_count):
        dep_count = rng.randint(0, deg_cap)
        if allow_dup:
            row = [rng.randrange(gene_count) for _ in range(dep_count)]
        else:
            row = rng.sample(range(gene_count), min(dep_count, gene_count))
        deps.append(row)
    return (generations, init_state, deps)


def make_random_block(rng, per_seed):
    cases = [make_random_case(rng, max_genes=8) for _ in range(per_seed - 4)]
    cases.append(make_random_case(rng, max_genes=25, max_gen=MAX_G))
    cases.append(make_random_case(rng, max_genes=40, max_gen=MAX_G, allow_dup=False))
    cases.append(make_random_case(rng, max_genes=15, max_gen=50))
    cases.append(make_random_case(rng, max_genes=1, max_gen=MAX_G, max_deg=5))
    return format_suite(cases)


def main():
    sample_text = "1\n2 3\n4 7 12\n2 0 1\n2 1 2\n2 2 0\n"
    assert oracle(sample_text) == "1. 30 35 27\n"
    assert krylov_oracle(0, [[0, 1], []], [5, 9]) == [5, 9]
    assert krylov_oracle(10, [[0, 0]], [7]) == [(7 * (2 ** 10)) % MOD]
    assert krylov_oracle(15, [[1], [0, 1]], [0, 1]) == [610, 987]
    assert krylov_oracle(100, [[0, 0]], [1]) == [pow(2, 100, MOD)]
    assert krylov_oracle(100, [[0, 1], [1, 2], [2, 0]], [4, 7, 12]) == simulate_direct(
        100, [[0, 1], [1, 2], [2, 0]], [4, 7, 12]
    )
    check_rng = random.Random(12345)
    for _ in range(25):
        g_small = check_rng.randint(0, 35)
        n_small = check_rng.randint(1, 10)
        init_small = [check_rng.randint(0, MAX_GENE) for _ in range(n_small)]
        deps_small = [
            [check_rng.randrange(n_small) for _ in range(check_rng.randint(0, n_small + 3))]
            for _ in range(n_small)
        ]
        assert krylov_oracle(g_small, deps_small, init_small) == simulate_direct(
            g_small, deps_small, init_small
        )

    max_input_bytes = len(
        format_suite([(MAX_G, [MAX_GENE] * MAX_N, make_full_dense(MAX_N)) for _ in range(MAX_T)])
        .encode("utf-8")
    )
    max_output_bytes = (
        9 * (len("1. ") + MAX_N * 10 + (MAX_N - 1) + 1)
        + (MAX_T - 9) * (len("10. ") + MAX_N * 10 + (MAX_N - 1) + 1)
    )

    suite = Suite(
        "LCPC12G",
        oracle,
        HERE,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample(sample_text)

    suite.add("02_tiny", "n1_g0_empty", format_suite([(0, [42], [[]])]))
    suite.add("02_tiny", "n1_g1_empty", format_suite([(1, [42], [[]])]))
    suite.add("02_tiny", "n1_g1_self", format_suite([(1, [42], [[0]])]))
    suite.add("02_tiny", "n1_g0_zero", format_suite([(0, [0], [[]])]))
    suite.add("02_tiny", "n1_g5_dup2", format_suite([(5, [3], [[0, 0]])]))
    suite.add("02_tiny", "n2_all_zero", format_suite([(999, [0, 0], [[0, 1], [1, 0]])]))

    suite.add("03_boundary", "g_zero_n100", format_suite([
        (0, [(idx * 10000003) % MOD for idx in range(MAX_N)], make_full_dense(MAX_N))
    ]))
    suite.add("03_boundary", "g_one_n100", format_suite([
        (1, [MAX_GENE] * MAX_N, make_full_dense(MAX_N))
    ]))
    suite.add("03_boundary", "g_powers_two", format_suite([
        (1 << shift, [1, 2, 3], [[0, 1], [1, 2], [2, 0]])
        for shift in (0, 1, 2, 30, 31, 58, 59)
    ]))
    suite.add("03_boundary", "g_mersenne_edges", format_suite([
        ((1 << shift) - 1, [MAX_GENE, 0, MAX_GENE], [[0, 0, 1], [1, 2], [0, 2]])
        for shift in (1, 2, 31, 32, 59)
    ]))
    suite.add("03_boundary", "g_max_n1_all_cases", format_suite([
        (MAX_G, [MAX_GENE], [[]]),
        (MAX_G, [MAX_GENE], [[0]]),
        (MAX_G, [MAX_GENE], [[0, 0]]),
        (MAX_G, [1], [[0] * 100]),
        (MAX_G, [0], [[0] * 100]),
    ]))
    suite.add("03_boundary", "gene_mod_edges", format_suite([
        (MAX_G, [0, 1, MAX_GENE - 1, MAX_GENE], [[0, 1, 2, 3], [1, 1], [2, 3], [0, 2]])
    ]))

    suite.add("04_structured", "identity_n100", format_suite([
        (MAX_G, [(idx * 9876543 + 1) % MOD for idx in range(MAX_N)], [[idx] for idx in range(MAX_N)])
    ]))
    suite.add("04_structured", "cycle_exact_period", format_suite([
        (MAX_N, list(range(1, MAX_N + 1)), make_cycle_deps(MAX_N, 1)),
        (MAX_N * 10 ** 15 + 37, list(range(1, MAX_N + 1)), make_cycle_deps(MAX_N, 1)),
    ]))
    suite.add("04_structured", "nilpotent_chain", format_suite([
        (MAX_N - 2, [1] * MAX_N, make_chain_deps(MAX_N)),
        (MAX_N - 1, [1] * MAX_N, make_chain_deps(MAX_N)),
        (MAX_N, [1] * MAX_N, make_chain_deps(MAX_N)),
        (MAX_G, [1] * MAX_N, make_chain_deps(MAX_N)),
    ]))
    suite.add("04_structured", "all_empty_rows", format_suite([
        (0, list(range(1, 21)), [[] for _ in range(20)]),
        (1, list(range(1, 21)), [[] for _ in range(20)]),
        (MAX_G, list(range(1, 21)), [[] for _ in range(20)]),
    ]))
    suite.add("04_structured", "heavy_duplicates", format_suite([
        (MAX_G, [1, 2, 3, 4], [[0] * 10, [0, 1] * 5, [2] * 25, [0, 1, 2, 3] * 8])
    ]))
    suite.add("04_structured", "rank_one_dense", format_suite([
        (MAX_G, [idx + 1 for idx in range(MAX_N)], [list(range(MAX_N)) for _ in range(MAX_N)])
    ]))

    suite.add("05_adversarial", "all_bits_set_dense_n100", format_suite([
        ((1 << 59) - 1, [(idx * 17 + 5) % MOD for idx in range(MAX_N)], [
            [(idx + offset) % MAX_N for offset in range(MAX_N)] for idx in range(MAX_N)
        ])
    ]))
    suite.add("05_adversarial", "companion_fib_n100", format_suite([
        (MAX_G, [1] + [0] * (MAX_N - 1), [
            [idx + 1] if idx + 1 < MAX_N else [0, 1, 50, 99] for idx in range(MAX_N)
        ])
    ]))
    suite.add("05_adversarial", "multi_component_cycles", format_suite([
        (MAX_G, [idx * 11111111 % MOD for idx in range(25)], (
            [[(i + 1) % 3] for i in range(3)]
            + [[3 + (i + 1) % 5] for i in range(5)]
            + [[8 + (i + 1) % 7] for i in range(7)]
            + [[15 + (i + 1) % 10] for i in range(10)]
        ))
    ]))
    suite.add("05_adversarial", "duplicate_only_single_col", format_suite([
        (MAX_G, [MAX_GENE] * 20, [[0] * 100 for _ in range(20)])
    ]))
    suite.add("05_adversarial", "upper_triangular_n100", format_suite([
        (MAX_G, [1] * MAX_N, [list(range(idx, MAX_N)) for idx in range(MAX_N)])
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        binary_2x2 = []
        for mask in range(16):
            deps = [
                [col for col in range(2) if (mask >> (row * 2 + col)) & 1]
                for row in range(2)
            ]
            for gen in (0, 1, 2, 5):
                binary_2x2.append((gen, [3, 7], deps))
        yield ("all_2x2_binary", format_suite(binary_2x2))
        single_1x1 = []
        for mult in range(5):
            for gen in range(10):
                single_1x1.append((gen, [9], [0] * mult))
        yield ("all_1x1_small", format_suite([(g, s, [d]) for g, s, d in single_1x1]))

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = [
        (MAX_G, [MAX_GENE] * MAX_N, make_full_dense(MAX_N))
        for _ in range(MAX_T)
    ]
    suite.add("08_max_input", "t20_n100_dense", format_suite(max_in_cases))

    out_rng = random.Random(20261212)
    max_out_cases = []
    for case_idx in range(MAX_T):
        init_vals = [out_rng.randint(10 ** 8, MAX_GENE) for _ in range(MAX_N)]
        deps = [
            [idx for idx in range(MAX_N) if idx != row_idx]
            for row_idx in range(MAX_N)
        ]
        max_out_cases.append((MAX_G - case_idx, init_vals, deps))
    suite.add("09_max_output", "t20_n100_wide_digits", format_suite(max_out_cases))

    suite.add("10_format", "blank_lines_and_spaces", (
        "\n  3  \n\n"
        "  2   3  \n"
        "  4   7   12  \n"
        "  2  0  1  \n"
        "  2  1  2  \n"
        "  2  2  0  \n\n\n"
        "  0  2  \n"
        "  10  20  \n"
        "  0   \n"
        "  1  0  \n\n"
        "  5  1  \n"
        "  9  \n"
        "  2  0  0  \n\n"
    ), raw=True)
    suite.add("10_format", "spaced_empty_rows", (
        "2\n"
        "3 4\n"
        "5 6 7 8\n"
        "0   \n"
        "  0\n"
        "1  0  \n"
        "0   \n"
        "1 3\n"
        "1 2 3\n"
        "0\n"
        "2 0 2\n"
        "1 1\n"
    ), raw=True)
    suite.add("10_format", "repeated_sample_layout", format_suite([
        (2, [4, 7, 12], [[0, 1], [1, 2], [2, 0]]) for _ in range(10)
    ]))

    suite.add("11_state", "size_shrink_and_grow", format_suite([
        (MAX_G, [MAX_GENE] * MAX_N, make_full_dense(MAX_N)),
        (1, [7], [[]]),
        (0, [13, 17, 19], [[0, 1], [1, 2], [2, 0]]),
        (3, [4, 7, 12], [[0, 1], [1, 2], [2, 0]]),
        (MAX_G, list(range(1, MAX_N + 1)), make_cycle_deps(MAX_N, 1)),
        (2, [5, 10], [[0, 0, 1], []]),
        (0, [99], [[0]]),
        (MAX_G, [1] * 10, make_full_dense(10)),
    ]))
    suite.add("11_state", "identical_repeats_mixed", format_suite([
        (7, [4, 7, 12], [[0, 1], [1, 2], [2, 0]]),
        (7, [4, 7, 12], [[0, 1], [1, 2], [2, 0]]),
        (7, [4, 7, 12], [[0, 1], [1, 2], [2, 0]]),
        (0, [0, 0, 0], [[], [], []]),
        (7, [4, 7, 12], [[0, 1], [1, 2], [2, 0]]),
    ]))
    suite.add("11_state", "toggle_zero_and_dense", format_suite([
        (MAX_G, [1] * MAX_N if step % 2 == 0 else [0] * MAX_N,
         make_full_dense(MAX_N) if step % 2 == 0 else [[] for _ in range(MAX_N)])
        for step in range(6)
    ]))

    suite.add("12_numeric", "overflow_sum_near_mod", format_suite([
        (1, [MAX_GENE] * MAX_N, [[idx] * 100 for idx in range(MAX_N)]),
        (2, [MAX_GENE] * MAX_N, [[idx] * 100 for idx in range(MAX_N)]),
        (MAX_G, [MAX_GENE] * MAX_N, [[idx] * 100 for idx in range(MAX_N)]),
        (MAX_G, [MAX_GENE] * MAX_N, make_full_dense(MAX_N)),
    ]))
    suite.add("12_numeric", "exact_mod_cancellation", format_suite([
        (1, [500000003, 500000004], [[0, 1], [0, 1]]),
        (2, [500000003, 500000004], [[0, 1], [0, 1]]),
        (1, [MAX_GENE, 1], [[0, 1], [0, 1]]),
        (MAX_G, [MAX_GENE, 1], [[0, 1], [0, 1]]),
    ]))
    suite.add("12_numeric", "batch_boundary_15_16_17", format_suite([
        (MAX_G, [MAX_GENE] * size, make_full_dense(size))
        for size in (15, 16, 17, 31, 32, 33)
    ]))
    suite.add("12_numeric", "power_of_100_mod", format_suite([
        (exp, [1], [[0] * 100])
        for exp in (0, 1, 2, 5, 10, 1000, 10 ** 9 + 6, 10 ** 9 + 7, MAX_G)
    ]))

    long_rng = random.Random(20269901)
    long_run_dense = []
    for _ in range(MAX_T):
        init_vals = [long_rng.randint(1, MAX_GENE) for _ in range(MAX_N)]
        deps = [
            [idx for idx in range(MAX_N) if long_rng.random() < 0.85]
            for _ in range(MAX_N)
        ]
        long_run_dense.append(((1 << 59) - 1, init_vals, deps))
    suite.add("13_long_run", "t20_n100_all_ones_exp", format_suite(long_run_dense))

    perm_rng = random.Random(20269902)
    long_run_shuffled = []
    for _ in range(MAX_T):
        init_vals = [perm_rng.randint(0, MAX_GENE) for _ in range(MAX_N)]
        deps = []
        for _ in range(MAX_N):
            row = list(range(MAX_N))
            perm_rng.shuffle(row)
            deps.append(row)
        long_run_shuffled.append((MAX_G, init_vals, deps))
    suite.add("13_long_run", "t20_n100_shuffled_dense", format_suite(long_run_shuffled))

    ext_rng = random.Random(20268888)
    extreme_cases = []
    for case_idx in range(MAX_T):
        init_vals = [MAX_GENE - ((ext_rng.randrange(1000) + case_idx) % MAX_GENE) for _ in range(MAX_N)]
        row_order = list(range(MAX_N))
        ext_rng.shuffle(row_order)
        deps = [row_order[:] for _ in range(MAX_N)]
        extreme_cases.append((MAX_G, init_vals, deps))
    suite.add("14_extreme", "t20_n100_max_combined", format_suite(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "1\n2 3\n4 7 12\n2 0 1\n2 1 2\n2 2 0", raw=True)
    suite.add("15_envelope", "crlf_endings", "1\r\n2 3\r\n4 7 12\r\n2 0 1\r\n2 1 2\r\n2 2 0\r\n", raw=True)
    suite.add("15_envelope", "leading_zeros_and_tabs", (
        "0002\n"
        "000000000000000002\t0003\n"
        "0004\t0007\t0012\n"
        "002\t00\t01\n"
        "002\t01\t02\n"
        "002\t02\t00\n\n"
        "000000000000000000\t001\n"
        "000000000999\n"
        "000\n"
    ), raw=True)
    suite.add("15_envelope", "huge_leading_zero_token", (
        "0" * 500 + "1\n"
        + "0" * 500 + "2 " + "0" * 500 + "3\n"
        "4 7 12\n2 0 1\n2 1 2\n2 2 0\n"
    ), raw=True)

    suite.skip(
        "16_recursion",
        "The statement defines a fixed-length array transition with no recursive tree or graph depth limit to trigger stack overflow."
    )

    mem_cases = [
        (MAX_G - idx, [MAX_GENE] * MAX_N, [[(r + c) % MAX_N for c in range(MAX_N)] for r in range(MAX_N)])
        for idx in range(MAX_T)
    ]
    suite.add("17_memory", "t20_n100_circulant_full", format_suite(mem_cases))

    suite.skip(
        "18_precision",
        "All chromosome values, indices, generation counts, and modulo outputs are exact integers with no floating-point values or rounding."
    )
    suite.skip(
        "19_collision",
        "Input indices are bounded integers in 0..99 stored in dense arrays, so no hash table or key-collision container is needed."
    )
    suite.skip(
        "20_heuristic_trap",
        "The transition rule is an exact deterministic linear recurrence modulo 1000000007 with no greedy choice or optimization objective."
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']} "
        f"(target {max_input_bytes}), max_out={report['max_output_bytes']} "
        f"(target {max_output_bytes})"
    )


if __name__ == "__main__":
    main()

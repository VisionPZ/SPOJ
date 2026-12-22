#!/usr/bin/env python3
from __future__ import annotations

import random
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """id1 a b
4
1 2 3
2 2 3
3 2 4
2 4 4
id2 c d
3
3 3 3
5 2 1
1 3 4
3
SELECT a,b,c
JOIN ON id1=d
SELECT id1,d
JOIN ON a=c
SELECT id2,id1,d
JOIN ON b=c
"""

SAMPLE_EXPECTED = """a b c
2 3 2
2 4 3

id1 d
1 1
2 1
3 1

id2 id1 d
1 1 4
1 2 4
3 1 3
3 2 3

"""

IDENT_RE = re.compile(r"[A-Za-z0-9_]+")


def oracle(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    pos = 0
    cols_one = IDENT_RE.findall(lines[pos])
    pos += 1
    count_one = int(lines[pos])
    pos += 1
    rows_one = [tuple(map(int, lines[pos + i].split())) for i in range(count_one)]
    pos += count_one
    cols_two = IDENT_RE.findall(lines[pos])
    pos += 1
    count_two = int(lines[pos])
    pos += 1
    rows_two = [tuple(map(int, lines[pos + i].split())) for i in range(count_two)]
    pos += count_two
    query_count = int(lines[pos])
    pos += 1
    map_one = {name: idx for idx, name in enumerate(cols_one)}
    map_two = {name: idx for idx, name in enumerate(cols_two)}
    output_parts: list[str] = []
    for _ in range(query_count):
        sel_tokens = IDENT_RE.findall(lines[pos])
        pos += 1
        join_tokens = IDENT_RE.findall(lines[pos])
        pos += 1
        selected = sel_tokens[1:]
        left_col = map_one[join_tokens[2]]
        right_col = map_two[join_tokens[3]]
        buckets: dict[int, list[tuple[int, ...]]] = defaultdict(list)
        for row_two in rows_two:
            buckets[row_two[right_col]].append(row_two)
        pickers: list[tuple[int, int]] = []
        for name in selected:
            if name in map_one:
                pickers.append((0, map_one[name]))
            else:
                pickers.append((1, map_two[name]))
        matched: list[tuple[int, ...]] = []
        for row_one in rows_one:
            key = row_one[left_col]
            if key in buckets:
                for row_two in buckets[key]:
                    pair = (row_one, row_two)
                    matched.append(tuple(pair[src][idx] for src, idx in pickers))
        matched.sort()
        output_parts.append(" ".join(selected))
        for row in matched:
            output_parts.append(" ".join(map(str, row)))
        output_parts.append("")
    return "\n".join(output_parts) + "\n"


def format_case(
    cols_one: list[str],
    rows_one: list[list[int]],
    cols_two: list[str],
    rows_two: list[list[int]],
    queries: list[tuple[list[str], str, str]],
) -> str:
    lines = [" ".join(cols_one), str(len(rows_one))]
    lines.extend(" ".join(map(str, row)) for row in rows_one)
    lines.append(" ".join(cols_two))
    lines.append(str(len(rows_two)))
    lines.extend(" ".join(map(str, row)) for row in rows_two)
    lines.append(str(len(queries)))
    for selected, left_name, right_name in queries:
        lines.append("SELECT " + ",".join(selected))
        lines.append(f"JOIN ON {left_name}={right_name}")
    return "\n".join(lines) + "\n"


def make_random_case(rng: random.Random, _per_seed: int) -> str:
    k_one = rng.randint(2, 10)
    k_two = rng.randint(2, 10)
    cols_one = [f"a{i}" for i in range(k_one)]
    cols_two = [f"b{i}" for i in range(k_two)]
    n_one = rng.randint(1, 80)
    n_two = rng.randint(1, 80)
    key_pool = rng.choice([2, 5, 20, 200, 99999])
    mode = rng.randint(0, 2)

    def pick_val() -> int:
        if mode == 0:
            return rng.randint(1, key_pool)
        if mode == 1:
            return rng.choice([1, 2, 9, 10, 99, 100, 999, 1000, 9999, 10000, 99999])
        return rng.randint(1, 99999)

    rows_one = [[pick_val() for _ in range(k_one)] for _ in range(n_one)]
    rows_two = [[pick_val() for _ in range(k_two)] for _ in range(n_two)]
    all_cols = cols_one + cols_two
    q_count = rng.randint(1, 10)
    queries = []
    for _ in range(q_count):
        sel_len = rng.randint(1, min(len(all_cols), 12))
        if rng.random() < 0.25:
            selected = [rng.choice(cols_one) for _ in range(rng.randint(1, k_one))]
        elif rng.random() < 0.25:
            selected = [rng.choice(cols_two) for _ in range(rng.randint(1, k_two))]
        else:
            selected = [rng.choice(all_cols) for _ in range(sel_len)]
        queries.append((selected, rng.choice(cols_one), rng.choice(cols_two)))
    return format_case(cols_one, rows_one, cols_two, rows_two, queries)


def verify_oracle_constants() -> None:
    assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
    empty_case = format_case(["a", "b"], [[1, 2]], ["c", "d"], [[3, 4]], [(["a", "d"], "a", "c")])
    assert oracle(empty_case) == "a d\n\n"
    numeric_order = format_case(
        ["a", "b"],
        [[1, 10], [1, 2], [1, 100], [1, 20]],
        ["c", "d"],
        [[1, 9]],
        [(["b", "d"], "a", "c")],
    )
    assert oracle(numeric_order) == "b d\n2 9\n10 9\n20 9\n100 9\n\n"
    multi_case = format_case(
        ["a", "b"],
        [[5, 1], [5, 1]],
        ["c", "d"],
        [[5, 2], [5, 2]],
        [(["a", "b", "d"], "a", "c")],
    )
    assert oracle(multi_case) == "a b d\n5 1 2\n5 1 2\n5 1 2\n5 1 2\n\n"


def main() -> None:
    verify_oracle_constants()
    suite = Suite(
        "ADV04H",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=6000000,
        max_output_bytes=36000000,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add(
        "02_tiny",
        "min_1x1_match",
        format_case(["a", "b"], [[1, 2]], ["c", "d"], [[1, 3]], [(["a", "b", "c", "d"], "a", "c")]),
    )
    suite.add(
        "02_tiny",
        "min_1x1_nomatch",
        format_case(["a", "b"], [[1, 2]], ["c", "d"], [[9, 3]], [(["a", "d"], "a", "c")]),
    )
    suite.add(
        "02_tiny",
        "only_table_one_cols",
        format_case(
            ["a", "b"],
            [[2, 9], [2, 1], [5, 3]],
            ["c", "d"],
            [[2, 8], [2, 4]],
            [(["b", "a"], "a", "c")],
        ),
    )
    suite.add(
        "02_tiny",
        "only_table_two_cols",
        format_case(
            ["a", "b"],
            [[2, 9], [2, 1]],
            ["c", "d"],
            [[2, 8], [2, 4], [7, 1]],
            [(["d", "c"], "a", "c")],
        ),
    )
    suite.add(
        "02_tiny",
        "single_col_select",
        format_case(
            ["a", "b"],
            [[3, 1], [3, 2], [4, 1]],
            ["c", "d"],
            [[3, 9], [3, 5]],
            [(["d"], "a", "c"), (["b"], "a", "c")],
        ),
    )

    suite.add(
        "03_boundary",
        "min_max_values",
        format_case(
            ["a", "b"],
            [[1, 99999], [99999, 1], [1, 1], [99999, 99999]],
            ["c", "d"],
            [[1, 99999], [99999, 1]],
            [(["a", "b", "c", "d"], "a", "c"), (["b", "d", "a", "c"], "b", "d")],
        ),
    )
    suite.add(
        "03_boundary",
        "numeric_vs_string_order",
        format_case(
            ["a", "b"],
            [[1, v] for v in [10000, 9999, 1000, 999, 100, 99, 10, 9, 2, 1, 99999]],
            ["c", "d"],
            [[1, 10], [1, 2], [1, 100]],
            [(["b", "d"], "a", "c"), (["d", "b"], "a", "c")],
        ),
    )
    c1 = [f"a{i}" for i in range(10)]
    c2 = [f"b{i}" for i in range(10)]
    suite.add(
        "03_boundary",
        "max_cols_20",
        format_case(
            c1,
            [[1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [1, 2, 3, 4, 5, 6, 7, 8, 9, 2]],
            c2,
            [[1, 11, 12, 13, 14, 15, 16, 17, 18, 19], [1, 21, 22, 23, 24, 25, 26, 27, 28, 29]],
            [(list(reversed(c1 + c2)), "a0", "b0")],
        ),
    )
    suite.add(
        "03_boundary",
        "dup_selected_cols",
        format_case(
            ["a", "b"],
            [[1, 10], [1, 2], [2, 5]],
            ["c", "d"],
            [[1, 3], [1, 11]],
            [(["a", "a", "b", "b", "d", "a"], "a", "c")],
        ),
    )
    suite.add(
        "03_boundary",
        "max_queries_10",
        format_case(
            ["a", "b", "c"],
            [[i, i % 3 + 1, i * 2] for i in range(1, 11)],
            ["x", "y", "z"],
            [[i % 4 + 1, i, i * 3] for i in range(1, 11)],
            [
                (["a", "y"], "a", "x"),
                (["b", "z"], "b", "x"),
                (["c", "x"], "c", "y"),
                (["z", "y", "x", "c", "b", "a"], "a", "y"),
                (["a"], "b", "y"),
                (["z"], "c", "z"),
                (["a", "z"], "a", "z"),
                (["b", "c", "x", "y"], "b", "x"),
                (["y", "a"], "c", "x"),
                (["x", "y", "z"], "a", "x"),
            ],
        ),
    )

    suite.add(
        "04_structured",
        "sorted_rows",
        format_case(
            ["a", "b"],
            [[i, i * 10] for i in range(1, 101)],
            ["c", "d"],
            [[i, i * 20] for i in range(1, 101)],
            [(["a", "b", "d"], "a", "c")],
        ),
    )
    suite.add(
        "04_structured",
        "reverse_rows",
        format_case(
            ["a", "b"],
            [[i, i * 10] for i in range(100, 0, -1)],
            ["c", "d"],
            [[i, i * 20] for i in range(100, 0, -1)],
            [(["b", "d", "a"], "a", "c")],
        ),
    )
    suite.add(
        "04_structured",
        "all_equal_multiset",
        format_case(
            ["a", "b"],
            [[7, 7] for _ in range(15)],
            ["c", "d"],
            [[7, 7] for _ in range(12)],
            [(["a", "b", "c", "d"], "a", "c")],
        ),
    )
    suite.add(
        "04_structured",
        "alternating",
        format_case(
            ["a", "b"],
            [[1 if i % 2 == 0 else 2, i + 1] for i in range(60)],
            ["c", "d"],
            [[2 if i % 2 == 0 else 1, 100 - i] for i in range(60)],
            [(["a", "b", "d"], "a", "c")],
        ),
    )
    suite.add(
        "04_structured",
        "cartesian_20x20",
        format_case(
            ["a", "b"],
            [[3, i] for i in range(20, 0, -1)],
            ["c", "d"],
            [[3, i] for i in range(1, 21)],
            [(["b", "d"], "a", "c"), (["d", "b"], "a", "c")],
        ),
    )

    all_eq_t1 = [[7] * 10 for _ in range(50000)]
    all_eq_t2 = [[7] * 10]
    suite.add(
        "05_adversarial",
        "all_equal_50k",
        format_case(c1, all_eq_t1, c2, all_eq_t2, [(c1 + c2, "a0", "b0")]),
    )
    pref_t1 = [[7] * 9 + [50000 - i] for i in range(50000)]
    pref_t2 = [[7] * 10]
    suite.add(
        "05_adversarial",
        "prefix19_equal_50k",
        format_case(c1, pref_t1, c2, pref_t2, [(c2 + c1, "a0", "b0")]),
    )
    fan_t1 = [[1, 250 - i] for i in range(250)]
    fan_t2 = [[1, i + 1] for i in range(200)]
    suite.add(
        "05_adversarial",
        "high_fanout_250x200",
        format_case(["a", "b"], fan_t1, ["c", "d"], fan_t2, [(["b", "d"], "a", "c")]),
    )
    disj_t1 = [[i + 1, i + 1] for i in range(20000)]
    disj_t2 = [[i + 25001, i + 1] for i in range(20000)]
    suite.add(
        "05_adversarial",
        "many_keys_zero_match",
        format_case(["a", "b"], disj_t1, ["c", "d"], disj_t2, [(["a", "d"], "a", "c")]),
    )
    organ = list(range(1, 2001)) + list(range(2000, 0, -1))
    organ_t1 = [[1, v] for v in organ]
    organ_t2 = [[1, 42]]
    suite.add(
        "05_adversarial",
        "organ_pipe",
        format_case(["a", "b"], organ_t1, ["c", "d"], organ_t2, [(["b", "d"], "a", "c")]),
    )

    suite.random_cases(make_random_case, seeds=32, per_seed=1)

    pair_opts = [(1, 1), (1, 2), (2, 1), (2, 2)]
    exh_idx = 0
    for r1_a in pair_opts:
        for r2_a in pair_opts:
            if r1_a <= r2_a:
                t1 = [list(r1_a), list(r2_a)]
                t2 = [[1, 2], [2, 1]]
                suite.add(
                    "07_exhaustive",
                    f"e{exh_idx:02d}",
                    format_case(
                        ["a", "b"],
                        t1,
                        ["c", "d"],
                        t2,
                        [(["a", "b", "c", "d"], "a", "c"), (["d", "b"], "b", "d")],
                    ),
                )
                exh_idx += 1

    max_in_t1 = [[10000 + (r % 40000)] + [10000 + ((r * 7 + j * 131) % 90000) for j in range(9)] for r in range(50000)]
    max_in_t2 = [[50000 + (r % 49999)] + [10000 + ((r * 11 + j * 197) % 90000) for j in range(9)] for r in range(50000)]
    max_in_queries = [(["a0", "b0"], "a0", "b0") for _ in range(10)]
    suite.add("08_max_input", "max_6mb_zero_match", format_case(c1, max_in_t1, c2, max_in_t2, max_in_queries))

    max_out_t1 = [
        [100 + (r * 3 + j * 7) % 900 if j < 6 else 10 + (r * 5 + j * 11) % 90 for j in range(10)]
        for r in range(50000)
    ]
    for r in range(50000):
        max_out_t1[r][0] = 555
    max_out_t2 = [[555 if j == 0 else (100 + j * 111 if j < 6 else 10 + j * 9) for j in range(10)]]
    max_out_queries = [(c1 + c2, "a0", "b0") for _ in range(10)]
    suite.add("09_max_output", "max_36mb_out", format_case(c1, max_out_t1, c2, max_out_t2, max_out_queries))

    fmt_text = (
        "select  join  on\n"
        "3\n"
        "1  2  3\n"
        "2  4  5\n"
        "1  6  7\n"
        "\n"
        "from  a0  0z\n"
        "2\n"
        "1  8  9\n"
        "2  10  11\n"
        "\n"
        "2\n"
        "\n"
        "SELECT select , join , 0z\n"
        "JOIN ON select = from\n"
        "\n"
        "SELECT on, a0\n"
        "JOIN ON join=a0\n"
    )
    suite.add("10_format", "spaces_blanks_keywords", fmt_text)

    long_names_1 = ["col" + "a" * 24 + "1", "col" + "b" * 24 + "2"]
    long_names_2 = ["col" + "c" * 24 + "1", "col" + "d" * 24 + "2"]
    suite.add(
        "10_format",
        "long_col_names",
        format_case(
            long_names_1,
            [[1, 2], [2, 3]],
            long_names_2,
            [[2, 4], [1, 5]],
            [(long_names_1 + long_names_2, long_names_1[0], long_names_2[0])],
        ),
    )

    state_t1 = [[1, 10, 5], [2, 20, 6], [99999, 30, 5], [1, 40, 7]]
    state_t2 = [[1, 100, 5], [99999, 200, 8], [3, 300, 5]]
    suite.add(
        "11_state",
        "ten_switching_queries",
        format_case(
            ["a", "b", "c"],
            state_t1,
            ["x", "y", "z"],
            state_t2,
            [
                (["a", "y"], "a", "x"),
                (["a", "y"], "b", "x"),
                (["a", "y"], "a", "x"),
                (["c", "x", "z"], "c", "z"),
                (["b"], "b", "y"),
                (["a", "b", "c", "x", "y", "z"], "a", "x"),
                (["z", "a"], "c", "z"),
                (["a", "a", "x"], "a", "x"),
                (["y"], "b", "z"),
                (["a", "y"], "a", "x"),
            ],
        ),
    )

    pow_vals = [1, 9, 10, 99, 100, 999, 1000, 9999, 10000, 99999]
    suite.add(
        "12_numeric",
        "powers_of_ten",
        format_case(
            ["a", "b"],
            [[v, 99999 - v + 1] for v in pow_vals],
            ["c", "d"],
            [[v, v] for v in reversed(pow_vals)],
            [(["a", "b", "d"], "a", "c"), (["b", "a", "c"], "a", "c")],
        ),
    )
    mod_vals = [1, 2, 9, 10, 11, 99, 100, 101, 199, 200, 999, 1000, 1099, 9999, 10000, 10001, 99998, 99999]
    suite.add(
        "12_numeric",
        "mod100_boundaries",
        format_case(
            ["a", "b"],
            [[1, v] for v in reversed(mod_vals)],
            ["c", "d"],
            [[1, 100], [1, 99999]],
            [(["b", "d"], "a", "c")],
        ),
    )

    long_t1 = [[1 + (r * 3 + j) % 9 for j in range(10)] for r in range(50000)]
    for r in range(50000):
        long_t1[r][0] = 5
    long_t2 = [[5, 1, 2, 3, 4, 5, 6, 7, 8, 9]]
    long_queries = [([c1[i % 10], c2[(i + 3) % 10]], "a0", "b0") for i in range(10)]
    suite.add("13_long_run", "ten_full_50k_queries", format_case(c1, long_t1, c2, long_t2, long_queries))

    ext_t1 = [[1 + r] + [1 + (r * 5 + j * 13) % 99 for j in range(9)] for r in range(50000)]
    ext_t1[0][1] = 1
    ext_t1[49999][1] = 99999
    ext_t2 = [[1 + (49999 - r)] + [1 + (r * 7 + j * 17) % 99 for j in range(9)] for r in range(50000)]
    ext_t2[0][1] = 99999
    ext_queries = [([c1[i % 10], c2[i % 10]], "a0", "b0") for i in range(10)]
    suite.add("14_extreme", "all_max_combined", format_case(c1, ext_t1, c2, ext_t2, ext_queries))

    env_text = (
        "id1\ta\tb  \r\n"
        "0004   \r\n"
        "01\t02\t03  \r\n"
        "02\t02\t03\r\n"
        "03\t02\t04\r\n"
        "02\t04\t04\r\n"
        "id2\tc\td\r\n"
        "0003\r\n"
        "03\t03\t03\r\n"
        "05\t02\t01\r\n"
        "01\t03\t04\r\n"
        "0002\r\n"
        "SELECT a,b,c  \r\n"
        "JOIN ON id1=d  \r\n"
        "SELECT id2,id1,d\r\n"
        "JOIN ON b=c"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_no_eof_nl", env_text, expected=oracle(env_text), raw=True)

    suite.skip(
        "16_recursion",
        "ADV04H is a flat relational equijoin on two tables with no recursive or tree structure in the statement.",
    )

    mem_t1 = [[1 + r, 99999 - (r % 99999)] + [1] * 8 for r in range(50000)]
    mem_t2 = [[1 + r, 1 + (r * 3) % 99999] + [9] * 8 for r in range(50000)]
    suite.add("17_memory", "max_tables_and_value_range", format_case(c1, mem_t1, c2, mem_t2, [(["a0", "a1", "b1"], "a0", "b0")]))

    suite.skip(
        "18_precision",
        "All table entries are positive integers below 100000 with exact equality joins and no floating-point math.",
    )

    rng_col = random.Random(99991)
    coll_keys = [1, 257, 1009, 1024, 2048, 4096, 8192, 16384, 32768, 65536, 99991, 99999]
    coll_t1 = [[rng_col.choice(coll_keys), rng_col.choice(coll_keys), r + 1] for r in range(200)]
    coll_t2 = [[rng_col.choice(coll_keys), rng_col.choice(coll_keys), r + 1] for r in range(200)]
    suite.add(
        "19_collision",
        "clustered_power_of_two_keys",
        format_case(
            ["a", "b", "c"],
            coll_t1,
            ["x", "y", "z"],
            coll_t2,
            [(["a", "c", "z"], "a", "x"), (["b", "c", "z"], "b", "y"), (["c", "z"], "a", "y")],
        ),
    )

    suite.skip(
        "20_heuristic_trap",
        "The output is uniquely determined by the relational equijoin and lexicographic sort with no greedy choice.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B, out={report['total_output_bytes']}B, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()

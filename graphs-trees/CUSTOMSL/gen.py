#!/usr/bin/env python3
from pathlib import Path
import random
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

ORACLE_C_PATH = Path("/tmp/CUSTOMSL_oracle.c")
ORACLE_BIN_PATH = Path("/tmp/CUSTOMSL_oracle")
ORACLE_C_SRC = chr(35) + "include <stdio.h>\n" + chr(35) + """include <stdlib.h>

int main(void) {
    int count = 0;
    int limit = 0;
    int tax = 0;
    if (scanf("%d %d %d", &count, &limit, &tax) != 3) return 1;
    int *prices = (int *)malloc((size_t)count * sizeof(int));
    int total_sum = 0;
    for (int i = 0; i < count; ++i) {
        if (scanf("%d", &prices[i]) != 1) return 1;
        total_sum += prices[i];
    }
    if (total_sum <= limit) {
        printf("0.00\\n");
        free(prices);
        return 0;
    }
    int stride = limit + 1;
    size_t cells = (size_t)stride * (size_t)stride;
    int inf = total_sum + 1;
    int *cur = (int *)malloc(cells * sizeof(int));
    int *nxt = (int *)malloc(cells * sizeof(int));
    for (size_t i = 0; i < cells; ++i) cur[i] = inf;
    cur[0] = 0;
    int prefix_sum = 0;
    for (int i = 0; i < count; ++i) {
        int price = prices[i];
        int max_sum = prefix_sum + price;
        int cap_bound = max_sum < limit ? max_sum : limit;
        for (int a = 0; a <= cap_bound; ++a) {
            int row = a * stride;
            int rem = max_sum - a;
            int b_bound = rem < limit ? rem : limit;
            for (int b = 0; b <= b_bound; ++b) nxt[row + b] = inf;
        }
        int prev_bound = prefix_sum < limit ? prefix_sum : limit;
        for (int a = 0; a <= prev_bound; ++a) {
            int row = a * stride;
            int rem = prefix_sum - a;
            int b_bound = rem < limit ? rem : limit;
            for (int b = 0; b <= b_bound; ++b) {
                int ov = cur[row + b];
                if (ov >= inf) continue;
                int c = prefix_sum - a - b - ov;
                if (c < 0) c = 0;
                int na = a + price;
                int add_a = na > limit ? na - limit : 0;
                if (na > limit) na = limit;
                int ova = ov + add_a;
                int idxa = na * stride + b;
                if (ova < nxt[idxa]) nxt[idxa] = ova;
                int nb = b + price;
                int add_b = nb > limit ? nb - limit : 0;
                if (nb > limit) nb = limit;
                int ovb = ov + add_b;
                int idxb = row + nb;
                if (ovb < nxt[idxb]) nxt[idxb] = ovb;
                int nc = c + price;
                int add_c = nc > limit ? nc - limit : 0;
                int ovc = ov + add_c;
                int idxc = row + b;
                if (ovc < nxt[idxc]) nxt[idxc] = ovc;
            }
        }
        prefix_sum += price;
        int *swap_ptr = cur;
        cur = nxt;
        nxt = swap_ptr;
        int floor_ov = prefix_sum - 3 * limit;
        if (floor_ov > 0 && cur[limit * stride + limit] == floor_ov) {
            int excess = total_sum - 3 * limit;
            int cents = excess * tax;
            printf("%d.%02d\\n", cents / 100, cents % 100);
            free(cur);
            free(nxt);
            free(prices);
            return 0;
        }
    }
    int best_ov = inf;
    for (int a = 0; a <= limit; ++a) {
        int row = a * stride;
        for (int b = 0; b <= limit; ++b) {
            if (cur[row + b] < best_ov) best_ov = cur[row + b];
        }
    }
    int cents = best_ov * tax;
    printf("%d.%02d\\n", cents / 100, cents % 100);
    free(cur);
    free(nxt);
    free(prices);
    return 0;
}
"""


def ensure_oracle_bin():
    ORACLE_C_PATH.write_text(ORACLE_C_SRC, encoding="utf-8")
    subprocess.run(
        ["gcc", "-O2", str(ORACLE_C_PATH), "-o", str(ORACLE_BIN_PATH)],
        check=True,
    )


def brute_force_excess(prices, limit):
    items = sorted(prices, reverse=True)
    count = len(items)
    best = [sum(items)]

    def dfs(index, sum_one, sum_two, sum_three):
        cur_excess = (
            (sum_one - limit if sum_one > limit else 0)
            + (sum_two - limit if sum_two > limit else 0)
            + (sum_three - limit if sum_three > limit else 0)
        )
        if cur_excess >= best[0]:
            return
        if index == count:
            best[0] = cur_excess
            return
        price = items[index]
        dfs(index + 1, sum_one + price, sum_two, sum_three)
        if sum_two != sum_one:
            dfs(index + 1, sum_one, sum_two + price, sum_three)
        if sum_three != sum_two and sum_three != sum_one:
            dfs(index + 1, sum_one, sum_two, sum_three + price)

    dfs(0, 0, 0, 0)
    return best[0]


def c_oracle(text):
    proc = subprocess.run(
        [str(ORACLE_BIN_PATH)],
        input=text,
        text=True,
        capture_output=True,
        check=True,
    )
    return proc.stdout


def lpt_greedy_excess(prices, limit):
    loads = [0, 0, 0]
    for price in sorted(prices, reverse=True):
        min_idx = 0
        if loads[1] < loads[min_idx]:
            min_idx = 1
        if loads[2] < loads[min_idx]:
            min_idx = 2
        loads[min_idx] += price
    return sum(load - limit for load in loads if load > limit)


def smallest_first_excess(prices, limit):
    loads = [0, 0, 0]
    for price in sorted(prices):
        min_idx = 0
        if loads[1] < loads[min_idx]:
            min_idx = 1
        if loads[2] < loads[min_idx]:
            min_idx = 2
        loads[min_idx] += price
    return sum(load - limit for load in loads if load > limit)


def parse_case(text):
    tokens = text.split()
    item_count = int(tokens[0])
    limit = int(tokens[1])
    tax = int(tokens[2])
    prices = [int(tokens[3 + i]) for i in range(item_count)]
    return item_count, limit, tax, prices


def format_duty(excess, tax):
    cents = excess * tax
    return f"{cents // 100}.{cents % 100:02d}\n"


def format_case(limit, tax, prices):
    lines = [str(len(prices)), f"{limit} {tax}"]
    lines.extend(str(price) for price in prices)
    return "\n".join(lines) + "\n"


def oracle(text):
    item_count, limit, tax, prices = parse_case(text)
    assert item_count == len(prices)
    assert 1 <= item_count <= 100
    assert 1 <= limit <= 500
    assert 1 <= tax <= 200
    assert all(1 <= price <= limit for price in prices)
    if item_count <= 9:
        excess = brute_force_excess(prices, limit)
        expected = format_duty(excess, tax)
        assert c_oracle(format_case(limit, tax, prices)) == expected
        return expected
    return c_oracle(format_case(limit, tax, prices))


def run_self_checks():
    ensure_oracle_bin()
    assert oracle("4\n10 1\n10\n9\n8\n7\n") == "0.05\n"
    assert oracle("6\n9 20\n9\n6\n3\n3\n3\n3\n") == "0.00\n"
    assert c_oracle(format_case(10, 1, [8, 7, 8, 7, 9])) == "0.10\n"
    assert brute_force_excess([8, 7, 8, 7, 9], 10) == 10
    assert brute_force_excess([7, 6, 4, 4, 3, 3, 3], 10) == 0
    assert lpt_greedy_excess([7, 6, 4, 4, 3, 3, 3], 10) > 0
    assert brute_force_excess([1, 2, 3, 4, 6, 7, 7], 10) == 0
    assert smallest_first_excess([1, 2, 3, 4, 6, 7, 7], 10) > 0
    assert c_oracle(format_case(500, 1, [15] * 100)) == "0.10\n"
    assert c_oracle(format_case(500, 1, [14] * 100)) == "0.00\n"
    check_rng = random.Random(999111)
    for _ in range(25):
        count = check_rng.randint(1, 8)
        limit = check_rng.randint(1, 25)
        tax = check_rng.randint(1, 200)
        prices = [check_rng.randint(1, limit) for _ in range(count)]
        assert c_oracle(format_case(limit, tax, prices)) == format_duty(
            brute_force_excess(prices, limit), tax
        )


def generate_exhaustive():
    cases = []
    index = 0
    for first in range(1, 4):
        for second in range(first, 4):
            for third in range(second, 4):
                for fourth in range(third, 4):
                    cases.append((
                        f"n4q3_{index:02d}",
                        format_case(3, 17, [first, second, third, fourth]),
                    ))
                    index += 1
    return cases


def make_random_builder(rng, per_seed):
    pool = [rng.randint(1, 500) for _ in range(per_seed)]
    seed_tag = pool[0] % 8
    if seed_tag < 2:
        count = 1 + (pool[1] % 9)
        limit = 1 + (pool[2] % 40)
        prices = [1 + (pool[3 + i] % limit) for i in range(count)]
    elif seed_tag < 5:
        count = 15 + (pool[1] % 45)
        limit = 20 + (pool[2] % 180)
        prices = [1 + (pool[3 + i] % limit) for i in range(count)]
    elif seed_tag < 7:
        count = 50 + (pool[1] % 51)
        limit = 100 + (pool[2] % 200)
        cap_val = max(1, (3 * limit) // count + 5)
        prices = [1 + (pool[3 + i] % min(limit, cap_val)) for i in range(count)]
    else:
        count = 100
        limit = 500
        prices = [1 + (pool[3 + i] % 500) for i in range(count)]
    tax = 1 + (pool[199] % 200)
    return format_case(limit, tax, prices)


def main():
    run_self_checks()
    suite = Suite(
        "CUSTOMSL",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=412,
        max_output_bytes=9,
    )

    suite.sample("4\n10 1\n10\n9\n8\n7\n")
    suite.add("01_sample", "sample2", "6\n9 20\n9\n6\n3\n3\n3\n3\n")

    suite.add("02_tiny", "n1_q1_a1", format_case(1, 1, [1]))
    suite.add("02_tiny", "n1_q500_a200", format_case(500, 200, [500]))
    suite.add("02_tiny", "n2_q10_a50", format_case(10, 50, [10, 10]))
    suite.add("02_tiny", "n3_q10_a100", format_case(10, 100, [10, 10, 10]))
    suite.add("02_tiny", "n4_q1_a1", format_case(1, 1, [1, 1, 1, 1]))

    suite.add("03_boundary", "q1_n100_a200", format_case(1, 200, [1] * 100))
    suite.add("03_boundary", "q1_n100_a1", format_case(1, 1, [1] * 100))
    suite.add("03_boundary", "q500_n1_a1", format_case(500, 1, [1]))
    suite.add("03_boundary", "q500_n3_exact", format_case(500, 200, [500, 500, 500]))
    suite.add("03_boundary", "q500_n4_plus1", format_case(500, 1, [500, 500, 500, 1]))
    suite.add("03_boundary", "q500_n100_all_1", format_case(500, 199, [1] * 100))

    suite.add("04_structured", "sorted_asc", format_case(100, 17, list(range(1, 31))))
    suite.add("04_structured", "sorted_desc", format_case(100, 17, list(range(30, 0, -1))))
    suite.add("04_structured", "all_equal_15", format_case(500, 10, [15] * 100))
    suite.add("04_structured", "alternating", format_case(100, 25, [99, 2] * 15))
    suite.add("04_structured", "two_clusters", format_case(200, 33, [199] * 4 + [3] * 30))

    suite.add("05_adversarial", "mod29_near_3q", format_case(500, 1, [(i % 29) + 1 for i in range(100)]))
    suite.add("05_adversarial", "mixed_10_22", format_case(500, 199, [10 + (i * 7) % 13 for i in range(100)]))
    suite.add("05_adversarial", "two_499_rest_5", format_case(500, 77, [499, 499] + [5] * 98))
    suite.add("05_adversarial", "all_14_sum_1400", format_case(500, 1, [14] * 100))

    suite.random_cases(make_random_builder, seeds=32, per_seed=200)

    suite.exhaustive_cases(generate_exhaustive)

    max_input_prices = [100 + (i * 4) for i in range(100)]
    suite.add("08_max_input", "all_3digit_412b", format_case(500, 200, max_input_prices))

    suite.add("09_max_output", "max_duty_97000", format_case(500, 200, [500] * 100))

    suite.add("10_format", "blank_lines", "\n4\n\n10   1\n\n10\n9\n8\n7\n\n", raw=True, expected="0.05\n")
    suite.add("10_format", "leading_trailing_spaces", "  4  \n  10   1  \n  10 \n 9  \n  8\n7  \n", raw=True, expected="0.05\n")
    suite.add("10_format", "same_line_tokens", "4 10 1 10 9 8 7\n", raw=True, expected="0.05\n")

    suite.add("11_state", "repeat_sample_variant", format_case(10, 2, [10, 9, 8, 7]))
    suite.add("11_state", "exact_zero_after_big", format_case(9, 20, [3, 3, 3, 3, 6, 9]))

    suite.add("12_numeric", "max_cents_9700000", format_case(500, 200, [500] * 99 + [499]))
    suite.add("12_numeric", "all_499_sum_49900", format_case(500, 200, [499] * 100))
    suite.add("12_numeric", "one_over_a200", format_case(500, 200, [500, 500, 500, 1]))

    suite.add("13_long_run", "dense_sum_1490", format_case(500, 1, [15] * 98 + [10, 10]))
    suite.add("13_long_run", "dense_10_to_20", format_case(500, 13, [10 + (i % 11) for i in range(100)]))
    suite.add("13_long_run", "dense_13_to_17", format_case(500, 99, [13 + (i % 5) for i in range(100)]))

    suite.add("14_extreme", "max_n_q_a_dense", format_case(500, 200, [10 + (i * 3) % 11 for i in range(100)]))
    suite.add("14_extreme", "max_n_q_a_heavy", format_case(500, 200, [498, 497, 496] + [495] * 97))

    suite.add("15_envelope", "no_trailing_newline", "4\n10 1\n10\n9\n8\n7", raw=True, expected="0.05\n")
    suite.add("15_envelope", "crlf", "4\r\n10 1\r\n10\r\n9\r\n8\r\n7\r\n", raw=True, expected="0.05\n")
    suite.add("15_envelope", "tabs_and_zeros", "00004\t\n0010\t0001\n00000000000000000000000000010\n09\n008\n07\n", raw=True, expected="0.05\n")
    suite.add("15_envelope", "blank_separators", "\n   \n4\n\t\n10\t1\n\n10\n\t\n9\n8\n7\n   \n", raw=True, expected="0.05\n")

    suite.skip(
        "16_recursion",
        "Statement bounds N <= 100 with no tree, graph, or recursive structure; the dynamic program is fully iterative.",
    )

    suite.add("17_memory", "full_table_q500", format_case(500, 200, [11 + (i * 5) % 9 for i in range(100)]))

    suite.add("18_precision", "cents_01", format_case(10, 1, [10, 10, 10, 1]))
    suite.add("18_precision", "cents_09", format_case(10, 9, [10, 10, 10, 1]))
    suite.add("18_precision", "cents_10", format_case(10, 10, [10, 10, 10, 1]))
    suite.add("18_precision", "cents_50", format_case(10, 50, [10, 10, 10, 1]))
    suite.add("18_precision", "cents_99", format_case(10, 99, [10, 10, 10, 1]))
    suite.add("18_precision", "cents_100", format_case(10, 100, [10, 10, 10, 1]))
    suite.add("18_precision", "cents_199", format_case(10, 199, [10, 10, 10, 1]))
    suite.add("18_precision", "cents_1000_00", format_case(500, 200, [500, 500, 500, 500]))

    suite.skip(
        "19_collision",
        "Statement gives only N <= 100 integer prices up to Q <= 500, so a flat indexed table replaces every hash container.",
    )

    assert brute_force_excess([7, 6, 4, 4, 3, 3, 3], 10) < lpt_greedy_excess([7, 6, 4, 4, 3, 3, 3], 10)
    suite.add("20_heuristic_trap", "lpt_suboptimal", format_case(10, 100, [7, 6, 4, 4, 3, 3, 3]))
    suite.add("20_heuristic_trap", "two_bins_over_q", format_case(10, 1, [8, 7, 8, 7, 9]))
    assert brute_force_excess([1, 2, 3, 4, 6, 7, 7], 10) < smallest_first_excess([1, 2, 3, 4, 6, 7, 7], 10)
    suite.add("20_heuristic_trap", "smallest_first_trap", format_case(10, 10, [1, 2, 3, 4, 6, 7, 7]))

    suite.write()


if __name__ == "__main__":
    main()

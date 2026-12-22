#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_CASES = 100
MAX_ORDERS = 1000
MAX_SHARES = 1000
MAX_PRICE = 1000

SAMPLE_INPUT = (
    "2\n"
    "6\n"
    "buy 10 shares at 100\n"
    "sell 1 shares at 120\n"
    "sell 20 shares at 110\n"
    "buy 30 shares at 110\n"
    "sell 10 shares at 99\n"
    "buy 1 shares at 120\n"
    "6\n"
    "sell 10 shares at 100\n"
    "buy 1 shares at 80\n"
    "buy 20 shares at 90\n"
    "sell 30 shares at 90\n"
    "buy 10 shares at 101\n"
    "sell 1 shares at 80\n"
)

SAMPLE_EXPECTED = (
    "- 100 -\n"
    "120 100 -\n"
    "110 100 -\n"
    "120 110 110\n"
    "120 100 99\n"
    "- 100 120\n"
    "100 - -\n"
    "100 80 -\n"
    "100 90 -\n"
    "90 80 90\n"
    "100 80 90\n"
    "100 - 80\n"
)


def fmt_case(orders):
    lines = [str(len(orders))]
    for side, shares, price in orders:
        lines.append(f"{side} {shares} shares at {price}")
    return "\n".join(lines)


def fmt_cases(case_list):
    return "\n".join([str(len(case_list))] + [fmt_case(orders) for orders in case_list]) + "\n"


def oracle(text):
    tokens = text.split()
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    out_lines = []
    for _ in range(test_count):
        order_count = int(tokens[pos])
        pos += 1
        buys = []
        sells = []
        last_stock = None
        for _ in range(order_count):
            side = tokens[pos]
            shares = int(tokens[pos + 1])
            price = int(tokens[pos + 4])
            pos += 5
            if side == "buy":
                buys.append([price, shares])
            else:
                sells.append([price, shares])
            while buys and sells:
                best_buy_idx = max(range(len(buys)), key=lambda i: buys[i][0])
                best_sell_idx = min(range(len(sells)), key=lambda i: sells[i][0])
                bid_price = buys[best_buy_idx][0]
                ask_price = sells[best_sell_idx][0]
                if bid_price < ask_price:
                    break
                traded = min(buys[best_buy_idx][1], sells[best_sell_idx][1])
                buys[best_buy_idx][1] -= traded
                sells[best_sell_idx][1] -= traded
                last_stock = ask_price
                if buys[best_buy_idx][1] == 0:
                    buys.pop(best_buy_idx)
                if sells[best_sell_idx][1] == 0:
                    sells.pop(best_sell_idx)
            ask_out = str(min(p for p, _ in sells)) if sells else "-"
            bid_out = str(max(p for p, _ in buys)) if buys else "-"
            stock_out = str(last_stock) if last_stock is not None else "-"
            out_lines.append(f"{ask_out} {bid_out} {stock_out}")
    return "\n".join(out_lines) + "\n"


def fast_oracle(text):
    tokens = text.split()
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    out_lines = []
    for _ in range(test_count):
        order_count = int(tokens[pos])
        pos += 1
        buys = {}
        sells = {}
        last_stock = None
        for _ in range(order_count):
            side = tokens[pos]
            shares = int(tokens[pos + 1])
            price = int(tokens[pos + 4])
            pos += 5
            if side == "buy":
                buys[price] = buys.get(price, 0) + shares
            else:
                sells[price] = sells.get(price, 0) + shares
            if buys and sells:
                best_bid = max(buys)
                best_ask = min(sells)
                while best_bid >= best_ask:
                    buy_qty = buys[best_bid]
                    sell_qty = sells[best_ask]
                    traded = buy_qty if buy_qty < sell_qty else sell_qty
                    last_stock = best_ask
                    if buy_qty == traded:
                        del buys[best_bid]
                    else:
                        buys[best_bid] = buy_qty - traded
                    if sell_qty == traded:
                        del sells[best_ask]
                    else:
                        sells[best_ask] = sell_qty - traded
                    if not buys or not sells:
                        break
                    best_bid = max(buys)
                    best_ask = min(sells)
            ask_out = str(min(sells)) if sells else "-"
            bid_out = str(max(buys)) if buys else "-"
            stock_out = str(last_stock) if last_stock is not None else "-"
            out_lines.append(f"{ask_out} {bid_out} {stock_out}")
    return "\n".join(out_lines) + "\n"


def verify_oracles():
    assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
    assert fast_oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
    cross_text = fmt_cases([
        [
            ("sell", 5, 10),
            ("sell", 5, 20),
            ("sell", 5, 30),
            ("buy", 12, 25),
            ("buy", 10, 30),
        ]
    ])
    assert oracle(cross_text) == fast_oracle(cross_text)
    eq_text = fmt_cases([
        [
            ("buy", 3, 50),
            ("buy", 4, 50),
            ("sell", 2, 50),
            ("sell", 5, 50),
            ("buy", 1, 50),
        ]
    ])
    assert oracle(eq_text) == fast_oracle(eq_text)


def max_input_target():
    return len("100\n") + MAX_CASES * (len("1000\n") + MAX_ORDERS * len("sell 1000 shares at 1000\n"))


def max_output_target():
    per_case = len("1000 - -\n") + len("1000 - 1000\n") + (MAX_ORDERS - 2) * len("1000 999 1000\n")
    return MAX_CASES * per_case


def build_max_input_case():
    block = [("sell", MAX_SHARES, MAX_PRICE)] * MAX_ORDERS
    return fmt_cases([block for _ in range(MAX_CASES)])


def build_max_output_case():
    cases = []
    for case_idx in range(MAX_CASES):
        orders = [
            ("sell", MAX_SHARES, MAX_PRICE),
            ("buy", 1, MAX_PRICE),
        ]
        for step in range(MAX_ORDERS - 2):
            if step == 400 and case_idx % 2 == 1:
                orders.append(("sell", MAX_SHARES, MAX_PRICE))
            elif step % 2 == 0:
                orders.append(("buy", 1, MAX_PRICE - 1))
            else:
                orders.append(("sell", 1, MAX_PRICE))
        cases.append(orders)
    return fmt_cases(cases)


def build_long_run_case():
    cases = []
    for case_idx in range(MAX_CASES):
        orders = []
        base = 400 + (case_idx % 20) * 10
        for step in range(MAX_ORDERS):
            side = "buy" if (step + case_idx) % 2 == 0 else "sell"
            shares = 1 + ((step * 37 + case_idx * 13) % MAX_SHARES)
            if step % 97 == 0:
                price = MAX_PRICE if side == "buy" else 1
            else:
                price = base + ((step * 17 + case_idx * 7) % 120)
            orders.append((side, shares, price))
        cases.append(orders)
    return fmt_cases(cases)


def build_extreme_case():
    cases = []
    for case_idx in range(MAX_CASES):
        orders = []
        for idx in range(499):
            orders.append(("sell", MAX_SHARES, 502 + idx))
        orders.append(("sell", MAX_SHARES, 501))
        for idx in range(498):
            orders.append(("buy", 1 + (idx % 3), 1 + idx))
        if case_idx % 2 == 0:
            orders.append(("buy", MAX_SHARES, MAX_PRICE))
            orders.append(("sell", MAX_SHARES, 1))
        else:
            orders.append(("buy", MAX_SHARES, 501))
            orders.append(("buy", MAX_SHARES, 500))
        cases.append(orders)
    return fmt_cases(cases)


def build_random_block(rng, per_seed):
    case_count = max(3, min(8, per_seed))
    cases = []
    for idx in range(case_count):
        order_count = rng.randint(15, 160)
        mode = (idx + rng.randint(0, 3)) % 4
        if mode == 0:
            lo, hi = 1, MAX_PRICE
        elif mode == 1:
            mid = rng.randint(50, MAX_PRICE - 50)
            lo, hi = mid - 15, mid + 15
        elif mode == 2:
            lo, hi = rng.randint(1, 990), 0
            hi = lo + rng.randint(0, 5)
        else:
            lo, hi = 1, 3
        orders = []
        for _ in range(order_count):
            side = "buy" if rng.random() < 0.5 else "sell"
            if rng.random() < 0.25:
                shares = rng.choice((1, 2, 10, 500, MAX_SHARES))
            else:
                shares = rng.randint(1, 40)
            price = rng.randint(lo, hi)
            orders.append((side, shares, price))
        cases.append(orders)
    return fmt_cases(cases)


def build_exhaustive_groups():
    sides = ("buy", "sell")
    qtys = (1, 2)
    prices = (1, 2)
    all_orders = [(s, q, p) for s in sides for q in qtys for p in prices]
    len1 = [[o] for o in all_orders]
    len2 = [[a, b] for a, b in itertools.product(all_orders, repeat=2)]
    half = len(len2) // 2
    len3_sample = []
    for a in all_orders[:4]:
        for b in all_orders[:4]:
            for c in all_orders[:4]:
                len3_sample.append([a, b, c])
    return [
        ("len1", fmt_cases(len1)),
        ("len2_a", fmt_cases(len2[:half])),
        ("len2_b", fmt_cases(len2[half:])),
        ("len3_sub", fmt_cases(len3_sample)),
    ]


def build_suite():
    verify_oracles()
    suite = Suite(
        "NWERC10H",
        fast_oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_input_target(),
        max_output_bytes=max_output_target(),
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "one_buy", fmt_cases([[("buy", 1, 1)]]))
    suite.add("02_tiny", "one_sell", fmt_cases([[("sell", 1, 1)]]))
    suite.add("02_tiny", "exact_pair", fmt_cases([[("buy", 5, 10), ("sell", 5, 10)]]))
    suite.add("02_tiny", "partial_buy", fmt_cases([[("buy", 7, 10), ("sell", 3, 8)]]))
    suite.add("02_tiny", "partial_sell", fmt_cases([[("sell", 7, 8), ("buy", 3, 10)]]))

    suite.add("03_boundary", "min_max_vals", fmt_cases([[
        ("buy", 1, 1),
        ("sell", 1000, 1000),
        ("buy", 1000, 999),
        ("sell", 1, 2),
        ("buy", 1000, 1000),
        ("sell", 1000, 1),
    ]]))
    suite.add("03_boundary", "spread_one", fmt_cases([[
        ("buy", 10, 500),
        ("sell", 10, 501),
        ("buy", 1, 501),
        ("sell", 1, 500),
        ("sell", 9, 501),
        ("buy", 9, 500),
    ]]))
    suite.add("03_boundary", "single_price_one", fmt_cases([[
        ("buy", 1000, 1),
        ("sell", 1000, 1),
        ("sell", 1, 1),
        ("buy", 2, 1),
        ("sell", 1, 1),
    ]]))
    suite.add("03_boundary", "single_price_max", fmt_cases([[
        ("sell", 1000, 1000),
        ("buy", 999, 1000),
        ("buy", 1, 1000),
        ("buy", 5, 1000),
        ("sell", 5, 1000),
    ]]))

    suite.add("04_structured", "asc_sell_desc_buy", fmt_cases([[
        ("sell", 10, p) for p in range(501, 601)
    ] + [
        ("buy", 10, p) for p in range(600, 500, -1)
    ]]))
    suite.add("04_structured", "desc_sell_asc_buy", fmt_cases([[
        ("sell", 10, p) for p in range(600, 500, -1)
    ] + [
        ("buy", 10, p) for p in range(501, 601)
    ]]))
    suite.add("04_structured", "all_equal_price", fmt_cases([[
        ("buy" if i % 2 == 0 else "sell", (i % 7) + 1, 500) for i in range(200)
    ]]))
    suite.add("04_structured", "all_buys_then_sells", fmt_cases([[
        ("buy", 5, 100 + (i % 50)) for i in range(150)
    ] + [
        ("sell", 8, 149 - (i % 50)) for i in range(150)
    ]]))
    suite.add("04_structured", "all_sells_then_buys", fmt_cases([[
        ("sell", 5, 100 + (i % 50)) for i in range(150)
    ] + [
        ("buy", 8, 100 + (i % 50)) for i in range(150)
    ]]))

    ping_pong = []
    for _ in range(300):
        ping_pong.append(("buy", 1, 1))
        ping_pong.append(("buy", 1, 1000))
        ping_pong.append(("sell", 1, 1000))
    suite.add("05_adversarial", "bid_ping_pong", fmt_cases([ping_pong]))

    ask_ping_pong = []
    for _ in range(300):
        ask_ping_pong.append(("sell", 1, 1000))
        ask_ping_pong.append(("sell", 1, 1))
        ask_ping_pong.append(("buy", 1, 1))
    suite.add("05_adversarial", "ask_ping_pong", fmt_cases([ask_ping_pong]))

    sweep_sell = [("sell", 1, p) for p in range(1, 501)] + [("buy", 500, 1000)]
    suite.add("05_adversarial", "single_buy_sweep", fmt_cases([sweep_sell]))

    sweep_buy = [("buy", 1, p) for p in range(1, 501)] + [("sell", 500, 1)]
    suite.add("05_adversarial", "single_sell_sweep", fmt_cases([sweep_buy]))

    multi_wipe = []
    for round_idx in range(10):
        for offset in range(49):
            multi_wipe.append(("sell", 2, 100 + offset + round_idx))
        multi_wipe.append(("buy", 98, 1000))
        for offset in range(49):
            multi_wipe.append(("buy", 2, 50 + offset))
        multi_wipe.append(("sell", 98, 1))
    suite.add("05_adversarial", "repeated_sweeps", fmt_cases([multi_wipe]))

    suite.random_cases(build_random_block, seeds=32, per_seed=5)

    for label, text in build_exhaustive_groups():
        suite.add("07_exhaustive", label, text)

    suite.add("08_max_input", "all_max_lines", build_max_input_case())
    suite.add("09_max_output", "max_line_width", build_max_output_case())

    suite.add("10_format", "extra_spaces", (
        "\n  2  \n\n"
        "  3 \n"
        "   buy    10   shares   at   100   \n"
        "sell   5  shares  at   90\n\n"
        "  buy  1  shares  at  120\n\n"
        "  1\n"
        "   sell   2   shares   at   50   \n\n"
    ))
    suite.add("10_format", "wide_blank_gaps", (
        "3\n\n\n1\nbuy 4 shares at 200\n\n\n"
        "2\nsell 4 shares at 200\nbuy 1 shares at 200\n\n\n"
        "1\nsell 1 shares at 1\n"
    ))

    suite.add("11_state", "residual_isolation", fmt_cases([
        [("buy", 500, 300), ("sell", 500, 700), ("buy", 10, 700), ("sell", 5, 300)],
        [("buy", 1, 500)],
        [("sell", 1, 500)],
        [("buy", 2, 100), ("sell", 1, 100)],
        [("sell", 2, 200)],
    ]))
    suite.add("11_state", "stock_reset", fmt_cases([
        [("sell", 10, 42), ("buy", 10, 42)],
        [("buy", 1, 999), ("sell", 1, 1000)],
        [("sell", 1, 1), ("buy", 1, 2)],
        [("buy", 1, 50)],
    ]))

    suite.add("12_numeric", "max_volume_one_level", fmt_cases([
        [("sell", 1000, 777)] * 500 + [("buy", 1000, 777)] * 500,
        [("buy", 1000, 1)] * 999 + [("sell", 1000, 1)],
    ]))
    suite.add("12_numeric", "drain_large_pile", fmt_cases([
        [("sell", 1000, 500)] * 400 + [("buy", 500, 600)] * 600,
    ]))

    suite.add("13_long_run", "full_100_cases", build_long_run_case())
    suite.add("14_extreme", "combined_maxima", build_extreme_case())

    suite.add("15_envelope", "leading_zeros_tabs", (
        "002\r\n"
        "0003\r\n"
        "buy\t0010\tshares\tat\t0100 \r\n"
        "sell\t0005\tshares\tat\t0090 \r\n"
        "buy\t0002\tshares\tat\t0095 \r\n"
        "0002\r\n"
        "sell\t0001\tshares\tat\t0001\r\n"
        "buy\t0001\tshares\tat\t1000\r\n"
    ), raw=True)
    suite.add("15_envelope", "no_trailing_nl", (
        "1\n4\n"
        "sell 3 shares at 250\n"
        "buy 1 shares at 300\n"
        "buy 2 shares at 250\n"
        "sell 1 shares at 200"
    ), raw=True)

    suite.skip(
        "16_recursion",
        "Orders are processed iteratively in a flat order book with no tree, graph, or recursion in the statement.",
    )

    suite.add("17_memory", "all_1000_prices", fmt_cases([
        [("buy", 1, p) for p in range(1, 501)] + [("sell", 1, p) for p in range(501, 1001)],
        [("sell", 1, p) for p in range(1000, 500, -1)] + [("buy", 1, p) for p in range(500, 0, -1)],
    ]))
    suite.add("17_memory", "full_sweep_all_levels", fmt_cases([
        [("sell", 1, p) for p in range(2, 1001)] + [("buy", 1000, 1000)],
    ]))

    suite.skip(
        "18_precision",
        "All share counts, prices, and trade quantities are exact integers in [1, 1000] with no division or rounding.",
    )

    pow2_prices = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1000]
    mod32_prices = [1 + 32 * k for k in range(32) if 1 + 32 * k <= 1000]
    suite.add("19_collision", "power_of_two_keys", fmt_cases([[
        ("sell" if i % 2 == 0 else "buy", 1 + (i % 5), pow2_prices[i % len(pow2_prices)])
        for i in range(400)
    ]]))
    suite.add("19_collision", "mod32_cluster", fmt_cases([[
        ("buy" if i % 2 == 0 else "sell", 1 + (i % 9), mod32_prices[i % len(mod32_prices)])
        for i in range(400)
    ]]))

    suite.add("20_heuristic_trap", "trade_at_ask_not_bid", fmt_cases([[
        ("sell", 5, 100),
        ("buy", 5, 200),
        ("buy", 5, 300),
        ("sell", 5, 150),
    ]]))
    suite.add("20_heuristic_trap", "last_deal_not_first", fmt_cases([[
        ("sell", 5, 100),
        ("sell", 5, 120),
        ("sell", 5, 140),
        ("buy", 15, 200),
    ]]))
    suite.add("20_heuristic_trap", "full_sweep_not_one", fmt_cases([[
        ("buy", 4, 300),
        ("buy", 4, 250),
        ("buy", 4, 200),
        ("sell", 10, 100),
    ]]))
    suite.add("20_heuristic_trap", "accumulate_not_overwrite", fmt_cases([[
        ("buy", 10, 100),
        ("buy", 20, 100),
        ("sell", 15, 100),
        ("sell", 15, 100),
    ]]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases ({report['unique_inputs']} unique) "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()

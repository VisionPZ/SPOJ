#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 1000
MAX_M = 100000
MAX_INPUT_TARGET = 900000
MAX_OUTPUT_TARGET = 2300000

SAMPLE_INPUT = (
    "3\n"
    "DROP 100\n"
    "TAKE 50\n"
    "TAKE 20\n"
    "3\n"
    "DROP 3\n"
    "DROP 5\n"
    "TAKE 8\n"
    "0\n"
)

SAMPLE_EXPECTED = (
    "DROP 2 100\n"
    "MOVE 2->1 100\n"
    "TAKE 1 50\n"
    "TAKE 1 20\n"
    "\n"
    "DROP 2 3\n"
    "DROP 2 5\n"
    "MOVE 2->1 8\n"
    "TAKE 1 8\n"
)


def parse_cases(text):
    tokens = text.split()
    cases = []
    pos = 0
    while pos < len(tokens):
        command_count = int(tokens[pos])
        pos += 1
        if command_count == 0:
            break
        commands = []
        for _ in range(command_count):
            kind = tokens[pos]
            count = int(tokens[pos + 1])
            pos += 2
            assert kind in ("DROP", "TAKE"), f"unexpected command {kind}"
            assert count > 0, f"non-positive count {count}"
            commands.append((kind, count))
        cases.append(commands)
    return cases


def push_range(stack, start_id, end_id, step):
    if start_id == end_id:
        return
    if stack:
        prev_start, prev_end, prev_step = stack[-1]
        if prev_step == step and prev_end == start_id:
            stack[-1] = (prev_start, end_id, step)
            return
    stack.append((start_id, end_id, step))


def pop_range(stack, count):
    taken = []
    left = count
    while left > 0:
        assert stack, "popped from empty pile"
        start_id, end_id, step = stack.pop()
        size = abs(end_id - start_id)
        if size <= left:
            taken.append((end_id - step, start_id - step, -step))
            left -= size
        else:
            cut_id = end_id - step * left
            stack.append((start_id, cut_id, step))
            taken.append((end_id - step, cut_id - step, -step))
            left = 0
    return taken


def simulate_and_verify(commands, emitted_lines):
    total_commands = len(commands)
    total_dropped = sum(count for kind, count in commands if kind == "DROP")
    assert len(emitted_lines) <= 6 * total_commands
    total_moves = 0
    piles = {1: [], 2: []}
    pile_sizes = {1: 0, 2: 0}
    next_drop_id = 1
    next_wash_id = 1
    line_idx = 0
    cmd_idx = 0
    pending_kind, pending_left = commands[0]
    while cmd_idx < total_commands:
        assert line_idx < len(emitted_lines), "missing emitted operations"
        parts = emitted_lines[line_idx].split()
        line_idx += 1
        op = parts[0]
        if op == "DROP":
            assert pending_kind == "DROP", "DROP during TAKE command"
            pile = int(parts[1])
            amount = int(parts[2])
            assert pile in (1, 2) and 0 < amount <= pending_left
            total_moves += amount
            end_id = next_drop_id + amount
            push_range(piles[pile], next_drop_id, end_id, 1)
            next_drop_id = end_id
            pile_sizes[pile] += amount
            pending_left -= amount
        elif op == "TAKE":
            assert pending_kind == "TAKE", "TAKE during DROP command"
            pile = int(parts[1])
            amount = int(parts[2])
            assert pile in (1, 2) and 0 < amount <= pending_left
            assert pile_sizes[pile] >= amount
            total_moves += amount
            segments = pop_range(piles[pile], amount)
            pile_sizes[pile] -= amount
            for seg_start, seg_end, seg_step in segments:
                assert seg_step == 1, "plates left out of FIFO order"
                assert seg_start == next_wash_id, "wrong first plate washed"
                next_wash_id = seg_end
            pending_left -= amount
        elif op == "MOVE":
            arrow = parts[1]
            amount = int(parts[2])
            assert arrow in ("1->2", "2->1") and amount > 0
            src = 1 if arrow == "1->2" else 2
            dst = 2 if src == 1 else 1
            assert pile_sizes[src] >= amount
            total_moves += amount
            segments = pop_range(piles[src], amount)
            pile_sizes[src] -= amount
            pile_sizes[dst] += amount
            for seg_start, seg_end, seg_step in segments:
                push_range(piles[dst], seg_start, seg_end, seg_step)
        else:
            raise AssertionError(f"unknown op {op}")
        if pending_left == 0:
            cmd_idx += 1
            if cmd_idx < total_commands:
                pending_kind, pending_left = commands[cmd_idx]
    assert line_idx == len(emitted_lines), "extra emitted lines after commands"
    assert total_moves <= 6 * total_dropped
    assert pile_sizes[1] + pile_sizes[2] == (next_drop_id - next_wash_id)


def simulate_explicit_plates(commands, emitted_lines):
    pile1 = []
    pile2 = []
    next_drop = 1
    next_wash = 1
    line_pos = 0
    for kind, need in commands:
        done = 0
        while done < need:
            parts = emitted_lines[line_pos].split()
            line_pos += 1
            op = parts[0]
            if op == "MOVE":
                src = pile1 if parts[1] == "1->2" else pile2
                dst = pile2 if parts[1] == "1->2" else pile1
                amount = int(parts[2])
                for _ in range(amount):
                    dst.append(src.pop())
            elif op == "DROP":
                assert kind == "DROP"
                target = pile1 if parts[1] == "1" else pile2
                amount = int(parts[2])
                for _ in range(amount):
                    target.append(next_drop)
                    next_drop += 1
                done += amount
            elif op == "TAKE":
                assert kind == "TAKE"
                target = pile1 if parts[1] == "1" else pile2
                amount = int(parts[2])
                for _ in range(amount):
                    plate = target.pop()
                    assert plate == next_wash
                    next_wash += 1
                done += amount
        assert done == need
    assert line_pos == len(emitted_lines)


def solve_case_oracle(commands):
    inbox = deque()
    outbox_count = 0
    inbox_count = 0
    lines = []
    for kind, amount in commands:
        if kind == "DROP":
            inbox.append(amount)
            inbox_count += amount
            lines.append(f"DROP 2 {amount}")
        else:
            left = amount
            if outbox_count > 0:
                take_now = min(left, outbox_count)
                lines.append(f"TAKE 1 {take_now}")
                outbox_count -= take_now
                left -= take_now
            if left > 0:
                moved = sum(inbox)
                assert moved == inbox_count and moved >= left
                inbox.clear()
                inbox_count = 0
                outbox_count = moved
                lines.append(f"MOVE 2->1 {moved}")
                lines.append(f"TAKE 1 {left}")
                outbox_count -= left
    simulate_and_verify(commands, lines)
    total_dropped = sum(count for kind, count in commands if kind == "DROP")
    if total_dropped <= 3000:
        simulate_explicit_plates(commands, lines)
    return lines


def oracle(text):
    cases = parse_cases(text)
    blocks = ["\n".join(solve_case_oracle(commands)) for commands in cases]
    if not blocks:
        return ""
    return "\n\n".join(blocks) + "\n"


def format_case(commands):
    return "\n".join([str(len(commands))] + [f"{kind} {count}" for kind, count in commands])


def format_suite(cases, tail="0\n"):
    return "\n".join(format_case(commands) for commands in cases) + "\n" + tail


def make_worst_split_case(command_count=MAX_N, batch_size=200):
    assert command_count % 2 == 0 and command_count >= 4
    half = batch_size // 2
    commands = [("DROP", batch_size), ("TAKE", half)]
    pairs = (command_count - 2) // 2
    for _ in range(pairs):
        commands.append(("DROP", batch_size))
        commands.append(("TAKE", batch_size))
    assert sum(count for kind, count in commands if kind == "DROP") <= MAX_M
    return commands


def make_max_input_case(command_count=MAX_N, batch_size=199):
    commands = []
    for _ in range(command_count // 2):
        commands.append(("DROP", batch_size))
        commands.append(("TAKE", batch_size))
    if len(commands) < command_count:
        commands.append(("DROP", 1))
    return commands


def make_random_block(rng, per_seed):
    cases = []
    generated = 0
    mode = rng.randrange(4)
    while generated < per_seed:
        remaining = max(1, per_seed - generated)
        if mode == 0:
            n_ops = min(remaining, rng.randint(1, 25))
            max_step = 10
        elif mode == 1:
            n_ops = min(remaining, rng.randint(5, 40))
            max_step = 500
        elif mode == 2:
            n_ops = min(remaining, rng.randint(1, 60))
            max_step = 5000
        else:
            n_ops = min(remaining, rng.randint(10, 50))
            max_step = 50
        commands = []
        on_table = 0
        dropped_total = 0
        for step in range(n_ops):
            can_drop = dropped_total < MAX_M
            if not can_drop and on_table == 0:
                break
            if on_table == 0 or (can_drop and rng.random() < 0.55):
                budget = MAX_M - dropped_total
                limit = min(max_step, budget)
                if rng.random() < 0.1 and budget >= 1:
                    amount = rng.randint(1, min(budget, max_step * 4))
                else:
                    amount = rng.randint(1, limit)
                commands.append(("DROP", amount))
                on_table += amount
                dropped_total += amount
            else:
                if rng.random() < 0.2:
                    amount = on_table
                elif rng.random() < 0.2:
                    amount = 1
                else:
                    amount = rng.randint(1, min(on_table, max_step))
                commands.append(("TAKE", amount))
                on_table -= amount
        if commands:
            cases.append(commands)
            generated += len(commands)
    return format_suite(cases)


def generate_exhaustive_groups():
    groups = []
    combined_small = []
    for length in range(1, 3):
        for mask in range(1 << length):
            commands = []
            balance = 0
            ok = True
            for bit in range(length):
                if (mask >> bit) & 1:
                    commands.append(("DROP", 1))
                    balance += 1
                else:
                    if balance == 0:
                        ok = False
                        break
                    commands.append(("TAKE", 1))
                    balance -= 1
            if ok:
                combined_small.append(commands)
    groups.append(("len1_and_2_unit", format_suite(combined_small)))
    for length in range(3, 7):
        cases = []
        for mask in range(1 << length):
            commands = []
            balance = 0
            ok = True
            for bit in range(length):
                if (mask >> bit) & 1:
                    commands.append(("DROP", 1))
                    balance += 1
                else:
                    if balance == 0:
                        ok = False
                        break
                    commands.append(("TAKE", 1))
                    balance -= 1
            if ok:
                cases.append(commands)
        if cases:
            groups.append((f"len{length}_unit", format_suite(cases)))
    cases_len3 = []
    for mask in range(1 << 3):
        for v0 in (1, 2, 3):
            for v1 in (1, 2, 3):
                for v2 in (1, 2, 3):
                    vals = (v0, v1, v2)
                    commands = []
                    balance = 0
                    ok = True
                    for bit in range(3):
                        if (mask >> bit) & 1:
                            commands.append(("DROP", vals[bit]))
                            balance += vals[bit]
                        else:
                            if balance < vals[bit]:
                                ok = False
                                break
                            commands.append(("TAKE", vals[bit]))
                            balance -= vals[bit]
                    if ok:
                        cases_len3.append(commands)
    groups.append(("len3_vals1to3", format_suite(cases_len3)))
    return groups


def verify_known_oracles():
    assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
    assert oracle("1\nDROP 1\n0\n") == "DROP 2 1\n"
    assert oracle("2\nDROP 5\nTAKE 5\n0\n") == "DROP 2 5\nMOVE 2->1 5\nTAKE 1 5\n"
    assert oracle("4\nDROP 4\nTAKE 1\nDROP 6\nTAKE 5\n0\n") == (
        "DROP 2 4\nMOVE 2->1 4\nTAKE 1 1\nDROP 2 6\nTAKE 1 3\nMOVE 2->1 6\nTAKE 1 2\n"
    )
    assert oracle("0\n") == ""


def build_suite():
    verify_known_oracles()
    suite = Suite(
        "RESTAURN",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_drop", format_suite([[("DROP", 1)]]))
    suite.add("02_tiny", "drop_take_one", format_suite([[("DROP", 1), ("TAKE", 1)]]))
    suite.add("02_tiny", "drop_max_take_one", format_suite([[("DROP", MAX_M), ("TAKE", 1)]]))
    suite.add("02_tiny", "drop_max_take_max", format_suite([[("DROP", MAX_M), ("TAKE", MAX_M)]]))
    suite.add("02_tiny", "drain_and_refill", format_suite([[("DROP", 1), ("TAKE", 1), ("DROP", 1)]]))

    suite.add("03_boundary", "single_max_drop", format_suite([[("DROP", MAX_M)]]))
    suite.add("03_boundary", "max_n_all_drops", format_suite([[("DROP", 1)] * MAX_N]))
    suite.add(
        "03_boundary",
        "max_n_many_drops_one_take",
        format_suite([[("DROP", 1)] * (MAX_N - 1) + [("TAKE", MAX_N - 1)]]),
    )
    suite.add(
        "03_boundary",
        "max_n_one_drop_many_takes",
        format_suite([[("DROP", MAX_N - 1)] + [("TAKE", 1)] * (MAX_N - 1)]),
    )
    suite.add(
        "03_boundary",
        "max_n_exact_max_m_pairs",
        format_suite([make_max_input_case(MAX_N, 200)]),
    )
    suite.add(
        "03_boundary",
        "exact_split_boundary",
        format_suite([[("DROP", 50), ("TAKE", 25), ("DROP", 50), ("TAKE", 25), ("TAKE", 25), ("TAKE", 25)]]),
    )

    suite.add(
        "04_structured",
        "increasing_drops_then_takes",
        format_suite([[("DROP", i) for i in range(1, 101)] + [("TAKE", i) for i in range(1, 101)]]),
    )
    suite.add(
        "04_structured",
        "decreasing_drops_then_takes",
        format_suite([[("DROP", i) for i in range(100, 0, -1)] + [("TAKE", i) for i in range(100, 0, -1)]]),
    )
    suite.add(
        "04_structured",
        "alternating_unit_max_n",
        format_suite([[("DROP", 1), ("TAKE", 1)] * (MAX_N // 2)]),
    )
    suite.add(
        "04_structured",
        "sawtooth_waves",
        format_suite([
            [("DROP", 10)] * 50 + [("TAKE", 7)] * 50 + [("DROP", 15)] * 40 + [("TAKE", 12)] * 40
        ]),
    )
    suite.add(
        "04_structured",
        "fibonacci_batches",
        format_suite([[
            ("DROP", 1), ("DROP", 1), ("DROP", 2), ("DROP", 3), ("DROP", 5),
            ("DROP", 8), ("DROP", 13), ("DROP", 21), ("DROP", 34), ("DROP", 55),
            ("TAKE", 1), ("TAKE", 2), ("TAKE", 5), ("TAKE", 13), ("TAKE", 34),
            ("TAKE", 88),
        ]]),
    )
    suite.add(
        "04_structured",
        "strict_alternating_growing",
        format_suite([
            [op for i in range(1, 201) for op in (("DROP", i), ("TAKE", i))]
        ]),
    )

    suite.add("05_adversarial", "every_take_splits_move", format_suite([make_worst_split_case(MAX_N, 200)]))
    suite.add(
        "05_adversarial",
        "huge_drop_tiny_takes",
        format_suite([[("DROP", MAX_M)] + [("TAKE", 1)] * (MAX_N - 1)]),
    )
    suite.add(
        "05_adversarial",
        "tiny_drops_huge_final_drop_take",
        format_suite([[("DROP", 1)] * 499 + [("DROP", MAX_M - 499), ("TAKE", MAX_M)]]),
    )
    suite.add(
        "05_adversarial",
        "leave_one_on_pile_one",
        format_suite([
            [("DROP", 101), ("TAKE", 100)] + [("DROP", 100), ("TAKE", 100)] * 400
        ]),
    )
    suite.add(
        "05_adversarial",
        "flip_after_huge_pile_two",
        format_suite([[("DROP", 1), ("TAKE", 1), ("DROP", 1), ("DROP", MAX_M - 2), ("TAKE", 2), ("TAKE", MAX_M - 3)]]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    for label, text in generate_exhaustive_groups():
        suite.add("07_exhaustive", label, text)

    max_in_case = make_max_input_case(MAX_N, 199)
    suite.add("08_max_input", "hundred_two_max_n_cases", format_suite([max_in_case] * 102))

    worst_out_case = make_worst_split_case(MAX_N, 200)
    suite.add("09_max_output", "hundred_worst_split_cases", format_suite([worst_out_case] * 100))

    suite.add(
        "10_format",
        "extra_blank_lines",
        "\n\n3\nDROP 10\nTAKE 4\nTAKE 6\n\n\n2\nDROP 7\nTAKE 3\n\n\n0\n\n",
    )
    suite.add(
        "10_format",
        "extra_spaces_between_tokens",
        "  3  \n  DROP    10  \n  TAKE   4 \n   TAKE   6  \n 0 \n",
    )
    suite.add(
        "10_format",
        "repeated_identical_cases",
        format_suite([[("DROP", 12), ("TAKE", 5), ("DROP", 8), ("TAKE", 15)]] * 20),
    )
    suite.add(
        "10_format",
        "blank_lines_inside_case",
        "4\n\nDROP 9\n\nTAKE 4\n\nDROP 3\n\nTAKE 8\n\n0\n",
    )

    suite.add(
        "11_state",
        "full_pile_one_then_tiny",
        format_suite([[("DROP", MAX_M), ("TAKE", 1)], [("DROP", 1), ("TAKE", 1)]]),
    )
    suite.add(
        "11_state",
        "full_pile_two_then_tiny",
        format_suite([[("DROP", MAX_M)], [("DROP", 2), ("TAKE", 2)]]),
    )
    suite.add(
        "11_state",
        "alternating_leftovers_and_drains",
        format_suite([
            [("DROP", 500), ("TAKE", 100)],
            [("DROP", 10), ("TAKE", 5), ("DROP", 10), ("TAKE", 15)],
            [("DROP", 300)],
            [("DROP", 7), ("TAKE", 7)],
        ]),
    )

    suite.add(
        "12_numeric",
        "sum_exact_max_m_units",
        format_suite([[("DROP", 1000)] * 100 + [("TAKE", 100000)]]),
    )
    suite.add(
        "12_numeric",
        "max_minus_one_and_one",
        format_suite([[("DROP", MAX_M - 1), ("DROP", 1), ("TAKE", MAX_M - 1), ("TAKE", 1)]]),
    )
    suite.add(
        "12_numeric",
        "powers_of_ten",
        format_suite([[
            ("DROP", 1), ("DROP", 10), ("DROP", 100), ("DROP", 1000), ("DROP", 10000),
            ("TAKE", 1), ("TAKE", 10), ("TAKE", 100), ("TAKE", 1000), ("TAKE", 10000),
        ]]),
    )
    suite.add(
        "12_numeric",
        "two_halves_exact_max_m",
        format_suite([[("DROP", 50000), ("DROP", 50000), ("TAKE", 25000), ("TAKE", 50000), ("TAKE", 25000)]]),
    )

    long_run_case = make_worst_split_case(MAX_N, 196)
    suite.add("13_long_run", "hundred_four_split_cases", format_suite([long_run_case] * 104))
    unit_max_case = [("DROP", 1), ("TAKE", 1)] * 500
    suite.add("13_long_run", "hundred_unit_max_n_cases", format_suite([unit_max_case] * 100))

    extreme_input = (
        "\n\n".join(
            format_case(make_worst_split_case(MAX_N, 200 if idx % 2 == 0 else 198))
            for idx in range(100)
        )
        + "\n\n0\n"
    )
    suite.add("14_extreme", "combined_max_cases_splits_and_blanks", extreme_input)

    crlf_input = SAMPLE_INPUT.replace("\n", "\r\n")
    suite.add("15_envelope", "crlf_line_endings", crlf_input, expected=SAMPLE_EXPECTED, raw=True)
    no_eof_nl = "3\nDROP 12\nTAKE 7\nTAKE 5\n0"
    suite.add("15_envelope", "no_trailing_newline", no_eof_nl, expected=oracle(no_eof_nl), raw=True)
    leading_zeros = "0003\nDROP 00100\nTAKE 00040\nTAKE 00060\n0000\n"
    suite.add("15_envelope", "leading_zeros", leading_zeros, expected=oracle(leading_zeros), raw=True)
    tabs_and_trailing = "\t4 \t\r\nDROP\t009  \r\n\tTAKE\t4\t\r\nDROP\t5 \r\nTAKE\t10 \r\n0 \t"
    suite.add("15_envelope", "tabs_crlf_trailing_spaces", tabs_and_trailing, expected=oracle(tabs_and_trailing), raw=True)

    suite.skip(
        "16_recursion",
        "Statement defines a flat sequence of DROP and TAKE commands with no tree, graph, or nested structure, so the algorithm is purely iterative.",
    )
    mem_cases = [make_max_input_case(MAX_N, 197)] * 105
    suite.add("17_memory", "multi_chunk_input_and_output_buffers", format_suite(mem_cases))
    suite.skip(
        "18_precision",
        "Statement uses only exact positive integer plate counts with no division, ratios, or floating-point values anywhere in input or output.",
    )
    suite.skip(
        "19_collision",
        "Statement has only two fixed piles and two command words DROP and TAKE with no keys, sets, or hash lookups required.",
    )
    trap_case = [
        ("DROP", 100), ("TAKE", 50), ("DROP", 100), ("TAKE", 60),
        ("DROP", 1), ("TAKE", 90), ("DROP", 50), ("TAKE", 51),
    ]
    suite.add("20_heuristic_trap", "partial_move_and_nonempty_pile_one", format_suite([trap_case]))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases "
        f"({report['unique_inputs']} unique), "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()

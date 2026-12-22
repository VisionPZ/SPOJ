#!/usr/bin/env python3
import itertools
import math
import random
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def compose_perm(first, second):
    return [second[pos] for pos in first]


def perm_power(perm, exponent):
    size = len(perm)
    result = list(range(size))
    base = list(perm)
    rem = exponent
    while rem > 0:
        if rem & 1:
            result = compose_perm(result, base)
        rem >>= 1
        if rem:
            base = compose_perm(base, base)
    return result


def encode_message_direct(perm, steps, message):
    size = len(perm)
    padded = list(message[:size])
    if len(padded) < size:
        padded.extend([" "] * (size - len(padded)))
    for _ in range(steps):
        nxt = [" "] * size
        for src in range(size):
            nxt[perm[src]] = padded[src]
        padded = nxt
    return "".join(padded)


def oracle(text):
    data = text
    length = len(data)
    pos = 0
    out_lines = []

    def skip_ws():
        nonlocal pos
        while pos < length and data[pos] in " \t\r\n":
            pos += 1

    def skip_hspace():
        nonlocal pos
        while pos < length and data[pos] in " \t":
            pos += 1

    def skip_eol():
        nonlocal pos
        if pos < length and data[pos] == "\r":
            pos += 1
            if pos < length and data[pos] == "\n":
                pos += 1
        elif pos < length and data[pos] == "\n":
            pos += 1

    def skip_to_eol():
        nonlocal pos
        while pos < length and data[pos] not in "\r\n":
            pos += 1
        skip_eol()

    def read_int():
        nonlocal pos
        skip_ws()
        start = pos
        while pos < length and "0" <= data[pos] <= "9":
            pos += 1
        if pos == start:
            return None
        return int(data[start:pos])

    while True:
        skip_ws()
        if pos >= length:
            break
        block_size = read_int()
        if not block_size:
            break
        perm = [read_int() - 1 for _ in range(block_size)]
        skip_hspace()
        skip_eol()
        while True:
            skip_ws()
            if pos >= length:
                break
            start = pos
            while pos < length and "0" <= data[pos] <= "9":
                pos += 1
            if pos == start:
                skip_to_eol()
                break
            repeat_count = int(data[start:pos])
            if repeat_count == 0:
                skip_to_eol()
                break
            if pos < length and data[pos] == " ":
                pos += 1
            msg_start = pos
            while pos < length and data[pos] not in "\r\n":
                pos += 1
            msg = data[msg_start:pos]
            skip_eol()
            padded = msg[:block_size].ljust(block_size, " ")
            mapping = perm_power(perm, repeat_count)
            encoded = [" "] * block_size
            for src in range(block_size):
                encoded[mapping[src]] = padded[src]
            out_lines.append("".join(encoded))
        out_lines.append("")

    return "\n".join(out_lines) + ("\n" if out_lines else "")


def verify_oracle():
    sample_in = (
        "10\n"
        "4 5 3 7 2 8 1 6 10 9\n"
        "1 Hello Bob\n"
        "1995 CERC\n"
        "0\n"
        "0\n"
    )
    assert oracle(sample_in) == "BolHeol  b\nC RCE     \n\n"
    test_perm = [3, 4, 2, 6, 1, 7, 0, 5, 9, 8]
    for step in range(1, 16):
        msg = "AbCdEfGhIj"
        expected = encode_message_direct(test_perm, step, msg)
        mapped = perm_power(test_perm, step)
        got = [""] * len(test_perm)
        for src in range(len(test_perm)):
            got[mapped[src]] = msg[src]
        assert "".join(got) == expected
    lcm_order = math.lcm(3, 2, 1, 2, 2)
    assert perm_power(test_perm, lcm_order) == list(range(10))
    assert oracle("1\n1\n0\n0\n") == "\n"


def format_block(perm, pairs, sep="\n"):
    lines = [str(len(perm)), " ".join(str(val + 1) for val in perm)]
    for repeat_count, msg in pairs:
        lines.append(f"{repeat_count} {msg}")
    lines.append("0")
    return sep.join(lines) + sep


def finish_blocks(blocks, sep="\n", trailer="0"):
    return "".join(blocks) + trailer + sep


def cycle_perm(lengths):
    perm = []
    offset = 0
    for length in lengths:
        for idx in range(length):
            perm.append(offset + ((idx + 1) % length))
        offset += length
    return perm


def landau_perm_200():
    lengths = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    lengths.append(200 - sum(lengths))
    return cycle_perm(lengths)


def distinct_cycle_perm_200():
    lengths = list(range(1, 20))
    lengths.append(200 - sum(lengths))
    return cycle_perm(lengths)


def rand_ascii(rng, length):
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?,.:;-+*/()[]{}<>@#$%^&=_~`'\" "
    return "".join(rng.choice(alphabet) for _ in range(length))


def main():
    verify_oracle()
    root = Path(__file__).resolve().parent
    max_input_target = 500000
    max_output_target = 500000
    suite = Suite(
        "CIPHERJ",
        oracle,
        root,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    sample = (
        "10\n"
        "4 5 3 7 2 8 1 6 10 9\n"
        "1 Hello Bob\n"
        "1995 CERC\n"
        "0\n"
        "0\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "n1_single", finish_blocks([format_block([0], [(1, "A"), (99, "")])]))
    suite.add("02_tiny", "n1_empty_block", finish_blocks([format_block([0], [])]))
    suite.add("02_tiny", "n2_identity", finish_blocks([format_block([0, 1], [(1, "ab"), (2, "x"), (5, " ")])]))
    suite.add("02_tiny", "n2_swap", finish_blocks([format_block([1, 0], [(1, "ab"), (2, "ab"), (3, "a")])]))

    rng_edge = random.Random(20260301)
    perm_200_cycle = cycle_perm([200])
    perm_200_rand = list(range(200))
    rng_edge.shuffle(perm_200_rand)
    suite.add(
        "03_boundary",
        "n200_k1_exact",
        finish_blocks([
            format_block(perm_200_cycle, [
                (1, rand_ascii(rng_edge, 200)),
                (199, rand_ascii(rng_edge, 200)),
                (200, rand_ascii(rng_edge, 200)),
                (201, rand_ascii(rng_edge, 200)),
            ])
        ]),
    )
    suite.add(
        "03_boundary",
        "n200_empty_and_single",
        finish_blocks([
            format_block(perm_200_rand, [
                (1, ""),
                (2, "Z"),
                (200, " "),
                (2147483647, "Q" * 200),
            ])
        ]),
    )
    suite.add(
        "03_boundary",
        "n1_large_k",
        finish_blocks([format_block([0], [(2147483647, "X"), (10**18, "Y")])]),
    )
    suite.add(
        "03_boundary",
        "n199_n200",
        finish_blocks([
            format_block(cycle_perm([199]), [(198, rand_ascii(rng_edge, 199)), (199, rand_ascii(rng_edge, 1))]),
            format_block(cycle_perm([1, 199]), [(199, rand_ascii(rng_edge, 200)), (398, rand_ascii(rng_edge, 100))]),
        ]),
    )
    suite.add(
        "03_boundary",
        "only_empty_blocks",
        finish_blocks([
            format_block([0], []),
            format_block([1, 0], []),
            format_block(perm_200_cycle, []),
        ]),
    )

    msg200 = "".join(chr(33 + (idx % 90)) for idx in range(200))
    suite.add(
        "04_structured",
        "identity_200",
        finish_blocks([format_block(list(range(200)), [(1, msg200), (1000003, msg200[:150]), (7, "")])]),
    )
    suite.add(
        "04_structured",
        "reverse_200",
        finish_blocks([format_block(list(range(199, -1, -1)), [(1, msg200), (2, msg200), (3, msg200[:99])])]),
    )
    suite.add(
        "04_structured",
        "shift_by_one",
        finish_blocks([format_block(cycle_perm([200]), [(1, msg200), (50, msg200), (199, msg200), (200, msg200)])]),
    )
    suite.add(
        "04_structured",
        "involution_100_pairs",
        finish_blocks([format_block(cycle_perm([2] * 100), [(1, msg200), (2, msg200), (10**18 + 1, msg200)])]),
    )
    suite.add(
        "04_structured",
        "fixed_points_and_cycles",
        finish_blocks([format_block(cycle_perm([1] * 100 + [100]), [(1, msg200), (99, msg200), (100, msg200)])]),
    )

    landau = landau_perm_200()
    distinct = distinct_cycle_perm_200()
    suite.add(
        "05_adversarial",
        "landau_cycles_200",
        finish_blocks([
            format_block(
                landau,
                [
                    (1, msg200),
                    (2 * 3 * 5 * 7 * 11 * 13 * 17 * 19 * 23 * 29 * 31 * 37, msg200),
                    (2 * 3 * 5 * 7 * 11 * 13 * 17 * 19 * 23 * 29 * 31 * 37 - 1, msg200),
                    (10**18 + 7, msg200),
                    (10**40 + 1234567890123456789, msg200),
                ],
            )
        ]),
    )
    suite.add(
        "05_adversarial",
        "distinct_cycle_lengths",
        finish_blocks([
            format_block(
                distinct,
                [
                    (math.lcm(*range(1, 20)), msg200),
                    (math.lcm(*range(1, 20)) - 1, msg200),
                    (10**25 + 999999, msg200),
                ],
            )
        ]),
    )
    suite.add(
        "05_adversarial",
        "many_two_cycles_huge_k",
        finish_blocks([
            format_block(
                cycle_perm([2] * 100),
                [(int("9" * 300) + idx, msg200) for idx in range(20)],
            )
        ]),
    )

    def make_random_block(rng, per_seed):
        blocks = []
        remaining = per_seed
        while remaining > 0:
            count = min(remaining, rng.randint(1, 40))
            remaining -= count
            size = rng.choice([1, 2, 3, 5, 10, 20, 50, 100, 199, 200, rng.randint(1, 200)])
            perm = list(range(size))
            rng.shuffle(perm)
            pairs = []
            for _ in range(count):
                kind = rng.randint(0, 4)
                if kind == 0:
                    repeat_count = rng.randint(1, 50)
                elif kind == 1:
                    repeat_count = rng.randint(1, 2147483647)
                elif kind == 2:
                    repeat_count = rng.randint(1, 10**18)
                elif kind == 3:
                    repeat_count = rng.randint(10**19, 10**35)
                else:
                    repeat_count = rng.randint(1, size * 3)
                msg_len = rng.choice([0, 1, size, rng.randint(0, size)])
                pairs.append((repeat_count, rand_ascii(rng, msg_len)))
            blocks.append(format_block(perm, pairs))
        return finish_blocks(blocks)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        cases = []
        for size in (1, 2, 3, 4):
            blocks = []
            base_msg = "".join(chr(ord("A") + idx) for idx in range(size))
            for perm in itertools.permutations(range(size)):
                pairs = []
                for step in range(1, 6):
                    pairs.append((step, base_msg))
                pairs.append((1, base_msg[: max(0, size - 1)]))
                pairs.append((size + 1, ""))
                blocks.append(format_block(list(perm), pairs))
            cases.append((f"all_n{size}", finish_blocks(blocks)))
        return cases

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20260801)
    max_in_blocks = []
    total_in_bytes = 0
    while total_in_bytes < 520000:
        perm = list(range(200))
        rng_max.shuffle(perm)
        pairs = [(rng_max.randint(10**10, 10**18), rand_ascii(rng_max, 200)) for _ in range(120)]
        block_text = format_block(perm, pairs)
        max_in_blocks.append(block_text)
        total_in_bytes += len(block_text.encode("utf-8"))
    suite.add("08_max_input", "max_input_520k", finish_blocks(max_in_blocks))

    rng_out = random.Random(20260901)
    max_out_blocks = []
    total_out_est = 0
    while total_out_est < 530000:
        perm = list(range(200))
        rng_out.shuffle(perm)
        pairs = [(rng_out.randint(1, 2000000), rand_ascii(rng_out, rng_out.randint(0, 15))) for _ in range(150)]
        block_text = format_block(perm, pairs)
        max_out_blocks.append(block_text)
        total_out_est += len(pairs) * 201 + 1
    suite.add("09_max_output", "max_output_530k", finish_blocks(max_out_blocks))

    suite.add(
        "10_format",
        "leading_trailing_spaces",
        finish_blocks([
            format_block(
                [3, 4, 2, 6, 1, 7, 0, 5, 9, 8],
                [
                    (1, "   abc"),
                    (1, "abc   "),
                    (1, "   "),
                    (1, ""),
                    (2, "a  b  c  d"),
                    (3, "1234567890"),
                ],
            )
        ]),
    )
    suite.add(
        "10_format",
        "crlf_and_blank_lines",
        "10\r\n4 5 3 7 2 8 1 6 10 9\r\n1 Hello Bob\r\n1995 CERC\r\n0\r\n\r\n\r\n3\r\n2 3 1\r\n1 xyz\r\n2 a b\r\n0\r\n\r\n0\r\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "symbols_and_quotes",
        finish_blocks([
            format_block(
                cycle_perm([5, 7, 11]),
                [
                    (1, "!@$%^&*()_+-=[]{}|;:'\""),
                    (7, ",.<>/?`~\\ 12345"),
                    (13, "tabs\tand\tspaces "),
                ],
            )
        ]),
    )
    suite.add(
        "10_format",
        "repeated_identical_blocks",
        finish_blocks([sample[:-2]] * 5),
    )

    state_blocks = []
    rng_state = random.Random(20261101)
    for size in [200, 1, 199, 2, 150, 3, 200, 1, 50, 200]:
        perm = list(range(size))
        rng_state.shuffle(perm)
        pairs = [
            (rng_state.randint(1, 10**18), rand_ascii(rng_state, size)),
            (rng_state.randint(10**20, 10**40), rand_ascii(rng_state, max(0, size - 5))),
            (1, ""),
        ]
        state_blocks.append(format_block(perm, pairs))
    suite.add("11_state", "alternating_sizes", finish_blocks(state_blocks))
    suite.add(
        "11_state",
        "tiny_after_huge",
        finish_blocks([
            format_block(landau, [(10**50 + 17, "A" * 200), (1, "B" * 200)]),
            format_block([1, 2, 0], [(1, "xyz"), (2, "xyz"), (3, "xyz")]),
            format_block([0], [(10**50, "W")]),
        ]),
    )

    suite.add(
        "12_numeric",
        "u32_u64_boundaries",
        finish_blocks([
            format_block(
                landau,
                [
                    (2**31 - 1, msg200),
                    (2**31, msg200),
                    (2**32 - 1, msg200),
                    (2**32, msg200),
                    (10**18 - 1, msg200),
                    (10**18, msg200),
                    (10**18 + 1, msg200),
                    (2**63 - 1, msg200),
                    (2**64 - 1, msg200),
                    (2**64, msg200),
                ],
            )
        ]),
    )
    suite.add(
        "12_numeric",
        "very_large_k",
        finish_blocks([
            format_block(
                distinct,
                [
                    (10**19, msg200),
                    (10**50 + 12345, msg200),
                    (10**200 + 987654321, msg200),
                    (10**500 + 7, msg200),
                ],
            )
        ]),
    )
    suite.add(
        "12_numeric",
        "power_of_ten_minus_one",
        finish_blocks([
            format_block(
                cycle_perm([3, 7, 11, 13, 17, 19, 23, 29, 31, 47]),
                [(10**deg - 1, msg200) for deg in (1, 9, 10, 17, 18, 19, 20, 40)],
            )
        ]),
    )

    rng_long = random.Random(20261301)
    long_blocks = []
    for _ in range(50):
        perm = list(landau)
        rng_long.shuffle(perm)
        pairs = [
            (rng_long.randint(10**20, 10**35), rand_ascii(rng_long, 200))
            if idx % 2 == 0
            else (rng_long.randint(10**12, 2**63 - 1), rand_ascii(rng_long, 200))
            for idx in range(50)
        ]
        long_blocks.append(format_block(perm, pairs))
    suite.add("13_long_run", "50_blocks_landau_large_k", finish_blocks(long_blocks))

    rng_ext = random.Random(20261401)
    ext_blocks = []
    for _ in range(26):
        perm = list(landau)
        rng_ext.shuffle(perm)
        pairs = [
            (int("9" * 120) - idx * 37, rand_ascii(rng_ext, 200))
            for idx in range(100)
        ]
        ext_blocks.append(format_block(perm, pairs))
    suite.add("14_extreme", "max_n_landau_huge_k_500k", finish_blocks(ext_blocks))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "10\n4 5 3 7 2 8 1 6 10 9\n1 Hello Bob\n1995 CERC\n0\n0",
        raw=True,
        expected="BolHeol  b\nC RCE     \n\n",
    )
    suite.add(
        "15_envelope",
        "leading_zeros_and_tabs",
        "0010\n04\t05 03\t07 02 08 01 06 10 09   \n00001 \tHello \n0000000000000000000001995 CERC\n0000   \n00\t  \n",
        raw=True,
        expected=oracle("10\n4 5 3 7 2 8 1 6 10 9\n1 \tHello \n1995 CERC\n0\n0\n"),
    )
    suite.add(
        "15_envelope",
        "no_space_after_k_empty",
        "5\n2 3 4 5 1\n1\n2 ab\n0\n0\n",
        raw=True,
        expected=oracle("5\n2 3 4 5 1\n1 \n2 ab\n0\n0\n"),
    )
    suite.add(
        "15_envelope",
        "crlf_and_blank_only_sep",
        "4\r\n2 1 4 3\r\n1 abcd\r\n   \r\n\t\r\n3   xy\r\n0   \r\n   \r\n0",
        raw=True,
        expected=oracle("4\n2 1 4 3\n1 abcd\n3   xy\n0\n0\n"),
    )

    suite.skip(
        "16_recursion",
        "The cipher applies a flat permutation of n <= 200 elements iteratively via cycle decomposition with zero recursion or tree traversal.",
    )
    suite.add(
        "17_memory",
        "multi_flush_520k",
        finish_blocks([
            format_block(
                distinct,
                [(idx + 1, rand_ascii(random.Random(20261700 + idx), 200)) for idx in range(2650)],
            )
        ]),
    )
    suite.skip(
        "18_precision",
        "All inputs and operations are exact integers and ASCII bytes representing a permutation of n <= 200 positions with no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "Cycle decomposition indexes flat fixed-size arrays directly by position 0..n-1 with no hash table or map container.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The task is an exact deterministic permutation cipher with a unique encoded string per input and no optimization or greedy choice.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}, seeds={report['random_seed_count']}"
    )


if __name__ == "__main__":
    main()

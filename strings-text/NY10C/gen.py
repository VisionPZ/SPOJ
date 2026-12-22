#!/usr/bin/env python3
import itertools
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

TOKEN_RE = re.compile(r"\S+")
MAX_INPUT_BYTES = 10_133_898
MAX_OUTPUT_BYTES = 10_214_893


def encode_rle_oracle(raw_bytes):
    segments = []
    pending_literals = []
    for byte_val, group in itertools.groupby(raw_bytes):
        count = sum(1 for _ in group)
        full_runs = count // 130
        remainder = count % 130
        if full_runs > 0:
            if pending_literals:
                segments.append(("L", pending_literals))
                pending_literals = []
            for _ in range(full_runs):
                segments.append(("R", byte_val, 130))
        if remainder >= 3:
            if pending_literals:
                segments.append(("L", pending_literals))
                pending_literals = []
            segments.append(("R", byte_val, remainder))
        elif remainder > 0:
            pending_literals.extend([byte_val] * remainder)
    if pending_literals:
        segments.append(("L", pending_literals))
    encoded = bytearray()
    for seg in segments:
        if seg[0] == "R":
            encoded.append(0x80 | (seg[2] - 3))
            encoded.append(seg[1])
        else:
            literals = seg[1]
            for start in range(0, len(literals), 128):
                chunk = literals[start : start + 128]
                encoded.append(len(chunk) - 1)
                encoded.extend(chunk)
    return bytes(encoded)


def decode_rle_check(encoded_bytes):
    decoded = bytearray()
    pos = 0
    total = len(encoded_bytes)
    while pos < total:
        header = encoded_bytes[pos]
        pos += 1
        if header & 0x80:
            run_len = (header & 0x7F) + 3
            decoded.extend([encoded_bytes[pos]] * run_len)
            pos += 1
        else:
            lit_len = header + 1
            decoded.extend(encoded_bytes[pos : pos + lit_len])
            pos += lit_len
    return bytes(decoded)


def oracle(text):
    tokens = TOKEN_RE.findall(text)
    if not tokens:
        return ""
    dataset_count = int(tokens[0])
    pos = 1
    out_lines = []
    for _ in range(dataset_count):
        dataset_number = int(tokens[pos])
        byte_count = int(tokens[pos + 1])
        pos += 2
        hex_parts = []
        collected = 0
        needed = byte_count * 2
        while collected < needed:
            part = tokens[pos]
            pos += 1
            hex_parts.append(part)
            collected += len(part)
        hex_stream = "".join(hex_parts)[:needed]
        raw_bytes = bytes.fromhex(hex_stream)
        encoded = encode_rle_oracle(raw_bytes)
        out_lines.append(f"{dataset_number} {len(encoded)}")
        encoded_hex = encoded.hex().upper()
        for start in range(0, len(encoded_hex), 80):
            out_lines.append(encoded_hex[start : start + 80])
    return "\n".join(out_lines) + "\n"


def format_dataset(dataset_number, raw_bytes, wrap=80, sep=" ", line_end="\n"):
    hex_str = bytes(raw_bytes).hex().upper()
    lines = [f"{dataset_number}{sep}{len(raw_bytes)}"]
    for start in range(0, len(hex_str), wrap):
        lines.append(hex_str[start : start + wrap])
    return line_end.join(lines) + line_end


def format_case(datasets, line_end="\n"):
    header = f"{len(datasets)}{line_end}"
    return header + "".join(
        format_dataset(num, data, line_end=line_end) for num, data in datasets
    )


def verify_oracle():
    sample_in = (
        "4\n"
        "1 1\n"
        "07\n"
        "2 5\n"
        "F4A5A5A5A5\n"
        "3 44\n"
        "0000000000000000FFFFFF66665A5A5A5A5A71727374758008011011135555555555555501020399\n"
        "777777CC\n"
        "4 40\n"
        "68686868686868686868686868686868686868686868686868686868686868686868686868686868\n"
    )
    sample_out = (
        "1 2\n"
        "0007\n"
        "2 4\n"
        "00F481A5\n"
        "3 32\n"
        "850080FF016666825A0A717273747580080110111384550301020399807700CC\n"
        "4 2\n"
        "A568\n"
    )
    assert oracle(sample_in) == sample_out
    assert encode_rle_oracle(bytes([0xAB]) * 262) == bytes(
        [0xFF, 0xAB, 0xFF, 0xAB, 0x01, 0xAB, 0xAB]
    )
    assert encode_rle_oracle(bytes([0x0F]) * 133) == bytes([0xFF, 0x0F, 0x80, 0x0F])
    for length in (1, 2, 3, 128, 129, 130, 131, 132, 133, 260, 261, 262, 263):
        raw = bytes([0x5A]) * length
        assert decode_rle_check(encode_rle_oracle(raw)) == raw
    return sample_in


def alternating_bytes(length, first=0x00, second=0x01):
    return bytes(first if idx % 2 == 0 else second for idx in range(length))


def make_random_dataset(rng, mode):
    if mode == 0:
        target = rng.randint(1, 25)
        return bytes(rng.randint(0, 255) for _ in range(target))
    if mode == 1:
        data = bytearray()
        target = rng.randint(1, 35)
        while len(data) < target:
            val = rng.randint(0, 255)
            run_len = rng.choice([1, 1, 2, 2, 3, 3, 4, 5])
            data.extend([val] * run_len)
        return bytes(data[:target])
    if mode == 2:
        data = bytearray()
        val = rng.randint(0, 255)
        run_len = rng.choice([1, 2, 3, 10, 39, 40, 41])
        data.extend([val] * run_len)
        return bytes(data)
    data = bytearray()
    target = rng.randint(5, 30)
    alphabet = [rng.randint(0, 255) for _ in range(rng.randint(1, 4))]
    while len(data) < target:
        data.append(rng.choice(alphabet))
    return bytes(data)


def make_random_block(rng, per_seed):
    datasets = []
    for idx in range(1, per_seed + 1):
        mode = rng.randint(0, 3)
        datasets.append((idx, make_random_dataset(rng, mode)))
    return format_case(datasets)


def build_extreme_dataset(seed_offset):
    data = bytearray()
    data.extend(alternating_bytes(128, seed_offset & 255, (seed_offset + 1) & 255))
    data.extend([seed_offset & 255] * 130)
    data.extend([(seed_offset + 7) & 255] * 132)
    data.extend(alternating_bytes(129, (seed_offset + 3) & 255, (seed_offset + 9) & 255))
    data.extend([0xFF] * 262)
    data.extend([0x00, 0x7F])
    data.extend([0x80] * 3)
    data.extend([0xFE] * 133)
    data.extend([0xAA] * 131)
    remaining = 5000 - len(data)
    data.extend([((seed_offset + 5) & 255)] * remaining)
    return bytes(data)


def build_long_run_dataset(seed_offset):
    data = bytearray()
    val = seed_offset & 255
    lengths = [130, 131, 132, 133, 262, 129, 260, 261, 263, 134, 3, 2]
    idx = 0
    while len(data) < 5000:
        span = lengths[(seed_offset + idx) % len(lengths)]
        take = min(span, 5000 - len(data))
        data.extend([val] * take)
        val = (val + 37) & 255
        idx += 1
    return bytes(data)


def main():
    sample_in = verify_oracle()
    suite = Suite(
        "NY10C",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(sample_in)

    suite.add("02_tiny", "one_zero", format_case([(1, b"\x00")]))
    suite.add("02_tiny", "one_ff", format_case([(1, b"\xff")]))
    suite.add("02_tiny", "two_equal", format_case([(1, b"\xaa\xaa")]))
    suite.add("02_tiny", "two_distinct", format_case([(1, b"\x01\xfe")]))
    suite.add("02_tiny", "three_equal", format_case([(1, b"\x77\x77\x77")]))

    suite.add(
        "03_boundary",
        "runs_129_to_134",
        format_case([(i, bytes([0x10 + i]) * (128 + i)) for i in range(1, 7)]),
    )
    suite.add(
        "03_boundary",
        "runs_259_to_264",
        format_case([(i, bytes([0xA0 + i]) * (258 + i)) for i in range(1, 7)]),
    )
    suite.add(
        "03_boundary",
        "lits_127_to_130",
        format_case([(i, alternating_bytes(126 + i, i, 255 - i)) for i in range(1, 5)]),
    )
    suite.add(
        "03_boundary",
        "output_wrap_edges",
        format_case(
            [
                (1, alternating_bytes(38, 1, 2)),
                (2, alternating_bytes(39, 3, 4)),
                (3, alternating_bytes(40, 5, 6)),
                (4, alternating_bytes(78, 7, 8)),
                (5, alternating_bytes(79, 9, 10)),
                (6, alternating_bytes(80, 11, 12)),
                (7, b"\x33" * (20 * 130)),
                (8, alternating_bytes(40, 0, 1) + b"\x99" * 3),
            ]
        ),
    )
    suite.add(
        "03_boundary",
        "dataset_id_edges",
        format_case(
            [
                (0, b"\x00"),
                (1, b"\x01\x01\x01"),
                (999, b"\xaa\xbb"),
                (1000, b"\xff" * 130),
                (100000, b"\x12" * 262),
                (999999, b"\x34" * 133),
            ]
        ),
    )
    suite.add("03_boundary", "max_b_all_run", format_case([(1, b"\x00" * 5000)]))
    suite.add(
        "03_boundary",
        "max_b_all_lit",
        format_case([(1, alternating_bytes(5000, 0x00, 0x01))]),
    )

    suite.add(
        "04_structured",
        "ascending_5000",
        format_case([(1, bytes(i % 256 for i in range(5000)))]),
    )
    suite.add(
        "04_structured",
        "descending_5000",
        format_case([(1, bytes(255 - (i % 256) for i in range(5000)))]),
    )
    suite.add(
        "04_structured",
        "all_byte_pairs",
        format_case([(1, bytes(b for b in range(256) for _ in range(2)))]),
    )
    suite.add(
        "04_structured",
        "all_byte_triples",
        format_case([(1, bytes(b for b in range(256) for _ in range(3)))]),
    )
    checker = bytearray()
    for block in range(18):
        checker.extend([block & 255] * 130)
        checker.extend(alternating_bytes(128, block & 255, (block + 1) & 255))
    checker.extend([0xEE] * (5000 - len(checker)))
    suite.add("04_structured", "checker_130_128", format_case([(1, bytes(checker))]))
    high_bit = bytearray()
    for val in (0x7F, 0x80, 0xFE, 0xFF, 0x00, 0x01):
        high_bit.extend([val] * 132)
        high_bit.extend([val ^ 0xFF, val, val ^ 0x55])
    suite.add("04_structured", "high_bit_patterns", format_case([(1, bytes(high_bit))]))

    alt_lit_run = bytearray()
    for idx in range(1250):
        alt_lit_run.append(idx & 255)
        alt_lit_run.extend([(idx + 1) & 255] * 3)
    suite.add(
        "05_adversarial",
        "lit1_run3_repeat",
        format_case([(1, bytes(alt_lit_run))]),
    )
    lit128_run3 = bytearray()
    while len(lit128_run3) + 131 <= 5000:
        lit128_run3.extend(alternating_bytes(128, 0x11, 0x22))
        lit128_run3.extend([0x33] * 3)
    lit128_run3.extend(alternating_bytes(5000 - len(lit128_run3), 0x44, 0x55))
    suite.add(
        "05_adversarial",
        "lit128_run3_chain",
        format_case([(1, bytes(lit128_run3))]),
    )
    run_tails = bytearray()
    for extra in range(6):
        run_tails.extend([0x50 + extra] * (130 + extra))
        run_tails.extend([0x01, 0x02, 0x03][: (extra % 3) + 1])
        run_tails.extend([0x90 + extra] * 3)
    suite.add(
        "05_adversarial",
        "run130_tail_transitions",
        format_case([(1, bytes(run_tails))]),
    )
    mix_sets = []
    for idx in range(1, 51):
        length = 1 + (idx - 1) * 3 if idx <= 45 else 258 + (idx - 45)
        mix_sets.append((idx, bytes([(idx * 17) & 255]) * length))
    suite.add("05_adversarial", "run_length_sweep", format_case(mix_sets))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    for length in range(1, 7):
        datasets = []
        for mask in range(1 << length):
            raw = bytes((mask >> bit) & 1 for bit in range(length))
            datasets.append((mask + 1, raw))
        suite.add("07_exhaustive", f"binary_len{length}", format_case(datasets))
    ternary_sets = []
    alphabet = (0x00, 0x7F, 0xFF)
    idx = 1
    for combo in itertools.product(alphabet, repeat=4):
        ternary_sets.append((idx, bytes(combo)))
        idx += 1
    suite.add("07_exhaustive", "ternary_len4", format_case(ternary_sets))

    suite.add(
        "08_max_input",
        "p1000_b5000_runs",
        format_case([(i, bytes([i & 255]) * 5000) for i in range(1, 1001)]),
    )
    suite.add(
        "09_max_output",
        "p1000_b5000_lits",
        format_case(
            [
                (i, alternating_bytes(5000, i & 255, (i + 1) & 255))
                for i in range(1, 1001)
            ]
        ),
    )

    suite.add(
        "10_format",
        "blank_lines",
        "3\n\n1 3\n\nAAAAAA\n\n2 4\n\n0102\n0304\n\n3 1\n\nFF\n",
    )
    suite.add(
        "10_format",
        "spare_spaces",
        "  3  \n  1   3  \n  AAAAAA  \n  2   5  \n  F4A5A5A5A5  \n  3   2  \n  00FF  \n",
    )
    wrapped = "2\n" + format_dataset(1, bytes(range(120)), wrap=2) + format_dataset(
        2, bytes([0xCC] * 133), wrap=40
    )
    suite.add("10_format", "short_wraps", wrapped)

    state_sets = []
    for block in range(10):
        base = block * 5
        state_sets.append((base + 1, bytes([block]) * 5000))
        state_sets.append((base + 2, bytes([(block + 10) & 255])))
        state_sets.append((base + 3, bytes([(block + 20) & 255]) * 130))
        state_sets.append((base + 4, alternating_bytes(128, block, block + 1)))
        state_sets.append((base + 5, bytes([(block + 30) & 255]) * 262))
    suite.add("11_state", "mixed_repeat_50", format_case(state_sets))

    suite.add(
        "12_numeric",
        "byte_and_count_extremes",
        format_case(
            [
                (1, b"\x00" * 3),
                (2, b"\x00" * 130),
                (3, b"\xff" * 3),
                (4, b"\xff" * 130),
                (5, b"\x7f" * 130 + b"\x80" * 130),
                (6, alternating_bytes(128, 0x00, 0xFF)),
                (7, alternating_bytes(1, 0x80, 0x7F)),
            ]
        ),
    )
    suite.add(
        "12_numeric",
        "large_dataset_ids",
        format_case(
            [
                (2147483647, b"\xaa" * 5),
                (2147483648, b"\xbb\xcc\xdd"),
                (1000000000000, b"\x01" * 131),
            ]
        ),
    )

    suite.add(
        "13_long_run",
        "p1000_b5000_boundaries",
        format_case([(i, build_long_run_dataset(i)) for i in range(1, 1001)]),
    )
    suite.add(
        "14_extreme",
        "p1000_b5000_combined",
        format_case([(i, build_extreme_dataset(i)) for i in range(1, 1001)]),
    )

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2\n1 3\n000000\n2 4\n01020304",
        expected=oracle("2\n1 3\n000000\n2 4\n01020304\n"),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "0002\n0001 00005\nF4A5A5A5A5\n00002 00003\n000000\n",
    )
    suite.add(
        "15_envelope",
        "tabs_and_crlf",
        "2\r\n\t1\t5\t\r\n\tF4A5A5A5A5\t\r\n \r\n\t2\t4\t\r\n\t0102\t0304\t\r\n",
        expected=oracle("2\n1 5\nF4A5A5A5A5\n2 4\n01020304\n"),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "single_token_5000",
        format_dataset(1, alternating_bytes(5000, 0x0A, 0x0B), wrap=10000).replace(
            "1 5000\n", "", 1
        ).replace("", "1\n1 5000\n", 1),
    )

    suite.skip(
        "16_recursion",
        "The RLE encoder uses a single iterative linear pass with zero recursion, and the statement defines no tree or nested structure.",
    )
    suite.skip(
        "17_memory",
        "The statement caps each dataset at B <= 5000 bytes, so encoding buffers take under 16 KiB against the 1536 MB judge limit.",
    )
    suite.skip(
        "18_precision",
        "The statement uses only exact 8-bit byte values and integer run counts with zero floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "The RLE encoder compares adjacent bytes in flat arrays and uses no hash table, map, or associative container.",
    )

    trap_bytes = bytearray()
    trap_bytes.extend([0x11, 0x11])
    trap_bytes.extend(alternating_bytes(128, 0x20, 0x21))
    trap_bytes.extend([0x33] * 3)
    trap_bytes.extend(alternating_bytes(128, 0x40, 0x41))
    trap_bytes.extend([0x55] * 131)
    trap_bytes.extend([0x66] * 132)
    trap_bytes.extend([0x77])
    trap_bytes.extend([0x88] * 133)
    trap_bytes.extend([0x99] * 262)
    trap_bytes.extend([0xAA])
    trap_bytes.extend(alternating_bytes(127, 0xB0, 0xB1))
    trap_bytes.extend([0xCC] * 132)
    trap_bytes.extend([0xDD, 0xEE])
    trap_bytes.extend([0x12] * 261)
    trap_bytes.extend([0x34] * 3)
    trap_bytes.extend([0x56] * 262)
    suite.add("20_heuristic_trap", "greedy_traps", format_case([(1, bytes(trap_bytes))]))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()

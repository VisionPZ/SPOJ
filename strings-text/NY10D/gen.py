#!/usr/bin/env python3
from __future__ import annotations

import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_TARGET = 10_133_898
MAX_OUTPUT_TARGET = 16_700_000


def decode_rle_bytes(raw: bytes) -> bytes:
    decoded = bytearray()
    pos = 0
    total = len(raw)
    while pos < total:
        header = raw[pos]
        pos += 1
        if header & 0x80:
            assert pos < total, "truncated run packet"
            count = (header & 0x7F) + 3
            decoded.extend(bytes([raw[pos]]) * count)
            pos += 1
        else:
            count = header + 1
            assert pos + count <= total, "truncated literal packet"
            decoded.extend(raw[pos : pos + count])
            pos += count
    return bytes(decoded)


def oracle(text: str) -> str:
    tokens = text.split()
    assert tokens, "empty input"
    dataset_count = int(tokens[0])
    assert 1 <= dataset_count <= 1000, f"invalid P={dataset_count}"
    cursor = 1
    out_lines: list[str] = []
    for _ in range(dataset_count):
        ds_num = int(tokens[cursor])
        byte_count = int(tokens[cursor + 1])
        cursor += 2
        assert 1 <= byte_count <= 5000, f"invalid B={byte_count}"
        hex_parts: list[str] = []
        hex_len = 0
        need_hex = byte_count * 2
        while hex_len < need_hex:
            chunk = tokens[cursor]
            cursor += 1
            hex_parts.append(chunk)
            hex_len += len(chunk)
        assert hex_len == need_hex, f"hex length {hex_len} != {need_hex}"
        hex_blob = "".join(hex_parts)
        assert re.fullmatch(r"[0-9A-Fa-f]+", hex_blob) is not None, "invalid hex digit"
        decoded = decode_rle_bytes(bytes.fromhex(hex_blob))
        hex_out = decoded.hex().upper()
        out_lines.append(f"{ds_num} {len(decoded)}")
        for offset in range(0, len(hex_out), 80):
            out_lines.append(hex_out[offset : offset + 80])
    assert cursor == len(tokens), f"leftover tokens: {len(tokens) - cursor}"
    return "\n".join(out_lines) + "\n"


def format_hex_lines(raw: bytes, width: int = 80) -> list[str]:
    hex_str = raw.hex().upper()
    return [hex_str[i : i + width] for i in range(0, len(hex_str), width)]


def pack_input(datasets: list[tuple[int, bytes]], width: int = 80) -> str:
    lines = [str(len(datasets))]
    for ds_num, raw in datasets:
        lines.append(f"{ds_num} {len(raw)}")
        lines.extend(format_hex_lines(raw, width))
    return "\n".join(lines) + "\n"


def literal_packet(data: bytes) -> bytes:
    assert 1 <= len(data) <= 128
    return bytes([len(data) - 1]) + data


def run_packet(count: int, value: int) -> bytes:
    assert 3 <= count <= 130
    assert 0 <= value <= 255
    return bytes([0x80 | (count - 3), value])


def encode_max_literals(length: int = 5000, seed: int = 0) -> bytes:
    out = bytearray()
    val = seed & 0xFF
    while len(out) < length:
        rem = length - len(out)
        assert rem >= 2
        chunk = min(128, rem - 1)
        if rem - (chunk + 1) == 1:
            chunk -= 1
        block = bytes(((val + i * 37) & 0xFF) for i in range(chunk))
        out.extend(literal_packet(block))
        val = (val + 53) & 0xFF
    assert len(out) == length
    return bytes(out)


def encode_max_runs(length: int = 5000, seed: int = 0) -> bytes:
    assert length % 2 == 0
    out = bytearray()
    for i in range(length // 2):
        out.extend(run_packet(130, (seed + i * 17) & 0xFF))
    assert len(out) == length
    return bytes(out)


def encode_random(rng: random.Random, target_bytes: int) -> bytes:
    assert target_bytes >= 2
    out = bytearray()
    rem = target_bytes
    while rem > 0:
        if rem == 2:
            if rng.random() < 0.5:
                out.extend(run_packet(rng.randint(3, 130), rng.randrange(256)))
            else:
                out.extend(literal_packet(bytes([rng.randrange(256)])))
            rem = 0
        elif rem == 3:
            out.extend(literal_packet(bytes(rng.randrange(256) for _ in range(2))))
            rem = 0
        else:
            if rng.random() < 0.5:
                out.extend(run_packet(rng.randint(3, 130), rng.randrange(256)))
                rem -= 2
            else:
                max_lit = min(128, rem - 1)
                lit_len = rng.randint(1, max_lit)
                if rem - (lit_len + 1) == 1:
                    lit_len = lit_len - 1 if lit_len > 1 else lit_len + 1
                out.extend(literal_packet(bytes(rng.randrange(256) for _ in range(lit_len))))
                rem -= lit_len + 1
    assert len(out) == target_bytes
    return bytes(out)


def make_random_block(rng: random.Random, per_seed: int) -> str:
    count = rng.randint(1, 18)
    datasets: list[tuple[int, bytes]] = []
    for i in range(1, count + 1):
        b = rng.randint(2, 160)
        datasets.append((i, encode_random(rng, b)))
    return pack_input(datasets)


def build_suite() -> Suite:
    suite = Suite(
        "NY10D",
        oracle,
        HERE,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    sample = (
        "4\n"
        "1 2\n"
        "0007\n"
        "2 4\n"
        "00F481A5\n"
        "3 32\n"
        "850080FF016666825A0A717273747580080110111384550301020399807700CC\n"
        "4 2\n"
        "A568\n"
    )
    sample_expected = (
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
    assert oracle(sample) == sample_expected
    suite.sample(sample)

    suite.add("02_tiny", "lit_min_00", pack_input([(1, literal_packet(b"\x00"))]))
    suite.add("02_tiny", "lit_min_ff", pack_input([(1, literal_packet(b"\xFF"))]))
    suite.add("02_tiny", "run_min_00", pack_input([(1, run_packet(3, 0x00))]))
    suite.add("02_tiny", "run_max_ff", pack_input([(1, run_packet(130, 0xFF))]))
    suite.add("02_tiny", "run_exact_line", pack_input([(1, run_packet(40, 0x0A))]))

    lit_bounds = [1, 2, 39, 40, 41, 79, 80, 81, 127, 128]
    suite.add(
        "03_boundary",
        "lit_lengths",
        pack_input(
            [
                (idx + 1, literal_packet(bytes((j * 13 + idx) & 0xFF for j in range(n))))
                for idx, n in enumerate(lit_bounds)
            ]
        ),
    )
    run_bounds = [3, 4, 39, 40, 41, 79, 80, 81, 129, 130]
    suite.add(
        "03_boundary",
        "run_lengths",
        pack_input([(idx + 1, run_packet(n, (idx * 29) & 0xFF)) for idx, n in enumerate(run_bounds)]),
    )
    wrap_datasets: list[tuple[int, bytes]] = []
    for idx, total_dec in enumerate([39, 40, 41, 79, 80, 81, 119, 120, 121]):
        wrap_datasets.append((idx + 1, literal_packet(bytes((k + idx) & 0xFF for k in range(total_dec)))))
    suite.add("03_boundary", "line_wraps_lit", pack_input(wrap_datasets))
    suite.add(
        "03_boundary",
        "line_wraps_run",
        pack_input(
            [
                (1, run_packet(39, 0x12)),
                (2, run_packet(40, 0x34)),
                (3, run_packet(41, 0x56)),
                (4, run_packet(79, 0x78)),
                (5, run_packet(80, 0x9A)),
                (6, run_packet(81, 0xBC)),
                (7, run_packet(39, 0xDE) + literal_packet(b"\x01")),
                (8, run_packet(39, 0xDE) + literal_packet(b"\x01\x02")),
                (9, run_packet(40, 0xEF) + run_packet(40, 0xFE)),
                (10, run_packet(40, 0xEF) + literal_packet(b"\xAA")),
            ]
        ),
    )
    suite.add("03_boundary", "b_4999", pack_input([(1, encode_max_literals(4999, 1))]))
    suite.add("03_boundary", "b_5000_lit", pack_input([(1, encode_max_literals(5000, 2))]))
    suite.add("03_boundary", "b_5000_run", pack_input([(1, encode_max_runs(5000, 3))]))
    suite.add(
        "03_boundary",
        "b_small_counts",
        pack_input(
            [
                (1, literal_packet(b"\x01")),
                (2, literal_packet(b"\x01\x02")),
                (3, run_packet(3, 0xAA) + literal_packet(b"\xBB")),
                (4, literal_packet(b"\xAA\xBB") + literal_packet(bytes(range(36)))),
                (5, literal_packet(bytes(range(39)))),
                (6, literal_packet(bytes(range(40)))),
            ]
        ),
    )
    suite.add(
        "03_boundary",
        "single_max_run_series",
        pack_input([(i + 1, run_packet(130, i & 0xFF)) for i in range(40)]),
    )
    suite.add(
        "03_boundary",
        "run_crossing_multi_line",
        pack_input(
            [
                (1, literal_packet(bytes(range(38))) + run_packet(130, 0xAB) + literal_packet(b"\xCD\xEF")),
                (2, literal_packet(bytes(range(39))) + run_packet(130, 0x00) + run_packet(41, 0xFF)),
                (3, literal_packet(bytes(range(40))) + run_packet(130, 0x55) + run_packet(130, 0xAA)),
            ]
        ),
    )

    suite.add(
        "04_structured",
        "all_zero_and_ff",
        pack_input(
            [
                (1, run_packet(130, 0x00) * 5),
                (2, run_packet(130, 0xFF) * 5),
                (3, literal_packet(bytes([0x00]) * 128)),
                (4, literal_packet(bytes([0xFF]) * 128)),
            ]
        ),
    )
    suite.add(
        "04_structured",
        "sorted_asc_desc",
        pack_input(
            [
                (1, literal_packet(bytes(range(0, 128))) + literal_packet(bytes(range(128, 256)))),
                (2, literal_packet(bytes(range(255, 127, -1))) + literal_packet(bytes(range(127, -1, -1)))),
            ]
        ),
    )
    suite.add(
        "04_structured",
        "alt_min_lit_run",
        pack_input(
            [
                (1, (literal_packet(b"\x01") + run_packet(3, 0xFE)) * 50),
                (2, (run_packet(3, 0x00) + literal_packet(b"\xFF")) * 50),
            ]
        ),
    )
    suite.add(
        "04_structured",
        "alt_max_lit_run",
        pack_input(
            [
                (1, (literal_packet(bytes((i * 3) & 0xFF for i in range(128))) + run_packet(130, 0x77)) * 10),
                (2, (run_packet(130, 0x88) + literal_packet(bytes((i * 5) & 0xFF for i in range(128)))) * 10),
            ]
        ),
    )
    suite.add(
        "04_structured",
        "all_equal_literals",
        pack_input([(i + 1, literal_packet(bytes([i * 17 & 0xFF]) * 45)) for i in range(12)]),
    )
    suite.add(
        "04_structured",
        "duplicated_packets",
        pack_input([(1, run_packet(40, 0x42) * 20), (2, literal_packet(b"\x80\x81\xFF\x00") * 20)]),
    )

    suite.add(
        "05_adversarial",
        "control_bytes_in_lit",
        pack_input(
            [
                (1, literal_packet(bytes([0xFF] * 128))),
                (2, literal_packet(bytes([0x80] * 128))),
                (3, literal_packet(bytes([0x7F] * 128))),
                (4, literal_packet(bytes([0x00] * 128))),
                (5, literal_packet(bytes([0x80, 0xFF, 0x7F, 0x00, 0xFE, 0x81, 0x01, 0x00] * 16))),
            ]
        ),
    )
    suite.add(
        "05_adversarial",
        "runs_with_control_vals",
        pack_input(
            [
                (1, run_packet(130, 0x80) + run_packet(130, 0xFF) + run_packet(130, 0x7F) + run_packet(130, 0x00)),
                (2, run_packet(3, 0xFF) * 80),
                (3, run_packet(3, 0x80) * 80),
            ]
        ),
    )
    offsets_ds: list[tuple[int, bytes]] = []
    for off in range(40):
        prefix = literal_packet(bytes([off & 0xFF] * (off + 1)))
        offsets_ds.append((off + 1, prefix + run_packet(130, (off + 100) & 0xFF) + run_packet(3, 0x99)))
    suite.add("05_adversarial", "every_line_wrap_offset", pack_input(offsets_ds))
    suite.add(
        "05_adversarial",
        "many_tiny_packets",
        pack_input([(i + 1, literal_packet(bytes([i & 0xFF])) * 2500) for i in range(4)]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    suite.add(
        "07_exhaustive",
        "all_control_bytes",
        pack_input(
            [
                (1, b"".join(literal_packet(bytes((k + h) & 0xFF for k in range(h + 1))) for h in range(90))),
                (2, b"".join(literal_packet(bytes((k + h) & 0xFF for k in range(h + 1))) for h in range(90, 128))),
                (3, b"".join(run_packet(h + 3, (h * 11) & 0xFF) for h in range(128))),
            ]
        ),
    )
    suite.add(
        "07_exhaustive",
        "all_literal_byte_values",
        pack_input([(1, literal_packet(bytes(range(128))) + literal_packet(bytes(range(128, 256))))]),
    )
    suite.add(
        "07_exhaustive",
        "all_run_byte_values",
        pack_input([(1, b"".join(run_packet(3, v) for v in range(256)))]),
    )

    max_in_datasets = [(i + 1, encode_max_literals(5000, i)) for i in range(1000)]
    max_in_text = pack_input(max_in_datasets)
    assert len(max_in_text.encode("utf-8")) == MAX_INPUT_TARGET
    suite.add("08_max_input", "p1000_b5000_lit", max_in_text)

    max_out_datasets = [(i + 1, encode_max_runs(5000, i)) for i in range(25)]
    for i in range(25, 1000):
        max_out_datasets.append((i + 1, run_packet(130, i & 0xFF)))
    suite.add("09_max_output", "p1000_25_max_runs", pack_input(max_out_datasets))

    fmt_blank = (
        "3\n\n"
        "  1   2  \n\n"
        "  0007  \n\n"
        "2 4\n"
        "00F4\n"
        "\n"
        "81A5\n\n"
        "3 5\n"
        "80AA 01BBCC\n"
    )
    suite.add("10_format", "blank_and_spaces", fmt_blank)
    suite.add(
        "10_format",
        "odd_line_wraps",
        pack_input(
            [
                (1, encode_max_literals(100, 7)),
                (2, run_packet(45, 0xC3) + literal_packet(bytes(range(30)))),
            ],
            width=79,
        ),
    )
    suite.add(
        "10_format",
        "single_hex_per_line",
        pack_input([(1, run_packet(10, 0x5A) + literal_packet(b"\x01\x23\x45\x67\x89\xAB\xCD\xEF"))], width=1),
    )

    state_datasets: list[tuple[int, bytes]] = []
    for i in range(1, 101):
        if i % 3 == 1:
            state_datasets.append((i, encode_max_runs(5000, i)))
        elif i % 3 == 2:
            state_datasets.append((i, literal_packet(bytes([i & 0xFF]))))
        else:
            state_datasets.append((i, encode_max_literals(5000, i)))
    suite.add("11_state", "alt_huge_tiny", pack_input(state_datasets[:9]))
    suite.add(
        "11_state",
        "non_sequential_ids",
        pack_input(
            [
                (999, run_packet(40, 0x11)),
                (1, literal_packet(b"\x22")),
                (500, run_packet(130, 0x33)),
                (1, run_packet(3, 0x44)),
                (42, literal_packet(bytes(range(41)))),
            ]
        ),
    )

    suite.add(
        "12_numeric",
        "id_digit_boundaries",
        pack_input(
            [
                (0, literal_packet(b"\x00")),
                (1, literal_packet(b"\x01")),
                (9, literal_packet(b"\x09")),
                (10, literal_packet(b"\x10")),
                (99, literal_packet(b"\x99")),
                (100, run_packet(3, 0x10)),
                (999, run_packet(130, 0x99)),
                (1000, run_packet(40, 0xFF)),
            ]
        ),
    )
    suite.add(
        "12_numeric",
        "header_bit_boundaries",
        pack_input(
            [
                (1, literal_packet(b"\x00") + literal_packet(bytes(range(128)))),
                (2, run_packet(3, 0x00) + run_packet(130, 0xFF)),
                (3, bytes([0x7F]) + bytes([0x80] * 128) + bytes([0x80, 0x7F])),
            ]
        ),
    )

    suite.add("13_long_run", "p1000_max_runs", pack_input([(i + 1, encode_max_runs(20, i)) for i in range(1000)]))

    extreme_block = (
        b"".join(literal_packet(bytes((k * 7 + 3) & 0xFF for k in range(128))) for _ in range(38))
        + literal_packet(bytes((k * 13) & 0xFF for k in range(95)))
        + run_packet(130, 0xFE)
    )
    assert len(extreme_block) == 5000
    suite.add("14_extreme", "p1000_b5000_mixed", pack_input([(i + 1, extreme_block) for i in range(1000)]))

    envelope_raw = (
        "0003\r\n"
        "001\t0002  \r\n"
        "  0007\t\r\n"
        "02   4\r\n"
        "00F481A5   \r\n"
        "3\t4\r\n"
        "80AA\r\n"
        "00BB"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_eof", envelope_raw, raw=True, expected=oracle(envelope_raw))

    suite.skip(
        "16_recursion",
        "RLE stream decoding uses a flat iterative loop over B <= 5000 bytes with no nested packets or recursion",
    )
    suite.add("17_memory", "single_max_decoded_buffer", pack_input([(1, encode_max_runs(5000, 99))]))
    suite.skip(
        "18_precision",
        "RLE decoding uses exact integer counts and byte masks with no floating-point or division rounding",
    )
    suite.skip(
        "19_collision",
        "RLE decoding processes bytes sequentially with fixed-size lookup tables and no hash structures",
    )
    suite.skip(
        "20_heuristic_trap",
        "RLE decoding is completely deterministic from each control byte high bit with no heuristic choice",
    )

    return suite


def main() -> None:
    suite = build_suite()
    report = suite.write()
    print(
        f"generated {report['case_count']} cases "
        f"in={report['total_input_bytes']}B "
        f"out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()

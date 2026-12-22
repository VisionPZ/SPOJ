#!/usr/bin/env python3
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills/spoj/tools"))

from spoj_hardcases import Suite


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    num_sets = int(tokens[pos])
    pos += 1
    lines = []
    for _ in range(num_sets):
        case_id = int(tokens[pos])
        sample_count = int(tokens[pos + 1])
        pos += 2
        bits = []
        while len(bits) < 2 * sample_count:
            for ch in tokens[pos]:
                bits.append(ch)
            pos += 1
        extra_bits = bits[2 * sample_count:]
        if extra_bits:
            tokens[pos - 1] = "".join(extra_bits)
            pos -= 1
            bits = bits[:2 * sample_count]
        pairs = [(bits[2 * i], bits[2 * i + 1]) for i in range(sample_count)]
        start_idx = None
        for i in range(1, sample_count):
            if pairs[i - 1] == ("1", "1") and pairs[i] == ("1", "0"):
                start_idx = i
                break
        if start_idx is None:
            lines.append(f"{case_id} ERROR NO START BIT")
            continue
        events = []
        low_run = 0
        for i in range(start_idx + 1, sample_count):
            ps, pd = pairs[i - 1]
            cs, cd = pairs[i]
            if cs == "0":
                low_run += 1
            else:
                if ps == "1" and pd == "0" and cd == "1":
                    events.append(("STOP", "", 0))
                elif ps == "0":
                    events.append(("BIT", cd, low_run))
                low_run = 0
        addr_bits = []
        stop_early = False
        idx = 0
        while idx < len(events) and len(addr_bits) < 9:
            kind, val, _ = events[idx]
            idx += 1
            if kind == "STOP":
                stop_early = True
                break
            addr_bits.append(val)
        if stop_early or len(addr_bits) < 9:
            lines.append(f"{case_id} ERROR NO STOP BIT")
            continue
        addr = int("".join(addr_bits[:7]), 2)
        rw = addr_bits[7]
        ack = addr_bits[8]
        hex_addr = f"{addr:02X}"
        if ack == "1":
            lines.append(f"{case_id} ERROR NO ACK FROM SLAVE {hex_addr}")
            continue
        data_bits = 0
        byte_count = 0
        finished = False
        while idx < len(events):
            kind, val, lrun = events[idx]
            idx += 1
            if kind == "STOP":
                if rw == "1":
                    lines.append(f"{case_id} READ OF {byte_count} BYTES FROM SLAVE {hex_addr}")
                else:
                    lines.append(f"{case_id} WRITE OF {byte_count} BYTES TO SLAVE {hex_addr}")
                finished = True
                break
            if data_bits == 0 and val == "0" and lrun >= 2:
                continue
            if data_bits < 8:
                data_bits += 1
            else:
                if val == "1":
                    lines.append(f"{case_id} ERROR NO ACK FOR DATA")
                    finished = True
                    break
                byte_count += 1
                data_bits = 0
        if not finished:
            lines.append(f"{case_id} ERROR NO STOP BIT")
    return "\n".join(lines) + "\n"


def encode_bit(bit: int, stretch_low: int = 1, stretch_high: int = 1) -> list[str]:
    low = "01" if bit else "00"
    high = "11" if bit else "10"
    return [low] * stretch_low + [high] * stretch_high


def encode_byte(value: int, stretch_rng: random.Random | None = None,
                stretch_prob: float = 0.0, stretch_max: int = 1,
                ack: int = 0) -> list[str]:
    out = []
    for shift in range(7, -1, -1):
        bit = (value >> shift) & 1
        sl = 1
        if stretch_rng and stretch_rng.random() < stretch_prob:
            sl = stretch_rng.randint(2, stretch_max)
        out.extend(encode_bit(bit, stretch_low=sl))
    sl_ack = 1
    if stretch_rng and stretch_rng.random() < stretch_prob:
        sl_ack = stretch_rng.randint(2, stretch_max)
    out.extend(encode_bit(ack, stretch_low=sl_ack))
    return out


def encode_transaction(
    addr: int,
    rw: int,
    payload: list[int],
    leading_prefix: list[str] | None = None,
    addr_ack: int = 0,
    data_nack_at: int | None = None,
    include_stop: bool = True,
    stop_simultaneous: bool = False,
    trailing_idle: int = 1,
    target_len: int | None = None,
    stretch_rng: random.Random | None = None,
    stretch_prob: float = 0.0,
    stretch_max: int = 4,
    include_prep_bit: bool = True,
) -> list[str]:
    samples = list(leading_prefix) if leading_prefix is not None else ["01", "11", "10"]
    for shift in range(6, -1, -1):
        bit = (addr >> shift) & 1
        sl = 1
        if stretch_rng and stretch_rng.random() < stretch_prob:
            sl = stretch_rng.randint(2, stretch_max)
        samples.extend(encode_bit(bit, stretch_low=sl))
    samples.extend(encode_bit(rw))
    samples.extend(encode_bit(addr_ack))
    if addr_ack == 0:
        for idx, bval in enumerate(payload):
            if stretch_rng and stretch_rng.random() < stretch_prob:
                wait_len = stretch_rng.randint(1, max(1, stretch_max - 1))
                wait_bit = "01" if stretch_rng.random() < 0.5 else "00"
                samples.extend([wait_bit] * wait_len)
                samples.extend(["00", "10"])
            ack = 1 if data_nack_at == idx else 0
            samples.extend(encode_byte(bval, ack=ack))
            if ack == 1:
                break
        else:
            if include_stop:
                if include_prep_bit:
                    samples.extend(["00", "10"])
                samples.append("11")
            elif stop_simultaneous:
                samples.extend(["00", "11"])
    samples.extend(["11"] * trailing_idle)
    if target_len is not None:
        if len(samples) < target_len:
            samples.extend(["11"] * (target_len - len(samples)))
        else:
            samples = samples[:target_len]
    return samples


def format_dataset(case_id: int, samples: list[str], per_line: int = 40,
                   sep: str = "", line_end: str = "\n") -> str:
    header = f"{case_id} {len(samples)}{line_end}"
    chunks = []
    for i in range(0, len(samples), per_line):
        chunks.append(sep.join(samples[i:i + per_line]))
    return header + line_end.join(chunks) + line_end


def format_suite(cases: list[tuple[int, list[str]]], per_line: int = 40) -> str:
    parts = [f"{len(cases)}\n"]
    for case_id, samples in cases:
        parts.append(format_dataset(case_id, samples, per_line=per_line))
    return "".join(parts)


SAMPLE_INPUT = (
    "4\n"
    "1 97\n"
    "01111001110010001000100111011101110111001000100010011100100010001000100010001000\n"
    "10001001110010001000100010011100100010001001110010001000100111001000100010001001\n"
    "1100100010001001110111001000101111\n"
    "2 169\n"
    "01111000100010011100100010001001110010001000100010011100100010001000100010001000\n"
    "10001001110010001000100010011100100010001001110010001000100111001000100010001001\n"
    "11001000100010011101110010001000100111001000100111001000100010001000100111001000\n"
    "10011100100111001000100010011100100010011101110010001000100010011100100010011101\n"
    "110111001000101111\n"
    "3 60\n"
    "01111000100010001001110010011101110010001000100010011100100010001000100010001000\n"
    "1000100111001000100010001001110010001111\n"
    "4 40\n"
    "01111000100010011101110010011100100111001111111111111111111111111111111111111111\n"
)


def make_random_block(rng: random.Random, per_seed: int) -> str:
    cases = []
    for i in range(1, per_seed + 1):
        kind = rng.randint(0, 5)
        addr = rng.randint(0, 0x7F)
        rw = rng.randint(0, 1)
        prefix = ["01", "11", "10"] if rng.random() < 0.7 else (["11"] * rng.randint(1, 5) + ["10"])
        if kind == 0:
            n = rng.randint(1, 30)
            payload = [rng.randint(0, 255) for _ in range(n)]
            samples = encode_transaction(
                addr, rw, payload, leading_prefix=prefix,
                trailing_idle=rng.randint(0, 6),
                stretch_rng=rng, stretch_prob=0.12, stretch_max=4,
            )
            if len(samples) > 1161:
                samples = encode_transaction(addr, rw, payload[:10], leading_prefix=prefix)
        elif kind == 1:
            length = rng.randint(1, 40)
            samples = [rng.choice(["00", "01", "11"]) for _ in range(length)]
        elif kind == 2:
            n = rng.randint(0, 10)
            payload = [rng.randint(0, 255) for _ in range(n)]
            samples = encode_transaction(
                addr, rw, payload, leading_prefix=prefix,
                include_stop=False, stop_simultaneous=rng.random() < 0.5,
                trailing_idle=rng.randint(0, 4),
            )
        elif kind == 3:
            samples = encode_transaction(
                addr, rw, [], leading_prefix=prefix,
                addr_ack=1, include_stop=False,
                trailing_idle=rng.randint(0, 20),
            )
        elif kind == 4:
            n = rng.randint(1, 15)
            nack_at = rng.randint(0, n - 1)
            payload = [rng.randint(0, 255) for _ in range(n)]
            samples = encode_transaction(
                addr, rw, payload, leading_prefix=prefix,
                data_nack_at=nack_at, include_stop=False,
                trailing_idle=rng.randint(0, 10),
            )
        else:
            full = encode_transaction(addr, rw, [rng.randint(0, 255) for _ in range(5)], leading_prefix=prefix)
            cut = rng.randint(1, len(full) - 2)
            samples = full[:cut]
        cases.append((i, samples))
    return format_suite(cases)


def main() -> None:
    sample_out = oracle(SAMPLE_INPUT).splitlines()
    assert sample_out[0] == "1 READ OF 4 BYTES FROM SLAVE 47", sample_out[0]
    assert sample_out[1] == "2 WRITE OF 8 BYTES TO SLAVE 11", sample_out[1]
    assert sample_out[2] == "3 ERROR NO STOP BIT", sample_out[2]
    assert sample_out[3] == "4 ERROR NO ACK FROM SLAVE 1A", sample_out[3]

    suite = Suite(
        code="NY10F",
        oracle=oracle,
        root=ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=2350000,
        max_output_bytes=33000,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "s1_00", "1\n1 1\n00\n")
    suite.add("02_tiny", "s1_01", "1\n1 1\n01\n")
    suite.add("02_tiny", "s1_10", "1\n1 1\n10\n")
    suite.add("02_tiny", "s1_11", "1\n1 1\n11\n")
    suite.add("02_tiny", "s2_start_only", "1\n1 2\n1110\n")
    suite.add("02_tiny", "s3_start_stop", "1\n1 3\n111011\n")
    suite.add("02_tiny", "min_read_1b", format_suite([(1, encode_transaction(0x00, 1, [0x00]))]))
    suite.add("02_tiny", "min_write_1b", format_suite([(1, encode_transaction(0x7F, 0, [0xFF]))]))

    boundary_cases = [
        (1, encode_transaction(0x00, 0, [0x00])),
        (2, encode_transaction(0x01, 1, [0x01])),
        (3, encode_transaction(0x09, 0, [0x09])),
        (4, encode_transaction(0x0A, 1, [0x0A])),
        (5, encode_transaction(0x0F, 0, [0x0F])),
        (6, encode_transaction(0x10, 1, [0x10])),
        (7, encode_transaction(0x3F, 0, [0x7F])),
        (8, encode_transaction(0x40, 1, [0x80])),
        (9, encode_transaction(0x7E, 0, [0xFE])),
        (10, encode_transaction(0x7F, 1, [0xFF])),
        (11, encode_transaction(0x00, 1, [], addr_ack=1, include_stop=False, trailing_idle=5)),
        (12, encode_transaction(0x7F, 0, [], addr_ack=1, include_stop=False, trailing_idle=5)),
        (13, encode_transaction(0x2A, 0, [0x12], data_nack_at=0, include_stop=False, trailing_idle=5)),
        (14, encode_transaction(0x2B, 1, list(range(63)), data_nack_at=62, include_stop=False, trailing_idle=4)),
        (15, encode_transaction(0x7F, 1, [i & 0xFF for i in range(63)], target_len=1161)),
        (16, encode_transaction(0x00, 0, [0xFF] * 63, target_len=1161)),
        (17, ["11"] * 1161),
    ]
    suite.add("03_boundary", "limits", format_suite(boundary_cases))
    suite.add("03_boundary", "zero_byte_stop", format_suite([(1, encode_transaction(0x12, 1, [], include_prep_bit=True))]))
    suite.add("03_boundary", "no_prep_stop", format_suite([(1, encode_transaction(0x12, 0, [0x34], include_prep_bit=False))]))
    suite.add("03_boundary", "max_single_1161_no_start", format_suite([(1, ["01"] * 1161)]))

    structured_cases = [
        (1, ["00"] * 200),
        (2, ["01"] * 200),
        (3, ["10"] * 200),
        (4, ["11"] * 200),
        (5, ["01", "10"] * 100),
        (6, ["00", "11"] * 100),
        (7, ["11", "10"] * 50),
        (8, encode_transaction(0x55, 0, [0x55] * 20, leading_prefix=["11"] * 20 + ["10"], trailing_idle=20)),
        (9, encode_transaction(0x2A, 1, [0xAA] * 20, leading_prefix=["01"] * 10 + ["11"] * 5 + ["10"], trailing_idle=20)),
        (10, encode_transaction(0x33, 0, [0x00, 0xFF] * 16)),
    ]
    suite.add("04_structured", "patterns", format_suite(structured_cases))

    adversarial_cases = [
        (1, encode_transaction(0x3C, 1, [0x11, 0x22, 0x33, 0x44],
                               stretch_rng=random.Random(1), stretch_prob=0.8, stretch_max=10)),
        (2, encode_transaction(0x4D, 0, [0x00, 0x01, 0x80, 0xFF],
                               leading_prefix=["10", "11", "01", "10", "01", "11", "10"])),
        (3, encode_transaction(0x1E, 1, [0xAA, 0xBB], include_stop=False, stop_simultaneous=True, trailing_idle=10)),
        (4, encode_transaction(0x05, 0, [0x12, 0x34], addr_ack=1, include_stop=False) + encode_byte(0x56, ack=1) + ["11"] * 10),
        (5, encode_transaction(0x06, 1, [0x12, 0x34], data_nack_at=1, include_stop=False, trailing_idle=10)),
        (6, encode_transaction(0x07, 1, [0x12, 0x34], leading_prefix=["11", "10"], trailing_idle=0)),
        (7, encode_transaction(0x7A, 0, [0x00] * 10)[:-1]),
        (999999, encode_transaction(0x2F, 1, [0x5A] * 12)),
    ]
    suite.add("05_adversarial", "protocol_traps", format_suite(adversarial_cases))
    base_wrap = encode_transaction(0x34, 1, [0x21, 0x43, 0x65, 0x87], trailing_idle=0)
    wrap_cases = [(k, ["11"] * k + base_wrap + ["11"] * 5) for k in range(1, 41)]
    suite.add("05_adversarial", "line_wrap_offsets", format_suite(wrap_cases))
    long_stretch = ["01", "11", "10"]
    for shift in range(6, -1, -1):
        long_stretch.extend(encode_bit((0x55 >> shift) & 1, stretch_low=40, stretch_high=5))
    long_stretch.extend(encode_bit(0, stretch_low=40, stretch_high=5))
    long_stretch.extend(encode_bit(0, stretch_low=40, stretch_high=5))
    long_stretch.extend(encode_byte(0xA5, stretch_rng=random.Random(7), stretch_prob=1.0, stretch_max=20))
    long_stretch.extend(["00"] * 30 + ["10"] * 5 + ["11"] * 5)
    suite.add("05_adversarial", "heavy_clock_stretch", format_suite([(1, long_stretch)]))

    wait_cases = []
    w1 = ["01", "11", "10"]
    for shift in range(6, -1, -1):
        w1.extend(encode_bit((0x47 >> shift) & 1))
    w1.extend(encode_bit(1) + encode_bit(0))
    w1.extend(encode_byte(0x20, ack=0))
    w1.extend(["00", "00", "00", "10"])
    w1.extend(encode_byte(0x21, ack=0))
    w1.extend(["01", "01", "00", "10"])
    w1.extend(encode_byte(0xFF, ack=0))
    w1.extend(["01", "00", "10"])
    w1.extend(encode_byte(0x00, ack=0))
    w1.extend(["00", "10", "11", "11"])
    wait_cases.append((1, w1))

    w2 = ["01", "11", "10"]
    for shift in range(6, -1, -1):
        w2.extend(encode_bit((0x11 >> shift) & 1))
    w2.extend(encode_bit(0) + encode_bit(0))
    w2.extend(["00", "00", "10"])
    w2.extend(["01", "01", "00", "10"])
    w2.extend(encode_byte(0x81, ack=0))
    w2.extend(["00", "10", "11", "11"])
    wait_cases.append((2, w2))

    w3 = ["01", "11", "10"]
    for shift in range(6, -1, -1):
        w3.extend(encode_bit((0x2A >> shift) & 1))
    w3.extend(encode_bit(0) + encode_bit(0))
    w3.extend(encode_byte(0x21, ack=0))
    w3.extend(["00", "00", "00", "10", "11", "11"])
    wait_cases.append((3, w3))

    w4 = ["01", "11", "10"]
    for shift in range(6, -1, -1):
        w4.extend(encode_bit((0x3B >> shift) & 1))
    w4.extend(encode_bit(1) + encode_bit(0))
    w4.extend(encode_byte(0x20, ack=0))
    w4.extend(["01", "01", "01", "00", "10"])
    w4.extend(encode_byte(0x21, ack=1))
    w4.extend(["11", "11"])
    wait_cases.append((4, w4))

    w5 = ["01", "11", "10"]
    for shift in range(6, -1, -1):
        w5.extend(encode_bit((0x5C >> shift) & 1))
    w5.extend(encode_bit(0) + encode_bit(0))
    w5.extend(encode_byte(0x20, ack=0))
    w5.extend(["00"] * 10)
    wait_cases.append((5, w5))

    suite.add("05_adversarial", "wait_mode_handshakes", format_suite(wait_cases))
    suite.add("05_adversarial", "bytes_128_over_1161", format_suite([
        (1, encode_transaction(0x7F, 1, [i & 0xFF for i in range(128)])),
        (2, encode_transaction(0x00, 0, [(i ^ 0xAA) & 0xFF for i in range(128)])),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=24)

    addr_ex = []
    cid = 1
    for a in range(128):
        addr_ex.append((cid, encode_transaction(a, 0, [a])))
        cid += 1
        addr_ex.append((cid, encode_transaction(a, 1, [a ^ 0xFF])))
        cid += 1
        addr_ex.append((cid, encode_transaction(a, a & 1, [], addr_ack=1, include_stop=False, trailing_idle=2)))
        cid += 1
    suite.add("07_exhaustive", "all_addresses", format_suite(addr_ex))

    byte_ex = [(b + 1, encode_transaction(b & 0x7F, b & 1, [b])) for b in range(256)]
    suite.add("07_exhaustive", "all_bytes", format_suite(byte_ex))

    unit = encode_transaction(0x47, 1, [0x20], trailing_idle=2)
    trunc_ex = [(k + 1, unit[:k + 1]) for k in range(len(unit))]
    suite.add("07_exhaustive", "all_truncations", format_suite(trunc_ex))

    max_read_63 = encode_transaction(0x7F, 1, [i & 0xFF for i in range(63)], target_len=1161)
    max_write_63 = encode_transaction(0x00, 0, [(i * 3) & 0xFF for i in range(63)], target_len=1161)
    suite.add("08_max_input", "p1000_s1161", format_suite(
        [(i + 1, max_read_63 if i % 2 == 0 else max_write_63) for i in range(1000)]
    ))

    suite.add("09_max_output", "p1000_read63_7f", format_suite(
        [(i + 1, max_read_63) for i in range(1000)]
    ))

    fmt_parts = ["\n  3  \n\n"]
    fmt_s1 = encode_transaction(0x47, 1, [0x20, 0x21])
    fmt_s2 = encode_transaction(0x11, 0, [0xAA])
    fmt_s3 = encode_transaction(0x0B, 1, [], addr_ack=1, include_stop=False, trailing_idle=4)
    fmt_parts.append(format_dataset(1, fmt_s1, per_line=1, sep=" "))
    fmt_parts.append("\n")
    fmt_parts.append(format_dataset(2, fmt_s2, per_line=10, sep="  "))
    fmt_parts.append("\n\n")
    fmt_parts.append(format_dataset(3, fmt_s3, per_line=len(fmt_s3), sep="\t"))
    suite.add("10_format", "whitespace_layouts", "".join(fmt_parts))

    state_seq = []
    for k in range(100):
        base = k * 6
        state_seq.append((base + 1, encode_transaction((k * 7) & 0x7F, 1, [0x11] * ((k % 5) + 1))))
        state_seq.append((base + 2, encode_transaction((k * 13) & 0x7F, 0, [0x22] * ((k % 4) + 1))))
        state_seq.append((base + 3, ["01", "11", "00"] * 10))
        state_seq.append((base + 4, encode_transaction((k * 5) & 0x7F, 0, [0x33], include_stop=False)))
        state_seq.append((base + 5, encode_transaction((k * 11) & 0x7F, 1, [], addr_ack=1, include_stop=False, trailing_idle=3)))
        state_seq.append((base + 6, encode_transaction((k * 17) & 0x7F, 0, [0x44, 0x55], data_nack_at=1, include_stop=False, trailing_idle=3)))
    suite.add("11_state", "mixed_cycle", format_suite(state_seq))

    numeric_cases = [
        (0, encode_transaction(0x00, 0, [0x00])),
        (1, encode_transaction(0x0F, 1, [0xFF])),
        (999, encode_transaction(0x10, 0, [0x80])),
        (1000, encode_transaction(0x7F, 1, [0x7F])),
        (1000000, encode_transaction(0x3A, 0, [0x55] * 3)),
        (42, ["11"]),
    ]
    suite.add("12_numeric", "id_and_hex_edges", format_suite(numeric_cases))

    long_rng = random.Random(20261222)
    long_cases = []
    for i in range(1, 1001):
        mode = i % 5
        if mode == 0:
            s = encode_transaction(i & 0x7F, 1, [((i + j) & 0xFF) for j in range(63)], target_len=1161)
        elif mode == 1:
            s = encode_transaction((i * 3) & 0x7F, 0, [((i ^ j) & 0xFF) for j in range(63)], target_len=1161)
        elif mode == 2:
            s = encode_transaction(i & 0x7F, i & 1, [(j & 0xFF) for j in range(40)],
                                   stretch_rng=long_rng, stretch_prob=0.25, stretch_max=5, target_len=1161)
        elif mode == 3:
            s = encode_transaction(i & 0x7F, 1, [(j & 0xFF) for j in range(30)],
                                   data_nack_at=29, include_stop=False, target_len=1161)
        else:
            s = encode_transaction(i & 0x7F, 0, [], addr_ack=1, include_stop=False, target_len=1161)
        long_cases.append((i, s))
    suite.add("13_long_run", "p1000_mixed_s1161", format_suite(long_cases))

    extreme_cases = []
    for i in range(1, 1001):
        payload = [0xFF if (i + j) % 2 == 0 else 0x00 for j in range(63)]
        extreme_cases.append((i, encode_transaction(0x7F, i & 1, payload, target_len=1161)))
    suite.add("14_extreme", "p1000_all_max", format_suite(extreme_cases))

    env_s1 = encode_transaction(0x0B, 0, [0x20, 0x21])
    env_s2 = encode_transaction(0x7F, 1, [0xFF])
    env_text = (
        "002  \t \r\n"
        + format_dataset(1, env_s1, per_line=40, sep="", line_end="\r\n").replace("1 ", "001\t ", 1)
        + "\r\n"
        + format_dataset(2, env_s2, per_line=20, sep=" ", line_end="\r\n").rstrip("\r\n")
        + "   "
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_eof", env_text, raw=True)

    suite.skip("16_recursion", "Single-pass iterative finite-state scanner processes samples linearly with zero recursion.")
    suite.skip("17_memory", "Streaming two-character sample decoder uses constant memory per dataset with no large arrays.")
    suite.skip("18_precision", "All outputs are exact integer counts and 7-bit hexadecimal addresses with no floating-point math.")
    suite.skip("19_collision", "Direct transition decoding uses no hash tables, maps, or keyed data structures.")
    suite.skip("20_heuristic_trap", "I2C frame decoding is fully deterministic from SCL and SDA transitions with no greedy choices.")

    suite.write()


if __name__ == "__main__":
    main()

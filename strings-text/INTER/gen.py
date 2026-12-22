#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

FLIP = str.maketrans("01", "10")
MAX_N1 = (1 << 32) - 1
MAX_N2 = 65535
MAX_INSTANCES = 200
MAX_INPUT_BYTES = MAX_INSTANCES * (32 + 16 + MAX_N2)
MAX_OUTPUT_BYTES = MAX_INSTANCES * 33


def encode_fixed(value, width):
    if width == 0:
        return ""
    return format(value, f"0{width}b").translate(FLIP)


def encode_record(modulus, bit_count, payload):
    return (
        encode_fixed(modulus, 32)
        + encode_fixed(bit_count, 16)
        + encode_fixed(payload, bit_count)
    )


def encode_raw_record(modulus, bit_count, raw_bits):
    assert len(raw_bits) == bit_count
    return encode_fixed(modulus, 32) + encode_fixed(bit_count, 16) + raw_bits


def make_congruent_payload(modulus, bit_count, target):
    limit = 1 << bit_count
    assert target < modulus
    assert target < limit
    quotient = (limit - 1 - target) // modulus
    return quotient * modulus + target


def oracle(text):
    bits = "".join(ch for ch in text if ch == "0" or ch == "1")
    pos = 0
    total = len(bits)
    lines = []
    while pos < total:
        n1_raw = bits[pos:pos + 32]
        pos += 32
        n2_raw = bits[pos:pos + 16]
        pos += 16
        assert len(n1_raw) == 32 and len(n2_raw) == 16
        modulus = int(n1_raw.translate(FLIP), 2)
        bit_count = int(n2_raw.translate(FLIP), 2)
        assert modulus > 0
        payload_raw = bits[pos:pos + bit_count]
        pos += bit_count
        assert len(payload_raw) == bit_count
        payload = int(payload_raw.translate(FLIP), 2) if bit_count > 0 else 0
        _, remainder = divmod(payload, modulus)
        lines.append(format(remainder, "b").translate(FLIP))
    return "".join(line + "\n" for line in lines)


SAMPLE = (
    "1111111111111111111111000100111011111111111011110011100111000100\n"
    "1111111111111111111111000100101111111111111011000100100001000011111\n"
)
assert oracle(SAMPLE) == "0101101001\n0010001111\n"
assert oracle(encode_raw_record(1, 0, "")) == "1\n"
assert oracle(encode_raw_record(MAX_N1, 32, encode_fixed(MAX_N1 - 1, 32))) == (
    "0" * 31 + "1\n"
)
assert oracle(encode_record(945, 16, 50747)) == "0101101001\n"


def make_random_block(rng, count):
    records = []
    for idx in range(count):
        mode = idx % 5
        if mode == 0:
            modulus = rng.randint(1, 2048)
            bit_count = rng.randint(0, 128)
        elif mode == 1:
            modulus = rng.randint(1, 1 << 20)
            bit_count = rng.randint(0, 320)
        elif mode == 2:
            modulus = rng.randint((1 << 31) - 128, (1 << 31) + 128)
            bit_count = rng.randint(30, 512)
        elif mode == 3:
            modulus = rng.randint(1, MAX_N1)
            bit_count = rng.randint(0, 400)
        else:
            modulus = rng.randint(1, MAX_N1)
            bit_count = rng.randint(0, 1200) if idx < 25 else rng.randint(0, 200)
        payload = rng.getrandbits(bit_count) if bit_count > 0 else 0
        records.append(encode_record(modulus, bit_count, payload))
    return "\n".join(records)


def make_exhaustive_cases():
    cases = []
    for modulus in range(1, 9):
        records = []
        for bit_count in range(0, 4):
            for payload in range(1 << bit_count):
                records.append(encode_record(modulus, bit_count, payload))
        cases.append((f"m{modulus}", "\n".join(records)))
    return cases


def build_suite():
    suite = Suite(
        "INTER",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "zero_bits_mod1", encode_raw_record(1, 0, ""))
    suite.add("02_tiny", "zero_bits_mod2", encode_raw_record(2, 0, ""))
    suite.add(
        "02_tiny",
        "single_bit_set",
        "\n".join([
            encode_raw_record(1, 1, "1"),
            encode_raw_record(1, 1, "0"),
            encode_raw_record(2, 1, "1"),
            encode_raw_record(2, 1, "0"),
            encode_raw_record(3, 1, "0"),
        ]),
    )
    suite.add(
        "02_tiny",
        "leading_zero_payload",
        "\n".join([
            encode_raw_record(7, 5, "11111"),
            encode_raw_record(7, 5, "11110"),
            encode_raw_record(7, 5, "11000"),
        ]),
    )

    suite.add(
        "03_boundary",
        "signed_32bit_edge",
        "\n".join([
            encode_record((1 << 31) - 1, 31, (1 << 31) - 2),
            encode_record((1 << 31) - 1, 31, (1 << 31) - 1),
            encode_record(1 << 31, 32, (1 << 31) - 1),
            encode_record(1 << 31, 32, 1 << 31),
            encode_record(1 << 31, 32, (1 << 32) - 1),
            encode_record((1 << 31) + 1, 33, (1 << 33) - 1),
        ]),
    )
    suite.add(
        "03_boundary",
        "unsigned_32bit_max",
        "\n".join([
            encode_record(MAX_N1, 32, 0),
            encode_record(MAX_N1, 32, 1),
            encode_record(MAX_N1, 32, MAX_N1 - 1),
            encode_record(MAX_N1, 32, MAX_N1),
            encode_record(MAX_N1 - 1, 32, MAX_N1 - 2),
            encode_record(MAX_N1 - 1, 32, MAX_N1 - 1),
        ]),
    )
    suite.add(
        "03_boundary",
        "n2_edges",
        "\n".join([
            encode_raw_record(MAX_N1, 0, ""),
            encode_raw_record(MAX_N1, 1, "0"),
            encode_raw_record(MAX_N1, 31, "0" * 31),
            encode_raw_record(MAX_N1, 32, "0" * 32),
            encode_raw_record(MAX_N1, 33, "0" * 33),
            encode_raw_record(MAX_N1, MAX_N2 - 1, "0" * (MAX_N2 - 1)),
            encode_raw_record(MAX_N1, MAX_N2, "0" * MAX_N2),
        ]),
    )
    suite.add(
        "03_boundary",
        "mod_one_large",
        "\n".join([
            encode_raw_record(1, 32, "0" * 32),
            encode_raw_record(1, MAX_N2, "0" * MAX_N2),
            encode_raw_record(1, MAX_N2, "1" * MAX_N2),
        ]),
    )
    suite.add(
        "03_boundary",
        "remainder_edges",
        "\n".join([
            encode_record(997, 40, make_congruent_payload(997, 40, 0)),
            encode_record(997, 40, make_congruent_payload(997, 40, 1)),
            encode_record(997, 40, make_congruent_payload(997, 40, 996)),
            encode_record(MAX_N1, 100, make_congruent_payload(MAX_N1, 100, 0)),
            encode_record(MAX_N1, 100, make_congruent_payload(MAX_N1, 100, 1)),
            encode_record(MAX_N1, 100, make_congruent_payload(MAX_N1, 100, MAX_N1 - 1)),
        ]),
    )

    suite.add(
        "04_structured",
        "all_zero_and_all_one",
        "\n".join([
            encode_raw_record(1234567, 5000, "1" * 5000),
            encode_raw_record(1234567, 5000, "0" * 5000),
            encode_raw_record(MAX_N1, 4096, "1" * 4096),
            encode_raw_record(MAX_N1, 4096, "0" * 4096),
        ]),
    )
    suite.add(
        "04_structured",
        "alternating_patterns",
        "\n".join([
            encode_raw_record(65537, 4096, "01" * 2048),
            encode_raw_record(65537, 4096, "10" * 2048),
            encode_raw_record(MAX_N1 - 4, 4097, ("01" * 2048) + "0"),
            encode_raw_record(MAX_N1 - 4, 4097, ("10" * 2048) + "1"),
        ]),
    )
    suite.add(
        "04_structured",
        "single_set_bit",
        "\n".join([
            encode_raw_record(1000003, 1024, "0" + "1" * 1023),
            encode_raw_record(1000003, 1024, "1" * 1023 + "0"),
            encode_raw_record(1000003, 1024, "1" * 511 + "0" + "1" * 512),
            encode_raw_record(MAX_N1, 2048, "0" + "1" * 2047),
        ]),
    )
    suite.add(
        "04_structured",
        "exact_multiples",
        "\n".join(
            encode_record(mod_val, 300, make_congruent_payload(mod_val, 300, 0))
            for mod_val in [1, 2, 3, 7, 17, 1024, 65537, (1 << 31) - 1, 1 << 31, MAX_N1]
        ),
    )

    suite.add(
        "05_adversarial",
        "all_zero_raw_max",
        encode_raw_record(MAX_N1, MAX_N2, "0" * MAX_N2),
    )
    suite.add(
        "05_adversarial",
        "largest_prime_max_bits",
        encode_raw_record(MAX_N1 - 4, MAX_N2, ("0" * (MAX_N2 - 1)) + "1"),
    )
    suite.add(
        "05_adversarial",
        "power_of_two_31_wave",
        "\n".join([
            encode_raw_record(1 << 31, 65535, ("0" * 31 + "1" * 32) * 1040 + "0" * 15),
            encode_raw_record((1 << 31) - 1, 65535, ("1" * 31 + "0" * 32) * 1040 + "1" * 15),
        ]),
    )
    suite.add(
        "05_adversarial",
        "max_work_min_output",
        encode_raw_record(1, MAX_N2, "01" * (MAX_N2 // 2) + "0"),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    rng_max = random.Random(20260808)
    max_input_records = []
    for _ in range(MAX_INSTANCES):
        modulus = rng_max.randint(1, MAX_N1)
        payload = rng_max.getrandbits(MAX_N2)
        max_input_records.append(encode_record(modulus, MAX_N2, payload))
    suite.add("08_max_input", "two_hundred_max_stream", "".join(max_input_records))

    max_out_records = []
    for idx in range(MAX_INSTANCES):
        modulus = MAX_N1 - (idx % 3)
        target = modulus - 1 - (idx % 2)
        max_out_records.append(encode_record(modulus, 32, target))
    suite.add("09_max_output", "two_hundred_32bit_rem", "\n".join(max_out_records))

    suite.add("10_format", "blank_lines", "\n\n" + SAMPLE.replace("\n", "\n\n\n"))
    suite.add(
        "10_format",
        "leading_trailing_spaces",
        "   " + SAMPLE.splitlines()[0] + "   \n  \n\t" + SAMPLE.splitlines()[1] + " \t \n",
    )
    suite.add(
        "10_format",
        "crlf_endings",
        SAMPLE.replace("\n", "\r\n"),
        raw=True,
    )
    suite.add(
        "10_format",
        "continuous_no_newlines",
        SAMPLE.replace("\n", ""),
    )
    rec1_a = encode_fixed(945, 32)
    rec1_b = encode_fixed(16, 16)
    rec1_c = encode_fixed(50747, 16)
    suite.add(
        "10_format",
        "whitespace_inside_record",
        f"{rec1_a[:10]} {rec1_a[10:20]}\n{rec1_a[20:]}\t{rec1_b}  {rec1_c[:8]}\r\n{rec1_c[8:]}\n",
        raw=True,
    )

    suite.add(
        "11_state",
        "twenty_identical",
        "\n".join([encode_record(945, 16, 50747)] * 20),
    )
    suite.add(
        "11_state",
        "alternating_zero_and_max",
        "\n".join([
            encode_raw_record(MAX_N1, MAX_N2, "0" * MAX_N2),
            encode_raw_record(1, 0, ""),
            encode_raw_record(MAX_N1, 32, encode_fixed(MAX_N1 - 1, 32)),
            encode_raw_record(2, 0, ""),
            encode_raw_record(MAX_N1 - 4, 1000, "10" * 500),
            encode_raw_record(3, 1, "0"),
        ] * 4),
    )
    suite.add(
        "11_state",
        "alternating_zero_and_full_rem",
        "\n".join([
            encode_record(MAX_N1, 64, make_congruent_payload(MAX_N1, 64, 0)),
            encode_record(MAX_N1, 64, make_congruent_payload(MAX_N1, 64, MAX_N1 - 1)),
        ] * 15),
    )

    suite.add(
        "12_numeric",
        "powers_of_two_series",
        "\n".join(
            encode_record(mod_val, exp + 1, (1 << exp) - delta)
            for mod_val in [(1 << 31) - 1, 1 << 31, (1 << 31) + 1, MAX_N1 - 4, MAX_N1]
            for exp in [31, 32, 33, 63, 64, 65, 127, 128, 1024]
            for delta in (0, 1)
        ),
    )
    suite.add(
        "12_numeric",
        "trailing_zero_remainders",
        "\n".join([
            encode_record(MAX_N1, 64, make_congruent_payload(MAX_N1, 64, 1 << 31)),
            encode_record(MAX_N1, 64, make_congruent_payload(MAX_N1, 64, 1 << 30)),
            encode_record(MAX_N1, 64, make_congruent_payload(MAX_N1, 64, (1 << 31) + 2)),
            encode_record(1 << 31, 64, make_congruent_payload(1 << 31, 64, 1 << 30)),
            encode_record(1 << 31, 64, make_congruent_payload(1 << 31, 64, 0)),
        ]),
    )
    suite.add(
        "12_numeric",
        "two_to_65535_minus_one",
        "\n".join([
            encode_raw_record((1 << 31) - 1, MAX_N2, "0" * MAX_N2),
            encode_raw_record(1 << 31, MAX_N2, "0" * MAX_N2),
            encode_raw_record((1 << 31) + 1, MAX_N2, "0" * MAX_N2),
            encode_raw_record(MAX_N1 - 4, MAX_N2, "0" * MAX_N2),
        ]),
    )

    rng_long = random.Random(20261313)
    long_run_records = []
    for _ in range(MAX_INSTANCES):
        payload = rng_long.getrandbits(MAX_N2)
        long_run_records.append(encode_record(MAX_N1 - 4, MAX_N2, payload))
    suite.add("13_long_run", "two_hundred_prime_mod_max", "\n".join(long_run_records))

    extreme_records = []
    for idx in range(MAX_INSTANCES):
        modulus = MAX_N1 if idx % 2 == 0 else MAX_N1 - 4
        target = modulus - 1 - (idx % 2)
        payload = make_congruent_payload(modulus, MAX_N2, target)
        extreme_records.append(encode_record(modulus, MAX_N2, payload))
    suite.add("14_extreme", "max_input_and_max_output", "".join(extreme_records))

    suite.add("15_envelope", "no_trailing_newline", SAMPLE.rstrip("\n"), raw=True)
    suite.add(
        "15_envelope",
        "tabs_crlf_blanks",
        "\t  \r\n" + SAMPLE.splitlines()[0] + "\t\r\n \t \r\n" + SAMPLE.splitlines()[1] + "\t",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_trailing_blanks",
        "   \n\t\n" + SAMPLE + "\n   \t  \n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "single_huge_token",
        encode_raw_record(MAX_N1 - 4, MAX_N2, "01" * (MAX_N2 // 2) + "0"),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "trailing_whitespace_eof",
        SAMPLE + " \t\r\n   \t",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The problem processes a flat bit stream iteratively with fixed loops and zero recursion or graph depth.",
    )

    rng_mem = random.Random(20261717)
    mem_records = []
    for _ in range(MAX_INSTANCES):
        modulus = rng_mem.randint(1 << 30, MAX_N1)
        payload = rng_mem.getrandbits(MAX_N2)
        mem_records.append(encode_record(modulus, MAX_N2, payload))
    suite.add("17_memory", "max_buffer_crlf", "\r\n".join(mem_records) + "\r\n", raw=True)

    suite.skip(
        "18_precision",
        "The specification requires exact integer binary division remainders with no floating-point values or rounding.",
    )
    suite.skip(
        "19_collision",
        "The solution scans a sequential bit stream modulo n1 directly without hash tables, sets, or key-based lookups.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The remainder of n3 divided by n1 is uniquely defined by exact arithmetic with no greedy or approximate choice.",
    )

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"in_max={report['max_input_bytes']}, out_max={report['max_output_bytes']}, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()

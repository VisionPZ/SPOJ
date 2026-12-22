#!/usr/bin/env python3
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MASK32 = 0xFFFFFFFF
MASK64 = 0xFFFFFFFFFFFFFFFF
ORACLE_BIN = Path("/tmp/MATRMUL_oracle_bin")
ORACLE_SRC = Path("/tmp/MATRMUL_oracle_bin.cpp")

ORACLE_CPP = """
#include <cstdint>
#include <cstdio>
#include <vector>

int main() {
    uint32_t size, multA, seedA, incA, bitsA, multB, seedB, incB, bitsB;
    if (scanf("%u %u %u %u %u %u %u %u %u",
              &size, &multA, &seedA, &incA, &bitsA,
              &multB, &seedB, &incB, &bitsB) != 9) {
        return 1;
    }
    const size_t total = static_cast<size_t>(size) * static_cast<size_t>(size);
    std::vector<uint32_t> left(total);
    std::vector<uint32_t> right(total);
    std::vector<uint64_t> product(total, 0);
    const uint32_t shiftA = 32u - bitsA;
    const uint32_t shiftB = 32u - bitsB;
    for (size_t idx = 0; idx < total; ++idx) {
        seedA = seedA * multA + incA;
        seedB = seedB * multB + incB;
        left[idx] = seedA >> shiftA;
        right[idx] = seedB >> shiftB;
    }
    #pragma omp parallel for schedule(static)
    for (uint32_t row = 0; row < size; ++row) {
        uint64_t* prodRow = &product[static_cast<size_t>(row) * size];
        const uint32_t* leftRow = &left[static_cast<size_t>(row) * size];
        for (uint32_t mid = 0; mid < size; ++mid) {
            const uint64_t leftVal = leftRow[mid];
            const uint32_t* rightRow = &right[static_cast<size_t>(mid) * size];
            for (uint32_t col = 0; col < size; ++col) {
                prodRow[col] += leftVal * static_cast<uint64_t>(rightRow[col]);
            }
        }
    }
    for (uint32_t row = 0; row < size; ++row) {
        uint64_t rowXor = 0;
        const uint64_t* prodRow = &product[static_cast<size_t>(row) * size];
        for (uint32_t col = 0; col < size; ++col) {
            rowXor ^= prodRow[col];
        }
        if (row > 0) {
            putchar(' ');
        }
        printf("%llu", static_cast<unsigned long long>(rowXor));
    }
    putchar('\\n');
    return 0;
}
""".lstrip()


def ensure_oracle_bin():
    src_hash = hashlib.sha256(ORACLE_CPP.encode("utf-8")).hexdigest()
    hash_file = Path("/tmp/MATRMUL_oracle_bin.sha")
    if ORACLE_BIN.exists() and hash_file.exists() and hash_file.read_text() == src_hash:
        return
    ORACLE_SRC.write_text(ORACLE_CPP, encoding="utf-8")
    subprocess.check_call(
        ["g++", "-O3", "-march=native", "-fopenmp", "-std=c++17",
         "-o", str(ORACLE_BIN), str(ORACLE_SRC)]
    )
    hash_file.write_text(src_hash, encoding="utf-8")


def python_oracle(params):
    size, mult_a, seed_a, inc_a, bits_a, mult_b, seed_b, inc_b, bits_b = params
    shift_a = 32 - bits_a
    shift_b = 32 - bits_b
    left = [[0] * size for _ in range(size)]
    right = [[0] * size for _ in range(size)]
    for row in range(size):
        for col in range(size):
            seed_a = (seed_a * mult_a + inc_a) & MASK32
            seed_b = (seed_b * mult_b + inc_b) & MASK32
            left[row][col] = seed_a >> shift_a
            right[row][col] = seed_b >> shift_b
    out = []
    for row in range(size):
        row_xor = 0
        for col in range(size):
            total = 0
            for mid in range(size):
                total = (total + left[row][mid] * right[mid][col]) & MASK64
            row_xor ^= total
        out.append(str(row_xor))
    return " ".join(out) + "\n"


def constant_oracle(params):
    size, mult_a, seed_a, inc_a, bits_a, mult_b, seed_b, inc_b, bits_b = params
    if mult_a == 0:
        val_a = (inc_a & MASK32) >> (32 - bits_a)
    else:
        val_a = (seed_a & MASK32) >> (32 - bits_a)
    if mult_b == 0:
        val_b = (inc_b & MASK32) >> (32 - bits_b)
    else:
        val_b = (seed_b & MASK32) >> (32 - bits_b)
    entry = (size * val_a * val_b) & MASK64
    val = str(entry) if (size & 1) else "0"
    return " ".join([val] * size) + "\n"


def oracle(text):
    values = [int(tok) for tok in text.split()]
    assert len(values) == 9
    size, mult_a, seed_a, inc_a, bits_a, mult_b, seed_b, inc_b, bits_b = values
    is_const_a = (mult_a == 0) or (mult_a == 1 and inc_a == 0)
    is_const_b = (mult_b == 0) or (mult_b == 1 and inc_b == 0)
    if size <= 48:
        return python_oracle(values)
    if is_const_a and is_const_b:
        return constant_oracle(values)
    ensure_oracle_bin()
    normalized_input = " ".join(str(v) for v in values) + "\n"
    proc = subprocess.run(
        [str(ORACLE_BIN)],
        input=normalized_input.encode("ascii"),
        capture_output=True,
        check=True,
    )
    return proc.stdout.decode("ascii")


def fmt(size, mult_a, seed_a, inc_a, bits_a, mult_b, seed_b, inc_b, bits_b):
    return f"{size} {mult_a} {seed_a} {inc_a} {bits_a} {mult_b} {seed_b} {inc_b} {bits_b}"


def main():
    ensure_oracle_bin()
    sample_text = "4 1664525 0 1013904223 26 1664525 1 1013904223 26"
    assert oracle(sample_text) == "3929555766216722 770418013451752 7738542081270672 4286515685761206\n"
    assert constant_oracle((4095, 0, 0, MASK32, 26, 0, 0, MASK32, 26)).split()[0] == str(4095 * ((1 << 26) - 1) ** 2)
    native_sample = subprocess.run(
        [str(ORACLE_BIN)],
        input=(sample_text + "\n").encode("ascii"),
        capture_output=True,
        check=True,
    ).stdout.decode("ascii")
    assert native_sample == python_oracle([int(t) for t in sample_text.split()])
    assert python_oracle((1, 0, 0, MASK32, 1, 0, 0, MASK32, 1)) == "1\n"

    max_input_target = len(fmt(4096, MASK32, MASK32, MASK32, 26, MASK32, MASK32, MASK32, 26)) + 1
    max_output_target = 4096 * 21

    suite = Suite(
        "MATRMUL",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    suite.sample(sample_text)

    suite.add("02_tiny", "n1_zero", fmt(1, 0, 0, 0, 1, 0, 0, 0, 1))
    suite.add("02_tiny", "n1_one", fmt(1, 0, 0, MASK32, 1, 0, 0, MASK32, 1))
    suite.add("02_tiny", "n1_max", fmt(1, 0, 0, MASK32, 26, 0, 0, MASK32, 26))
    suite.add("02_tiny", "n2_basic", fmt(2, 1664525, 3, 1013904223, 26, 1103515245, 7, 12345, 26))
    suite.add("02_tiny", "n3_odd", fmt(3, 1664525, 11, 1013904223, 26, 1664525, 29, 1013904223, 26))

    suite.add("03_boundary", "n63_max26", fmt(63, 1664525, 5, 1013904223, 26, 1103515245, 9, 12345, 26))
    suite.add("03_boundary", "n64_max26", fmt(64, 1664525, 5, 1013904223, 26, 1103515245, 9, 12345, 26))
    suite.add("03_boundary", "n65_max26", fmt(65, 1664525, 5, 1013904223, 26, 1103515245, 9, 12345, 26))
    suite.add("03_boundary", "n127_max26", fmt(127, 1664525, 5, 1013904223, 26, 1103515245, 9, 12345, 26))
    suite.add("03_boundary", "n128_max26", fmt(128, 1664525, 5, 1013904223, 26, 1103515245, 9, 12345, 26))
    suite.add("03_boundary", "n129_max26", fmt(129, 1664525, 5, 1013904223, 26, 1103515245, 9, 12345, 26))
    suite.add("03_boundary", "n129_max25", fmt(129, 1664525, 5, 1013904223, 25, 1103515245, 9, 12345, 25))
    suite.add("03_boundary", "n257_asym", fmt(257, 1664525, 5, 1013904223, 26, 1103515245, 9, 12345, 25))

    suite.add("04_structured", "all_zero_256", fmt(256, 0, 0, 0, 26, 0, 0, 0, 26))
    suite.add("04_structured", "all_max_256", fmt(256, 0, 0, MASK32, 26, 0, 0, MASK32, 26))
    suite.add("04_structured", "all_max_255", fmt(255, 0, 0, MASK32, 26, 0, 0, MASK32, 26))
    suite.add("04_structured", "const_seed_130", fmt(130, 1, 0xABCDEF01, 0, 26, 1, 0x12345678, 0, 26))
    suite.add("04_structured", "alternating_131", fmt(131, MASK32, 0x80000000, 0, 26, MASK32, 0x7FFFFFFF, 0, 26))

    suite.add("05_adversarial", "n193_deep25", fmt(193, 214013, 17, 2531011, 25, 1664525, 19, 1013904223, 25))
    suite.add("05_adversarial", "n289_odd26", fmt(289, 22695477, 1, 1, 26, 134775813, 2, 1, 26))
    suite.add("05_adversarial", "n513_mixed", fmt(513, 1664525, 99, 1013904223, 26, 69069, 77, 1, 1))

    def make_random_case(rng, _per_seed):
        size_choices = [1, 2, 3, 5, 7, 8, 9, 15, 16, 17, 31, 32, 33, 47, 48, 63, 64, 65, 72, 95, 128, 129, 144, 193, 256, 257]
        size = rng.choice(size_choices)
        bits_a = rng.randint(1, 26)
        bits_b = rng.randint(1, 26)
        return fmt(
            size,
            rng.randrange(0, 1 << 32),
            rng.randrange(0, 1 << 32),
            rng.randrange(0, 1 << 32),
            bits_a,
            rng.randrange(0, 1 << 32),
            rng.randrange(0, 1 << 32),
            rng.randrange(0, 1 << 32),
            bits_b,
        )

    suite.random_cases(make_random_case, seeds=32, per_seed=200)

    def make_exhaustive():
        for size in (1, 2, 3, 4):
            for bits in (1, 2, 26):
                yield f"n{size}_m{bits}", fmt(size, 1, size, bits, bits, 1, bits, size, bits)

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_bytes_4096", fmt(4096, MASK32, MASK32, MASK32, 26, MASK32, MASK32, MASK32, 26))
    suite.add("09_max_output", "max_bytes_4095", fmt(4095, 0, 0, MASK32, 26, 0, 0, MASK32, 26))

    suite.add("10_format", "extra_spaces", "  4   1664525  0  1013904223  26  1664525  1  1013904223  26   \n\n")
    suite.add("10_format", "multiline_tokens", "4\n1664525 0 1013904223 26\n1664525 1 1013904223 26\n")

    suite.add("11_state", "repeat_tiny_a", fmt(17, 1664525, 0, 1013904223, 26, 1664525, 1, 1013904223, 26))
    suite.add("11_state", "repeat_tiny_b", fmt(17, 1664525, 2, 1013904223, 26, 1664525, 3, 1013904223, 26))

    suite.add("12_numeric", "near_2p64_n4096", fmt(4096, 0, 0, MASK32, 26, 0, 0, MASK32, 26))
    suite.add("12_numeric", "max_bit26_n257", fmt(257, 4294967291, 4294967295, 4294967289, 26, 4294967279, 4294967295, 4294967293, 26))
    suite.add("12_numeric", "high_bits_odd_n19", fmt(19, 0, 0, MASK32, 26, 0, 0, MASK32, 26))

    suite.add("13_long_run", "full_entropy_4096", fmt(4096, 1664525, 0, 1013904223, 26, 1664525, 1, 1013904223, 26))
    suite.add("14_extreme", "max_all_4096", fmt(4096, 4294967291, 4294967295, 4294967289, 26, 4294967279, 4294967295, 4294967293, 26))

    suite.add(
        "15_envelope",
        "crlf_tabs_zeros_no_eof",
        "0004\t001664525\t0000\t1013904223\t026\r\n  001664525\t001\t1013904223\t26  ",
        expected="3929555766216722 770418013451752 7738542081270672 4286515685761206\n",
        raw=True,
    )

    suite.add("17_memory", "full_deep25_4096", fmt(4096, 1664525, 7, 1013904223, 25, 1103515245, 13, 12345, 25))

    suite.skip(
        "16_recursion",
        "MATRMUL uses fixed Strassen recursion depth at most 6 for n up to 4096, so deep stack overflow cannot occur.",
    )
    suite.skip(
        "18_precision",
        "MATRMUL computes exact integer products modulo 2^64 with no floating-point inputs or rounding tolerances.",
    )
    suite.skip(
        "19_collision",
        "MATRMUL stores dense matrices in flat arrays indexed by row and column with no hash containers or keys.",
    )
    suite.skip(
        "20_heuristic_trap",
        "MATRMUL requires the exact deterministic matrix product and row XOR with no greedy choice or approximation.",
    )

    suite.write()


if __name__ == "__main__":
    main()

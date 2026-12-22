#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "PLYGRND"
MAX_SCALED = 10_000_000_000 - 1
SAMPLE = ("1\n4.000\n2\n1.000 1.000\n3\n1.455 2.958 4.424\n"
          "7\n1.230 2.577 3.411 2.968 5.301 4.398 6.777\n0\n")


def parse_scaled(token):
    whole, _, fraction = token.partition(".")
    fraction = (fraction + "000")[:3]
    return int(whole) * 1000 + int(fraction)


def format_scaled(value):
    return f"{value // 1000}.{value % 1000:03d}"


def dataset(radii):
    return f"{len(radii)}\n" + " ".join(format_scaled(radius) for radius in radii) + "\n"


def case_text(datasets):
    return "".join(datasets) + "0\n"


def brute_possible(values):
    ordered = sorted(values)
    size = 1 << len(ordered)
    subset_sum = [0] * size
    subset_max = [0] * size
    subset_count = [0] * size
    for mask in range(1, size):
        low = mask & -mask
        index = low.bit_length() - 1
        previous = mask ^ low
        subset_sum[mask] = subset_sum[previous] + ordered[index]
        subset_max[mask] = max(subset_max[previous], ordered[index])
        subset_count[mask] = subset_count[previous] + 1
        if subset_count[mask] >= 2 and subset_max[mask] <= subset_sum[mask] - subset_max[mask]:
            return True
    return False


def prefix_possible(values):
    running = 0
    for index, value in enumerate(sorted(values)):
        if index > 0 and running >= value:
            return True
        running += value
    return False


def possible(values):
    if len(values) <= 12:
        return brute_possible(values)
    return prefix_possible(values)


def oracle(text):
    tokens = text.split()
    cursor = 0
    answers = []
    while cursor < len(tokens):
        wire_count = int(tokens[cursor])
        cursor += 1
        if wire_count == 0:
            break
        radii = [parse_scaled(tokens[cursor + offset]) for offset in range(wire_count)]
        cursor += wire_count
        answers.append("YES" if possible(radii) else "NO")
    return "\n".join(answers) + ("\n" if answers else "")


def random_block(rng, per_seed):
    datasets = []
    for _ in range(per_seed):
        wire_count = rng.randint(1, 20)
        style = rng.randint(0, 3)
        radii = []
        for _ in range(wire_count):
            if style == 0:
                value = rng.randint(1, 10_000)
            elif style == 1:
                value = rng.randint(1, MAX_SCALED)
            elif style == 2:
                value = rng.randint(1, 100) * 1000
            else:
                value = rng.choice([1, 999, 1000, 1001, 500_000, MAX_SCALED])
            radii.append(value)
        datasets.append(dataset(radii))
    return case_text(datasets)


def exhaustive_inputs():
    entries = []
    for wire_count in range(1, 5):
        for mask in range(4 ** wire_count):
            digits = []
            rest = mask
            for _ in range(wire_count):
                digits.append(rest % 4)
                rest //= 4
            entries.append(dataset([(digit + 1) * 1000 for digit in digits]))
    for start in range(0, len(entries), 100):
        yield f"grid_{start:03d}", case_text(entries[start:start + 100])


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=200_000, max_output_bytes=20_000)

    assert oracle(SAMPLE) == "NO\nYES\nNO\nYES\n"
    for trial in range(3000):
        rng = random.Random(trial)
        values = [rng.randint(1, 30) for _ in range(rng.randint(1, 12))]
        assert brute_possible(values) == prefix_possible(values), values
    rng = random.Random(99)
    large = [rng.randint(1, 9_999_999_999) for _ in range(20)]
    assert brute_possible(large) == prefix_possible(large), large

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        case_text([dataset([1000])]),
        case_text([dataset([1])]),
        case_text([dataset([1000, 1000])]),
        case_text([dataset([1000, 2000])]),
        case_text([dataset([MAX_SCALED, MAX_SCALED])]),
        case_text([dataset([1000]), dataset([1000, 1000])]),
    ])

    suite.add_many("03_boundary", [
        case_text([dataset([MAX_SCALED])]),
        case_text([dataset([MAX_SCALED] * 20)]),
        case_text([dataset([1] * 20)]),
        case_text([dataset([MAX_SCALED] + [1] * 19)]),
        case_text([dataset([MAX_SCALED, MAX_SCALED - 1])]),
        case_text([dataset([MAX_SCALED, 1])]),
        case_text([dataset([999 + index * 1000 for index in range(20)])]),
        case_text([dataset([3 * (1 << index) for index in range(20)])]),
    ])

    suite.add_many("04_structured", [
        case_text([dataset([500_000] * 20)]),
        case_text([dataset([(index + 1) * 1000 for index in range(20)])]),
        case_text([dataset([(20 - index) * 1000 for index in range(20)])]),
        case_text([dataset([1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000,
                            256000, 512000, 1024000, 2048000, 4096000, 8192000,
                            16384000, 32768000, 65536000, 131072000, 262144000,
                            524288000])]),
        case_text([dataset([MAX_SCALED if index % 2 else 1 for index in range(20)])]),
        case_text([dataset([1] * 10 + [MAX_SCALED] * 10)]),
        case_text([dataset([1000, 1000, 2000, 2000, 2000, 3000, 3000, 3000, 3000])]),
    ])

    suite.add_many("05_adversarial", [
        case_text([dataset([1 << index for index in range(20)])]),
        case_text([dataset([(1 << index) if index < 19 else (1 << 19) - 1
                            for index in range(20)])]),
        case_text([dataset([MAX_SCALED] * 19 + [MAX_SCALED - 1])]),
        case_text([dataset([1000] * 20)]),
        case_text([dataset([(1 << 19) + 1] + [(1 << index) for index in range(19)])]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    max_line = dataset([MAX_SCALED] * 20)
    per_dataset = len(max_line.encode())
    count = 200_000 // per_dataset + 1
    suite.add("08_max_input", "long_numbers",
              case_text([dataset([rng.randint(9_000_000_000, MAX_SCALED)
                                  for _ in range(20)]) for _ in range(count)]))

    yes_pair = dataset([1000, 1000])
    pair_count = 20_000 // 4 + 1
    suite.add("09_max_output", "many_answers",
              case_text([yes_pair] * pair_count))

    suite.add_many("10_format", [
        " 2 \n 1.000  2.000 \n 0 \n",
        "2\n1.000\t2.000\n0\n",
        "2\r\n1.000 2.000\r\n0\r\n",
        "\n\n2\n\n1.000\n\n2.000\n\n0\n\n",
        "3\n1.000\n2.000\n3.000\n1\n1.000\n0\n",
        case_text([dataset([1000, 2000])]) + "\t \n",
        "2\n1.5 2.5\n0\n",
        "3\n1.25 2.5 3.75\n0\n",
        "2\n107 1\n0\n",
    ])

    suite.add_many("11_state", [
        case_text([dataset([1000, 2000])] * 50),
        case_text([dataset([1000, 2000]), dataset([3000, 4000])] * 25),
        case_text([dataset([index * 1000 + 1 for index in range(20)])] * 10),
        case_text([dataset([1000] * (index % 5 + 1)) for index in range(60)]),
    ])

    suite.add_many("12_numeric", [
        case_text([dataset([MAX_SCALED - 1] * 20)]),
        case_text([dataset([MAX_SCALED] * 19 + [1])]),
        case_text([dataset([1, 2, 3])]),
        case_text([dataset([1, 2, 4])]),
        case_text([dataset([1001, 2002, 3003])]),
        case_text([dataset([1001, 2002, 3004])]),
        case_text([dataset([MAX_SCALED // 2, MAX_SCALED // 2])]),
        case_text([dataset([MAX_SCALED // 2, MAX_SCALED // 2 + 1])]),
    ])

    suite.add("13_long_run", "many_datasets",
              case_text([dataset([rng.randint(1, 100_000) for _ in range(20)])
                         for _ in range(400)]))

    suite.add("14_extreme", "combined_maxima",
              case_text([dataset([MAX_SCALED - rng.randint(0, 999) for _ in range(20)])
                         for _ in range(700)]))

    suite.add("15_envelope", "no_trailing_newline",
              "2\n1.000 2.000\n0", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "002\n0001.500 0002.500\n0\n", raw=True)
    suite.add("15_envelope", "tabs",
              "2\t1.000\t2.000\n0\n", raw=True)
    suite.add("15_envelope", "carriage_returns",
              "2\r\n3.500 4.500\r\n0\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces",
              "2 \n1.000 2.000 \n0 \n", raw=True)
    suite.add("15_envelope", "blank_separators",
              "\n\n2\n\n1.000\n\n2.000\n\n0\n", raw=True)
    suite.add("15_envelope", "huge_token",
              "2\n" + "0" * 2000 + "1.500 " + "0" * 2000 + "2.500\n0\n", raw=True)

    suite.add("17_memory", "large_buffer",
              case_text([dataset([rng.randint(1, MAX_SCALED) for _ in range(20)])
                         for _ in range(500)]))

    suite.add_many("18_precision", [
        case_text([dataset([1, 1, 2])]),
        case_text([dataset([1, 1, 3])]),
        case_text([dataset([999, 1000, 1999])]),
        case_text([dataset([999, 1000, 2000])]),
        case_text([dataset([1, 499, 500])]),
        case_text([dataset([1, 499, 501])]),
        case_text([dataset([333, 333, 333, 999])]),
        case_text([dataset([333, 333, 333, 1000])]),
        case_text([dataset([MAX_SCALED, MAX_SCALED, MAX_SCALED])]),
        case_text([dataset([1] * 19 + [2])]),
        case_text([dataset([500] * 20)]),
        case_text([dataset([1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                            11, 12, 13, 14, 15, 16, 17, 18, 19, 210])]),
        case_text([dataset([1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                            11, 12, 13, 14, 15, 16, 17, 18, 19, 209])]),
    ])

    suite.add_many("20_heuristic_trap", [
        case_text([dataset([10_000, 3000, 3000, 3000])]),
        case_text([dataset([10_000, 3000, 3000])]),
        case_text([dataset([10_000, 5000, 4000])]),
        case_text([dataset([9000, 4000, 4000, 4000, 1000])]),
    ])

    suite.skip("16_recursion",
               "K is at most 20 and the check is an iterative sort and prefix scan, "
               "so the statement has no recursion or deep chain to test")
    suite.skip("19_collision",
               "the solution sorts at most 20 numbers and uses no hash container, "
               "so there are no keys that could collide")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()

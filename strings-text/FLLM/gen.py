#!/usr/bin/env python3
import heapq
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_sequences(text):
    tokens = text.split()
    iterator = iter(tokens)
    sequence_count = int(next(iterator))
    sequences = []
    for _ in range(sequence_count):
        length = int(next(iterator))
        sequences.append([int(next(iterator)) for _ in range(length)])
    return sequences


def naive_heap_merge(sequences):
    max_value = max(value for seq in sequences for value in seq)
    sentinel = max_value + 1
    augmented = [seq + [sentinel] for seq in sequences]
    heap = [(augmented[i], i, 0) for i in range(len(augmented)) if len(sequences[i]) > 0]
    heapq.heapify(heap)
    output = []
    while heap:
        current, seq_index, offset = heapq.heappop(heap)
        output.append(str(current[0]))
        next_offset = offset + 1
        if next_offset < len(sequences[seq_index]):
            heapq.heappush(heap, (augmented[seq_index][next_offset:], seq_index, next_offset))
    return " ".join(output) + "\n"


def doubling_merge(sequences):
    flat = []
    starts = []
    ends = []
    real_values = set()
    for seq in sequences:
        starts.append(len(flat))
        for value in seq:
            flat.append(value)
            real_values.add(value)
        ends.append(len(flat))
        flat.append(0)
    flat.append(0)
    total_len = len(flat)
    sorted_values = sorted(real_values)
    compressed = {value: index + 1 for index, value in enumerate(sorted_values)}
    separator = len(sorted_values) + 1
    rank = [0] * total_len
    for i in range(len(sequences)):
        start = starts[i]
        end = ends[i]
        for pos in range(start, end):
            rank[pos] = compressed[flat[pos]]
        rank[end] = separator
    rank[total_len - 1] = 0
    step = 1
    shift = 21
    pos_mask = (1 << shift) - 1
    while step < total_len:
        packed = []
        current_rank = rank
        for pos in range(total_len):
            second = current_rank[pos + step] if pos + step < total_len else 0
            packed.append((((current_rank[pos] << shift) | second) << shift) | pos)
        packed.sort()
        next_rank = [0] * total_len
        prev_key = packed[0] >> shift
        group_id = 0
        next_rank[packed[0] & pos_mask] = 0
        for item in packed[1:]:
            key = item >> shift
            if key != prev_key:
                group_id += 1
                prev_key = key
            next_rank[item & pos_mask] = group_id
        rank = next_rank
        if group_id == total_len - 1:
            break
        step <<= 1
    heap = [(rank[starts[i]], i) for i in range(len(sequences)) if starts[i] < ends[i]]
    heapq.heapify(heap)
    cursors = starts[:]
    output = []
    heap_pop = heapq.heappop
    heap_replace = heapq.heapreplace
    while heap:
        _, seq_index = heap[0]
        pos = cursors[seq_index]
        output.append(str(flat[pos]))
        pos += 1
        cursors[seq_index] = pos
        if pos < ends[seq_index]:
            heap_replace(heap, (rank[pos], seq_index))
        else:
            heap_pop(heap)
    return " ".join(output) + "\n"


def oracle(text):
    sequences = parse_sequences(text)
    answer = doubling_merge(sequences)
    total_cards = sum(len(seq) for seq in sequences)
    if total_cards <= 250:
        assert answer == naive_heap_merge(sequences)
    return answer


def format_case(sequences):
    lines = [str(len(sequences))]
    for seq in sequences:
        lines.append(str(len(seq)) + " " + " ".join(str(value) for value in seq))
    return "\n".join(lines) + "\n"


def thue_morse(length):
    return [bin(i).count("1") & 1 for i in range(length)]


def check_oracle_constants():
    assert oracle("3\n1 2\n1 100\n1 1\n") == "1 2 100\n"
    assert oracle("2\n1 2\n2 2 1\n") == "2 1 2\n"
    assert oracle("2\n2 1 2\n3 1 2 0\n") == "1 1 2 0 2\n"
    assert oracle("2\n2 -5 2\n2 -5 -10\n") == "-5 -10 -5 2\n"


def build_random_block(rng, per_seed, seed_index):
    mode = seed_index % 4
    remaining = per_seed
    sequences = []
    while remaining > 0:
        if mode == 0:
            max_len = min(remaining, 12)
            length = rng.randint(1, max_len)
            seq = [rng.randint(0, 2) for _ in range(length)]
        elif mode == 1:
            max_len = min(remaining, 20)
            length = rng.randint(1, max_len)
            seq = [rng.randint(0, 20) for _ in range(length)]
        elif mode == 2:
            max_len = min(remaining, 15)
            length = rng.randint(1, max_len)
            seq = [rng.randint(0, 99999999) for _ in range(length)]
        else:
            max_len = min(remaining, 8)
            length = rng.randint(1, max_len)
            seq = [rng.randint(-50, 50) for _ in range(length)]
        sequences.append(seq)
        remaining -= length
    return format_case(sequences)


def build_exhaustive():
    small_seqs = []
    for length in (1, 2):
        for mask in range(1 << length):
            seq = [(mask >> bit) & 1 for bit in range(length)]
            small_seqs.append(seq)
    cases = []
    for first_index in range(len(small_seqs)):
        for second_index in range(first_index, len(small_seqs)):
            label = f"p{first_index:02d}_{second_index:02d}"
            cases.append((label, format_case([small_seqs[first_index], small_seqs[second_index]])))
    return cases


def main():
    check_oracle_constants()
    suite = Suite(
        "FLLM",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=9005005,
        max_output_bytes=9000000,
    )
    suite.sample("3\n1 2\n1 100\n1 1\n")

    suite.add("02_tiny", "n1_l1_zero", format_case([[0]]))
    suite.add("02_tiny", "n1_l1_one", format_case([[1]]))
    suite.add("02_tiny", "n1_l1_max", format_case([[99999999]]))
    suite.add("02_tiny", "n1_l2_desc", format_case([[5, 1]]))
    suite.add("02_tiny", "n2_l1_eq", format_case([[7], [7]]))
    suite.add("02_tiny", "n2_l1_diff", format_case([[9], [3]]))

    suite.add("03_boundary", "n1000_l1", format_case([[i % 1000] for i in range(1000)]))
    suite.add("03_boundary", "n1_l1000", format_case([[99999999 - i for i in range(1000)]]))
    suite.add("03_boundary", "n2_l999_l1000", format_case([[0] * 999, [0] * 999 + [1]]))
    suite.add("03_boundary", "minmax_cards", format_case([[0, 99999999], [99999998, 1]]))

    suite.add("04_structured", "sorted_asc", format_case([[i * 10 + j for j in range(10)] for i in range(20)]))
    suite.add("04_structured", "reverse_desc", format_case([[1000 - i * 10 - j for j in range(10)] for i in range(20)]))
    suite.add("04_structured", "all_equal", format_case([[42] * 30 for _ in range(15)]))
    suite.add("04_structured", "all_distinct", format_case([[i * 100 + j for j in range(20)] for i in range(25)]))
    suite.add("04_structured", "alternating", format_case([[((i + j) & 1) for j in range(40)] for i in range(20)]))
    suite.add("04_structured", "palindromes", format_case([list(range(1, 15)) + list(range(14, 0, -1)) for _ in range(10)]))
    suite.add("04_structured", "ramp_lengths", format_case([[1] * i + [2] for i in range(1, 41)]))

    suite.add("05_adversarial", "long_eq_prefix", format_case([[1] * 250 + [i] for i in range(20)]))
    suite.add("05_adversarial", "nested_prefixes", format_case([[1] * i for i in range(1, 121)]))
    tm_word = thue_morse(256)
    suite.add("05_adversarial", "thue_morse_shifts", format_case([tm_word[i:] + tm_word[:i] for i in range(0, 256, 8)]))
    suite.add("05_adversarial", "fib_like", format_case([[((i * 13 + j * 21) % 3) for j in range(180)] for i in range(30)]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        suite.add("06_random", f"s{seed:02d}", build_random_block(rng, 200, seed), seed=seed)

    suite.exhaustive_cases(build_exhaustive)

    distinct_seqs = []
    current_val = 10000000
    for _ in range(1000):
        distinct_seqs.append(list(range(current_val, current_val + 1000)))
        current_val += 1000
    suite.add("08_max_input", "distinct_1000x1000", format_case(distinct_seqs))

    rng_out = random.Random(90001234)
    rand_out_seqs = [[rng_out.randint(10000000, 99999999) for _ in range(1000)] for _ in range(910)]
    suite.add("09_max_output", "rand_910x1000", format_case(rand_out_seqs))

    suite.add("10_format", "blank_lines", "3\n\n1   2\n\n\n1\t100\n\n1  1  \n\n")
    suite.add("10_format", "crlf_spaces", "3\r\n  2  5  1\r\n2  5  2\r\n1  5\r\n", raw=True)

    suite.add("11_state", "repeated_identical", format_case([[3, 1, 4, 1, 5] for _ in range(40)]))
    suite.add("11_state", "mixed_reset", format_case([[9, 1], [9, 1, 0], [9, 1], [0, 9], [9, 1, 9], [0]]))

    suite.add("12_numeric", "wide_span_radix", format_case([[0, 99999999, 50000000], [99999999, 0, 1], [0, 1, 99999998]]))
    suite.add("12_numeric", "negative_values", format_case([[-99999999, -1, 0], [-99999999, -2, 99999999], [-1, -100, 0]]))
    suite.add("12_numeric", "radix_boundaries", format_case([[65535, 65536, 0], [65535, 65534, 131072], [0, 16777215, 16777216]]))

    alt_seqs = [[1 if (i + j) % 2 == 0 else 2 for j in range(1000)] for i in range(1000)]
    suite.add("13_long_run", "alt_1000x1000", format_case(alt_seqs))

    extreme_seqs = [[99999998] * 999 + [99999000 + i] for i in range(1000)]
    suite.add("14_extreme", "near_max_lcp999", format_case(extreme_seqs))

    suite.add("15_envelope", "no_newline_zeros", "3\n000001 000002\n000001 000000\n000001 000002", raw=True)
    suite.add("15_envelope", "tabs_crlf_trail", " 2 \t\r\n\t 0003\t 00010\t00000\t00005  \r\n \r\n 0002\t00010 00000   ", raw=True)
    suite.add("15_envelope", "huge_single_line", "1\n1000 " + " ".join(str(i) for i in range(1000)), raw=True)

    suite.skip(
        "16_recursion",
        "FLLM specifies N<=1000 flat sequences of length L<=1000 with no graph, tree, or recursive nesting; SA-IS recursion depth is at most 20.",
    )

    mem_seqs = [[0] * 999 + [i & 1] for i in range(1000)]
    suite.add("17_memory", "full_1000x1000", format_case(mem_seqs))

    suite.skip(
        "18_precision",
        "FLLM compares and outputs integer card values smaller than 100000000 with no floating-point numbers, division, or rounding in the statement.",
    )

    suite.add("19_collision", "clustered_stride", format_case([[i * 100000 + j * 100000 for j in range(40)] for i in range(30)]))
    suite.add("19_collision", "thue_morse_pairs", format_case([tm_word[:128], tm_word[1:129], tm_word[:127] + [1 - tm_word[127]], tm_word[:128]]))

    suite.add("20_heuristic_trap", "zero_sentinel_trap", format_case([[2], [2, 1]]))
    suite.add("20_heuristic_trap", "shorter_prefix_trap", format_case([[1, 2], [1, 2, 0]]))
    suite.add("20_heuristic_trap", "first_card_trap", format_case([[1, 5], [1, 2]]))
    suite.add("20_heuristic_trap", "lookahead_10_trap", format_case([[1] * 10 + [5], [1] * 10 + [2]]))
    suite.add("20_heuristic_trap", "high_prefix_longer", format_case([[2, 5, 1], [2, 5]]))
    suite.add("20_heuristic_trap", "mixed_lengths", format_case([[1, 9], [1, 2, 3, 4, 5], [1, 2]]))

    suite.write()


if __name__ == "__main__":
    main()

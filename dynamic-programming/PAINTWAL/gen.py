#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

ORACLE_CACHE = {}

def solve_grid(row0, row1):
    n = len(row0)
    mapping = {}
    grid0 = [0] * n
    grid1 = [0] * n
    for col in range(n):
        ch = row0[col]
        if ch not in mapping:
            mapping[ch] = len(mapping)
        grid0[col] = mapping[ch]
        ch = row1[col]
        if ch not in mapping:
            mapping[ch] = len(mapping)
        grid1[col] = mapping[ch]
    key = (tuple(grid0), tuple(grid1))
    cached = ORACLE_CACHE.get(key)
    if cached is not None:
        return cached
    color_count = len(mapping)
    if color_count == 1:
        ORACLE_CACHE[key] = 1
        return 1
    color_masks = [0] * color_count
    for col in range(n):
        color_masks[grid0[col]] |= 1 << col
        color_masks[grid1[col]] |= 1 << (n + col)
    full = (1 << (2 * n)) - 1
    row_full = (1 << n) - 1

    def peel_safe(mask):
        cost = 0
        while mask:
            changed = False
            for color_idx in range(color_count):
                sub = color_masks[color_idx] & mask
                if not sub:
                    continue
                sub0 = sub & row_full
                sub1 = sub >> n
                union = sub0 | sub1
                left = (union & -union).bit_length() - 1
                right = union.bit_length() - 1
                span = ((1 << (right - left + 1)) - 1) << left
                box = (span if sub0 else 0) | ((span << n) if sub1 else 0)
                if (box & mask) == sub:
                    mask ^= sub
                    cost += 1
                    changed = True
            if not changed:
                break
        return mask, cost

    start, start_cost = peel_safe(full)
    if start == 0:
        ORACLE_CACHE[key] = start_cost
        return start_cost
    dist = {start: start_cost}
    max_b = 2 * n + 2
    buckets = [[] for _ in range(max_b)]
    buckets[start_cost].append(start)
    best = 2 * n
    cur = start_cost
    while cur < best:
        if not buckets[cur]:
            cur += 1
            continue
        mask = buckets[cur].pop()
        if dist[mask] != cur:
            continue
        for color_idx in range(color_count):
            sub = color_masks[color_idx] & mask
            if not sub:
                continue
            other = mask ^ sub
            sub0 = sub & row_full
            sub1 = sub >> n
            other0 = other & row_full
            other1 = other >> n
            pending = sub0
            while pending:
                left = (pending & -pending).bit_length() - 1
                right = left
                while right + 1 < n and not ((other0 >> (right + 1)) & 1):
                    right += 1
                span = ((1 << (right - left + 1)) - 1) << left
                pending &= ~span
                next_mask, rc = peel_safe(mask & ~span)
                next_cost = cur + 1 + rc
                if next_mask == 0:
                    if next_cost < best:
                        best = next_cost
                elif next_cost < best and next_cost < dist.get(next_mask, 99):
                    dist[next_mask] = next_cost
                    buckets[next_cost].append(next_mask)
            pending = sub1
            while pending:
                left = (pending & -pending).bit_length() - 1
                right = left
                while right + 1 < n and not ((other1 >> (right + 1)) & 1):
                    right += 1
                span = ((1 << (right - left + 1)) - 1) << left
                pending &= ~span
                next_mask, rc = peel_safe(mask & ~(span << n))
                next_cost = cur + 1 + rc
                if next_mask == 0:
                    if next_cost < best:
                        best = next_cost
                elif next_cost < best and next_cost < dist.get(next_mask, 99):
                    dist[next_mask] = next_cost
                    buckets[next_cost].append(next_mask)
            both_other = other0 | other1
            pending = (sub0 | sub1) & ~both_other
            while pending:
                left = (pending & -pending).bit_length() - 1
                right = left
                while right + 1 < n and not ((both_other >> (right + 1)) & 1):
                    right += 1
                span = ((1 << (right - left + 1)) - 1) << left
                pending &= ~span
                if (sub0 & span) and (sub1 & span):
                    next_mask, rc = peel_safe(mask & ~(span | (span << n)))
                    next_cost = cur + 1 + rc
                    if next_mask == 0:
                        if next_cost < best:
                            best = next_cost
                    elif next_cost < best and next_cost < dist.get(next_mask, 99):
                        dist[next_mask] = next_cost
                        buckets[next_cost].append(next_mask)
    ORACLE_CACHE[key] = best
    return best

assert solve_grid("ABA", "CBC") == 3
assert solve_grid("BAA", "CCB") == 3
assert solve_grid("BBB", "BAB") == 2
assert solve_grid("ACBB", "ACCA") == 3
assert solve_grid("ABAB", "BABA") == 5
assert solve_grid("ABBB", "CCCB") == 3
assert solve_grid("ABABABAB", "BABABABA") == 9

def format_cases(cases):
    lines = [str(len(cases))]
    for row0, row1 in cases:
        lines.append(str(len(row0)))
        lines.append(row0)
        lines.append(row1)
    return "\n".join(lines) + "\n"

def oracle(text):
    tokens = text.split()
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    out_lines = []
    for case_idx in range(1, test_count + 1):
        width = int(tokens[pos])
        pos += 1
        row0 = tokens[pos]
        row1 = tokens[pos + 1]
        pos += 2
        assert len(row0) == width and len(row1) == width
        ans = solve_grid(row0, row1)
        out_lines.append(f"Case #{case_idx}: {ans}")
    return "\n".join(out_lines) + "\n"

def make_random_block(rng, count):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    cases = []
    for idx in range(count):
        if idx < 12:
            n = rng.randint(1, 3)
            k = rng.randint(1, min(6, 2 * n))
        elif idx < 40:
            n = rng.randint(4, 6)
            k = rng.randint(2, min(8, 2 * n))
        else:
            n = 8 if idx % 3 != 0 else rng.randint(5, 8)
            k = rng.choice((2, 3, 4, 5, 6, 8, 12, 16, 26))
        pool = rng.sample(alphabet, k)
        row0 = "".join(rng.choice(pool) for _ in range(n))
        row1 = "".join(rng.choice(pool) for _ in range(n))
        cases.append((row0, row1))
    return format_cases(cases)

def main():
    suite = Suite(
        "PAINTWAL",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=100000,
        max_output_bytes=60000,
    )
    sample_text = (
        "3\n"
        "3\nABA\nCBC\n"
        "3\nBAA\nCCB\n"
        "3\nBBB\nBAB\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "n1_same", format_cases([("A", "A")]))
    suite.add("02_tiny", "n1_diff", format_cases([("A", "B")]))
    suite.add("02_tiny", "n1_z", format_cases([("Z", "Z"), ("Z", "A")]))
    suite.add("02_tiny", "n2_same", format_cases([("AA", "AA")]))
    suite.add("02_tiny", "n2_checker", format_cases([("AB", "BA")]))
    suite.add("02_tiny", "n2_stripes_v", format_cases([("AB", "AB")]))
    suite.add("02_tiny", "n2_stripes_h", format_cases([("AA", "BB")]))
    suite.add("02_tiny", "n2_diag", format_cases([("AA", "AB"), ("AB", "AA"), ("BA", "AA"), ("AA", "BA")]))
    suite.add("02_tiny", "n2_four", format_cases([("AB", "CD")]))

    suite.add("03_boundary", "n8_single_a", format_cases([("AAAAAAAA", "AAAAAAAA")]))
    suite.add("03_boundary", "n8_single_z", format_cases([("ZZZZZZZZ", "ZZZZZZZZ")]))
    suite.add("03_boundary", "n8_all_16", format_cases([("ABCDEFGH", "IJKLMNOP")]))
    suite.add("03_boundary", "n8_high_letters", format_cases([("STUVWXYZ", "ZYXWVUTS")]))
    suite.add("03_boundary", "n8_row_stripes", format_cases([("AAAAAAAA", "ZZZZZZZZ")]))
    suite.add("03_boundary", "n8_col_stripes", format_cases([("AZAZAZAZ", "AZAZAZAZ")]))
    suite.add("03_boundary", "n8_outer_wrap", format_cases([("AZZZZZZA", "ABBBBBBA"), ("AAAAAAAA", "ABBBBBBA")]))

    suite.add("04_structured", "patterns", format_cases([
        ("ABCDEFGH", "ABCDEFGH"),
        ("HGFEDCBA", "HGFEDCBA"),
        ("ABCDCBAZ", "ZABCDCBA"),
        ("AAAABBBB", "BBBBAAAA"),
        ("AABBCCDD", "DDAABBCC"),
        ("ABABABAB", "ABABABAB"),
        ("ABCABCAB", "ABCABCAB"),
        ("ABCDABCD", "ABCDABCD"),
        ("BBBBBBBB", "BBBABBBB"),
        ("AABBBBAA", "AABBBBAA"),
        ("ABCDDCBA", "DCBAABCD"),
        ("AABCCBAA", "DDEFFEED"),
    ]))

    suite.add("05_adversarial", "worst_shapes", format_cases([
        ("ABABABAB", "BABABABA"),
        ("ABCDABCD", "CDABCDAB"),
        ("ABCDEABC", "BCDEABCD"),
        ("ABCDEFAB", "BCDEFABC"),
        ("ABCDEFGH", "BCDEFGHA"),
        ("ABACABAC", "CACBCACB"),
        ("ABCDDCBA", "BADCABDC"),
        ("AABBAABB", "BAABBAAB"),
        ("ABABABAB", "BCBCBCBC"),
        ("ABABABAB", "CBABABAC"),
        ("AZAZAZAZ", "ZAZAZAZA"),
        ("ABCDABCD", "BADCFEHG"),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    exhaustive_2x3 = []
    for mask in range(64):
        r0 = "".join("B" if (mask >> c) & 1 else "A" for c in range(3))
        r1 = "".join("B" if (mask >> (3 + c)) & 1 else "A" for c in range(3))
        exhaustive_2x3.append((r0, r1))
    suite.add("07_exhaustive", "all_2x3_2col", format_cases(exhaustive_2x3))

    exhaustive_2x2 = []
    for a in "ABC":
        for b in "ABC":
            for c in "ABC":
                for d in "ABC":
                    exhaustive_2x2.append((a + b, c + d))
    suite.add("07_exhaustive", "all_2x2_3col", format_cases(exhaustive_2x2))

    rng_max = random.Random(9001)
    max_in_cases = []
    alpha_full = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for idx in range(5000):
        k = rng_max.choice((2, 3, 4, 5, 6, 8, 12, 16))
        pool = rng_max.sample(alpha_full, k)
        r0 = "".join(rng_max.choice(pool) for _ in range(8))
        r1 = "".join(rng_max.choice(pool) for _ in range(8))
        max_in_cases.append((r0, r1))
    suite.add("08_max_input", "t5000_n8", format_cases(max_in_cases))

    max_out_cases = []
    for idx in range(5000):
        if idx % 2 == 0:
            max_out_cases.append(("ABCDEFGH", "IJKLMNOP"))
        else:
            max_out_cases.append(("ZYXWVUTS", "RQPONMLK"))
    suite.add("09_max_output", "t5000_max_ans", format_cases(max_out_cases))

    suite.add(
        "10_format",
        "blank_and_spaces",
        "\n  3  \n\n  3 \n  ABA  \n  CBC \n\n\n 3\n BAA \n CCB\n\n 3 \n BBB \n BAB \n\n",
        raw=True,
        expected="Case #1: 3\nCase #2: 3\nCase #3: 2\n",
    )
    suite.add(
        "10_format",
        "repeated_sample",
        format_cases([("ABA", "CBC"), ("BAA", "CCB"), ("BBB", "BAB")] * 10),
    )

    suite.add("11_state", "mixed_reset", format_cases([
        ("ABCDEFGH", "IJKLMNOP"),
        ("AAAAAAAA", "AAAAAAAA"),
        ("ABCDABCD", "CDABCDAB"),
        ("Z", "Z"),
        ("ABABABAB", "BABABABA"),
        ("A", "B"),
        ("MNOPQRST", "UVWXYZAB"),
        ("ACBB", "ACCA"),
        ("Q", "Q"),
        ("ABCDEFGH", "IJKLMNOP"),
        ("BBBBBBBB", "BBBBBBBB"),
        ("ABABABAB", "BABABABA"),
    ]))

    suite.add("12_numeric", "full_alphabet_extremes", format_cases([
        ("A", "A"),
        ("Z", "Z"),
        ("ABCDEFGH", "IJKLMNOP"),
        ("QRSTUVWX", "YZABCDEF"),
        ("GHIJKLMN", "OPQRSTUV"),
        ("WXYZABCD", "EFGHIJKL"),
    ]))
    suite.add("12_numeric", "case_numbering_1000", format_cases([
        ("ABA", "CBC") if i % 4 == 0 else
        ("BAA", "CCB") if i % 4 == 1 else
        ("BBB", "BAB") if i % 4 == 2 else
        ("ACBB", "ACCA")
        for i in range(1000)
    ]))

    hard_pool = [
        ("ABCDABCD", "CDABCDAB"),
        ("ABABABAB", "BABABABA"),
        ("ABACABAC", "CACBCACB"),
        ("ABCDDCBA", "BADCABDC"),
        ("ABCDEABC", "BCDEABCD"),
    ]
    long_cases = []
    for _ in range(50):
        long_cases.extend(hard_pool)
    suite.add("13_long_run", "hard_repeat_250", format_cases(long_cases))

    rng_ext = random.Random(314159)
    extreme_cases = []
    for idx in range(5000):
        if idx % 50 == 0:
            extreme_cases.append(("ABCDABCD", "CDABCDAB"))
        elif idx % 50 == 1:
            extreme_cases.append(("ABABABAB", "BABABABA"))
        elif idx % 50 == 2:
            extreme_cases.append(("ABCDEFGH", "IJKLMNOP"))
        else:
            k = rng_ext.choice((2, 3, 4, 6, 16))
            pool = rng_ext.sample(alpha_full, k)
            r0 = "".join(rng_ext.choice(pool) for _ in range(8))
            r1 = "".join(rng_ext.choice(pool) for _ in range(8))
            extreme_cases.append((r0, r1))
    suite.add("14_extreme", "combined_t5000_n8", format_cases(extreme_cases))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3\n3\nABA\nCBC\n3\nBAA\nCCB\n3\nBBB\nBAB",
        raw=True,
        expected="Case #1: 3\nCase #2: 3\nCase #3: 2\n",
    )
    suite.add(
        "15_envelope",
        "crlf",
        "3\r\n3\r\nABA\r\nCBC\r\n3\r\nBAA\r\nCCB\r\n3\r\nBBB\r\nBAB\r\n",
        raw=True,
        expected="Case #1: 3\nCase #2: 3\nCase #3: 2\n",
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs",
        "\t003\t\n\n\t008\t\n  ABABABAB \t\n\tBABABABA  \n\n004\n\tACBB\nACCA\t\n\t001\n\tA\n\tB",
        raw=True,
        expected="Case #1: 9\nCase #2: 3\nCase #3: 2\n",
    )
    suite.add(
        "15_envelope",
        "blank_only_separators",
        "2\n   \n\t\n3\n   \nABA\n   \nCBC\n\t\n4\n\nACBB\n   \nACCA\n",
        raw=True,
        expected="Case #1: 3\nCase #2: 3\n",
    )

    suite.skip(
        "16_recursion",
        "statement caps wall width at 8 and solver uses iterative A* with no recursion or deep chain",
    )

    mem_cases = []
    for idx in range(500):
        if idx % 3 == 0:
            mem_cases.append(("ABCDEFGH", "IJKLMNOP"))
        elif idx % 3 == 1:
            mem_cases.append(("ABCDABCD", "CDABCDAB"))
        else:
            mem_cases.append(("ABABABAB", "BABABABA"))
    suite.add("17_memory", "max_16col_and_65k_states", format_cases(mem_cases))

    suite.skip(
        "18_precision",
        "statement asks for exact integer brush step counts on discrete uppercase letter grids with no floats",
    )
    suite.skip(
        "19_collision",
        "solver indexes fixed-size arrays over 26 letters and 65536 bitmasks without any hash container",
    )

    suite.add("20_heuristic_trap", "interval_dp_traps", format_cases([
        ("ACBB", "ACCA"),
        ("ABBB", "CCCB"),
        ("XAAAY", "BBXCC"),
        ("BAABB", "BBAAA"),
        ("AACBC", "BDDAA"),
        ("CBABC", "AACDD"),
        ("BCCBB", "CCBBC"),
        ("DAADE", "CCDDC"),
        ("BAAD", "CBDC"),
        ("AEBDE", "DDABB"),
        ("EDDCB", "EACDA"),
        ("DDACC", "DBCAB"),
        ("ABBC", "CCBA"),
        ("AABBA", "BAABB"),
    ]))

    suite.write()
    print(f"wrote {len(suite.cases)} cases")

if __name__ == "__main__":
    main()

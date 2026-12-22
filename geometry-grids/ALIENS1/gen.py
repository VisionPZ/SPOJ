#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef"
VALUE = {ch: idx for idx, ch in enumerate(ALPHABET)}
BASE = 42
MOD = 21 * (BASE ** 3) + 18 * (BASE ** 2) + 15 * BASE + 14
PRIME_POWERS = (
    (2, 2, 4, 2),
    (7, 1, 7, 6),
    (131, 1, 131, 130),
    (433, 1, 433, 432),
)
MAX_CASES = 500
MAX_DIGITS = 10000
MAX_INPUT_BYTES = 4 + MAX_CASES * (MAX_DIGITS + 3 + MAX_DIGITS + 1)
MAX_OUTPUT_BYTES = MAX_CASES * 5
CHUNK = 64
BASE_POW_CHUNK = BASE ** CHUNK
CHUNK_MODS = {mod: pow(BASE, CHUNK, mod) for _, _, mod, _ in PRIME_POWERS}
for _, _, _, phi_pe in PRIME_POWERS:
    CHUNK_MODS[phi_pe] = pow(BASE, CHUNK, phi_pe)
CHUNK_MODS[MOD] = pow(BASE, CHUNK, MOD)


def parse_chunk_exact(text):
    acc = 0
    for ch in text:
        acc = acc * BASE + VALUE[ch]
    return acc


def parse_mod(token, mod):
    acc = 0
    step = CHUNK_MODS[mod]
    pos = 0
    length = len(token)
    while pos + CHUNK <= length:
        acc = (acc * step + parse_chunk_exact(token[pos:pos + CHUNK])) % mod
        pos += CHUNK
    if pos < length:
        tail = token[pos:]
        acc = (acc * pow(BASE, len(tail), mod) + parse_chunk_exact(tail)) % mod
    return acc


def parse_exp_for_prime_power(token, exp_cap, phi_pe):
    trimmed = token.lstrip("0")
    if not trimmed:
        return True, 0
    if len(trimmed) <= 4:
        exact = parse_chunk_exact(trimmed)
        if exact < exp_cap:
            return True, exact
    return False, parse_mod(trimmed, phi_pe)


def to_base42(number):
    if number == 0:
        return "0"
    out = []
    cur = number
    while cur > 0:
        cur, rem = divmod(cur, BASE)
        out.append(ALPHABET[rem])
    out.reverse()
    return "".join(out)


def crt_combine(residues):
    total = 0
    for (_, _, pe, _), rem in zip(PRIME_POWERS, residues):
        other = MOD // pe
        inv = pow(other, -1, pe)
        total = (total + rem * other * inv) % MOD
    return total


def eval_power_crt(left_tok, right_tok):
    residues = []
    for prime, exp_cap, pe, phi_pe in PRIME_POWERS:
        base_pe = parse_mod(left_tok, pe)
        is_small, exp_info = parse_exp_for_prime_power(right_tok, exp_cap, phi_pe)
        if is_small:
            residues.append(pow(base_pe, exp_info, pe))
        elif base_pe % prime == 0:
            residues.append(0)
        else:
            residues.append(pow(base_pe, exp_info, pe))
    return crt_combine(residues)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    pos = 1
    lines = []
    for _ in range(count):
        left_tok = tokens[pos]
        op = tokens[pos + 1]
        right_tok = tokens[pos + 2]
        pos += 3
        if op == "+":
            val = (parse_mod(left_tok, MOD) + parse_mod(right_tok, MOD)) % MOD
        elif op == "-":
            val = (parse_mod(left_tok, MOD) - parse_mod(right_tok, MOD)) % MOD
        elif op == "*":
            val = (parse_mod(left_tok, MOD) * parse_mod(right_tok, MOD)) % MOD
        elif op == "^":
            val = eval_power_crt(left_tok, right_tok)
        else:
            raise ValueError(f"unknown op {op!r}")
        lines.append(to_base42(val))
    return "\n".join(lines) + ("\n" if lines else "")


def verify_oracle():
    assert MOD == 1588244
    assert to_base42(MOD) == "LIFE"
    assert to_base42(MOD - 1) == "LIFD"
    phi_total = 673920
    assert to_base42(phi_total) == "941U"
    assert oracle("1\n2 ^ 941U\n") == to_base42(pow(2, phi_total, MOD)) + "\n"
    for base in (0, 1, 2, 4, 7, 14, 28, 131, 433, 1588243, 1588244):
        base_s = to_base42(base)
        for exp in (0, 1, 2, 3, 7, 130, 432):
            exp_s = to_base42(exp)
            assert oracle(f"1\n{base_s} ^ {exp_s}\n") == to_base42(pow(base, exp, MOD)) + "\n"


def rand_b42(rng, length):
    if length == 1:
        return ALPHABET[rng.randint(0, BASE - 1)]
    first = ALPHABET[rng.randint(1, BASE - 1)]
    rest = rng.choices(ALPHABET, k=length - 1)
    return first + "".join(rest)


def make_lines(pairs):
    return f"{len(pairs)}\n" + "\n".join(f"{a} {op} {b}" for a, op, b in pairs) + "\n"


def make_random_block(rng, per_seed):
    ops = ("+", "-", "*", "^")
    special_vals = [
        "0", "1", "2", "4", "7", "E", "S", to_base42(131), to_base42(433),
        "941U", "941T", "941V", "LIFD", "LIFE", "LIFF",
    ]
    rows = []
    for _ in range(per_seed):
        op = rng.choice(ops)
        mode = rng.randint(0, 9)
        if mode == 0:
            left = rng.choice(special_vals)
            right = rng.choice(special_vals)
        elif mode <= 3:
            left = rand_b42(rng, rng.randint(1, 8))
            right = rand_b42(rng, rng.randint(1, 8))
        elif mode <= 7:
            left = rand_b42(rng, rng.randint(1, 60))
            right = rand_b42(rng, rng.randint(1, 60))
        else:
            left = rand_b42(rng, rng.randint(1, 180))
            right = rand_b42(rng, rng.randint(1, 180))
        rows.append((left, op, right))
    return make_lines(rows)


def build_four_digit_pairs(seed, count, length_a, length_b, ops):
    rng = random.Random(seed)
    min_four = BASE ** 3
    rows = []
    while len(rows) < count:
        op = ops[len(rows) % len(ops)]
        left = rand_b42(rng, length_a)
        right = rand_b42(rng, length_b)
        if op == "+":
            val = (parse_mod(left, MOD) + parse_mod(right, MOD)) % MOD
        elif op == "-":
            val = (parse_mod(left, MOD) - parse_mod(right, MOD)) % MOD
        elif op == "*":
            val = (parse_mod(left, MOD) * parse_mod(right, MOD)) % MOD
        else:
            val = eval_power_crt(left, right)
        if val >= min_four:
            rows.append((left, op, right))
    return make_lines(rows)


def main():
    verify_oracle()
    suite = Suite(
        "ALIENS1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "11\n"
        "a + a\n"
        "e - A\n"
        "91 * 89\n"
        "AEIOU + abcd\n"
        "A - B\n"
        "b ^ 2\n"
        "5 ^ 0\n"
        "123 - 45\n"
        "ABC * 10\n"
        "6 - 6\n"
        "0 ^ 0\n"
    )
    suite.sample(sample_text)

    tiny_cases = [
        ("zero_add", "1\n0 + 0\n"),
        ("zero_sub", "1\n0 - 0\n"),
        ("zero_mul", "1\n0 * 0\n"),
        ("zero_pow_zero", "1\n0 ^ 0\n"),
        ("zero_pow_one", "1\n0 ^ 1\n"),
        ("max_digit_ops", "4\nf + f\nf - 0\nf * f\nf ^ 1\n"),
    ]
    for label, text in tiny_cases:
        suite.add("02_tiny", label, text)

    phi = 673920
    boundary_rows = []
    for base in (0, 1, 2, 3, 4, 7, 131, 433, MOD - 1, MOD, MOD + 1):
        bs = to_base42(base)
        for exp in (0, 1, 2, 3, phi - 1, phi, phi + 1, 2 * phi):
            boundary_rows.append((bs, "^", to_base42(exp)))
    suite.add("03_boundary", "mod_phi_grid", make_lines(boundary_rows))

    sub_boundary = []
    for x in (0, 1, 41, 42, MOD - 2, MOD - 1, MOD, MOD + 1, 2 * MOD - 1, 2 * MOD):
        xs = to_base42(x)
        for y in (0, 1, MOD - 1, MOD, MOD + 1):
            ys = to_base42(y)
            sub_boundary.append((xs, "-", ys))
            sub_boundary.append((xs, "+", ys))
            sub_boundary.append((xs, "*", ys))
    suite.add("03_boundary", "arith_wrap", make_lines(sub_boundary))

    five_hundred_small = [(to_base42(i % BASE), ("+", "-", "*", "^")[i % 4], to_base42((i * 7) % BASE))
                          for i in range(MAX_CASES)]
    suite.add("03_boundary", "max_t_single_digit", make_lines(five_hundred_small))

    pow_boundaries = [
        (to_base42(MOD - 1), "^", to_base42(MOD - 1)),
        (to_base42(MOD), "^", "1" + "0" * 9999),
        ("f" * 10000, "^", "f" * 10000),
        ("1", "^", "f" * 10000),
        ("0", "^", "1" + "0" * 9999),
    ]
    suite.add("03_boundary", "max_digit_single_ops", make_lines(pow_boundaries))

    all_equal_rows = []
    for ch in ("1", "9", "A", "Z", "a", "f"):
        s = ch * 200
        for op in ("+", "-", "*", "^"):
            all_equal_rows.append((s, op, s))
    suite.add("04_structured", "all_equal_digits", make_lines(all_equal_rows))

    alt_a = "0f" * 100
    alt_b = "f0" * 100
    alt_c = "aZ" * 100
    alt_d = "1" + "0" * 199
    alt_rows = []
    for x in (alt_a.lstrip("0"), alt_b, alt_c, alt_d):
        for y in (alt_a.lstrip("0"), alt_b, alt_c, alt_d):
            alt_rows.append((x, "^", y))
            alt_rows.append((x, "*", y))
    suite.add("04_structured", "alternating_patterns", make_lines(alt_rows))

    asc = ALPHABET[1:] * 5
    desc = ALPHABET[:0:-1] * 5
    suite.add(
        "04_structured",
        "ascending_descending",
        make_lines([
            (asc, "+", desc),
            (desc, "-", asc),
            (asc, "-", desc),
            (asc, "*", desc),
            (asc, "^", desc),
            (desc, "^", asc),
        ]),
    )

    gcd_factors = [2, 4, 7, 14, 28, 131, 262, 524, 433, 866, 917, 1732, 3031, 3668, 56723, MOD]
    adv_rows = []
    for f in gcd_factors:
        fs = to_base42(f)
        for mult in (0, 1, 2, 3):
            for offset in (-1, 0, 1):
                exp = mult * phi + offset
                if exp >= 0:
                    adv_rows.append((fs, "^", to_base42(exp)))
        adv_rows.append((to_base42(f + MOD), "^", to_base42(phi)))
        adv_rows.append((to_base42(f + 2 * MOD), "^", to_base42(2 * phi)))
    suite.add("05_adversarial", "gcd_totient_trap", make_lines(adv_rows))

    adv_large = []
    for idx, f in enumerate(gcd_factors):
        large_base = to_base42(f * (10 ** 40))
        large_exp = to_base42(phi * (42 ** 80) + (idx % 5))
        adv_large.append((large_base, "^", large_exp))
        adv_large.append((to_base42(f), "^", large_exp))
    suite.add("05_adversarial", "gcd_huge_exp", make_lines(adv_large))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def exhaustive_all():
        for op_name, op in (("add", "+"), ("sub", "-"), ("mul", "*"), ("pow", "^")):
            rows = [(ALPHABET[x], op, ALPHABET[y]) for x in range(10) for y in range(10)]
            yield f"small_{op_name}", make_lines(rows)
        all_digits = []
        for x in range(BASE):
            dx = ALPHABET[x]
            all_digits.append((dx, "^", "2"))
            all_digits.append((dx, "^", "3"))
            all_digits.append((dx, "-", ALPHABET[BASE - 1 - x]))
            all_digits.append((dx, "+", ALPHABET[BASE - 1 - x]))
            all_digits.append((dx, "*", dx))
        yield "all_42_digits", make_lines(all_digits)

    suite.exhaustive_cases(exhaustive_all)

    rng_max = random.Random(20260808)
    max_in_rows = [
        (rand_b42(rng_max, MAX_DIGITS), ("+", "-", "*", "^")[i % 4], rand_b42(rng_max, MAX_DIGITS))
        for i in range(MAX_CASES)
    ]
    suite.add("08_max_input", "full_500x10000", make_lines(max_in_rows))

    suite.add(
        "09_max_output",
        "full_500x4digits",
        build_four_digit_pairs(20260909, MAX_CASES, 6, 6, ("+", "-", "*", "^")),
    )

    fmt_spaced = (
        "  5  \n\n"
        "   a\t+\ta   \n"
        "\n\n"
        "\tLIFD   -   1\t\n"
        "  AEIOU\t*\tabcd  \n"
        "\n"
        "  2\t\t^\t\t941U  \n"
        "  0  -  1  \n\n"
    )
    suite.add("10_format", "spaces_tabs_blanks", fmt_spaced)

    fmt_crlf = (
        "6\r\n"
        "a + a\r\n"
        "A - B\r\n"
        "b ^ 2\r\n"
        "0 ^ 0\r\n"
        "LIFD + 1\r\n"
        "2 ^ 941U\r\n"
    )
    suite.add("10_format", "crlf_lines", fmt_crlf, expected=oracle(fmt_crlf), raw=True)

    state_block = [
        ("f" * 50, "^", "f" * 50),
        ("2", "^", to_base42(phi)),
        ("0", "^", "0"),
        ("0", "^", "1"),
        ("0", "-", "1"),
        ("1", "+", "0"),
        ("LIFD", "+", "1"),
        ("0", "*", "f" * 50),
        ("2", "^", "1"),
        ("4", "^", "2"),
    ]
    suite.add("11_state", "repeated_mixed_blocks", make_lines(state_block * 20))

    state_zero_after_huge = [
        ("f" * 1000, "^", "f" * 1000),
        ("1", "^", "0"),
        ("0", "^", "0"),
        ("2", "^", "0"),
        ("2", "^", to_base42(phi)),
        ("2", "^", "1"),
        ("A", "-", "B"),
        ("B", "-", "A"),
    ]
    suite.add("11_state", "zero_after_huge", make_lines(state_zero_after_huge * 10))

    num_rows = [
        (to_base42(MOD - 1), "*", to_base42(MOD - 1)),
        (to_base42(MOD - 1), "+", to_base42(MOD - 1)),
        ("0", "-", to_base42(MOD - 1)),
        ("1", "-", to_base42(MOD - 1)),
        (to_base42(MOD - 1), "-", to_base42(MOD - 1)),
        (to_base42(MOD), "^", "0"),
        (to_base42(MOD), "^", "1"),
        (to_base42(MOD), "^", "2"),
        (to_base42(MOD), "^", to_base42(phi)),
        (to_base42(MOD), "^", to_base42(phi * 1000)),
        ("2", "^", to_base42((1 << 63) - 1)),
        ("2", "^", to_base42(1 << 63)),
        ("7", "^", to_base42((1 << 64) - 1)),
        (to_base42(131), "^", to_base42(1 << 64)),
        (to_base42(433), "^", to_base42(1 << 100)),
        (to_base42(MOD - 1), "^", to_base42(phi - 1)),
        (to_base42(MOD - 1), "^", to_base42(phi)),
        (to_base42(MOD - 1), "^", to_base42(phi + 1)),
    ]
    suite.add("12_numeric", "mod_and_power_edges", make_lines(num_rows))

    num_powers = []
    for base in (2, 7, 131, 433, 42, 41):
        bs = to_base42(base)
        for p in (0, 1, 2, 3, 4, 5, 10, 50, 100, 1000, phi - 1, phi, phi + 1):
            num_powers.append((bs, "^", to_base42(p)))
    suite.add("12_numeric", "prime_factor_chains", make_lines(num_powers))

    rng_long = random.Random(20261313)
    long_rows = [
        (rand_b42(rng_long, MAX_DIGITS), "^", rand_b42(rng_long, MAX_DIGITS))
        for _ in range(MAX_CASES)
    ]
    suite.add("13_long_run", "full_500x10000_pow", make_lines(long_rows))

    suite.add(
        "14_extreme",
        "max_in_and_max_out",
        build_four_digit_pairs(20261414, MAX_CASES, MAX_DIGITS, MAX_DIGITS, ("^", "*", "+", "-")),
    )

    env_no_nl = "3\n2 ^ 941U\nA - B\n0 ^ 0"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, expected=oracle(env_no_nl), raw=True)

    env_leading_zeros = (
        "0006\r\n"
        "  0000000a\t+\t00000a  \r\n"
        "\r\n"
        "000000000000002 ^ 0000000000000000000000\r\n"
        "000000000000002 ^ 000000000000000000941U\r\n"
        "000000000000000 ^ 0000000000000000000000\r\n"
        "000000000000000 ^ 0000000000000000000001\r\n"
        "00000000000000A - 000000000000000000000B"
    )
    suite.add(
        "15_envelope",
        "leading_zeros_crlf_eof",
        env_leading_zeros,
        expected=oracle(env_leading_zeros),
        raw=True,
    )

    env_single_huge = "1\n" + ("f" * MAX_DIGITS) + " ^ " + ("0" * (MAX_DIGITS - 1) + "1") + "\n"
    suite.add("15_envelope", "huge_leading_zero_exp", env_single_huge)

    suite.skip(
        "16_recursion",
        "ALIENS1 evaluates flat arithmetic queries (A op B mod LIFE_42) with iterative modular exponentiation and no recursive structure.",
    )

    rng_mem = random.Random(20261717)
    mem_rows = [
        (rand_b42(rng_mem, MAX_DIGITS), ("+", "-", "*", "^")[i % 4], rand_b42(rng_mem, MAX_DIGITS))
        for i in range(250)
    ]
    suite.add("17_memory", "half_max_buffer_250x10000", make_lines(mem_rows))

    suite.skip(
        "18_precision",
        "ALIENS1 performs exact integer arithmetic modulo LIFE_42 (1588244) in base 42 with no floating-point values or rounding.",
    )
    suite.skip(
        "19_collision",
        "ALIENS1 evaluates independent arithmetic queries using a fixed 256-entry digit lookup array with no hash tables or keyed containers.",
    )
    suite.skip(
        "20_heuristic_trap",
        "ALIENS1 has an exact deterministic arithmetic output per query (A op B mod LIFE_42) with no optimization choice or greedy heuristic.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()

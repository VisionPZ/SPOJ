#!/usr/bin/env python3
import hashlib
import os
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 1000000007
INV2 = (MOD + 1) // 2
INV5 = pow(5, MOD - 2, MOD)
MAX_LINES = 100000
MAX_VAL = 1000000000
MAX_INPUT_BYTES = 1000000
MAX_OUTPUT_BYTES = 1000000
ORACLE_BIN = Path("/tmp/PWSUMF_oracle")
ORACLE_SRC = Path("/tmp/PWSUMF_oracle.c")


def f2_mul(left, right):
    a0, a1 = left
    b0, b1 = right
    return ((a0 * b0 + 5 * a1 * b1) % MOD, (a0 * b1 + a1 * b0) % MOD)


def f2_pow(base, exp):
    res = (1, 0)
    cur = base
    rem = exp
    while rem > 0:
        if rem & 1:
            res = f2_mul(res, cur)
        cur = f2_mul(cur, cur)
        rem >>= 1
    return res


def f2_inv(val):
    a0, a1 = val
    norm = (a0 * a0 - 5 * a1 * a1) % MOD
    inv_norm = pow(norm, MOD - 2, MOD)
    return (a0 * inv_norm % MOD, (-a1 * inv_norm) % MOD)


def solve_brute_py(n_val, k_val):
    prev_fib = 0
    cur_fib = 1
    total = 0
    for _ in range(n_val):
        total = (total + pow(cur_fib, k_val, MOD)) % MOD
        prev_fib, cur_fib = cur_fib, (prev_fib + cur_fib) % MOD
    return total


def solve_f2_py(n_val, k_val):
    alpha = (INV2, INV2)
    alpha_sq = f2_mul(alpha, alpha)
    alpha_n = f2_pow(alpha, n_val)
    alpha_2n = f2_mul(alpha_n, alpha_n)
    neg_alpha_sq = ((-alpha_sq[0]) % MOD, (-alpha_sq[1]) % MOD)
    sign_n = 1 if (n_val & 1) == 0 else MOD - 1
    neg_alpha_2n = ((sign_n * alpha_2n[0]) % MOD, (sign_n * alpha_2n[1]) % MOD)
    is_even = (k_val & 1) == 0
    h = k_val // 2
    comb = 1
    for i in range(1, h + 1):
        comb = comb * (k_val - i + 1) % MOD * pow(i, MOD - 2, MOD) % MOD
    start_j = h
    r_cur = (1, 0) if (h & 1) == 0 else (MOD - 1, 0)
    if not is_even:
        comb = comb * (k_val - h) % MOD * pow(h + 1, MOD - 2, MOD) % MOD
        start_j = h + 1
        r_cur = alpha if (h & 1) == 0 else ((-alpha[0]) % MOD, (-alpha[1]) % MOD)
    if is_even:
        rn_cur = (1, 0) if ((h * n_val) & 1) == 0 else (MOD - 1, 0)
    else:
        rn_cur = alpha_n if ((h * n_val) & 1) == 0 else ((-alpha_n[0]) % MOD, (-alpha_n[1]) % MOD)
    total_re = 0
    total_im = 0
    for j in range(start_j, k_val + 1):
        if r_cur == (1, 0):
            s_re = n_val % MOD
            s_im = 0
        else:
            rn1 = f2_mul(rn_cur, r_cur)
            num = ((rn1[0] - r_cur[0]) % MOD, (rn1[1] - r_cur[1]) % MOD)
            den = ((r_cur[0] - 1) % MOD, r_cur[1])
            s_re, s_im = f2_mul(num, f2_inv(den))
        sgn = 1 if ((k_val - j) & 1) == 0 else MOD - 1
        signed_comb = comb * sgn % MOD
        if is_even and 2 * j == k_val:
            total_re = (total_re + signed_comb * s_re) % MOD
        else:
            if is_even:
                total_re = (total_re + 2 * signed_comb * s_re) % MOD
            else:
                total_im = (total_im + 2 * signed_comb * s_im) % MOD
        if j < k_val:
            comb = comb * (k_val - j) % MOD * pow(j + 1, MOD - 2, MOD) % MOD
            r_cur = f2_mul(r_cur, neg_alpha_sq)
            rn_cur = f2_mul(rn_cur, neg_alpha_2n)
    scale = pow(INV5, h, MOD)
    return (total_re if is_even else total_im) * scale % MOD


assert solve_brute_py(6, 1) == 20
assert solve_brute_py(6, 2) == 104
assert solve_brute_py(6, 3) == 674
for _n in range(1, 7):
    for _k in range(1, 9):
        assert solve_brute_py(_n, _k) == solve_f2_py(_n, _k)


def build_c_oracle():
    hash_inc = chr(35) + "include "
    c_src = "\n".join(
        [
            hash_inc + "<stdio.h>",
            hash_inc + "<stdint.h>",
            hash_inc + "<stdlib.h>",
            "static const uint64_t MOD = 1000000007ULL;",
            "static const uint32_t MOD32 = 1000000007U;",
            "static const uint32_t NEGINV = 2226617417U;",
            "static const uint32_t R2 = 582344008U;",
            "static const uint64_t INV2 = 500000004ULL;",
            "static const uint64_t INV5 = 400000003ULL;",
            "static inline uint32_t mred(uint64_t x) {",
            "  uint32_t q = (uint32_t)x * NEGINV;",
            "  uint32_t t = (uint32_t)((x + (uint64_t)q * MOD) >> 32);",
            "  if (t >= MOD32) t -= MOD32;",
            "  if (t >= MOD32) t -= MOD32;",
            "  return t;",
            "}",
            "static inline uint32_t mmul(uint32_t a, uint32_t b) { return mred((uint64_t)a * b); }",
            "static inline uint32_t madd(uint32_t a, uint32_t b) { uint32_t s = a + b; return s >= MOD32 ? s - MOD32 : s; }",
            "static inline uint32_t msub(uint32_t a, uint32_t b) { return a >= b ? a - b : a + MOD32 - b; }",
            "static inline uint32_t mneg(uint32_t a) { return a ? MOD32 - a : 0; }",
            "static uint64_t mpow(uint64_t a, uint64_t e) {",
            "  uint64_t r = 1; a %= MOD;",
            "  while (e) { if (e & 1) r = r * a % MOD; a = a * a % MOD; e >>= 1; }",
            "  return r;",
            "}",
            "static inline void f2mul(uint32_t a0, uint32_t a1, uint32_t b0, uint32_t b1, uint32_t *o0, uint32_t *o1) {",
            "  uint64_t p0 = (uint64_t)a0 * b0 + 5ULL * (uint64_t)a1 * b1;",
            "  uint64_t p1 = (uint64_t)a0 * b1 + (uint64_t)a1 * b0;",
            "  *o0 = mred(p0);",
            "  *o1 = mred(p1);",
            "}",
            "static void f2pow(uint32_t a0, uint32_t a1, uint64_t e, uint32_t *o0, uint32_t *o1) {",
            "  uint32_t r0 = mmul(1, R2), r1 = 0;",
            "  uint32_t c0 = a0, c1 = a1;",
            "  while (e) {",
            "    if (e & 1) f2mul(r0, r1, c0, c1, &r0, &r1);",
            "    f2mul(c0, c1, c0, c1, &c0, &c1);",
            "    e >>= 1;",
            "  }",
            "  *o0 = r0; *o1 = r1;",
            "}",
            "static void f2inv_table(int cnt, uint32_t *in0, uint32_t *in1, uint32_t *out0, uint32_t *out1) {",
            "  static uint32_t p0[60005], p1[60005];",
            "  if (cnt <= 0) return;",
            "  p0[0] = in0[0]; p1[0] = in1[0];",
            "  for (int i = 1; i < cnt; i++) f2mul(p0[i-1], p1[i-1], in0[i], in1[i], &p0[i], &p1[i]);",
            "  uint32_t x0 = mred(p0[cnt-1]), x1 = mred(p1[cnt-1]);",
            "  uint64_t norm = ((uint64_t)x0 * x0 + 5ULL * (MOD - (uint64_t)x1 * x1 % MOD)) % MOD;",
            "  uint32_t inorm = (uint32_t)mpow(norm, MOD - 2);",
            "  uint32_t ci0 = mmul((uint32_t)((uint64_t)x0 * inorm % MOD), R2);",
            "  uint32_t ci1 = mmul((uint32_t)((uint64_t)(x1 ? MOD32 - x1 : 0) * inorm % MOD), R2);",
            "  for (int i = cnt - 1; i >= 1; i--) {",
            "    f2mul(ci0, ci1, p0[i-1], p1[i-1], &out0[i], &out1[i]);",
            "    f2mul(ci0, ci1, in0[i], in1[i], &ci0, &ci1);",
            "  }",
            "  out0[0] = ci0; out1[0] = ci1;",
            "}",
            "static uint32_t fact[120005], ifact[120005], ifactM[120005], ipow5[60005];",
            "static uint32_t invEvenPos0[60005], invEvenPos1[60005];",
            "static uint32_t invEvenNeg0[60005], invEvenNeg1[60005];",
            "static uint32_t invOddPos0[60005], invOddPos1[60005];",
            "static uint32_t invOddNeg0[60005], invOddNeg1[60005];",
            "static uint32_t oneM, alp0, alp1, alpSq0, alpSq1, negAlpSq0, negAlpSq1;",
            "static void init(int lim) {",
            "  oneM = mmul(1, R2);",
            "  alp0 = mmul((uint32_t)INV2, R2); alp1 = alp0;",
            "  f2mul(alp0, alp1, alp0, alp1, &alpSq0, &alpSq1);",
            "  negAlpSq0 = mneg(alpSq0); negAlpSq1 = mneg(alpSq1);",
            "  int hl = lim / 2 + 4;",
            "  fact[0] = 1;",
            "  for (int i = 1; i <= lim; i++) fact[i] = (uint64_t)fact[i-1] * i % MOD;",
            "  ifact[lim] = (uint32_t)mpow(fact[lim], MOD - 2);",
            "  for (int i = lim; i >= 1; i--) ifact[i-1] = (uint64_t)ifact[i] * i % MOD;",
            "  for (int i = 0; i <= lim; i++) ifactM[i] = mmul(ifact[i], R2);",
            "  ipow5[0] = 1;",
            "  for (int i = 1; i <= hl; i++) ipow5[i] = (uint64_t)ipow5[i-1] * INV5 % MOD;",
            "  static uint32_t d0[60005], d1[60005];",
            "  uint32_t c0 = alpSq0, c1 = alpSq1;",
            "  for (int t = 1; t <= hl; t++) {",
            "    d0[t-1] = msub(c0, oneM); d1[t-1] = c1;",
            "    f2mul(c0, c1, alpSq0, alpSq1, &c0, &c1);",
            "  }",
            "  f2inv_table(hl, d0, d1, invEvenPos0 + 1, invEvenPos1 + 1);",
            "  c0 = alpSq0; c1 = alpSq1;",
            "  for (int t = 1; t <= hl; t++) {",
            "    d0[t-1] = msub(mneg(c0), oneM); d1[t-1] = mneg(c1);",
            "    f2mul(c0, c1, alpSq0, alpSq1, &c0, &c1);",
            "  }",
            "  f2inv_table(hl, d0, d1, invEvenNeg0 + 1, invEvenNeg1 + 1);",
            "  c0 = alp0; c1 = alp1;",
            "  for (int t = 0; t <= hl; t++) {",
            "    d0[t] = msub(c0, oneM); d1[t] = c1;",
            "    f2mul(c0, c1, alpSq0, alpSq1, &c0, &c1);",
            "  }",
            "  f2inv_table(hl + 1, d0, d1, invOddPos0, invOddPos1);",
            "  c0 = alp0; c1 = alp1;",
            "  for (int t = 0; t <= hl; t++) {",
            "    d0[t] = msub(mneg(c0), oneM); d1[t] = mneg(c1);",
            "    f2mul(c0, c1, alpSq0, alpSq1, &c0, &c1);",
            "  }",
            "  f2inv_table(hl + 1, d0, d1, invOddNeg0, invOddNeg1);",
            "}",
            "static uint32_t solve_k(int64_t n, int k) {",
            "  uint32_t an0, an1, a2n0, a2n1;",
            "  f2pow(alp0, alp1, (uint64_t)n, &an0, &an1);",
            "  f2mul(an0, an1, an0, an1, &a2n0, &a2n1);",
            "  uint32_t na2n0 = (n & 1) ? mneg(a2n0) : a2n0;",
            "  uint32_t na2n1 = (n & 1) ? mneg(a2n1) : a2n1;",
            "  int h = k >> 1;",
            "  uint64_t acc = 0;",
            "  if ((k & 1) == 0) {",
            "    uint32_t mid = 0;",
            "    if ((h & 1) == 0) mid = mmul((uint32_t)(n % MOD), R2);",
            "    else mid = (n & 1) ? oneM : 0;",
            "    acc += mmul(mmul(ifactM[h], ifactM[h]), mid);",
            "    uint32_t a0 = alpSq0, a1 = alpSq1;",
            "    uint32_t rn0 = a2n0, rn1 = a2n1;",
            "    for (int t = 1; t <= h; t++) {",
            "      int j = h + t;",
            "      uint32_t r0 = ((j & 1) == 0) ? a0 : mneg(a0);",
            "      uint32_t r1 = ((j & 1) == 0) ? a1 : mneg(a1);",
            "      uint32_t crn0 = (((j * n) & 1) == 0) ? rn0 : mneg(rn0);",
            "      uint32_t crn1 = (((j * n) & 1) == 0) ? rn1 : mneg(rn1);",
            "      uint32_t crn1_0, crn1_1;",
            "      f2mul(crn0, crn1, r0, r1, &crn1_0, &crn1_1);",
            "      uint32_t num0 = msub(crn1_0, r0);",
            "      uint32_t num1 = msub(crn1_1, r1);",
            "      uint32_t iv0 = ((j & 1) == 0) ? invEvenPos0[t] : invEvenNeg0[t];",
            "      uint32_t iv1 = ((j & 1) == 0) ? invEvenPos1[t] : invEvenNeg1[t];",
            "      uint32_t s0 = mred((uint64_t)num0 * iv0 + 5ULL * (uint64_t)num1 * iv1);",
            "      uint32_t coef = mmul(ifactM[j], ifactM[h - t]);",
            "      if (j & 1) coef = mneg(coef);",
            "      uint32_t term = mmul(coef, madd(s0, s0));",
            "      acc += term;",
            "      f2mul(a0, a1, alpSq0, alpSq1, &a0, &a1);",
            "      f2mul(rn0, rn1, a2n0, a2n1, &rn0, &rn1);",
            "    }",
            "  } else {",
            "    uint32_t a0 = alp0, a1 = alp1;",
            "    uint32_t rn0 = an0, rn1 = an1;",
            "    for (int t = 0; t <= h; t++) {",
            "      int j = h + 1 + t;",
            "      int sgn = (k - j) & 1;",
            "      uint32_t r0 = sgn ? mneg(a0) : a0;",
            "      uint32_t r1 = sgn ? mneg(a1) : a1;",
            "      int sgnN = ((k - j) * n) & 1;",
            "      uint32_t crn0 = sgnN ? mneg(rn0) : rn0;",
            "      uint32_t crn1 = sgnN ? mneg(rn1) : rn1;",
            "      uint32_t crn1_0, crn1_1;",
            "      f2mul(crn0, crn1, r0, r1, &crn1_0, &crn1_1);",
            "      uint32_t num0 = msub(crn1_0, r0);",
            "      uint32_t num1 = msub(crn1_1, r1);",
            "      uint32_t iv0 = sgn ? invOddNeg0[t] : invOddPos0[t];",
            "      uint32_t iv1 = sgn ? invOddNeg1[t] : invOddPos1[t];",
            "      uint32_t s1 = madd(mred((uint64_t)num0 * iv1), mred((uint64_t)num1 * iv0));",
            "      uint32_t coef = mmul(ifactM[j], ifactM[h - t]);",
            "      if (sgn) coef = mneg(coef);",
            "      uint32_t term = mmul(coef, madd(s1, s1));",
            "      acc += term;",
            "      f2mul(a0, a1, alpSq0, alpSq1, &a0, &a1);",
            "      f2mul(rn0, rn1, a2n0, a2n1, &rn0, &rn1);",
            "    }",
            "  }",
            "  (void)na2n0; (void)na2n1;",
            "  uint64_t sum = mred(acc % MOD);",
            "  uint64_t scale = (uint64_t)fact[k] * ipow5[h] % MOD;",
            "  return (uint32_t)(sum * scale % MOD);",
            "}",
            "int main(int argc, char **argv) {",
            "  static int64_t qs[120005];",
            "  int qn = 0;",
            "  int64_t v;",
            "  while (scanf(\"%lld\", (long long*)&v) == 1) qs[qn++] = v;",
            "  if (qn == 0) return 0;",
            "  init(qn);",
            "  static char obuf[1 << 20];",
            "  int opos = 0;",
            "  for (int i = 0; i < qn; i++) {",
            "    uint32_t ans = solve_k(qs[i], i + 1);",
            "    opos += sprintf(obuf + opos, \"%u\\n\", ans);",
            "    if (opos > (1 << 20) - 32) { fwrite(obuf, 1, opos, stdout); opos = 0; }",
            "  }",
            "  if (opos > 0) fwrite(obuf, 1, opos, stdout);",
            "  return 0;",
            "}",
        ]
    ) + "\n"
    if not ORACLE_BIN.exists() or not ORACLE_SRC.exists() or ORACLE_SRC.read_text() != c_src:
        ORACLE_SRC.write_text(c_src)
        subprocess.run(["gcc", "-O3", str(ORACLE_SRC), "-o", str(ORACLE_BIN)], check=True)
    probe = "6\n6\n6\n6\n6\n6\n"
    got = subprocess.run([str(ORACLE_BIN)], input=probe, text=True, capture_output=True, check=True).stdout
    exp = "\n".join(str(solve_brute_py(6, k)) for k in range(1, 7)) + "\n"
    assert got == exp, f"oracle mismatch: {got!r} != {exp!r}"


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    if not tokens:
        return ""
    if len(tokens) > 200 or any(v > 60 for v in tokens):
        build_c_oracle()
        res = subprocess.run(
            [str(ORACLE_BIN)],
            input=text,
            text=True,
            capture_output=True,
            check=True,
        )
        return res.stdout
    return "\n".join(str(solve_brute_py(val, idx + 1)) for idx, val in enumerate(tokens)) + "\n"


def fmt(values):
    return "\n".join(str(v) for v in values) + "\n"


def make_random_block(rng, count):
    vals = []
    for i in range(count):
        if i % 5 == 0:
            vals.append(rng.randint(1, 20))
        elif i % 5 == 1:
            vals.append(rng.randint(MAX_VAL - 1000, MAX_VAL))
        else:
            vals.append(rng.randint(1, MAX_VAL))
    return fmt(vals)


def make_max_lines(seed, force_nine_digits=True):
    rng = random.Random(seed)
    if force_nine_digits:
        return fmt([rng.randint(100000000, MAX_VAL) for _ in range(MAX_LINES)])
    return fmt([rng.randint(1, MAX_VAL) for _ in range(MAX_LINES)])


def build_suite():
    suite = Suite(
        "PWSUMF",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("6\n6\n6")

    suite.add("02_tiny", "single_one", "1")
    suite.add("02_tiny", "single_two", "2")
    suite.add("02_tiny", "single_three", "3")
    suite.add("02_tiny", "two_ones", "1\n1")
    suite.add("02_tiny", "small_ramp", fmt([1, 2, 3, 4, 5, 6]))

    suite.add("03_boundary", "min_and_max", fmt([1, MAX_VAL, 2, MAX_VAL - 1, 3, MAX_VAL - 2, 1, MAX_VAL]))
    suite.add("03_boundary", "around_ten_powers", fmt([
        1, 9, 10, 11, 99, 100, 999, 1000,
        99999, 100000, 999999, 1000000,
        99999999, 100000000, 999999999, 1000000000,
    ]))
    suite.add("03_boundary", "k_mod_four_edges", fmt([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]))

    suite.add("04_structured", "all_ones", fmt([1] * 60))
    suite.add("04_structured", "all_sixes", fmt([6] * 50))
    suite.add("04_structured", "all_max", fmt([MAX_VAL] * 40))
    suite.add("04_structured", "ascending", fmt(list(range(1, 51))))
    suite.add("04_structured", "descending", fmt(list(range(50, 0, -1))))
    suite.add("04_structured", "alternating_parity", fmt([1 if i % 2 == 0 else MAX_VAL for i in range(60)]))

    suite.add("05_adversarial", "even_odd_large_mix", fmt([
        MAX_VAL - (i * 9973) % 100000 for i in range(180)
    ]))
    suite.add("05_adversarial", "all_even_n", fmt([2 * (i + 1) * 100000 for i in range(150)]))
    suite.add("05_adversarial", "all_odd_n", fmt([2 * (i + 1) * 100000 - 1 for i in range(150)]))
    suite.add("05_adversarial", "zero_fib_edge_n4", fmt([4, 24, 4, 24, 4, 24, 4, 24, 4, 24] * 6))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    for n_val in range(1, 9):
        suite.add("07_exhaustive", f"ramp_n{n_val}", fmt([n_val] * 12))

    suite.add("08_max_input", "lines_100k_max_digits", fmt([
        MAX_VAL if i % 3 == 0 else MAX_VAL - 1 if i % 3 == 1 else MAX_VAL - 2
        for i in range(MAX_LINES)
    ]))
    suite.add("09_max_output", "lines_100k_random_9digit", make_max_lines(20261222))

    suite.add("10_format", "blanks_and_spaces", "\n  6   \n\n\t6\t\n   6  \n\n")
    suite.add("10_format", "multi_per_line", "6 6 6 1 2 3 4 5\n")

    suite.add("11_state", "repeated_cycles", fmt([6, 1, MAX_VAL, 4, 24, 7] * 30))

    suite.add("12_numeric", "mod_and_overflow_edges", fmt([
        1, 2, 4, 24, 500000003, 500000004,
        999999999, 1000000000, 999999998, 999999997,
        4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4,
    ]))

    suite.add("13_long_run", "lines_100k_challenge_uniform", make_max_lines(20260405, force_nine_digits=False))
    suite.add("14_extreme", "lines_100k_all_1e9", fmt([MAX_VAL] * MAX_LINES))

    suite.add("15_envelope", "crlf_leading_zeros_tabs", "000006\t \r\n\r\n  0000006\r\n\t0006  \r\n", raw=True)
    suite.add("15_envelope", "no_trailing_newline", "6\n6\n6", expected="20\n104\n674\n", raw=True)

    suite.skip("16_recursion", "iterative modular arithmetic and Binet summation only; no recursive graph or tree structure in statement")
    suite.add("17_memory", "lines_100k_full_tables", make_max_lines(20269999))
    suite.skip("18_precision", "exact integer arithmetic modulo 1000000007 only; no floating point or rounding in statement")
    suite.skip("19_collision", "no hashing, map, or key-collision structure in this fixed-modulus Fibonacci power-sum problem")
    suite.skip("20_heuristic_trap", "exact closed-form modular sum with no greedy, DP, or heuristic choice in the problem statement")

    return suite


def main():
    suite = build_suite()
    suite.write()


if __name__ == "__main__":
    main()

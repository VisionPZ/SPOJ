#!/usr/bin/env python3
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD_P = 63303212889375877567328165411288303907410870625225931671654121339922293885519921
MAX_N = 100000000
MAX_T = 10
STEP = 250000
HALF = 125000
MAX_INPUT_BYTES = 103
MAX_OUTPUT_BYTES = 891

KNOWN = {
    1: 1,
    5: 34560,
    100: 30320185692040509343149810686654647278680728299485184027723296362520679295668953,
    429: 49116522183503229678644619968184124916695876848076217702050317922528502280661110,
    1000: 38310494067749735972957877453766730719859042112664856832928508845605975573300554,
    1000000: 59623175509081913319809873890125269865036398088611331352359071382248773213856402,
    100000000: 43046234475587180053977224639514165196068475389708692929440906111909653614719387,
}

SAMPLE_TEXT = "7\n1\n5\n100\n429\n1000\n1000000\n100000000\n"

ORACLE_C = r"""
typedef unsigned __int128 u128;
typedef uint32_t u32;
typedef uint64_t u64;

static const u32 MOD32[10] = {
    0x4c4c4831U, 0xb66313f4U, 0x862042dbU, 0xf99527e2U, 0x22c1376cU,
    0xddce1848U, 0x7b89bf33U, 0xb27cc95bU, 0x00000222U, 0x00000000U
};
static const u32 INV32 = 0xb2e9ef2fU;
static const u32 R1_32[10] = {
    0x5d5836fdU, 0x37a95dcbU, 0x3c5a2fecU, 0x616cc583U, 0xf8ccb544U,
    0x2941e2ccU, 0x99e20be9U, 0x8d4229adU, 0x0000013dU, 0x00000000U
};
static const u32 ONE32[10] = {1U,0U,0U,0U,0U,0U,0U,0U,0U,0U};

static void mont_mul32(const u32 a[10], const u32 b[10], u32 out[10]) {
    u32 t[11] = {0};
    for (int i = 0; i < 10; i++) {
        u64 ai = a[i];
        u64 c = 0;
        for (int j = 0; j < 10; j++) {
            u64 cur = ai * b[j] + t[j] + c;
            t[j] = (u32)cur;
            c = cur >> 32;
        }
        u64 hi = (u64)t[10] + c;
        t[10] = (u32)hi;
        u64 extra = hi >> 32;
        u64 m = (u32)(t[0] * INV32);
        c = (m * MOD32[0] + t[0]) >> 32;
        for (int j = 1; j < 9; j++) {
            u64 cur = m * MOD32[j] + t[j] + c;
            t[j - 1] = (u32)cur;
            c = cur >> 32;
        }
        u64 s9 = (u64)t[9] + c;
        t[8] = (u32)s9;
        u64 s10 = (u64)t[10] + (s9 >> 32);
        t[9] = (u32)s10;
        t[10] = (u32)(extra + (s10 >> 32));
    }
    int ge = (t[10] != 0);
    if (!ge) {
        for (int i = 9; i >= 0; i--) {
            if (t[i] != MOD32[i]) { ge = (t[i] > MOD32[i]); break; }
            if (i == 0) ge = 1;
        }
    }
    if (ge) {
        u64 br = 0;
        for (int i = 0; i < 10; i++) {
            u64 ai = t[i];
            u64 mi = (u64)MOD32[i] + br;
            if (ai < mi) {
                out[i] = (u32)(ai + (1ULL << 32) - mi);
                br = 1;
            } else {
                out[i] = (u32)(ai - mi);
                br = 0;
            }
        }
    } else {
        for (int i = 0; i < 10; i++) out[i] = t[i];
    }
}

static void mul_small32(u32 a[10], u64 k) {
    u64 c = 0;
    for (int i = 0; i < 10; i++) {
        u64 cur = (u64)a[i] * k + c;
        a[i] = (u32)cur;
        c = cur >> 32;
    }
}

static void print_dec(const u32 a[10]) {
    u32 d[10];
    for (int i = 0; i < 10; i++) d[i] = a[i];
    char buf[120];
    int len = 0;
    for (;;) {
        u32 nz = 0;
        for (int i = 0; i < 10; i++) nz |= d[i];
        if (!nz) break;
        u64 rem = 0;
        for (int i = 9; i >= 0; i--) {
            u64 cur = (rem << 32) | d[i];
            d[i] = (u32)(cur / 10ULL);
            rem = cur % 10ULL;
        }
        buf[len++] = (char)('0' + rem);
    }
    if (!len) buf[len++] = '0';
    for (int i = len - 1; i >= 0; i--) putchar(buf[i]);
}

int main(void) {
    int count = 0;
    if (scanf("%d", &count) != 1) return 1;
    int *targets = (int *)malloc((size_t)count * sizeof(int));
    for (int i = 0; i < count; i++) {
        if (scanf("%d", &targets[i]) != 1) return 1;
    }
    u32 f[10], s[10], tmp[10], norm[10];
    for (int i = 0; i < 10; i++) { f[i] = R1_32[i]; s[i] = R1_32[i]; }
    int pos = 0;
    int max_n = count > 0 ? targets[count - 1] : 0;
    for (int k = 1; k <= max_n; k++) {
        mul_small32(f, (u64)k);
        mont_mul32(s, f, tmp);
        for (int i = 0; i < 10; i++) s[i] = tmp[i];
        mont_mul32(f, R1_32, tmp);
        for (int i = 0; i < 10; i++) f[i] = tmp[i];
        while (pos < count && targets[pos] == k) {
            mont_mul32(s, ONE32, norm);
            printf("%d ", k);
            print_dec(norm);
            putchar('\n');
            pos++;
        }
    }
    free(targets);
    return 0;
}
"""


def parse_tokens(text):
    tokens = text.split()
    if not tokens:
        return []
    count = int(tokens[0])
    values = [int(tok) for tok in tokens[1 : 1 + count]]
    assert len(values) == count
    return values


def compute_answers_python(targets):
    answers = {}
    target_set = set(targets)
    max_n = max(targets) if targets else 0
    fact = 1
    prod = 1
    mod = MOD_P
    for k in range(1, max_n + 1):
        fact = (fact * k) % mod
        prod = (prod * fact) % mod
        if k in target_set:
            answers[k] = prod
    return answers


def compute_answers(targets):
    uniq = sorted(set(targets))
    if not uniq:
        return {}
    gcc = shutil.which("gcc")
    if gcc is None:
        return compute_answers_python(uniq)
    with tempfile.TemporaryDirectory() as tmpdir:
        src = Path(tmpdir) / "oracle.c"
        exe = Path(tmpdir) / "oracle"
        src.write_text(ORACLE_C, encoding="utf-8")
        subprocess.run([gcc, "-O3", "-include", "stdio.h", "-include", "stdint.h", "-include", "stdlib.h", str(src), "-o", str(exe)], check=True)
        payload = f"{len(uniq)}\n" + "\n".join(str(v) for v in uniq) + "\n"
        proc = subprocess.run([str(exe)], input=payload, text=True, capture_output=True, check=True)
    answers = {}
    for line in proc.stdout.splitlines():
        k_str, v_str = line.split()
        answers[int(k_str)] = int(v_str)
    assert set(answers.keys()) == set(uniq)
    return answers


def format_case_input(values):
    return f"{len(values)}\n" + "\n".join(str(v) for v in values) + "\n"


def format_case_output(values, answers):
    return "".join(f"Case {idx}: {answers[val]}\n" for idx, val in enumerate(values, 1))


def collect_cases():
    pending = []

    def queue(cls, label, text, seed="", raw=False):
        pending.append((cls, label, text, seed, raw))

    queue("01_sample", "sample", SAMPLE_TEXT)

    queue("02_tiny", "pair11", format_case_input([1, 1]))
    queue("02_tiny", "pair12", format_case_input([1, 2]))
    queue("02_tiny", "pair21", format_case_input([2, 1]))
    queue("02_tiny", "triple123", format_case_input([1, 2, 3]))
    queue("02_tiny", "small_seq", format_case_input([1, 2, 3, 4, 5]))

    queue("03_boundary", "first_checkpoint", format_case_input([1, 124999, 125000, 125001, 249999, 250000, 250001, 375000, 375001, 500000]))
    queue("03_boundary", "last_checkpoint", format_case_input([99500000, 99625000, 99625001, 99749999, 99750000, 99750001, 99875000, 99875001, 99999999, 100000000]))
    queue("03_boundary", "exact_min_max", format_case_input([1, 100000000]))
    queue("03_boundary", "dist_one_two", format_case_input([249998, 249999, 250001, 250002, 499998, 499999, 500001, 500002, 99999998, 99999999]))

    queue("04_structured", "sorted_asc", format_case_input([1000, 50000, 200000, 500000, 1000000, 5000000, 20000000, 50000000, 75000000, 100000000]))
    queue("04_structured", "sorted_desc", format_case_input([100000000, 75000000, 50000000, 20000000, 5000000, 1000000, 500000, 200000, 50000, 1000]))
    queue("04_structured", "all_equal_min", format_case_input([1] * 10))
    queue("04_structured", "all_equal_mid", format_case_input([125000] * 10))
    queue("04_structured", "all_equal_max", format_case_input([100000000] * 10))
    queue("04_structured", "alternating", format_case_input([1, 100000000, 2, 99999999, 125000, 99875001, 250000, 99750000, 375000, 99625001]))

    queue("05_adversarial", "fwd_midpoints", format_case_input([125000 + i * 250000 for i in range(10)]))
    queue("05_adversarial", "bwd_midpoints", format_case_input([125001 + i * 250000 for i in range(10)]))
    queue("05_adversarial", "high_midpoints", format_case_input([97625000 + i * 250000 for i in range(10)]))
    queue("05_adversarial", "high_bwd_midpoints", format_case_input([97625001 + i * 250000 for i in range(10)]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        if seed < 8:
            vals = [rng.randint(1, 1000) for _ in range(10)]
        elif seed < 16:
            vals = [rng.randint(1, 1000000) for _ in range(10)]
        else:
            vals = [rng.randint(1, MAX_N) for _ in range(10)]
        queue("06_random", f"s{seed:02d}", format_case_input(vals), seed=str(seed))

    for n_val in range(1, 11):
        queue("07_exhaustive", f"single_{n_val:02d}", format_case_input([n_val]))

    queue("08_max_input", "ten_nine_digit", format_case_input([100000000, 99999999, 99999998, 99999997, 99999996, 99999995, 99999994, 99999993, 99999992, 99999991]))

    queue("09_max_output", "ten_eighty_digit", format_case_input([100000000, 99999999, 99999998, 99999997, 99999996, 99999995, 99999994, 99999993, 99999992, 99999991 - 1]))

    queue("10_format", "blank_lines", "4\n\n1\n\n5\n\n250000\n\n100000000\n")
    queue("10_format", "crlf_lines", "4\r\n1\r\n5\r\n125001\r\n1000000\r\n", raw=True)
    queue("10_format", "spaced_lines", "  4  \n  1  \n  5  \n  250001  \n  999999  \n")

    queue("11_state", "repeated_mixed", format_case_input([125000, 125001, 250000, 1, 125000, 125001, 250000, 100000000, 1, 125001]))
    queue("11_state", "checkpoints_only", format_case_input([250000 * i for i in range(1, 11)]))

    queue("12_numeric", "threshold_growth", format_case_input([10, 15, 20, 30, 50, 100, 429, 1000, 10000, 100000]))
    queue("12_numeric", "odd_even_steps", format_case_input([250001, 250002, 250003, 250004, 249999, 249998, 249997, 249996, 125000, 125001]))

    queue("13_long_run", "all_worst_midpoints", format_case_input([
        125000, 375001, 12375000, 24875001, 37375000,
        49875001, 62375000, 74875001, 87375000, 99875001
    ]))

    queue("14_extreme", "max_all_combined", format_case_input([
        99875000, 99625001, 99375000, 99125001, 98875000,
        98625001, 98375000, 98125001, 97875000, 97625001
    ]))

    queue("15_envelope", "no_trailing_nl", "3\n1\n5\n1000000", raw=True)
    queue("15_envelope", "leading_zeros", "4\n000001\n000005\n000125000\n0000000000000000000000100000000\n")
    queue("15_envelope", "tabs_crlf_spaces", "  \t3\t \r\n\t\r\n 000429 \t\r\n125001\t\r\n100000000 \t", raw=True)

    return pending


def main():
    pending = collect_cases()
    all_targets = list(KNOWN.keys())
    for _, _, text, _, _ in pending:
        all_targets.extend(parse_tokens(text))

    answers = compute_answers(all_targets)
    for k, expected in KNOWN.items():
        assert answers[k] == expected, f"oracle mismatch at n={k}: {answers[k]} != {expected}"

    small_check = compute_answers_python([1, 2, 3, 4, 5, 100, 429, 1000])
    for k, expected in small_check.items():
        assert answers[k] == expected, f"python cross-check mismatch at n={k}"

    def oracle_fn(text):
        return format_case_output(parse_tokens(text), answers)

    suite = Suite(
        "FACTMULM",
        oracle_fn,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    for cls, label, text, seed, raw in pending:
        expected = oracle_fn(text)
        suite.add(cls, label, text, seed=seed, expected=expected, raw=raw)

    suite.skip("16_recursion", "The statement gives at most ten independent integers with no tree, graph, or recursive structure; the solver is purely iterative.")
    suite.skip("17_memory", "Input is at most 10 integers up to 10^8 and the modulus is fixed, so the solver uses fixed-size arrays with no input-scaled heap allocation.")
    suite.skip("18_precision", "All inputs and outputs are exact integers modulo an 80-digit prime; no floating-point arithmetic, rounding, or tolerance appears in the statement.")
    suite.skip("19_collision", "Queries are independent integers indexed directly by integer division into a flat checkpoint array; no hash table or hash key structure is used.")
    suite.skip("20_heuristic_trap", "The product of factorials modulo a fixed prime has a unique exact value per input with no optimization objective, greedy choice, or approximation.")

    report = suite.write()
    assert report["max_input_bytes"] == MAX_INPUT_BYTES, report["max_input_bytes"]
    assert report["max_output_bytes"] == MAX_OUTPUT_BYTES, report["max_output_bytes"]
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()

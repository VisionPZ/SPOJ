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


def construct_path(n, k):
    result = [0] * n
    aux = [0] * (n // 2 + 2)

    def fill(write_pos, cur_n, cur_k, base, step):
        while True:
            if cur_k > (cur_n + 1) // 2:
                base += step * (cur_n - 1)
                step = -step
                cur_k = cur_n + 1 - cur_k
            if cur_n == 1:
                result[write_pos] = base
                return
            if cur_k == 1:
                left = 1
                right = cur_n
                pos = write_pos
                while left <= right:
                    result[pos] = base + step * (left - 1)
                    pos += 1
                    left += 1
                    if left <= right:
                        result[pos] = base + step * (right - 1)
                        pos += 1
                        right -= 1
                return
            if cur_n == 2 * cur_k - 1:
                cur = cur_k
                result[write_pos] = base + step * (cur - 1)
                for delta in range(1, cur_n):
                    cur += -delta if delta % 2 == 1 else delta
                    result[write_pos + delta] = base + step * (cur - 1)
                return
            if cur_n == 2 * cur_k:
                cur = cur_k
                result[write_pos] = base + step * (cur - 1)
                for delta in range(1, cur_n):
                    cur += delta if delta % 2 == 1 else -delta
                    result[write_pos + delta] = base + step * (cur - 1)
                return
            if cur_n >= 3 * cur_k - 1:
                pos = write_pos
                for idx in range(cur_k):
                    result[pos] = base + step * (cur_k - idx - 1)
                    pos += 1
                    if idx < cur_k - 1:
                        result[pos] = base + step * (cur_n - cur_k + 1 + idx)
                        pos += 1
                write_pos = pos
                base += step * cur_k
                cur_n, cur_k = cur_n - 2 * cur_k + 1, cur_n - 3 * cur_k + 2
                continue
            side = cur_k - 1
            mid_len = cur_n - 2 * side
            pos = write_pos
            left = 1
            right = mid_len
            last_rel = 1
            while left <= right:
                last_rel = side + left
                result[pos] = base + step * (last_rel - 1)
                pos += 1
                left += 1
                if left <= right:
                    last_rel = side + right
                    result[pos] = base + step * (last_rel - 1)
                    pos += 1
                    right -= 1
            start_right_zero = last_rel + mid_len - cur_n + side - 1
            fill(pos, side, start_right_zero + 1, 0, 1)
            for idx in range(side):
                aux[idx] = result[pos + idx]
            right_base = base + step * (cur_n - side)
            limit = 2 * side - 1
            for idx in range(side):
                offset_val = aux[idx]
                if idx % 2 == 0:
                    result[pos + idx] = right_base + step * offset_val
                    result[pos + limit - idx] = base + step * offset_val
                else:
                    result[pos + idx] = base + step * offset_val
                    result[pos + limit - idx] = right_base + step * offset_val
            return

    fill(0, n, k, 1, 1)
    return result


def verify_jumps(n, k, jumps):
    if n == 1:
        assert jumps == []
        return
    assert len(jumps) == n - 1
    seen_planets = bytearray(n + 1)
    used_teleports = bytearray(n)
    cur = k
    seen_planets[cur] = 1
    for jump in jumps:
        teleport = abs(jump)
        assert 1 <= teleport < n and not used_teleports[teleport]
        used_teleports[teleport] = 1
        cur += jump
        assert 1 <= cur <= n and not seen_planets[cur]
        seen_planets[cur] = 1
    assert all(seen_planets[1:])


def oracle(text):
    parts = [int(value) for value in text.split()]
    n, k = parts[0], parts[1]
    if n == 1:
        return "\n"
    planets = construct_path(n, k)
    jumps = [planets[idx + 1] - planets[idx] for idx in range(n - 1)]
    verify_jumps(n, k, jumps)
    return " ".join(str(jump) for jump in jumps) + "\n"


def brute_exists(n, k):
    seen = [False] * (n + 1)
    used = [False] * n
    seen[k] = True

    def dfs(planet, count):
        if count == n:
            return True
        for teleport in range(1, n):
            if not used[teleport]:
                for nxt in (planet - teleport, planet + teleport):
                    if 1 <= nxt <= n and not seen[nxt]:
                        used[teleport] = True
                        seen[nxt] = True
                        if dfs(nxt, count + 1):
                            return True
                        seen[nxt] = False
                        used[teleport] = False
        return False

    return dfs(k, 1)


SAMPLE = "6 2\n"
SAMPLE_OUT = "4 -5 3 -1 2\n"
assert oracle(SAMPLE) == SAMPLE_OUT
for small_n in range(1, 9):
    for small_k in range(1, small_n + 1):
        assert brute_exists(small_n, small_k)
        verify_jumps(small_n, small_k,
                     [int(token) for token in oracle(f"{small_n} {small_k}\n").split()])
assert oracle("2 2\n") == "-1\n"
assert oracle("3 1\n") == "2 -1\n"
assert oracle("1 1\n") == "\n"

suite = Suite("TPORT", oracle, ROOT, level=2,
              max_input_bytes=16, max_output_bytes=7388888,
              max_total_bytes=64 * 1024 * 1024)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1 1\n",
    "10 1\n",
    "10 10\n",
    "11 5\n",
])

suite.add_many("03_boundary", [
    "1000000 1\n",
    "100000 99999\n",
    "100000 50000\n",
])

suite.add_many("04_structured", [
    "1000 1\n",
    "1000 2\n",
    "1001 500\n",
    "1002 501\n",
    "4095 2\n",
    "4096 2048\n",
])

suite.add("05_adversarial", "max_recursive_gap", "300000 100001\n")

reserved_inputs = {
    "1 1\n", "10 1\n", "10 10\n", "11 5\n",
    "1000000 1000000\n", "1000000 1\n", "1000000 999999\n", "999999 500000\n",
    "1000 1\n", "1000 2\n", "1001 500\n", "1002 501\n", "4095 2\n", "4096 2048\n",
    "1000000 333334\n", "1000000 500001\n", "1000000 500000\n", "999999 1\n",
    "1000000 2\n", "1000000 3\n", "1000000 700000\n",
}
for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    while True:
        n = rng.randint(12, 3000)
        k = rng.randint(1, n)
        text = f"{n} {k}\n"
        if text not in reserved_inputs:
            break
    suite.add("06_random", f"s{seed:02d}", text, seed=seed)

exhaustive = []
for n in range(2, 10):
    for k in range(1, n + 1):
        if (n, k) == (6, 2):
            continue
        exhaustive.append((f"n{n}k{k}", f"{n} {k}\n"))
suite.exhaustive_cases(lambda: exhaustive)

suite.add("08_max_input", "max_both", "1000000 1000000\n")
suite.add("09_max_output", "max_negatives", "1000000 500001\n")

suite.add_many("10_format", [
    "000006 000002\n",
    "\t6\t2\t\n",
    "  6   2  ",
    "\n\n6\n2\n\n",
])

suite.add_many("11_state", [
    "6 2 6 2 6 2\n",
    "6 2\n6 2\n6 2\n",
])

suite.add_many("12_numeric", [
    "100000 49999\n",
    "100000 3\n",
    "100000 99998\n",
])

suite.add("13_long_run", "max_n_linear", "999999 499999\n")
suite.add("14_extreme", "max_combined", "1000000 3\n")

suite.add("15_envelope", "no_final_newline", "6 2", raw=True)
suite.add("15_envelope", "leading_zeros", "0000006 0000002\n", raw=True)
suite.add("15_envelope", "crlf", "6 2\r\n", raw=True)
suite.add("15_envelope", "tabs_spaces", "\t 6 \t 2 \t\n", raw=True)

suite.add("17_memory", "max_with_both_ends", "1000000 700000\n")

suite.skip("16_recursion",
           "The recursive decomposition halves the remaining size, so n up to one million needs at most twenty stack frames.")
suite.skip("18_precision",
           "Every input and output value is an integer jump between planets; the statement has no floating-point quantity.")
suite.skip("19_collision",
           "The program uses two flat integer arrays indexed by planet and teleport; it has no hash container to collide.")
suite.skip("20_heuristic_trap",
           "The construction is an exact recursive decomposition with a validity proof, not a greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")

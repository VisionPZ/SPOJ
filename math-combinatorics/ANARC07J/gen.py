#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
import spoj_hardcases

MAX_INPUT_BYTES = 25704
MAX_OUTPUT_BYTES = 50800
_ORACLE_CACHE = {}


def make_equation(lhs, rhs):
    return f"{lhs}={rhs}"


def make_case(lines):
    return "\n".join([str(len(lines))] + lines) + "\n"


def max_achievable_sum(lhs):
    length = len(lhs)
    if length == 0 or lhs[0] == "0" or not lhs.isdigit():
        return -1
    dp = [-1] * (length + 1)
    dp[0] = 0
    for pos in range(length):
        if dp[pos] < 0 or lhs[pos] == "0":
            continue
        val = 0
        for chunk_len in range(1, 6):
            if pos + chunk_len > length:
                break
            val = val * 10 + (ord(lhs[pos + chunk_len - 1]) - 48)
            cand = dp[pos] + val
            if cand > dp[pos + chunk_len]:
                dp[pos + chunk_len] = cand
    return dp[length]


def min_achievable_sum(lhs):
    length = len(lhs)
    if length == 0 or lhs[0] == "0" or not lhs.isdigit():
        return -1
    inf = 10 ** 18
    dp = [inf] * (length + 1)
    dp[0] = 0
    for pos in range(length):
        if dp[pos] >= inf or lhs[pos] == "0":
            continue
        val = 0
        for chunk_len in range(1, 6):
            if pos + chunk_len > length:
                break
            val = val * 10 + (ord(lhs[pos + chunk_len - 1]) - 48)
            cand = dp[pos] + val
            if cand < dp[pos + chunk_len]:
                dp[pos + chunk_len] = cand
    return -1 if dp[length] >= inf else dp[length]


def verify_solution_format(lhs, rhs, answer):
    if answer == "IMPOSSIBLE":
        return
    assert answer.endswith("=" + rhs)
    assert " " not in answer and "\t" not in answer
    left_part = answer[: len(answer) - len(rhs) - 1]
    parts = left_part.split("+")
    assert len(parts) >= 1
    assert "".join(parts) == lhs
    total = 0
    for part in parts:
        assert 1 <= len(part) <= 5
        assert part[0] != "0"
        assert part.isdigit()
        total += int(part)
    assert total == int(rhs)


def raw_dp_oracle(lhs, rhs):
    length = len(lhs)
    if length == 0 or lhs[0] == "0" or not rhs or rhs[0] == "0":
        return "IMPOSSIBLE"
    if not lhs.isdigit() or not rhs.isdigit():
        return "IMPOSSIBLE"
    target = int(rhs)
    inf = 10 ** 9
    layers = [{} for _ in range(length + 1)]
    layers[0][0] = 0
    for pos in range(length):
        if not layers[pos] or lhs[pos] == "0":
            continue
        val = 0
        for chunk_len in range(1, 6):
            if pos + chunk_len > length:
                break
            val = val * 10 + (ord(lhs[pos + chunk_len - 1]) - 48)
            nxt = layers[pos + chunk_len]
            for prev_sum, prev_cnt in layers[pos].items():
                new_sum = prev_sum + val
                if new_sum <= target:
                    new_cnt = prev_cnt + 1
                    old = nxt.get(new_sum, inf)
                    if new_cnt < old:
                        nxt[new_sum] = new_cnt
    best = layers[length].get(target, inf)
    if best >= inf:
        return "IMPOSSIBLE"
    lens = [0] * best
    cur_pos = length
    cur_sum = target
    for step in range(best, 0, -1):
        for chunk_len in range(1, 6):
            prev_pos = cur_pos - chunk_len
            if prev_pos >= 0 and lhs[prev_pos] != "0":
                val = int(lhs[prev_pos:cur_pos])
                prev_sum = cur_sum - val
                if layers[prev_pos].get(prev_sum, inf) == step - 1:
                    lens[step - 1] = chunk_len
                    cur_pos = prev_pos
                    cur_sum = prev_sum
                    break
    parts = []
    pos = 0
    for chunk_len in lens:
        parts.append(lhs[pos : pos + chunk_len])
        pos += chunk_len
    return "+".join(parts) + "=" + rhs


def solve_equation(lhs, rhs):
    key = (lhs, rhs)
    if key in _ORACLE_CACHE:
        return _ORACLE_CACHE[key]
    length = len(lhs)
    if length == 0 or lhs[0] == "0" or not rhs or rhs[0] == "0":
        _ORACLE_CACHE[key] = "IMPOSSIBLE"
        return "IMPOSSIBLE"
    if not lhs.isdigit() or not rhs.isdigit():
        _ORACLE_CACHE[key] = "IMPOSSIBLE"
        return "IMPOSSIBLE"
    max_possible = ((length + 4) // 5) * 99999
    if len(rhs) > 7:
        _ORACLE_CACHE[key] = "IMPOSSIBLE"
        return "IMPOSSIBLE"
    target_raw = int(rhs)
    if target_raw <= 0 or target_raw > max_possible:
        _ORACLE_CACHE[key] = "IMPOSSIBLE"
        return "IMPOSSIBLE"
    digits = [ord(ch) - 48 for ch in lhs]
    digit_sum = sum(digits)
    if target_raw < digit_sum or (target_raw - digit_sum) % 9 != 0:
        _ORACLE_CACHE[key] = "IMPOSSIBLE"
        return "IMPOSSIBLE"
    target = (target_raw - digit_sum) // 9
    weights = [[0] * 6 for _ in range(length)]
    for pos in range(length):
        if digits[pos] == 0:
            continue
        val = 0
        sub_sum = 0
        for chunk_len in range(1, 6):
            if pos + chunk_len > length:
                break
            digit = digits[pos + chunk_len - 1]
            val = val * 10 + digit
            sub_sum += digit
            weights[pos][chunk_len] = (val - sub_sum) // 9
    mask = (1 << (target + 1)) - 1
    reach = [0] * (length + 1)
    reach[0] = 1
    for pos in range(length):
        bits = reach[pos]
        if bits == 0 or digits[pos] == 0:
            continue
        for chunk_len in range(1, 6):
            next_pos = pos + chunk_len
            if next_pos <= length:
                weight = weights[pos][chunk_len]
                if weight <= target:
                    reach[next_pos] |= (bits << weight) & mask
    if not ((reach[length] >> target) & 1):
        _ORACLE_CACHE[key] = "IMPOSSIBLE"
        return "IMPOSSIBLE"
    layers = [[0] * (length + 1)]
    layers[0][0] = 1
    win_count = -1
    for step in range(1, length + 1):
        prev_layer = layers[-1]
        cur_layer = [0] * (length + 1)
        min_pos = max(0, step - 1)
        max_pos = min(length - 1, 5 * (step - 1))
        for pos in range(min_pos, max_pos + 1):
            bits = prev_layer[pos]
            if bits == 0 or digits[pos] == 0:
                continue
            for chunk_len in range(1, 6):
                next_pos = pos + chunk_len
                if next_pos <= length:
                    weight = weights[pos][chunk_len]
                    if weight <= target:
                        cur_layer[next_pos] |= (bits << weight) & mask
        if (cur_layer[length] >> target) & 1:
            win_count = step
            break
        layers.append(cur_layer)
    assert win_count >= 1
    lens = [0] * win_count
    cur_pos = length
    cur_sum = target
    for step in range(win_count, 0, -1):
        prev_layer = layers[step - 1]
        matched = 0
        for chunk_len in range(1, 6):
            prev_pos = cur_pos - chunk_len
            if prev_pos >= 0 and digits[prev_pos] != 0:
                prev_sum = cur_sum - weights[prev_pos][chunk_len]
                if prev_sum >= 0 and ((prev_layer[prev_pos] >> prev_sum) & 1):
                    matched = chunk_len
                    cur_pos = prev_pos
                    cur_sum = prev_sum
                    break
        assert matched >= 1
        lens[step - 1] = matched
    parts = []
    cursor = 0
    for chunk_len in lens:
        parts.append(lhs[cursor : cursor + chunk_len])
        cursor += chunk_len
    answer = "+".join(parts) + "=" + rhs
    verify_solution_format(lhs, rhs, answer)
    _ORACLE_CACHE[key] = answer
    return answer


def oracle(text):
    raw_lines = text.splitlines()
    idx = 0
    while idx < len(raw_lines) and raw_lines[idx].strip() == "":
        idx += 1
    if idx >= len(raw_lines):
        return ""
    count = int(raw_lines[idx].strip())
    idx += 1
    results = []
    while len(results) < count and idx < len(raw_lines):
        cleaned = raw_lines[idx].replace(" ", "").replace("\t", "").replace("\r", "")
        idx += 1
        if not cleaned:
            continue
        if cleaned.count("=") != 1:
            results.append("IMPOSSIBLE")
            continue
        lhs, rhs = cleaned.split("=")
        if not lhs or not rhs:
            results.append("IMPOSSIBLE")
            continue
        results.append(solve_equation(lhs, rhs))
    return ("\n".join(results) + "\n") if results else ""


def random_partition(rng, target_len, allow_zeros=True):
    parts = []
    remaining = target_len
    while remaining > 0:
        max_len = min(5, remaining)
        chunk_len = rng.randint(1, max_len)
        first = str(rng.randint(1, 9))
        if chunk_len == 1:
            parts.append(first)
        else:
            digit_lo = 0 if allow_zeros else 1
            rest = "".join(str(rng.randint(digit_lo, 9)) for _ in range(chunk_len - 1))
            parts.append(first + rest)
        remaining -= chunk_len
    return parts


def make_line_exact_width(lhs, rhs_sum):
    rhs = str(rhs_sum)
    assert len(lhs) + 1 + len(rhs) == 256
    return f"{lhs}={rhs}"


def make_hard_256_line(rng, variant):
    if variant == 0:
        lhs = ("123456789" * 28)[:249]
        parts = [lhs[i : i + 5] for i in range(0, len(lhs), 5)]
        rhs_sum = sum(int(p) for p in parts)
        if rng.random() < 0.5:
            rhs_sum = min_achievable_sum(lhs) + (max_achievable_sum(lhs) - min_achievable_sum(lhs)) // 2
            dsum = sum(int(c) for c in lhs)
            rhs_sum -= (rhs_sum - dsum) % 9
        rhs = str(rhs_sum)
        if len(lhs) + 1 + len(rhs) != 256:
            lhs = ("123456789" * 28)[: 255 - len(rhs)]
            dsum = sum(int(c) for c in lhs)
            rhs_sum -= (rhs_sum - dsum) % 9
            rhs = str(rhs_sum)
        return f"{lhs}={rhs}"
    if variant == 1:
        lhs = "99991" * 50
        dsum = sum(int(c) for c in lhs)
        if len(lhs) == 250:
            lhs = lhs[:249]
            dsum = sum(int(c) for c in lhs)
        target = dsum + 9 * rng.randint(150000, 350000)
        rhs = str(target)
        if len(lhs) + 1 + len(rhs) != 256:
            lhs = lhs[: 255 - len(rhs)]
            dsum = sum(int(c) for c in lhs)
            target = dsum + 9 * rng.randint(150000, 300000)
            rhs = str(target)
        return f"{lhs}={rhs}"
    if variant == 2:
        lhs = "9" * 245 + "1111"
        dsum = sum(int(c) for c in lhs)
        target = dsum + 9 * rng.randint(250000, 320000)
        rhs = str(target)
        if len(rhs) < 6:
            target = dsum + 9 * 280000
            rhs = str(target)
        return f"{lhs}={rhs}"
    if variant == 3:
        lhs = "19" * 124 + "1"
        dsum = sum(int(c) for c in lhs)
        target = dsum + 9 * rng.randint(180000, 240000)
        rhs = str(target)
        return f"{lhs}={rhs}"
    if variant == 4:
        parts = random_partition(rng, 249, allow_zeros=True)
        lhs = "".join(parts)
        rhs_sum = sum(int(p) for p in parts)
        if rhs_sum < 100000:
            rhs_sum += 9 * 20000
        rhs = str(rhs_sum)
        if len(lhs) + 1 + len(rhs) != 256:
            extra = 255 - len(rhs) - len(lhs)
            if extra > 0:
                lhs = lhs + "9" * extra
                dsum = sum(int(c) for c in lhs)
                rhs_sum = max(rhs_sum, dsum)
                rhs_sum += (dsum - rhs_sum) % 9
                rhs = str(rhs_sum)
        return f"{lhs}={rhs}"
    lhs = "9" * 249
    dsum = sum(int(c) for c in lhs)
    target = dsum + 81 * rng.randint(10000, 40000)
    rhs = str(target)
    if len(rhs) != 6:
        target = dsum + 81 * 20000
        rhs = str(target)
    return f"{lhs}={rhs}"


def make_256_max_line(rng, index):
    kind = index % 6
    if kind == 0:
        lhs = "123456789" * 27 + "12345"
        dsum = sum(int(c) for c in lhs)
        target = dsum + 9 * (170000 + (index * 137) % 100000)
        rhs = str(target)
        assert len(lhs) + 1 + len(rhs) == 256
        return f"{lhs}={rhs}"
    if kind == 1:
        lhs = "987654321" * 27 + "98765"
        dsum = sum(int(c) for c in lhs)
        target = dsum + 9 * (160000 + (index * 211) % 120000)
        rhs = str(target)
        assert len(lhs) + 1 + len(rhs) == 256
        return f"{lhs}={rhs}"
    if kind == 2:
        lhs = "99991" * 49 + "999"
        dsum = sum(int(c) for c in lhs)
        target = dsum + 9 * (220000 + (index * 313) % 120000)
        rhs = str(target)
        assert len(lhs) + 1 + len(rhs) == 256
        return f"{lhs}={rhs}"
    if kind == 3:
        lhs = "9" * 244 + "1111"
        dsum = sum(int(c) for c in lhs)
        target = dsum + 9 * (250000 + (index * 199) % 100000)
        rhs = str(target)
        assert len(lhs) + 1 + len(rhs) == 256
        return f"{lhs}={rhs}"
    if kind == 4:
        lhs = "19" * 124
        dsum = sum(int(c) for c in lhs)
        target = dsum + 9 * (190000 + (index * 257) % 80000)
        rhs = str(target)
        assert len(lhs) + 1 + len(rhs) == 256
        return f"{lhs}={rhs}"
    lhs = "9" * 248
    dsum = sum(int(c) for c in lhs)
    if index % 12 == 5:
        target = dsum + 9 * (9 * 44403)
    else:
        target = dsum + 81 * (15000 + (index * 173) % 25000)
    rhs = str(target)
    assert len(lhs) + 1 + len(rhs) == 256
    return f"{lhs}={rhs}"


def make_random_block(rng, per_seed):
    lines = []
    for item in range(per_seed):
        mode = item % 5
        if mode == 0:
            length = rng.randint(1, 20)
        elif mode == 1:
            length = rng.randint(21, 80)
        elif mode == 2:
            length = rng.randint(81, 180)
        else:
            length = rng.randint(181, 248)
        parts = random_partition(rng, length, allow_zeros=True)
        lhs = "".join(parts)
        rhs_sum = sum(int(p) for p in parts)
        if item % 7 == 0:
            rhs_sum += rng.choice([-9, -1, 1, 9, 18])
            if rhs_sum <= 0:
                rhs_sum = 1
        rhs = str(rhs_sum)
        if len(lhs) + 1 + len(rhs) > 256:
            lhs = lhs[: 255 - len(rhs)]
            dsum = sum(int(c) for c in lhs)
            rhs_sum = dsum
            rhs = str(rhs_sum)
        lines.append(f"{lhs}={rhs}")
    return make_case(lines)


def self_check_oracles():
    import random

    rng = random.Random(123456)
    for _ in range(250):
        length = rng.randint(1, 16)
        parts = random_partition(rng, length, allow_zeros=True)
        lhs = "".join(parts)
        rhs_sum = sum(int(p) for p in parts)
        for delta in (0, -9, -1, 1, 9):
            cand = rhs_sum + delta
            if cand < 0:
                continue
            rhs = str(cand)
            fast_ans = solve_equation(lhs, rhs)
            slow_ans = raw_dp_oracle(lhs, rhs)
            assert fast_ans == slow_ans, f"mismatch {lhs}={rhs}: {fast_ans} vs {slow_ans}"
    for lhs, rhs in [
        ("4123", "19"),
        ("15442147612367219875", "472"),
        ("111", "8"),
        ("5", "5"),
        ("10", "1"),
        ("10", "10"),
        ("01", "1"),
        ("1", "01"),
        ("0", "0"),
        ("100000", "100000"),
        ("10000", "10000"),
        ("1000001", "10001"),
        ("102", "12"),
        ("102", "102"),
        ("99999", "99999"),
        ("999991", "100000"),
        ("111111", "112"),
        ("111", "3"),
    ]:
        assert solve_equation(lhs, rhs) == raw_dp_oracle(lhs, rhs)


def main():
    self_check_oracles()
    suite = spoj_hardcases.Suite(
        "ANARC07J",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(
        "3\n"
        "4123=19\n"
        "15442147612367219875=472\n"
        "111=8\n"
    )

    suite.add("02_tiny", "single_digits", make_case([
        "1=1", "9=9", "5=5", "1=2", "0=0", "0=1", "1=0", "01=1", "1=01",
    ]))
    suite.add("02_tiny", "two_and_three", make_case([
        "10=1", "10=10", "11=2", "11=11", "11=3", "101=11", "101=101", "102=12",
        "102=3", "100=100", "100=1", "100=10", "123=6", "123=15", "123=24", "123=123",
    ]))
    suite.add("02_tiny", "zero_cases", make_case([
        "1000=1000", "10000=10000", "100000=100000", "1000001=10001", "1000001=100001",
        "10001=10001", "10001=1001", "10001=101", "10001=11", "10001=2",
        "100001=10001", "100001=1001", "100001=101", "100001=11", "100001=2",
    ]))
    suite.add("02_tiny", "zero_count", "0\n")

    suite.add("03_boundary", "five_digit_edges", make_case([
        "99999=99999", "99999=100000", "99999=99998", "99999=45", "99999=44",
        "999999=100008", "999999=10008", "999999=999999", "999991=100000",
        "10000=9999", "10000=10000", "10000=10001", "100001=10001",
        "9999999999=199998", "9999999999=199997", "9999999999=199999",
    ]))
    s254 = "9" * 248
    d254 = sum(int(c) for c in s254)
    mx254 = max_achievable_sum(s254)
    suite.add("03_boundary", "max_len_edges", make_case([
        f"{'9' * 248}={max_achievable_sum('9' * 248)}",
        f"{'9' * 248}={max_achievable_sum('9' * 248) + 1}",
        f"{'9' * 248}={max_achievable_sum('9' * 248) - 9}",
        f"{s254}={mx254}",
        f"{s254}={d254}",
        f"{s254}={d254 - 1}",
        f"{s254}={d254 + 9}",
        f"{'1' * 252}=252",
        f"{'1' * 252}=251",
        f"{'1' * 252}=261",
        f"{'1' * 249}={max_achievable_sum('1' * 249)}",
        f"{'1' * 249}={max_achievable_sum('1' * 249) + 9}",
    ]))

    suite.add("04_structured", "repeating_patterns", make_case([
        f"{'1' * 248}={sum(int(c) for c in '1'*248) + 9 * 30000}",
        f"{'2' * 248}={sum(int(c) for c in '2'*248) + 9 * 60000}",
        f"{'5' * 248}={sum(int(c) for c in '5'*248) + 9 * 150000}",
        f"{'8' * 248}={sum(int(c) for c in '8'*248) + 9 * 200000}",
        f"{'9' * 248}={sum(int(c) for c in '9'*248) + 9 * 360000}",
        f"{'123456789' * 27 + '12345'}={sum(int(c) for c in '123456789'*27+'12345') + 9 * 175000}",
        f"{'987654321' * 27 + '98765'}={sum(int(c) for c in '987654321'*27+'98765') + 9 * 200000}",
        f"{'19' * 124}={sum(int(c) for c in '19'*124) + 9 * 214420}",
        f"{'91' * 124}={sum(int(c) for c in '91'*124) + 9 * 214420}",
        f"{'10' * 124}={10 * 124}",
        f"{'90' * 124}={90 * 124}",
        f"{'10' * 124}={1010 * 62}",
        f"{'90' * 124}={9090 * 62}",
    ]))
    suite.add("04_structured", "ties_and_symmetry", make_case([
        "1111=23", "11111=123", "12121=36", "22222=46", "33333=69",
        "123123=138", "12341234=2468", "99999999=19998", "11111111=1122",
        "50505050=1010", "50505050=10100", "50505050=50505050",
    ]))

    s9 = "9" * 248
    d9 = sum(int(c) for c in s9)
    s91 = "9" * 244 + "1111"
    d91 = sum(int(c) for c in s91)
    s98 = "9" * 247 + "8"
    d98 = sum(int(c) for c in s98)
    s123 = "123456789" * 27 + "12345"
    d123 = sum(int(c) for c in s123)
    s99991 = "99991" * 49 + "999"
    d99991 = sum(int(c) for c in s99991)
    s19 = "19" * 124
    d19 = sum(int(c) for c in s19)
    suite.add("05_adversarial", "mod_and_gap_traps", make_case([
        f"{s9}={d9 + 9 * 9 * 44403}",
        f"{s9}={d9 + 9 * 9 * 44404}",
        f"{s9}={d9 + 9 * 200001}",
        f"{s91}={d91 + 9 * 300000}",
        f"{s91}={d91 + 9 * 400000}",
        f"{s91}={d91 + 9 * 300004}",
        f"{s91}={d91 + 9 * 400005}",
        f"{s98}={d98 + 9 * 360000}",
        f"{s98}={d98 + 9 * 360001}",
        f"{s123}={d123 + 9 * 347759}",
        f"{s123}={d123 + 9 * 175000}",
        f"{s123}={d123 + 9 * 250000}",
        f"{s99991}={d99991 + 9 * 270000}",
        f"{s99991}={d99991 + 9 * 500000}",
        f"{s19}={d19 + 9 * 214420}",
        f"{s19}={d19 + 9 * 365487}",
        f"{'10000' * 49}={490000}",
        f"{'10000' * 49}={490009}",
        f"{'100000' * 41}={4100000}",
        f"{'100000' * 41}1={4100001}",
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=6)

    exhaustive_lines = []
    for length in range(1, 5):
        alphabet = "0129"
        for mask in range(4 ** length):
            temp = mask
            chars = []
            for _ in range(length):
                chars.append(alphabet[temp % 4])
                temp //= 4
            lhs = "".join(chars)
            if lhs[0] == "0":
                if length <= 2:
                    exhaustive_lines.append(f"{lhs}=1")
                continue
            mn = min_achievable_sum(lhs)
            mx = max_achievable_sum(lhs)
            if mn < 0:
                exhaustive_lines.append(f"{lhs}=1")
                continue
            if length <= 3:
                for val in sorted({mn, mx, (mn + mx) // 2, mn + 9, mx - 9, mn + 1}):
                    if val >= 1:
                        exhaustive_lines.append(f"{lhs}={val}")
            else:
                exhaustive_lines.append(f"{lhs}={mn}")
                exhaustive_lines.append(f"{lhs}={mx}")
                if (mn + mx) // 2 > mn:
                    exhaustive_lines.append(f"{lhs}={(mn + mx) // 2}")
    for chunk_idx in range(0, len(exhaustive_lines), 90):
        batch = exhaustive_lines[chunk_idx : chunk_idx + 90]
        suite.add("07_exhaustive", f"p{chunk_idx // 90:02d}", make_case(batch))

    import random as _rand
    max_in_lines = [make_256_max_line(_rand.Random(20260707 + idx), idx) for idx in range(100)]
    max_in_text = make_case(max_in_lines)
    assert len(max_in_text.encode("utf-8")) == MAX_INPUT_BYTES
    suite.add("08_max_input", "full_100x256", max_in_text)

    max_out_lines = [f"{'1' * 252}=252"] * 100
    max_out_text = make_case(max_out_lines)
    assert len(max_out_text.encode("utf-8")) == 25704
    assert len(oracle(max_out_text).encode("utf-8")) == MAX_OUTPUT_BYTES
    suite.add("09_max_output", "full_100x252_plus", max_out_text)

    suite.add("10_format", "spaces_and_blanks", (
        "\n"
        "   5   \n"
        "\n"
        "  4123 = 19  \n"
        "   15442147612367219875   =   472\n"
        "\n"
        " 111 = 8 \n"
        "   102   = 12\n"
        "  99999 = 99999  \n"
    ))

    suite.add("11_state", "alternating_reset", make_case([
        f"{s91}={d91 + 9 * 300000}",
        "5=5",
        f"{s123}={d123 + 9 * 175000}",
        "01=1",
        f"{s9}={d9 + 9 * 9 * 44403}",
        "10000=10000",
        f"{s99991}={d99991 + 9 * 270000}",
        "111=8",
        "1=1",
        f"{s19}={d19 + 9 * 214420}",
        "999999=100008",
        f"{s9}={d9 + 81 * 20000}",
        "10=1",
        "123=15",
    ]))

    suite.add("12_numeric", "large_and_overflow_rhs", make_case([
        "12345=2147483647",
        "12345=2147483648",
        "12345=4294967295",
        "12345=4294967296",
        "12345=9223372036854775807",
        "12345=9223372036854775808",
        "12345=18446744073709551615",
        "12345=18446744073709551616",
        f"12345={'9' * 250}",
        f"{'9' * 248}=5099949",
        f"{'9' * 248}=5100000",
        f"{'9' * 248}=9999999",
        f"{'9' * 247}=10000000",
        "12345=0",
        "12345=0000000",
        "12345=0012345",
        "1=1",
        "99999=99999",
    ]))

    long_lines = []
    for idx in range(100):
        long_lines.append(make_256_max_line(_rand.Random(20261300 + idx), idx + 3))
    suite.add("13_long_run", "repeated_100_hard", make_case(long_lines))

    extreme_lines = []
    for idx in range(100):
        if idx < 20:
            extreme_lines.append(f"{'1' * 252}=252")
        elif idx < 40:
            extreme_lines.append(f"{s91}={d91 + 9 * (260000 + idx * 101)}")
        elif idx < 60:
            extreme_lines.append(f"{s123}={d123 + 9 * (170000 + idx * 97)}")
        elif idx < 80:
            extreme_lines.append(f"{s99991}={d99991 + 9 * (250000 + idx * 131)}")
        else:
            extreme_lines.append(f"{s19}={d19 + 9 * (200000 + idx * 89)}")
    suite.add("14_extreme", "combined_maxima", make_case(extreme_lines))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof_nl",
        "004\r\n"
        "\t4123\t=\t19   \r\n"
        "  15442147612367219875=472\t\r\n"
        "111=8   \r\n"
        "\t102\t=\t12\t",
        raw=True,
        expected=(
            "4+12+3=19\n"
            "15+44+21+47+61+23+67+21+98+75=472\n"
            "IMPOSSIBLE\n"
            "10+2=12\n"
        ),
    )

    suite.add("16_recursion", "max_chain_251_plus", make_case([
        f"{'1' * 251}2=253",
        f"{'1' * 250}12=253",
        f"{'1' * 249}212=254",
        f"{'2' * 251}1=503",
        f"{'12' * 125}=375",
        f"{'9' * 251}=2259",
    ]))

    suite.add("17_memory", "peak_word_buffer", make_case([
        f"{s91}={d91 + 9 * 278200}",
        f"{s99991}={d99991 + 9 * 277650}",
        f"{s19}={d19 + 9 * 214420}",
        f"{s123}={d123 + 9 * 174907}",
        f"{s9}={d9 + 9 * 278203}",
    ]))

    suite.add("18_precision", "int64_wrap_traps", make_case([
        f"123={123 + (1 << 32)}",
        f"123={123 + (1 << 64)}",
        f"1234={1234 + (1 << 63)}",
        f"4123={19 + (1 << 32)}",
        f"4123={19 + (1 << 64)}",
        f"99999={99999 + (1 << 64)}",
        f"{'9' * 235}={5099949 + (1 << 64)}",
        f"{'9' * 244}={d254 + (1 << 32)}",
    ]))

    suite.skip(
        "19_collision",
        "ANARC07J uses direct array and bitset indexing by digit position and sum rather than hash tables",
    )

    suite.add("20_heuristic_trap", "k_lo_and_greedy_traps", make_case([
        "111111=112",
        "111111=1112",
        "12345=15",
        "12345=24",
        "12345=126",
        "12345=135",
        "12345=1239",
        "9999999=100008",
        "9999999=10008",
        f"{s123}={d123 + 9 * 175000}",
        f"{s123}={d123 + 9 * 250000}",
        f"{s19}={d19 + 9 * 214420}",
        f"{s99991}={d99991 + 9 * 270000}",
        f"{s9}={d9 + 9 * 360000}",
        f"{s9}={d9 + 9 * 50000}",
    ]))

    report = suite.write()
    print(
        f"wrote level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']}/{MAX_INPUT_BYTES} "
        f"max_out={report['max_output_bytes']}/{MAX_OUTPUT_BYTES}"
    )


if __name__ == "__main__":
    main()

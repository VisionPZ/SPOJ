#!/usr/bin/env python3
import heapq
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


def digits(value):
    return len(str(value))


def parse(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    cases = []
    for _ in range(case_count):
        channel_count = tokens[cursor]
        banned_count = tokens[cursor + 1]
        cursor += 2
        banned = tokens[cursor:cursor + banned_count]
        cursor += banned_count
        target_count = tokens[cursor]
        cursor += 1
        targets = tokens[cursor:cursor + target_count]
        cursor += target_count
        cases.append((channel_count, banned, targets))
    return cases


def relax_ring(values):
    count = len(values)
    if count <= 1:
        return
    for _ in range(2):
        for position in range(count):
            nxt = position + 1 if position + 1 < count else 0
            if values[position] + 1 < values[nxt]:
                values[nxt] = values[position] + 1
        for position in range(count - 1, -1, -1):
            prv = position - 1 if position > 0 else count - 1
            if values[position] + 1 < values[prv]:
                values[prv] = values[position] + 1


def oracle(text):
    inf = 10 ** 9
    answers = []
    for channel_count, banned, targets in parse(text):
        banned_set = set(banned)
        allowed = [channel for channel in range(1, channel_count + 1)
                   if channel not in banned_set]
        count = len(allowed)
        rank = {channel: index for index, channel in enumerate(allowed)}
        dig = [digits(channel) for channel in allowed]
        nearest = list(dig)
        relax_ring(nearest)
        dp = {}
        best_prev = digits(targets[0])
        for index in range(1, len(targets)):
            u = rank[targets[index - 1]]
            v = rank[targets[index]]
            if u == v:
                continue
            dv = dig[v]
            lv = (v - 1) % count
            rv = (v + 1) % count
            cands = {lv, rv}
            for delta in range(-3, 4):
                cands.add((u + delta) % count)
            walk = {}
            for p, cost in dp.items():
                base = cost + 1
                max_d = best_prev + 4 - base
                if max_d >= 0:
                    for delta in range(-max_d, max_d + 1):
                        q = (p + delta) % count
                        w = base + (delta if delta >= 0 else -delta)
                        if w < walk.get(q, inf):
                            walk[q] = w
                        cands.add(q)
            ndp = {}
            best_new = inf
            for q in cands:
                diff = u - q if u >= q else q - u
                rdist = diff if diff < count - diff else count - diff
                d_uq = rdist if rdist < nearest[q] else nearest[q]
                reach = best_prev + d_uq
                wq = walk.get(q)
                if wq is not None and wq < reach:
                    reach = wq
                if q != v:
                    val = reach + dv
                    if val < ndp.get(q, inf):
                        ndp[q] = val
                    if val < best_new:
                        best_new = val
                if q == lv or q == rv:
                    val = reach + 1
                    if val < ndp.get(q, inf):
                        ndp[q] = val
                    if val < best_new:
                        best_new = val
            if v in dp:
                val = dp[v] + 1
                if val < ndp.get(u, inf):
                    ndp[u] = val
                if val < best_new:
                    best_new = val
            dp = {p: c for p, c in ndp.items() if c <= best_new + 4}
            best_prev = best_new
        answers.append(f"Case #{len(answers) + 1}: {best_prev}")
    return "\n".join(answers) + "\n"


def brute(text):
    answers = []
    for channel_count, banned, targets in parse(text):
        banned_set = set(banned)
        allowed = [channel for channel in range(1, channel_count + 1)
                   if channel not in banned_set]
        count = len(allowed)
        upward = {}
        downward = {}
        rank = {}
        for index, channel in enumerate(allowed):
            rank[channel] = index
            upward[channel] = allowed[(index + 1) % count]
            downward[channel] = allowed[(index - 1) % count]
        target_count = len(targets)
        start = (0, targets[0], 1)
        best = {start: digits(targets[0])}
        queue = [(digits(targets[0]), start)]
        answer = None
        while queue:
            cost, state = heapq.heappop(queue)
            if cost > best.get(state, 10 ** 9):
                continue
            prior, current, progress = state
            if progress == target_count:
                answer = cost
                break
            moves = [(upward[current], 1), (downward[current], 1)]
            if prior > 0:
                moves.append((prior, 1))
            for channel in allowed:
                if channel != current:
                    moves.append((channel, digits(channel)))
            for channel, step_cost in moves:
                new_progress = progress
                if channel == targets[progress]:
                    new_progress = progress + 1
                    if new_progress == target_count:
                        candidate = cost + step_cost
                        if answer is None or candidate < answer:
                            answer = candidate
                        continue
                new_state = (current, channel, new_progress)
                new_cost = cost + step_cost
                if new_cost < best.get(new_state, 10 ** 9):
                    best[new_state] = new_cost
                    heapq.heappush(queue, (new_cost, new_state))
        answers.append(f"Case #{len(answers) + 1}: {answer}")
    return "\n".join(answers) + "\n"


SAMPLE = """3
5 0

5
1 2 3 4 5
500 0

4
140 160 139 160
5 2
2 4
5
1 3 5 3 5
"""
SAMPLE_OUT = """Case #1: 5
Case #2: 9
Case #3: 5
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n5 0\n\n2\n1 5\n") == "Case #1: 2\n"
assert oracle("1\n9 0\n\n2\n1 9\n") == "Case #1: 2\n"
assert oracle("1\n5 2\n2 4\n\n3\n1 3 5\n") == "Case #1: 3\n"
assert oracle("1\n500 0\n\n3\n140 142 140\n") == "Case #1: 7\n"
assert oracle("1\n500 0\n\n4\n100 102 100 102\n") == "Case #1: 8\n"
assert oracle("1\n500 0\n\n5\n140 160 138 160 138\n") == "Case #1: 11\n"
checker = random.Random(20268000)
for _ in range(120):
    channel_count = checker.randint(2, 120)
    allowed_count = checker.randint(2, min(14, channel_count))
    allowed = sorted(checker.sample(range(1, channel_count + 1), allowed_count))
    allowed_set = set(allowed)
    banned = [channel for channel in range(1, channel_count + 1)
              if channel not in allowed_set]
    target_count = checker.randint(1, 5)
    targets = [checker.choice(allowed)]
    for _ in range(target_count - 1):
        choices = [channel for channel in allowed if channel != targets[-1]]
        targets.append(checker.choice(choices))
    block = (f"1\n{channel_count} {len(banned)}\n"
             + (" ".join(map(str, banned)) if banned else "") + "\n"
             + f"{len(targets)}\n" + " ".join(map(str, targets)) + "\n")
    assert oracle(block) == brute(block)


def format_case(channel_count, banned, targets):
    lines = [f"{channel_count} {len(banned)}"]
    lines.append(" ".join(str(channel) for channel in banned))
    lines.append(str(len(targets)))
    lines.append(" ".join(str(channel) for channel in targets))
    return "\n".join(lines) + "\n"


def format_many(cases):
    return str(len(cases)) + "\n" + "".join(format_case(*case) for case in cases)


def random_case(rng, channel_count=None, target_count=None):
    if channel_count is None:
        channel_count = rng.randint(2, 40)
    banned_count = rng.randint(0, max(0, channel_count // 2))
    banned = sorted(rng.sample(range(1, channel_count + 1), banned_count))
    allowed = [channel for channel in range(1, channel_count + 1)
               if channel not in banned]
    if target_count is None:
        target_count = rng.randint(1, min(12, len(allowed) + 1))
    targets = [rng.choice(allowed)]
    while len(targets) < target_count:
        choices = [channel for channel in allowed if channel != targets[-1]]
        if not choices:
            break
        targets.append(rng.choice(choices))
    return channel_count, banned, targets


def random_block(rng, per_seed):
    return format_many([random_case(rng) for _ in range(min(per_seed, 100))])


def exhaustive_blocks():
    blocks = []
    for channel_count in range(2, 4):
        for mask in range(1 << channel_count):
            banned = [channel for channel in range(1, channel_count + 1)
                      if mask >> (channel - 1) & 1]
            allowed = [channel for channel in range(1, channel_count + 1)
                       if channel not in banned]
            if not allowed:
                continue
            target_sets = [[allowed[0]]]
            if len(allowed) >= 2:
                target_sets.append([allowed[0], allowed[1]])
                target_sets.append([allowed[0], allowed[1], allowed[0]])
                target_sets.append([allowed[-1], allowed[0]])
            for targets in target_sets:
                label = (f"c{len(blocks):03d}n{channel_count}b{len(banned)}t"
                         + "".join(map(str, targets)))
                blocks.append((label, format_many([(channel_count, banned, targets)])))
    return blocks


def max_case(rng, channel_count, banned_count, target_count):
    banned = sorted(rng.sample(range(1, channel_count + 1), banned_count))
    allowed = [channel for channel in range(1, channel_count + 1)
               if channel not in banned]
    targets = [allowed[0]]
    while len(targets) < target_count:
        choices = [channel for channel in allowed if channel != targets[-1]]
        targets.append(rng.choice(choices))
    return channel_count, banned, targets


max_rng = random.Random(20268001)
max_cases = [max_case(max_rng, 1000, 900, 1000) for _ in range(100)]
max_input_text = format_many(max_cases)

output_rng = random.Random(20268002)
output_cases = []
for _ in range(100):
    banned = []
    targets = [output_rng.choice([1, 1000])]
    while len(targets) < 1000:
        choices = [channel for channel in (1, 1000) if channel != targets[-1]]
        targets.append(output_rng.choice(choices))
    output_cases.append((1000, banned, targets))
max_output_text = format_many(output_cases)
target_output = len(oracle(max_output_text).encode())

suite = Suite("WITTYBOY", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=target_output)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1\n1 0\n\n1\n1\n",
    "1\n2 0\n\n4\n1 2 1 2\n",
    "1\n3 2\n1 3\n\n1\n2\n",
    "1\n4 1\n2\n\n5\n1 3 4 3 4\n",
])

suite.add_many("03_boundary", [
    format_many([(1000, [], [1])]),
    format_many([(1000, [], [1000])]),
    format_many([(1000, [], [1, 1000, 1])]),
    format_many([(1000, list(range(1, 1000)), [1000])]),
])

structured_rng = random.Random(20268003)
structured = []
structured.append(format_many([(1000, [], list(range(1, 1001)))]))
structured.append(format_many([(1000, [], list(range(1000, 0, -1)))]))
structured.append(format_many([(1000, [], [1, 1000] * 500)]))
structured.append(format_many([(1000, [], [500, 501] * 500)]))
structured.append(format_many([(1000, [], [999, 1000] * 500)]))
structured.append(format_many([(1000, list(range(10, 991)),
                                list(range(1, 10)) * 111 + [1])]))
suite.add_many("04_structured", structured)

adversarial_rng = random.Random(20268004)
adversarial = []
for variant in range(4):
    cases = []
    for _ in range(20):
        banned = []
        if variant == 0:
            targets = [1, 1000] * 20
        elif variant == 1:
            targets = [500, 501] * 20
        elif variant == 2:
            banned = sorted(adversarial_rng.sample(range(2, 1000), 900))
            allowed = [1, 1000]
            targets = [adversarial_rng.choice(allowed) for _ in range(40)]
            targets = [targets[0]] + [value for index, value in enumerate(targets[1:], 1)
                                      if value != targets[index - 1]]
        else:
            targets = [1, 500, 1000, 500] * 10
        cases.append((1000, banned, targets))
    adversarial.append(format_many(cases))
suite.add_many("05_adversarial", adversarial)

for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    suite.add("06_random", f"s{seed:02d}", random_block(rng, 100), seed=seed)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "many_banned", max_input_text)
suite.add("09_max_output", "alternating_extremes", max_output_text)

suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE.replace("\n", "\n\n"),
    "\n".join("  " + line + "   " for line in SAMPLE.splitlines()) + "\n",
])

state_rng = random.Random(20268005)
state_case = format_many([random_case(state_rng, 30, 10) for _ in range(20)])
suite.add_many("11_state", [
    "20\n" + "".join(format_case(*random_case(state_rng, 30, 10)) for _ in range(20)),
    format_many([(1000, [], [2, 1] * 500)]),
    format_many([(1000, [], [1, 1000, 1] * 333)]),
])

suite.add_many("12_numeric", [
    format_many([(1000, [], [999, 1, 1000] * 333)]),
    format_many([(1000, [], [1000, 999] * 500)]),
    format_many([(1000, [], [2, 3] * 500)]),
    format_many([(1000, list(range(2, 1000)), [1000, 1, 1000])]),
])

long_rng = random.Random(20268006)
suite.add("13_long_run", "max_repeated", format_many(
    [max_case(long_rng, 1000, 0, 1000) for _ in range(100)]))
suite.add("14_extreme", "max_combined", format_many(
    [max_case(long_rng, 1000, 950, 1000) for _ in range(100)]))

suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf_no_final_newline",
          SAMPLE.rstrip("\n").replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "huge_leading_zeros",
          "0000001\n0000005 0000000\n\n0000002\n0000001 0000005\n", raw=True)
suite.add("15_envelope", "tabs_no_final_newline",
          SAMPLE.rstrip("\n").replace(" ", "\t"), raw=True)

suite.add("17_memory", "max_tables", format_many(
    [max_case(long_rng, 1000, 500, 1000) for _ in range(50)]))

suite.skip("16_recursion",
           "Both the solution and the model use iterative loops over channels and targets; the program has no recursion.")
suite.skip("18_precision",
           "All costs and channel numbers are exact integers, so the statement has no floating-point or rounding edge.")
suite.skip("19_collision",
           "The program indexes arrays by channel number and rank; it uses no hash container whose keys could collide.")
suite.add("20_heuristic_trap", "walk_changes_previous",
          format_many([(500, [], [140, 142, 140]),
                       (500, [], [100, 102, 100, 102]),
                       (500, [], [140, 160, 138, 160, 138])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")

#!/usr/bin/env python3
import bisect
import itertools
import math
import random
import sys
from array import array
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_S = 1000000
NAMES = ("sin", "cos")
TWO_PI = 2.0 * math.pi
ALPHA_FRACTION = TWO_PI - 6.0
SMALL_REMAINDER = 200


def fraction_of_peak(peak_index):
    return (peak_index * ALPHA_FRACTION) % 1.0


class NearestActive:
    def __init__(self, kmin, kmax):
        self.kmin = kmin
        self.size = kmax - kmin + 1
        fractions = [fraction_of_peak(k) for k in range(kmin, kmax + 1)]
        order = sorted(range(self.size), key=lambda i: fractions[i])
        self.order = order
        self.sorted_fractions = [fractions[i] for i in order]
        self.position = [0] * self.size
        for slot, i in enumerate(order):
            self.position[i] = slot
        self.tree = [0] * (self.size + 1)
        self.active = 0

    def add(self, k):
        i = self.position[k - self.kmin] + 1
        self.active += 1
        tree = self.tree
        while i <= self.size:
            tree[i] += 1
            i += i & -i

    def kth(self, rank):
        index = 0
        bit = 1 << (self.size.bit_length() - 1)
        tree = self.tree
        while bit:
            nxt = index + bit
            if nxt <= self.size and tree[nxt] < rank:
                index = nxt
                rank -= tree[nxt]
            bit >>= 1
        return self.order[index] + self.kmin

    def count_before(self, slot):
        total = 0
        tree = self.tree
        while slot > 0:
            total += tree[slot]
            slot -= slot & -slot
        return total

    def around(self, target, reach=4):
        slot = bisect.bisect_left(self.sorted_fractions, target)
        below = self.count_before(slot)
        result = []
        rank = below
        while rank > 0 and len(result) < reach:
            result.append(self.kth(rank))
            rank -= 1
        rank = below + 1
        while rank <= self.active and len(result) < 2 * reach:
            result.append(self.kth(rank))
            rank += 1
        best_local = 1.0
        for k in result:
            gap = abs(fraction_of_peak(k) - target)
            best_local = min(best_local, gap, 1.0 - gap)
        if min(target, 1.0 - target) < best_local:
            for rank in (1, 2, self.active - 1, self.active):
                if 1 <= rank <= self.active:
                    result.append(self.kth(rank))
        return result


def pair_phase(second, third, remaining):
    r = float(remaining)
    if second == 0 and third == 0:
        amplitude = 2.0 * math.sin(r / 2.0)
        return (r / 2.0 + (math.pi if amplitude < 0 else 0.0)) % TWO_PI, False
    if second == 1 and third == 1:
        amplitude = 2.0 * math.cos(r / 2.0)
        return (r / 2.0 + (math.pi if amplitude < 0 else 0.0)) % TWO_PI, False
    delta = math.atan2(math.cos(r), 1.0 + math.sin(r))
    return (-delta) % TWO_PI, second == 0 and third == 1


class PairSolver:
    def __init__(self, second, third, mode, limit):
        self.second = second
        self.third = third
        self.mode = mode
        self.value_second = math.sin if second == 0 else math.cos
        self.value_third = math.sin if third == 0 else math.cos
        self.limit = 1
        self.best = array("d", [0.0]) * (limit + 1)
        self.nearest = NearestActive(-1, int(limit / TWO_PI) + 2)
        self.nearest.add(-1)
        self.inserted = -1
        self.extend(limit)

    def extend(self, limit):
        if limit <= self.limit:
            return
        if limit + 1 > len(self.best):
            self.best.extend([0.0] * (limit + 1 - len(self.best)))
        if int(limit / TWO_PI) + 2 > self.nearest.kmin + self.nearest.size - 1:
            self.nearest = NearestActive(-1, int(limit / TWO_PI) + 2)
            for k in range(-1, self.inserted + 1):
                self.nearest.add(k)
        value_second = self.value_second
        value_third = self.value_third
        mode = self.mode
        for remaining in range(self.limit + 1, limit + 1):
            needed = int((remaining - 1) / TWO_PI) + 1
            while self.inserted < needed:
                self.inserted += 1
                self.nearest.add(self.inserted)
            if remaining <= SMALL_REMAINDER:
                best = -1e100 if mode == 0 else 1e100
                for second_argument in range(1, remaining):
                    value = value_second(second_argument) + value_third(remaining - second_argument)
                    if (value > best) if mode == 0 else (value < best):
                        best = value
                self.best[remaining] = best
                continue
            phase, sine_type = pair_phase(self.second, self.third, remaining)
            target = math.pi / 2.0 if sine_type else 0.0
            if mode == 1:
                target += math.pi
            shifted = phase + target
            unit = shifted - math.floor(shifted)
            wanted = (1.0 - unit) % 1.0
            best = -1e100 if mode == 0 else 1e100
            for second_argument in (1, remaining - 1):
                value = value_second(second_argument) + value_third(remaining - second_argument)
                if (value > best) if mode == 0 else (value < best):
                    best = value
            for peak in self.nearest.around(wanted):
                second_argument = math.floor(shifted + TWO_PI * peak + 0.5)
                if 1 <= second_argument <= remaining - 1:
                    value = value_second(second_argument) + value_third(remaining - second_argument)
                    if (value > best) if mode == 0 else (value < best):
                        best = value
            self.best[remaining] = best
        self.limit = limit


_pair_cache = {}


def exact_case(first, second, third, mode, total):
    key = (second, third, mode)
    solver = _pair_cache.get(key)
    if solver is None:
        solver = PairSolver(second, third, mode, total)
        _pair_cache[key] = solver
    else:
        solver.extend(total)
    first_value = math.sin if first == 0 else math.cos
    best = -1e100 if mode == 0 else 1e100
    for first_argument in range(1, total - 1):
        value = first_value(first_argument) + solver.best[total - first_argument]
        if (value > best) if mode == 0 else (value < best):
            best = value
    return best


def brute(first, second, third, mode, total):
    best = -1e100 if mode == 0 else 1e100
    functions = (math.sin, math.cos)
    for x in range(1, total - 1):
        for y in range(1, total - x):
            z = total - x - y
            if z < 1:
                continue
            value = functions[first](x) + functions[second](y) + functions[third](z)
            if mode == 0:
                if value > best:
                    best = value
            else:
                if value < best:
                    best = value
    return best


@lru_cache(maxsize=None)
def solve_case(first, second, third, mode, total):
    return brute(first, second, third, mode, total) if total <= 300 else exact_case(first, second, third, mode, total)


def oracle(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    case_count = int(lines[0])
    cursor = 1
    answers = []
    for _ in range(case_count):
        first = 0 if lines[cursor] == "sin" else 1
        second = 0 if lines[cursor + 1] == "sin" else 1
        third = 0 if lines[cursor + 2] == "sin" else 1
        mode = 0 if lines[cursor + 3] == "max" else 1
        total = int(lines[cursor + 4])
        cursor += 5
        value = solve_case(first, second, third, mode, total)
        answers.append(f"{value:.10f}")
    return "\n".join(answers) + "\n"


def document(cases):
    lines = [str(len(cases))]
    for first, second, third, mode, total in cases:
        lines.append(NAMES[first])
        lines.append(NAMES[second])
        lines.append(NAMES[third])
        lines.append("max" if mode == 0 else "min")
        lines.append(str(total))
    return "\n".join(lines) + "\n"


def random_cases(rng, count, low, high):
    cases = []
    for _ in range(count):
        cases.append((rng.randrange(2), rng.randrange(2), rng.randrange(2), rng.randrange(2), rng.randint(low, high)))
    return cases


assert oracle(document([(0, 1, 0, 0, 10)])) == "2.7787651403\n"
assert oracle(document([(0, 0, 0, 0, 3)])) == "2.5244129544\n"
assert oracle(document([(1, 1, 1, 1, 3)])) == "1.6209069176\n"
assert oracle(document([(0, 0, 0, 0, 10)])) == "2.6723002162\n"

suite = Suite("TRIOPT", oracle, ROOT)
suite.sample(document([(0, 1, 0, 0, 10)]))
suite.add_many("02_tiny", [
    document([(0, 0, 0, 0, 3)]),
    document([(0, 0, 0, 1, 3)]),
    document([(1, 1, 1, 0, 3)]),
    document([(1, 1, 1, 1, 3)]),
    document([(0, 1, 0, 0, 4)]),
])
suite.add_many("03_boundary", [
    document([(0, 0, 0, 0, 300)]),
    document([(1, 1, 1, 1, 300)]),
    document([(0, 1, 1, 0, 301)]),
    document([(0, 1, 1, 1, 301)]),
    document([(0, 0, 0, 0, 999999)]),
])
suite.add_many("04_structured", [
    document([(first, second, third, mode, 20)
              for first in range(2) for second in range(2)
              for third in range(2) for mode in range(2)]),
    document([(0, 0, 0, 0, 60), (1, 1, 1, 0, 60), (0, 1, 0, 0, 60), (1, 0, 1, 0, 60)]),
    document([(0, 0, 0, 1, 60), (1, 1, 1, 1, 60), (0, 1, 0, 1, 60), (1, 0, 1, 1, 60)]),
])
suite.add_many("05_adversarial", [
    document([(0, 0, 0, 0, 1000)] * 65),
    document([(1, 1, 1, 1, 1000)] * 65),
    document([(0, 1, 0, 0, 100000)] * 5),
    document([(index % 2, (index // 2) % 2, (index // 4) % 2, (index // 8) % 2, MAX_S) for index in range(65)]),
])
suite.random_cases(lambda rng, count: document(random_cases(rng, max(1, count // 20), 3, 120)), seeds=16, per_seed=200)
suite.exhaustive_cases(lambda: [
    (f"s{total}", document([(first, second, third, mode, total)
                            for first in range(2) for second in range(2)
                            for third in range(2) for mode in range(2)]))
    for total in range(3, 9)
])
suite.add("08_max_input", "cases", document([(0, 0, 0, 0, MAX_S)] * 65))
suite.add("09_max_output", "cases", document(random_cases(random.Random(9), 65, 3, 20)))
suite.add_many("10_format", [
    document([(0, 1, 0, 0, 10)]).replace("\n", "\r\n"),
    "3\nsin\ncos\nsin\nmax\n10\ncos\ncos\ncos\nmin\n20\nsin\nsin\nsin\nmax\n15\n",
])
suite.add_many("11_state", [
    document([(0, 1, 0, 0, 10), (1, 1, 1, 1, 20), (0, 1, 0, 0, 10), (1, 0, 1, 0, 30)] * 10),
    document([(0, 0, 0, 0, 50), (1, 1, 1, 1, 50)] * 20),
])
suite.add_many("12_numeric", [
    document([(0, 0, 0, 0, 999997)]),
    document([(1, 1, 1, 1, 999996)]),
    document([(0, 1, 1, 0, 3), (1, 0, 0, 1, 3)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")

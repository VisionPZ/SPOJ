#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEARCH = ROOT
while SEARCH != SEARCH.parent and not (SEARCH / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    SEARCH = SEARCH.parent
sys.path.insert(0, str(SEARCH / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

BASES = "AGTC"
BASE_TO_CODE = {"A": 0, "G": 1, "T": 2, "C": 3}
MAX_DNA_LEN = 2_000_000_000
MAX_INPUT_TARGET = 1_300_000
MAX_OUTPUT_TARGET = 1_199_000


def parse_case(text):
    tokens = text.split()
    pos = 0
    n = int(tokens[pos])
    pos += 1
    dnas = tokens[pos:pos + n]
    pos += n
    q = int(tokens[pos])
    pos += 1
    ops = []
    for _ in range(q):
        kind = tokens[pos]
        if kind == "MUTATE":
            ops.append(("MUTATE", int(tokens[pos + 1]), int(tokens[pos + 2]), tokens[pos + 3]))
            pos += 4
        elif kind == "CROSS":
            ops.append(("CROSS", int(tokens[pos + 1]), int(tokens[pos + 2]), int(tokens[pos + 3]), int(tokens[pos + 4])))
            pos += 5
        elif kind == "COUNT":
            ops.append(("COUNT", int(tokens[pos + 1]), int(tokens[pos + 2]), int(tokens[pos + 3])))
            pos += 4
        else:
            raise ValueError(f"unknown op {kind}")
    assert pos == len(tokens)
    return n, dnas, ops


def brute_oracle(dnas, ops):
    arr = [None] + list(dnas)
    lines = []
    for op in ops:
        kind = op[0]
        if kind == "MUTATE":
            _, dna_id, k, ch = op
            s = arr[dna_id]
            assert 1 <= k <= len(s)
            arr[dna_id] = s[:k - 1] + ch + s[k:]
        elif kind == "CROSS":
            _, id1, id2, k1, k2 = op
            s1 = arr[id1]
            s2 = arr[id2]
            assert 0 <= k1 <= len(s1) and 0 <= k2 <= len(s2)
            arr.append(s1[:k1] + s2[k2:])
            arr.append(s2[:k2] + s1[k1:])
        else:
            _, dna_id, k1, k2 = op
            s = arr[dna_id]
            assert 1 <= k1 <= k2 <= len(s)
            sub = s[k1 - 1:k2]
            lines.append(f"{sub.count('A')} {sub.count('G')} {sub.count('T')} {sub.count('C')}")
    return "\n".join(lines) + ("\n" if lines else "")


class SpanTreapOracle:
    def __init__(self, seed=987654321):
        self.rng = random.Random(seed)
        self.prefs = []

    def _span_counts(self, src, l, r):
        p = self.prefs[src]
        pl = p[l]
        pr = p[r]
        return (pr[0] - pl[0], pr[1] - pl[1], pr[2] - pl[2], pr[3] - pl[3])

    def _make_span(self, src, l, r):
        if l >= r:
            return None
        ca, cg, ct, cc = self._span_counts(src, l, r)
        return (r - l, ca, cg, ct, cc, 0, src, l, r)

    def _make_char(self, code):
        if code == 0:
            return (1, 1, 0, 0, 0, 1, 0, 0, 0)
        if code == 1:
            return (1, 0, 1, 0, 0, 1, 1, 0, 0)
        if code == 2:
            return (1, 0, 0, 1, 0, 1, 2, 0, 0)
        return (1, 0, 0, 0, 1, 1, 3, 0, 0)

    def _make_branch(self, left, right):
        if left is None:
            return right
        if right is None:
            return left
        return (
            left[0] + right[0],
            left[1] + right[1],
            left[2] + right[2],
            left[3] + right[3],
            left[4] + right[4],
            2,
            left,
            right,
            0,
        )

    def _merge(self, left, right):
        if left is None:
            return right
        if right is None:
            return left
        ls = left[0]
        rs = right[0]
        if self.rng.randrange(ls + rs) < ls:
            if left[5] == 2:
                return self._make_branch(left[6], self._merge(left[7], right))
            return self._make_branch(left, right)
        if right[5] == 2:
            return self._make_branch(self._merge(left, right[6]), right[7])
        return self._make_branch(left, right)

    def _split(self, node, k):
        if node is None:
            return None, None
        sz = node[0]
        if k <= 0:
            return None, node
        if k >= sz:
            return node, None
        kind = node[5]
        if kind == 0:
            src, l, r = node[6], node[7], node[8]
            return self._make_span(src, l, l + k), self._make_span(src, l + k, r)
        if kind == 1:
            return None, node
        left, right = node[6], node[7]
        ls = left[0]
        if k <= ls:
            ll, lr = self._split(left, k)
            return ll, self._merge(lr, right)
        rl, rr = self._split(right, k - ls)
        return self._merge(left, rl), rr

    def _count(self, node, ql, qr):
        if node is None or ql > qr:
            return (0, 0, 0, 0)
        sz = node[0]
        if qr < 1 or ql > sz:
            return (0, 0, 0, 0)
        if ql <= 1 and qr >= sz:
            return (node[1], node[2], node[3], node[4])
        kind = node[5]
        if kind == 0:
            src, l, r = node[6], node[7], node[8]
            cl = max(1, ql) - 1
            cr = min(sz, qr)
            return self._span_counts(src, l + cl, l + cr)
        if kind == 1:
            return (node[1], node[2], node[3], node[4])
        left, right = node[6], node[7]
        ls = left[0]
        a = g = t = c = 0
        if ql <= ls:
            la, lg, lt, lc = self._count(left, ql, qr)
            a += la
            g += lg
            t += lt
            c += lc
        if qr > ls:
            ra, rg, rt, rc = self._count(right, ql - ls, qr - ls)
            a += ra
            g += rg
            t += rt
            c += rc
        return (a, g, t, c)

    def _mutate(self, node, pos, code):
        kind = node[5]
        if kind == 0:
            src, l, r = node[6], node[7], node[8]
            p = l + pos - 1
            left_part = self._make_span(src, l, p)
            mid_part = self._make_char(code)
            right_part = self._make_span(src, p + 1, r)
            return self._merge(self._merge(left_part, mid_part), right_part)
        if kind == 1:
            return self._make_char(code)
        left, right = node[6], node[7]
        ls = left[0]
        if pos <= ls:
            return self._make_branch(self._mutate(left, pos, code), right)
        return self._make_branch(left, self._mutate(right, pos - ls, code))

    def run(self, dnas, ops):
        roots = [None]
        for src, s in enumerate(dnas):
            p = [(0, 0, 0, 0)]
            a = g = t = c = 0
            for ch in s:
                if ch == "A":
                    a += 1
                elif ch == "G":
                    g += 1
                elif ch == "T":
                    t += 1
                else:
                    c += 1
                p.append((a, g, t, c))
            self.prefs.append(p)
            roots.append(self._make_span(src, 0, len(s)))
        lines = []
        for op in ops:
            kind = op[0]
            if kind == "MUTATE":
                _, dna_id, pos, ch = op
                assert 1 <= dna_id < len(roots)
                cur = roots[dna_id]
                assert cur is not None and 1 <= pos <= cur[0]
                roots[dna_id] = self._mutate(cur, pos, BASE_TO_CODE[ch])
            elif kind == "CROSS":
                _, id1, id2, k1, k2 = op
                assert 1 <= id1 < len(roots) and 1 <= id2 < len(roots)
                r1 = roots[id1]
                r2 = roots[id2]
                l1_sz = 0 if r1 is None else r1[0]
                l2_sz = 0 if r2 is None else r2[0]
                assert 0 <= k1 <= l1_sz and 0 <= k2 <= l2_sz
                a1, b1 = self._split(r1, k1)
                a2, b2 = self._split(r2, k2)
                c1 = self._merge(a1, b2)
                c2 = self._merge(a2, b1)
                assert (0 if c1 is None else c1[0]) <= MAX_DNA_LEN
                assert (0 if c2 is None else c2[0]) <= MAX_DNA_LEN
                roots.append(c1)
                roots.append(c2)
            else:
                _, dna_id, ql, qr = op
                assert 1 <= dna_id < len(roots)
                cur = roots[dna_id]
                assert cur is not None and 1 <= ql <= qr <= cur[0]
                ca, cg, ct, cc = self._count(cur, ql, qr)
                assert ca >= 0 and cg >= 0 and ct >= 0 and cc >= 0
                assert ca + cg + ct + cc == qr - ql + 1
                lines.append(f"{ca} {cg} {ct} {cc}")
        return "\n".join(lines) + ("\n" if lines else "")


def can_brute(dnas, ops):
    if len(ops) > 3000:
        return False
    lengths = [0] + [len(s) for s in dnas]
    total_work = 0
    for op in ops:
        if op[0] == "CROSS":
            _, id1, id2, k1, k2 = op
            nl1 = k1 + (lengths[id2] - k2)
            nl2 = k2 + (lengths[id1] - k1)
            if nl1 > 50000 or nl2 > 50000:
                return False
            lengths.append(nl1)
            lengths.append(nl2)
            total_work += nl1 + nl2
        elif op[0] == "MUTATE":
            total_work += lengths[op[1]]
        else:
            total_work += op[3] - op[2] + 1
        if total_work > 5_000_000:
            return False
    return True


def oracle(text):
    n, dnas, ops = parse_case(text)
    assert 1 <= n <= 20
    assert 1 <= len(ops) <= 30000
    for s in dnas:
        assert 1 <= len(s) <= 30000
    ans = SpanTreapOracle().run(dnas, ops)
    if can_brute(dnas, ops):
        ref = brute_oracle(dnas, ops)
        assert ans == ref, "span treap oracle disagreed with brute oracle"
    return ans


def format_case(dnas, ops):
    parts = [str(len(dnas))]
    parts.extend(dnas)
    parts.append(str(len(ops)))
    for op in ops:
        if op[0] == "MUTATE":
            parts.append(f"MUTATE {op[1]} {op[2]} {op[3]}")
        elif op[0] == "CROSS":
            parts.append(f"CROSS {op[1]} {op[2]} {op[3]} {op[4]}")
        else:
            parts.append(f"COUNT {op[1]} {op[2]} {op[3]}")
    return "\n".join(parts) + "\n"


def rand_dna(rng, length):
    return "".join(rng.choice(BASES) for _ in range(length))


def build_exact_ops(unit_len, target_len, start_id=1):
    assert target_len % unit_len == 0
    mult = target_len // unit_len
    ops = []
    lengths = [0, unit_len]
    next_id = start_id + 1
    powers = [(start_id, unit_len)]
    cur_id = start_id
    cur_len = unit_len
    while cur_len * 2 <= target_len:
        ops.append(("CROSS", cur_id, cur_id, cur_len, 0))
        new_id = next_id
        next_id += 2
        cur_len *= 2
        lengths.extend([cur_len, 0])
        powers.append((new_id, cur_len))
        cur_id = new_id
    acc_id = None
    acc_len = 0
    bit = 0
    while mult > 0:
        if mult & 1:
            pid, plen = powers[bit]
            if acc_id is None:
                acc_id = pid
                acc_len = plen
            else:
                ops.append(("CROSS", acc_id, pid, acc_len, 0))
                acc_id = next_id
                next_id += 2
                acc_len += plen
                lengths.extend([acc_len, 0])
        mult >>= 1
        bit += 1
    return ops, acc_id, acc_len, next_id - 1


def make_random_case(rng, per_seed):
    n = rng.randint(1, 10)
    dnas = [rand_dna(rng, rng.randint(1, 60)) for _ in range(n)]
    lengths = [0] + [len(s) for s in dnas]
    ops = []
    for _ in range(per_seed):
        roll = rng.random()
        if roll < 0.25 and len(lengths) - 1 + 2 <= 10000:
            id1 = rng.randint(1, len(lengths) - 1)
            id2 = rng.randint(1, len(lengths) - 1)
            k1 = rng.randint(0, lengths[id1])
            k2 = rng.randint(0, lengths[id2])
            nl1 = k1 + (lengths[id2] - k2)
            nl2 = k2 + (lengths[id1] - k1)
            if nl1 <= 4000 and nl2 <= 4000:
                ops.append(("CROSS", id1, id2, k1, k2))
                lengths.append(nl1)
                lengths.append(nl2)
                continue
        non_empty = [idx for idx in range(1, len(lengths)) if lengths[idx] > 0]
        dna_id = rng.choice(non_empty)
        ln = lengths[dna_id]
        if roll < 0.55:
            ops.append(("MUTATE", dna_id, rng.randint(1, ln), rng.choice(BASES)))
        else:
            a = rng.randint(1, ln)
            b = rng.randint(a, ln)
            ops.append(("COUNT", dna_id, a, b))
    return format_case(dnas, ops)


def make_sample():
    return (
        "2\n"
        "CTCGC\n"
        "TGCGG\n"
        "5\n"
        "MUTATE 1 2 A\n"
        "COUNT 2 2 4\n"
        "MUTATE 2 1 G\n"
        "CROSS 2 1 1 5\n"
        "COUNT 4 3 6\n"
    )


def build_max_input():
    rng = random.Random(20260808)
    dnas = [rand_dna(rng, 30000) for _ in range(20)]
    lengths = [0] + [30000] * 20
    ops = []
    cur_big = 1
    for _ in range(16):
        l = lengths[cur_big]
        ops.append(("CROSS", cur_big, cur_big, l, 0))
        new_big = len(lengths)
        lengths.append(l * 2)
        lengths.append(0)
        cur_big = new_big
    big_list = [cur_big]
    while len(lengths) - 1 < 10000:
        if len(lengths) - 1 + 2 > 10000:
            break
        id1 = rng.choice(big_list)
        id2 = rng.choice(big_list)
        l1 = lengths[id1]
        l2 = lengths[id2]
        k1 = rng.randint(l1 // 3, (2 * l1) // 3)
        k2 = k1
        nl1 = k1 + (l2 - k2)
        nl2 = k2 + (l1 - k1)
        if nl1 > MAX_DNA_LEN or nl2 > MAX_DNA_LEN:
            k1 = l1 // 2
            k2 = l2 // 2
            nl1 = k1 + (l2 - k2)
            nl2 = k2 + (l1 - k1)
        ops.append(("CROSS", id1, id2, k1, k2))
        c1 = len(lengths)
        c2 = c1 + 1
        lengths.append(nl1)
        lengths.append(nl2)
        if nl1 > 100_000_000 and len(big_list) < 200:
            big_list.append(c1)
        if nl2 > 100_000_000 and len(big_list) < 200:
            big_list.append(c2)
    while len(ops) < 30000:
        dna_id = rng.choice(big_list)
        ln = lengths[dna_id]
        a = rng.randint(1, ln // 3)
        b = rng.randint((2 * ln) // 3, ln)
        ops.append(("COUNT", dna_id, a, b))
    return format_case(dnas, ops)


def build_max_output():
    base = "AGTC" * 7250
    dnas = [base]
    ops = []
    cur = 1
    cur_len = len(base)
    for step in range(16):
        ops.append(("CROSS", cur, cur, cur_len, 0))
        cur = 2 + step * 2
        cur_len *= 2
    assert cur_len <= MAX_DNA_LEN
    for i in range(30000 - len(ops)):
        ops.append(("COUNT", cur, 1 + i, cur_len - i))
    return format_case(dnas, ops)


def build_long_run():
    rng = random.Random(20261313)
    dnas = [rand_dna(rng, 25000) for _ in range(10)]
    lengths = [0] + [25000] * 10
    ops = []
    cur = 1
    for _ in range(16):
        ln = lengths[cur]
        ops.append(("CROSS", cur, cur, ln, 0))
        cur = len(lengths)
        lengths.append(ln * 2)
        lengths.append(0)
    active = [cur]
    for _ in range(2000):
        id1 = rng.choice(active)
        id2 = rng.choice(active)
        l1 = lengths[id1]
        l2 = lengths[id2]
        k1 = rng.randint(1, l1 - 1)
        k2 = k1 if k1 < l2 else l2 // 2
        nl1 = k1 + (l2 - k2)
        nl2 = k2 + (l1 - k1)
        if nl1 > MAX_DNA_LEN or nl2 > MAX_DNA_LEN:
            k1 = l1 // 2
            k2 = l2 // 2
            nl1 = k1 + (l2 - k2)
            nl2 = k2 + (l1 - k1)
        ops.append(("CROSS", id1, id2, k1, k2))
        c1 = len(lengths)
        c2 = c1 + 1
        lengths.append(nl1)
        lengths.append(nl2)
        if nl1 > 1_000_000 and len(active) < 80:
            active.append(c1)
        if nl2 > 1_000_000 and len(active) < 80:
            active.append(c2)
    while len(ops) < 30000:
        dna_id = rng.choice(active)
        ln = lengths[dna_id]
        if len(ops) % 2 == 0:
            ops.append(("MUTATE", dna_id, rng.randint(1, ln), rng.choice(BASES)))
        else:
            a = rng.randint(1, ln)
            b = rng.randint(a, ln)
            ops.append(("COUNT", dna_id, a, b))
    return format_case(dnas, ops)


def build_extreme():
    rng = random.Random(20261414)
    dnas = [rand_dna(rng, 30000) for _ in range(20)]
    lengths = [0] + [30000] * 20
    ops = []
    cur = 1
    for _ in range(16):
        ln = lengths[cur]
        ops.append(("CROSS", cur, cur, ln, 0))
        cur = len(lengths)
        lengths.append(ln * 2)
        lengths.append(0)
    pool = [cur]
    while len(lengths) - 1 < 10000:
        id1 = rng.choice(pool)
        id2 = rng.choice(pool)
        l1 = lengths[id1]
        l2 = lengths[id2]
        k1 = l1 // 2
        k2 = l2 // 2
        nl1 = k1 + (l2 - k2)
        nl2 = k2 + (l1 - k1)
        if nl1 > MAX_DNA_LEN or nl2 > MAX_DNA_LEN:
            break
        ops.append(("CROSS", id1, id2, k1, k2))
        c1 = len(lengths)
        c2 = c1 + 1
        lengths.append(nl1)
        lengths.append(nl2)
        if len(pool) < 120:
            pool.append(c1)
            pool.append(c2)
    rem = 30000 - len(ops)
    for i in range(rem):
        dna_id = rng.choice(pool)
        ln = lengths[dna_id]
        if i % 2 == 0:
            ops.append(("MUTATE", dna_id, rng.randint(1, ln), rng.choice(BASES)))
        else:
            a = rng.randint(1, ln // 2)
            b = rng.randint(ln // 2 + 1, ln)
            ops.append(("COUNT", dna_id, a, b))
    return format_case(dnas, ops)


def build_recursion():
    dnas = ["AGTC"]
    lengths = [0, 4]
    ops = []
    cur = 1
    for _ in range(28):
        ln = lengths[cur]
        ops.append(("CROSS", cur, cur, ln, 0))
        cur = len(lengths)
        lengths.append(ln * 2)
        lengths.append(0)
    big = cur
    for i in range(4900):
        ln = lengths[big]
        k1 = 1 if i % 2 == 0 else ln - 1
        k2 = k1
        ops.append(("CROSS", big, big, k1, k2))
        c1 = len(lengths)
        c2 = c1 + 1
        lengths.append(k1 + (ln - k2))
        lengths.append(k2 + (ln - k1))
        big = c1 if i % 2 == 0 else c2
        if i % 5 == 0:
            ops.append(("MUTATE", big, 1 if i % 2 == 0 else ln, BASES[i % 4]))
            ops.append(("COUNT", big, 1, ln))
    return format_case(dnas, ops)


def build_memory():
    rng = random.Random(20261717)
    dnas = [rand_dna(rng, 30000) for _ in range(20)]
    lengths = [0] + [30000] * 20
    ops = []
    cur = 1
    for _ in range(16):
        ln = lengths[cur]
        ops.append(("CROSS", cur, cur, ln, 0))
        cur = len(lengths)
        lengths.append(ln * 2)
        lengths.append(0)
    pool = [cur]
    for _ in range(4974):
        id1 = rng.choice(pool)
        id2 = rng.choice(pool)
        l1 = lengths[id1]
        l2 = lengths[id2]
        k1 = rng.randint(1, l1 - 1)
        k2 = k1 if k1 < l2 else l2 // 2
        nl1 = k1 + (l2 - k2)
        nl2 = k2 + (l1 - k1)
        if nl1 > MAX_DNA_LEN or nl2 > MAX_DNA_LEN:
            k1 = l1 // 2
            k2 = l2 // 2
            nl1 = k1 + (l2 - k2)
            nl2 = k2 + (l1 - k1)
        ops.append(("CROSS", id1, id2, k1, k2))
        c1 = len(lengths)
        c2 = c1 + 1
        lengths.append(nl1)
        lengths.append(nl2)
        if len(pool) < 60:
            pool.append(c1)
            pool.append(c2)
    while len(ops) < 29990:
        dna_id = rng.choice(pool)
        ln = lengths[dna_id]
        ops.append(("MUTATE", dna_id, rng.randint(1, ln), rng.choice(BASES)))
    while len(ops) < 30000:
        dna_id = rng.choice(pool)
        ln = lengths[dna_id]
        ops.append(("COUNT", dna_id, 1, ln))
    return format_case(dnas, ops)


def build_trace():
    sample = make_sample()
    n, dnas, ops = parse_case(sample)
    arr = [None] + list(dnas)
    lines = ["Initial:"]
    for i in range(1, n + 1):
        lines.append(f"  DNA {i}: {arr[i]}")
    for step, op in enumerate(ops, 1):
        if op[0] == "MUTATE":
            _, dna_id, k, ch = op
            s = arr[dna_id]
            arr[dna_id] = s[:k - 1] + ch + s[k:]
            lines.append(f"Step {step}: MUTATE {dna_id} {k} {ch} -> DNA {dna_id} = {arr[dna_id]}")
        elif op[0] == "CROSS":
            _, id1, id2, k1, k2 = op
            c1 = arr[id1][:k1] + arr[id2][k2:]
            c2 = arr[id2][:k2] + arr[id1][k1:]
            arr.append(c1)
            arr.append(c2)
            lines.append(
                f"Step {step}: CROSS {id1} {id2} {k1} {k2} -> "
                f"DNA {len(arr) - 2} = {c1}, DNA {len(arr) - 1} = {c2}"
            )
        else:
            _, dna_id, k1, k2 = op
            sub = arr[dna_id][k1 - 1:k2]
            res = f"{sub.count('A')} {sub.count('G')} {sub.count('T')} {sub.count('C')}"
            lines.append(f"Step {step}: COUNT {dna_id} {k1} {k2} on '{sub}' -> {res}")
    return "\n".join(lines)


def build_suite():
    suite = Suite(
        "GENETICS",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(make_sample())

    suite.add("02_tiny", "single_base_count", format_case(["A"], [("COUNT", 1, 1, 1)]))
    suite.add("02_tiny", "single_base_mutate", format_case(["G"], [("MUTATE", 1, 1, "C"), ("COUNT", 1, 1, 1)]))
    suite.add("02_tiny", "cross_to_empty", format_case(
        ["A", "T"],
        [
            ("CROSS", 1, 2, 0, 1),
            ("COUNT", 4, 1, 2),
            ("CROSS", 3, 4, 0, 1),
            ("COUNT", 5, 1, 1),
            ("COUNT", 6, 1, 1),
        ],
    ))

    suite.add("03_boundary", "cross_edges", format_case(
        ["AGTC", "CCGGTT"],
        [
            ("CROSS", 1, 2, 0, 0),
            ("CROSS", 1, 2, 4, 6),
            ("CROSS", 1, 2, 0, 6),
            ("CROSS", 1, 2, 4, 0),
            ("COUNT", 3, 1, 6),
            ("COUNT", 4, 1, 4),
            ("COUNT", 5, 1, 4),
            ("COUNT", 6, 1, 6),
            ("COUNT", 8, 1, 10),
        ],
    ))
    suite.add("03_boundary", "count_single_endpoints", format_case(
        ["ATGCTAGCA"],
        [
            ("COUNT", 1, 1, 1),
            ("COUNT", 1, 9, 9),
            ("COUNT", 1, 1, 9),
            ("CROSS", 1, 1, 4, 5),
            ("COUNT", 2, 1, 1),
            ("COUNT", 2, 8, 8),
            ("COUNT", 3, 1, 1),
            ("COUNT", 3, 10, 10),
        ],
    ))
    suite.add("03_boundary", "mutate_endpoints", format_case(
        ["ACGTACGT"],
        [
            ("MUTATE", 1, 1, "A"),
            ("MUTATE", 1, 1, "T"),
            ("MUTATE", 1, 8, "G"),
            ("COUNT", 1, 1, 8),
            ("CROSS", 1, 1, 1, 7),
            ("MUTATE", 2, 1, "C"),
            ("MUTATE", 3, 14, "A"),
            ("COUNT", 1, 1, 8),
            ("COUNT", 2, 1, 2),
            ("COUNT", 3, 1, 14),
        ],
    ))
    suite.add("03_boundary", "self_cross_edges", format_case(
        ["GATTACA"],
        [
            ("CROSS", 1, 1, 0, 7),
            ("CROSS", 1, 1, 7, 0),
            ("CROSS", 1, 1, 1, 1),
            ("MUTATE", 1, 1, "A"),
            ("COUNT", 1, 1, 7),
            ("COUNT", 3, 1, 14),
            ("COUNT", 4, 1, 14),
            ("COUNT", 6, 1, 7),
            ("COUNT", 7, 1, 7),
        ],
    ))

    suite.add("04_structured", "all_same_base", format_case(
        ["A" * 50, "G" * 50, "T" * 50, "C" * 50],
        [
            ("CROSS", 1, 2, 25, 25),
            ("CROSS", 3, 4, 10, 40),
            ("CROSS", 5, 7, 30, 15),
            ("COUNT", 5, 1, 50),
            ("COUNT", 6, 1, 50),
            ("COUNT", 7, 1, 20),
            ("COUNT", 8, 1, 80),
            ("COUNT", 9, 1, 35),
            ("COUNT", 10, 1, 35),
        ],
    ))
    suite.add("04_structured", "alternating_agtc", format_case(
        ["AGTC" * 40, "CTGA" * 40],
        [
            ("CROSS", 1, 2, 41, 79),
            ("COUNT", 3, 1, 122),
            ("COUNT", 4, 1, 198),
            ("MUTATE", 3, 42, "A"),
            ("COUNT", 3, 35, 50),
            ("COUNT", 4, 70, 90),
        ],
    ))
    pal = "AGTCCTGA" * 10
    suite.add("04_structured", "palindromic_mirror", format_case(
        [pal, pal[::-1]],
        [
            ("CROSS", 1, 2, 40, 40),
            ("COUNT", 3, 1, 80),
            ("COUNT", 4, 1, 80),
            ("COUNT", 3, 21, 60),
            ("COUNT", 4, 21, 60),
        ],
    ))
    suite.add("04_structured", "repeated_self_double", format_case(
        ["A", "G", "T", "C"],
        [
            ("CROSS", 1, 2, 1, 0),
            ("CROSS", 3, 4, 1, 0),
            ("CROSS", 5, 7, 2, 0),
            ("CROSS", 9, 9, 4, 0),
            ("CROSS", 11, 11, 8, 0),
            ("CROSS", 13, 13, 16, 0),
            ("CROSS", 15, 15, 32, 0),
            ("COUNT", 17, 1, 64),
            ("COUNT", 17, 17, 48),
            ("MUTATE", 17, 33, "C"),
            ("COUNT", 17, 1, 64),
        ],
    ))

    suite.add("05_adversarial", "deep_persistence_fork", format_case(
        ["AGCT" * 30],
        [
            ("CROSS", 1, 1, 60, 0),
            ("CROSS", 2, 2, 90, 0),
            ("MUTATE", 1, 10, "A"),
            ("MUTATE", 2, 10, "G"),
            ("MUTATE", 4, 10, "T"),
            ("MUTATE", 4, 130, "C"),
            ("COUNT", 1, 1, 120),
            ("COUNT", 2, 1, 180),
            ("COUNT", 4, 1, 270),
        ],
    ))
    zig_ops = []
    cur_len = 200
    cur_id = 1
    for i in range(60):
        k1 = 1 if i % 2 == 0 else cur_len - 1
        k2 = cur_len - 1 if i % 2 == 0 else 1
        zig_ops.append(("CROSS", cur_id, cur_id, k1, k2))
        c1 = cur_id + 1 if cur_id == 1 else 2 + i * 2
        zig_ops.append(("COUNT", c1, 1, k1 + (cur_len - k2)))
        cur_id = 2 + i * 2
        cur_len = k1 + (cur_len - k2)
    suite.add("05_adversarial", "zig_zag_split", format_case(["AGTC" * 50], zig_ops))
    same_ops = []
    same_ops.append(("CROSS", 1, 1, 20, 0))
    for i in range(250):
        ch = "A" if i % 2 == 0 else BASES[i % 4]
        same_ops.append(("MUTATE", 2, (i % 40) + 1, ch))
        if i % 10 == 0:
            same_ops.append(("COUNT", 1, 1, 40))
            same_ops.append(("COUNT", 2, 1, 60))
    suite.add("05_adversarial", "repeated_same_base_mutate", format_case(["A" * 40], same_ops))

    suite.random_cases(make_random_case, seeds=32, per_seed=80)

    mut_all_ops = []
    for pos in range(1, 5):
        for ch in BASES:
            mut_all_ops.append(("MUTATE", 1, pos, ch))
            mut_all_ops.append(("COUNT", 1, 1, 4))
    suite.add("07_exhaustive", "all_4_bases_mutate", format_case(["AGTC"], mut_all_ops))

    split_ops = []
    next_id = 3
    for k1 in range(4):
        for k2 in range(4):
            split_ops.append(("CROSS", 1, 2, k1, k2))
            l1 = k1 + (3 - k2)
            l2 = k2 + (3 - k1)
            if l1 > 0:
                split_ops.append(("COUNT", next_id, 1, l1))
            if l2 > 0:
                split_ops.append(("COUNT", next_id + 1, 1, l2))
            next_id += 2
    suite.add("07_exhaustive", "all_split_pairs_len3", format_case(["AGC", "TCA"], split_ops))

    cnt_all_ops = []
    for a in range(1, 5):
        for b in range(a, 5):
            cnt_all_ops.append(("COUNT", 1, a, b))
    suite.add("07_exhaustive", "all_single_mut_count_len4", format_case(["CTGA"], cnt_all_ops))

    suite.add("07_exhaustive", "all_base_order_check", format_case(
        ["A", "G", "T", "C"],
        [("COUNT", 1, 1, 1), ("COUNT", 2, 1, 1), ("COUNT", 3, 1, 1), ("COUNT", 4, 1, 1)],
    ))

    suite.add("08_max_input", "max_n_l_q", build_max_input())
    suite.add("09_max_output", "max_9digit_counts", build_max_output())

    suite.add("10_format", "extra_spaces_blank_lines", (
        "\n  2  \n\n"
        "  CTCGC  \n\n"
        "  TGCGG  \n\n"
        "  5  \n\n"
        "  MUTATE   1   2   A  \n\n"
        "  COUNT   2   2   4  \n"
        "  MUTATE   2   1   G  \n"
        "  CROSS   2   1   1   5  \n"
        "  COUNT   4   3   6  \n\n"
    ))
    suite.add("10_format", "leading_trailing_ws", (
        "   2   \n"
        "   AAA   \n"
        "   GGG   \n"
        "   3   \n"
        "   CROSS   1   2   1   2   \n"
        "   COUNT   3   1   2   \n"
        "   COUNT   4   1   4   \n"
    ))

    state_ops = []
    for i in range(1, 21):
        state_ops.append(("COUNT", i, 1, 10))
        state_ops.append(("MUTATE", i, 1, BASES[i % 4]))
        state_ops.append(("COUNT", i, 1, 10))
    suite.add("11_state", "interleaved_max_id_counts", format_case(
        ["AGTCAGTCAG" for _ in range(20)], state_ops
    ))
    suite.add("11_state", "back_to_back_cross_reset", format_case(
        ["AAAA", "CCCC"],
        [
            ("CROSS", 1, 2, 0, 4),
            ("COUNT", 4, 1, 8),
            ("COUNT", 1, 1, 4),
            ("CROSS", 3, 4, 0, 0),
            ("COUNT", 5, 1, 8),
            ("COUNT", 2, 1, 4),
            ("CROSS", 5, 1, 4, 4),
            ("COUNT", 7, 1, 4),
            ("COUNT", 8, 1, 8),
        ],
    ))

    exact_ops, exact_id, exact_len, _ = build_exact_ops(1000, MAX_DNA_LEN, 1)
    assert exact_len == MAX_DNA_LEN
    exact_ops.extend([
        ("COUNT", exact_id, 1, MAX_DNA_LEN),
        ("MUTATE", exact_id, 1, "C"),
        ("MUTATE", exact_id, 1_000_000_000, "T"),
        ("MUTATE", exact_id, MAX_DNA_LEN, "A"),
        ("COUNT", exact_id, 1, MAX_DNA_LEN),
        ("COUNT", exact_id, 1, 1_000_000_000),
        ("COUNT", exact_id, 1_000_000_001, MAX_DNA_LEN),
        ("COUNT", exact_id, 999_999_999, 1_000_000_002),
    ])
    suite.add("12_numeric", "near_2e9_exact", format_case(["AGTC" * 250], exact_ops))

    single_ops, single_id, single_len, _ = build_exact_ops(1000, MAX_DNA_LEN, 1)
    assert single_len == MAX_DNA_LEN
    single_ops.extend([
        ("COUNT", single_id, 1, MAX_DNA_LEN),
        ("MUTATE", single_id, 1_234_567_890, "G"),
        ("COUNT", single_id, 1, MAX_DNA_LEN),
    ])
    suite.add("12_numeric", "single_base_2e9", format_case(["A" * 1000], single_ops))

    suite.add("13_long_run", "heavy_mixed_30k", build_long_run())
    suite.add("14_extreme", "all_maxima_combined", build_extreme())

    env1 = (
        "0002\r\n"
        "CTCGC\r\n"
        "TGCGG\r\n"
        "00005\r\n"
        "MUTATE\t01\t02\tA\r\n"
        "COUNT\t002\t002\t004\r\n"
        "MUTATE\t2\t01\tG\r\n"
        "CROSS\t02\t01\t01\t005\r\n"
        "COUNT\t004\t003\t006"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof", env1, raw=True, expected=oracle(env1))
    env2 = (
        "\t2   \r\n"
        "AGTC\n"
        "CGTA\r\n"
        "3\t\n"
        "CROSS\t1\t2\t2\t2  \r\n"
        "COUNT 3 1 4\n"
        "COUNT 4 1 4\r\n\r\n"
    )
    suite.add("15_envelope", "mixed_eol_extra_trailing", env2, raw=True, expected=oracle(env2))

    suite.add("16_recursion", "deep_doubling_skew", build_recursion())
    suite.add("17_memory", "persistent_node_stress", build_memory())
    suite.skip(
        "18_precision",
        "All DNA positions and base counts are exact integers up to 2000000000 with no floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "DNAs are indexed sequentially from 1 to 10000 and bases are mapped directly to 0..3 with no hash tables or key hashing.",
    )

    trap_ops = []
    trap_len = 1000
    trap_id = 1
    next_id = 2
    for _ in range(19):
        trap_ops.append(("CROSS", trap_id, trap_id, trap_len, 0))
        trap_id = next_id
        next_id += 2
        trap_len *= 2
    base_len = trap_len
    base_id = trap_id
    trap_ops.append(("CROSS", base_id, base_id, base_len // 2, base_len // 2))
    alias1 = next_id
    alias2 = next_id + 1
    next_id += 2
    trap_ops.append(("CROSS", base_id, base_id, base_len, 0))
    clone1 = next_id
    next_id += 2
    trap_ops.append(("CROSS", alias1, alias2, base_len, 0))
    clone2 = next_id
    next_id += 2
    for pos in (1, 1000, 123456, base_len // 2, base_len // 2 + 1, base_len - 1, base_len):
        trap_ops.append(("MUTATE", alias1, pos, "C"))
    trap_ops.append(("MUTATE", clone1, 1, "G"))
    trap_ops.append(("MUTATE", clone2, base_len, "T"))
    trap_ops.extend([
        ("COUNT", base_id, 1, base_len),
        ("COUNT", alias1, 1, base_len),
        ("COUNT", alias2, 1, base_len),
        ("COUNT", clone1, 1, base_len * 2),
        ("COUNT", clone2, 1, base_len * 2),
    ])
    suite.add("20_heuristic_trap", "dag_aliasing_trap", format_case(["AGTC" * 250], trap_ops))

    return suite


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        print(build_trace())
        raise SystemExit(0)
    report = build_suite().write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )

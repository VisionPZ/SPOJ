#!/usr/bin/env python3
import random
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Char mapping: index -> char
CH = ['/', '\\', '-', '|', '+', '+']


class Quilt:
    def __init__(self, h=0, w=0, pts=None):
        self.h = h
        self.w = w
        self.vs = list(pts) if pts else []

    @staticmethod
    def A():
        return Quilt(2, 2, [(0, 0, '/'), (0, 1, '/'), (1, 0, '/'), (1, 1, '+')])

    @staticmethod
    def B():
        return Quilt(2, 2, [(0, 0, '-'), (0, 1, '-'), (1, 0, '-'), (1, 1, '-')])

    def copy(self):
        return Quilt(self.h, self.w, list(self.vs))

    def turn(self):
        self.h, self.w = self.w, self.h
        for i in range(len(self.vs)):
            x, y, ch = self.vs[i]
            self.vs[i] = (y, self.w - x - 1, CH[CH.index(ch) ^ 1])

    def sew(self, other):
        if self.h != other.h:
            return False
        for x, y, ch in other.vs:
            self.vs.append((x, y + self.w, ch))
        self.w += other.w
        return True

    def to_string(self):
        pts = sorted(self.vs, key=lambda p: (p[0], p[1]))
        lines = []
        cur_x, cur_y = 0, 0
        chars = []
        for x, y, ch in pts:
            if x > cur_x:
                lines.append(''.join(chars))
                chars = []
                cur_x = x
                cur_y = 0
            chars.append(ch)
            cur_y += 1
        if chars:
            lines.append(''.join(chars))
        return '\n'.join(lines)


# Known approaches to generate expressions
# We'll generate random expression trees and evaluate them

MAX_EXPR_DEPTH = 8


def random_expr(depth=0):
    """Generate a random Little Quilt expression."""
    if depth >= MAX_EXPR_DEPTH or (depth > 0 and random.random() < 0.3):
        return random.choice(['A', 'B'])

    op = random.choice(['turn', 'sew'])
    if op == 'turn':
        inner = random_expr(depth + 1)
        return f'turn({inner})'
    else:
        left = random_expr(depth + 1)
        right = random_expr(depth + 1)
        return f'sew({left},{right})'


def eval_expr(expr):
    """Evaluate expression string to a Quilt. Returns None on error."""
    # Strip spaces/newlines and extract skeleton
    skel = ''
    for ch in expr:
        if ch == 'A':
            skel += 'A'
        elif ch == 'B':
            skel += 'B'
        elif ch in ('s', 'S'):
            skel += 'S'
        elif ch in ('t', 'T'):
            skel += 'T'

    if not skel:
        return None

    return parse_skel(skel, 0)[0]


def parse_skel(s, pos):
    """Parse skeleton string, return (Quilt, new_pos)"""
    if pos >= len(s):
        return None, pos

    ch = s[pos]
    if ch == 'A':
        return Quilt.A(), pos + 1
    elif ch == 'B':
        return Quilt.B(), pos + 1
    elif ch == 'T':
        q, pos = parse_skel(s, pos + 1)
        if q is None:
            return None, pos
        q.turn()
        return q, pos
    elif ch == 'S':
        q1, pos = parse_skel(s, pos + 1)
        if q1 is None:
            return None, pos
        q2, pos = parse_skel(s, pos)
        if q2 is None:
            return None, pos
        if not q1.sew(q2):
            return None, pos
        return q1, pos
    return None, pos


def oracle(expressions):
    """Given list of expression strings, produce expected output."""
    results = []
    for i, expr in enumerate(expressions):
        results.append(f'Quilt {i + 1}:')
        q = eval_expr(expr)
        if q is None or q.h == 0 or q.w == 0:
            results.append('error')
        else:
            results.append(q.to_string())
    return '\n'.join(results) + '\n'


# ------- Test cases ----------

SAMPLE_IN = [
    "sew(turn(sew(B,turn(B))), turn(sew(turn(B),B)))",
    "sew(turn(sew(B,turn(B))),A)",
    "sew(turn(sew(A,turn(A))), turn(turn(turn(sew(A,turn(A))))))",
]

SAMPLE_OUT = oracle(SAMPLE_IN)
# Verify against the known sample
assert 'Quilt 1:' in SAMPLE_OUT
assert 'Quilt 2:' in SAMPLE_OUT
assert 'Quilt 3:' in SAMPLE_OUT
assert 'error' in SAMPLE_OUT
assert '||--' in SAMPLE_OUT

# Generate a variety of test cases
random.seed(2026)


def write(name, cases):
    lines = []
    for expr in cases:
        lines.append(expr + ' ;')
    input_text = '\n'.join(lines) + '\n'
    output_text = oracle(cases)
    (ROOT / 'in' / f'{name}.txt').write_text(input_text)
    (ROOT / 'out' / f'{name}.out').write_text(output_text)


# Ensure directories exist
(ROOT / 'in').mkdir(parents=True, exist_ok=True)
(ROOT / 'out').mkdir(parents=True, exist_ok=True)

write('1_sample', SAMPLE_IN)

# Edge cases: simple primitives
EDGE_EXPR = [
    'A',
    'B',
    'turn(A)',
    'turn(B)',
    'turn(turn(A))',
    'turn(turn(turn(turn(A))))',  # 4 turns = identity
    'sew(A,A)',
    'sew(B,B)',
]
write('2_edge', EDGE_EXPR)

# Error cases: mismatched heights
ERROR_CASES = [
    'sew(A,sew(A,A))',  # A is 2x2, sew(A,A) is 2x4 — heights match (2=2), so no error
    # Let's make a case where heights actually differ
    'sew(turn(sew(A,turn(A))), A)',  # turn(sew(A,turn(A))) is 4x2, A is 2x2 — error!
]
write('3_error', ERROR_CASES)

# Random expressions
random.seed(2026)
RANDOM_EXPR = []
for _ in range(99):
    expr = ''
    while True:
        expr = random_expr()
        q = eval_expr(expr)
        if q is not None and q.h > 0 and q.w > 0 and q.h <= 24 and q.w <= 24:
            RANDOM_EXPR.append(expr)
            break
write('4_random', RANDOM_EXPR)

# Max depth expressions
DEEP_EXPR = []
for _ in range(99):
    expr = random_expr(depth=MAX_EXPR_DEPTH - 2)
    q = eval_expr(expr)
    if q is not None and q.h > 0 and q.w > 0 and q.h <= 24 and q.w <= 24:
        DEEP_EXPR.append(expr)
    else:
        DEEP_EXPR.append('A')
write('5_deep', DEEP_EXPR)

# Wide sew chain: sew(A, sew(A, sew(A, A))) etc — grows width quickly
WIDE_EXPR = ['A']
for _ in range(16):
    WIDE_EXPR.append(f'sew({WIDE_EXPR[-1]},A)')
write('6_wide', WIDE_EXPR)

# Tall expressions (using turn to swap h/w): turn(sew(A, turn(sew(A, A))))
# sew(A, A) = 2x4. turn = 4x2. sew(A, 4x2) = error. 
# Instead: turn(sew(turn(A), turn(A))) = turn(2x2 sewn with 2x2) = turn(2x4) = 4x2
TALL_EXPR = []
expr = 'A'
for _ in range(12):
    expr = f'turn(sew(turn({expr}),turn({expr})))'
    q = eval_expr(expr)
    if q is not None and q.h > 0 and q.w > 0 and q.h <= 24 and q.w <= 24:
        TALL_EXPR.append(expr)
    else:
        break
write('7_tall', TALL_EXPR)
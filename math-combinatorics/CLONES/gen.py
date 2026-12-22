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

MODULUS = 1000003
LETTERS = ("Z", "P", "D", "A")
BINARY_OPS = ("v", "^", "\\")
SAMPLE_INPUT = """2
6
Z
Z^P
!A
!(AvP)^D
AvZvP\\A
!A^(Z\\(Dv!P))
"""
SAMPLE_OUTPUT = """8
4
8
0
6
2
"""


def brute_force_atoms(arity):
    input_count = 1 << arity
    function_count = 1 << input_count
    counts = [0] * 16
    for table in range(function_count):
        in_z = ((table >> 0) & 1) == 0
        in_p = ((table >> (input_count - 1)) & 1) == 1
        in_d = True
        for x in range(input_count):
            if ((table >> x) & 1) == ((table >> (input_count - 1 - x)) & 1):
                in_d = False
                break
        const_term = (table >> 0) & 1
        coeff = [((table >> (1 << i)) & 1) ^ const_term for i in range(arity)]
        in_a = True
        for x in range(input_count):
            expected = const_term
            for i in range(arity):
                if (x >> i) & 1:
                    expected ^= coeff[i]
            if ((table >> x) & 1) != expected:
                in_a = False
                break
        atom = (1 if in_z else 0) | (2 if in_p else 0) | (4 if in_d else 0) | (8 if in_a else 0)
        counts[atom] += 1
    return counts


def oracle_atoms(arity):
    exp_all = pow(2, arity, MODULUS - 1)
    exp_half = pow(2, arity - 1, MODULUS - 1)
    inter = [0] * 16
    for subset in range(16):
        z = subset & 1
        p = (subset >> 1) & 1
        d = (subset >> 2) & 1
        a = (subset >> 3) & 1
        if a:
            if (z and p) or (d and (z or p)):
                inter[subset] = pow(2, arity - 1, MODULUS)
            elif z or p or d:
                inter[subset] = pow(2, arity, MODULUS)
            else:
                inter[subset] = pow(2, arity + 1, MODULUS)
        elif d:
            sub_exp = (exp_half - (1 if (z or p) else 0)) % (MODULUS - 1)
            inter[subset] = pow(2, sub_exp, MODULUS)
        else:
            sub_exp = (exp_all - z - p) % (MODULUS - 1)
            inter[subset] = pow(2, sub_exp, MODULUS)
    atoms = [0] * 16
    for atom in range(16):
        total = 0
        for superset in range(16):
            if (superset & atom) == atom:
                diff_bits = bin(superset ^ atom).count("1")
                if diff_bits & 1:
                    total -= inter[superset]
                else:
                    total += inter[superset]
        atoms[atom] = total % MODULUS
    return atoms


def to_rpn(expression):
    precedence = {"!": 2, "v": 1, "^": 1, "\\": 1}
    output = []
    stack = []
    for ch in expression:
        if ch in (" ", "\t", "\r"):
            continue
        if ch in LETTERS:
            output.append(ch)
        elif ch == "!":
            stack.append(ch)
        elif ch in BINARY_OPS:
            while stack and stack[-1] != "(" and precedence[stack[-1]] >= precedence[ch]:
                output.append(stack.pop())
            stack.append(ch)
        elif ch == "(":
            stack.append(ch)
        elif ch == ")":
            while stack and stack[-1] != "(":
                output.append(stack.pop())
            if not stack:
                raise ValueError(f"unmatched ')' in {expression}")
            stack.pop()
            while stack and stack[-1] == "!":
                output.append(stack.pop())
        else:
            raise ValueError(f"unexpected character {ch!r} in {expression}")
    while stack:
        top = stack.pop()
        if top == "(":
            raise ValueError(f"unmatched '(' in {expression}")
        output.append(top)
    return output


def eval_rpn_for_atom(rpn, atom):
    in_z = (atom & 1) != 0
    in_p = (atom & 2) != 0
    in_d = (atom & 4) != 0
    in_a = (atom & 8) != 0
    values = {"Z": in_z, "P": in_p, "D": in_d, "A": in_a}
    stack = []
    for token in rpn:
        if token in values:
            stack.append(values[token])
        elif token == "!":
            stack[-1] = not stack[-1]
        elif token == "v":
            rhs = stack.pop()
            stack[-1] = stack[-1] or rhs
        elif token == "^":
            rhs = stack.pop()
            stack[-1] = stack[-1] and rhs
        elif token == "\\":
            rhs = stack.pop()
            stack[-1] = stack[-1] and (not rhs)
    if len(stack) != 1:
        raise ValueError(f"malformed RPN: {rpn}")
    return stack[0]


def oracle(text):
    tokens = text.splitlines()
    non_empty = [line.strip() for line in tokens if line.strip() != ""]
    arity = int(non_empty[0])
    query_count = int(non_empty[1])
    queries = non_empty[2:]
    if len(queries) != query_count:
        raise ValueError(f"expected {query_count} queries, got {len(queries)}")
    atoms = oracle_atoms(arity)
    lines = []
    for expr in queries:
        rpn = to_rpn(expr)
        answer = 0
        for atom in range(16):
            if eval_rpn_for_atom(rpn, atom):
                answer = (answer + atoms[atom]) % MODULUS
        lines.append(str(answer))
    return "\n".join(lines) + "\n"


def format_case(arity, expressions):
    return f"{arity}\n{len(expressions)}\n" + "\n".join(expressions) + "\n"


def random_expression(rng, max_len=100):
    def build(budget):
        if budget <= 1:
            return rng.choice(LETTERS)
        choice = rng.random()
        if budget >= 2 and choice < 0.22:
            inner = build(budget - 1)
            return "!" + inner
        if budget >= 3 and choice < 0.44:
            inner = build(budget - 2)
            return "(" + inner + ")"
        if budget >= 3:
            left_budget = rng.randint(1, budget - 2)
            right_budget = budget - 1 - left_budget
            left = build(left_budget)
            right = build(right_budget)
            op = rng.choice(BINARY_OPS)
            return left + op + right
        return rng.choice(LETTERS)

    for _ in range(20):
        expr = build(rng.randint(1, max_len))
        if len(expr) <= max_len:
            return expr
    return rng.choice(LETTERS)


def exact_len_expression(rng, target_len=100):
    parts = [rng.choice(LETTERS)]
    cur_len = 1
    while cur_len + 2 <= target_len:
        if cur_len + 3 <= target_len and rng.random() < 0.35:
            parts.append(rng.choice(BINARY_OPS) + "!" + rng.choice(LETTERS))
            cur_len += 3
        elif cur_len + 4 <= target_len and rng.random() < 0.25:
            parts.append(rng.choice(BINARY_OPS) + "(" + rng.choice(LETTERS) + ")")
            cur_len += 4
        else:
            parts.append(rng.choice(BINARY_OPS) + rng.choice(LETTERS))
            cur_len += 2
    expr = "".join(parts)
    while len(expr) < target_len:
        expr = "!" + expr
    return expr


def check_assertions():
    for small_n in (1, 2, 3):
        assert oracle_atoms(small_n) == brute_force_atoms(small_n), f"mismatch at n={small_n}"
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT, "sample oracle mismatch"
    assert oracle("15\n1\n(!D^!A)v(Z^!P^A)\n") == "999804\n", "max answer mismatch"
    assert oracle("2\n1\nAvZvP\\A\n") == "6\n", "left-associativity mismatch"
    assert oracle("2\n1\n!ZvP\n") == oracle("2\n1\n(!Z)vP\n"), "unary precedence mismatch"


def minterm_expressions():
    exprs = []
    for atom in range(16):
        terms = []
        for bit, letter in enumerate(LETTERS):
            terms.append(letter if (atom >> bit) & 1 else "!" + letter)
        exprs.append("^".join(terms))
    return exprs


def all_two_operand_expressions():
    exprs = []
    for left in LETTERS:
        for op in BINARY_OPS:
            for right in LETTERS:
                exprs.append(left + op + right)
    return exprs


def build_suite():
    check_assertions()
    suite = Suite(
        "CLONES",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=10108,
        max_output_bytes=700,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_single_z", format_case(1, ["Z"]))
    suite.add("02_tiny", "n1_single_not_a", format_case(1, ["!A"]))
    suite.add("02_tiny", "n1_all_atoms", format_case(1, minterm_expressions()))
    suite.add("02_tiny", "n1_identities", format_case(1, [
        "Zv!Z", "Z^!Z", "Z\\Z", "!(!Z)", "(((D)))", "Pv!P", "Dv!D", "Av!A",
        "Z\\!Z", "!(Z^!Z)", "A\\(AvZ)", "(Z^P)v(Z\\P)",
    ]))

    suite.add("03_boundary", "n1_min_max_q", format_case(1, [
        LETTERS[i % 4] if i % 3 == 0 else ("!" * ((i % 10) + 1) + LETTERS[i % 4])
        for i in range(100)
    ]))
    suite.add("03_boundary", "n100_min_q", format_case(100, ["Z"]))
    suite.add("03_boundary", "n100_all_atoms", format_case(100, minterm_expressions()))
    suite.add("03_boundary", "n20_transition", format_case(20, minterm_expressions()))
    suite.add("03_boundary", "n99_all_atoms", format_case(99, minterm_expressions()))

    suite.add("04_structured", "repeated_union_chain", format_case(17, [
        "v".join(["Z" if i % 2 == 0 else "P" for i in range(50)]),
        "^".join(["D" if i % 2 == 0 else "A" for i in range(50)]),
        "\\".join(["Z" if i % 2 == 0 else "A" for i in range(50)]),
        "v".join(["!Z" if i % 2 == 0 else "Z" for i in range(33)]),
        "^".join(["!D" if i % 2 == 0 else "D" for i in range(33)]),
    ]))
    suite.add("04_structured", "left_assoc_mix", format_case(31, [
        "AvZvP\\A",
        "ZvPvD\\A^Z",
        "A\\Z\\P\\D",
        "Z\\(P\\(D\\A))",
        "((Z\\P)\\D)\\A",
        "Z^PvD\\A^P",
        "Z^(PvD)\\(A^P)",
        "!Zv!P^!D\\!A",
        "!(ZvP)^!(D\\A)",
        "!!Z^!!P^!!D^!!A",
    ]))
    suite.add("04_structured", "demorgan_checks", format_case(42, [
        "!(ZvP)", "!Z^!P", "!(Z^P)", "!Zv!P",
        "!(DvA)", "!D^!A", "!(D^A)", "!Dv!A",
        "!(Z\\P)", "!ZvP", "!(Z\\!P)", "!Zv!P",
        "!(ZvPvDvA)", "!Z^!P^!D^!A", "!(Z^P^D^A)", "!Zv!Pv!Dv!A",
    ]))
    suite.add("04_structured", "double_negations", format_case(55, [
        "!" * k + LETTERS[k % 4] for k in range(1, 51)
    ]))

    rng_adv = random.Random(999111)
    suite.add("05_adversarial", "precedence_traps", format_case(64, [
        "!Z^P", "!(Z^P)", "!ZvP", "!(ZvP)", "!Z\\P", "!(Z\\P)",
        "Z\\P\\D", "Z\\(P\\D)", "Z^PvD", "Z^(PvD)", "ZvP^D", "Z\\PvD",
        "!!Z\\!!P^!!D", "!(!Z\\!P)^!(!D)", "Z\\Z\\Z", "Z\\(Z\\Z)",
        "!(Z\\Z)\\Z", "Av!Dv!Pv!Z\\!A",
    ]))
    suite.add("05_adversarial", "mixed_max_precedence", format_case(73, [
        exact_len_expression(rng_adv, 100) for _ in range(100)
    ]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        arity = (seed % 100) + 1
        exprs = []
        for idx in range(100):
            if idx % 3 == 0:
                exprs.append(exact_len_expression(rng, rng.randint(50, 100)))
            else:
                exprs.append(random_expression(rng, rng.randint(1, 100)))
        suite.add("06_random", f"s{seed:02d}", format_case(arity, exprs), seed=seed)

    suite.add("07_exhaustive", "n1_all_pairs", format_case(1, all_two_operand_expressions()))
    suite.add("07_exhaustive", "n2_all_pairs", format_case(2, all_two_operand_expressions()))
    suite.add("07_exhaustive", "n3_all_pairs", format_case(3, all_two_operand_expressions()))
    suite.add("07_exhaustive", "n4_all_pairs", format_case(4, all_two_operand_expressions()))
    suite.add("07_exhaustive", "n2_all_atoms", format_case(2, minterm_expressions()))
    suite.add("07_exhaustive", "n3_all_atoms", format_case(3, minterm_expressions()))
    suite.add("07_exhaustive", "n4_all_atoms", format_case(4, minterm_expressions()))
    suite.add("07_exhaustive", "n5_unary_and_atoms", format_case(5, [
        "Z", "P", "D", "A", "!Z", "!P", "!D", "!A",
    ] + minterm_expressions()))

    rng_max = random.Random(888888)
    max_input_exprs = [exact_len_expression(rng_max, 100) for _ in range(100)]
    suite.add("08_max_input", "full_100x100", format_case(100, max_input_exprs))

    base_max = "(!D^!A)v(Z^!P^A)"
    max_output_exprs = []
    for i in range(100):
        pad = i % 20
        expr = "!" * (2 * pad) + base_max
        if len(expr) > 100:
            expr = base_max
        max_output_exprs.append(expr)
    suite.add("09_max_output", "max_999804", format_case(15, max_output_exprs))

    suite.add("10_format", "blank_lines_and_spaces",
              "\n  2  \n\n  6  \n\n  Z  \n  Z ^ P  \n\n  ! A  \n!( A v P ) ^ D\nA v Z v P \\ A\n!A ^ ( Z \\ ( D v !P ) )\n\n")
    suite.add("10_format", "crlf_lines",
              "2\r\n6\r\nZ\r\nZ^P\r\n!A\r\n!(AvP)^D\r\nAvZvP\\A\r\n!A^(Z\\(Dv!P))\r\n", raw=True)

    suite.add("11_state", "repeated_identical_100", format_case(47, ["!A^(Z\\(Dv!P))"] * 100))
    suite.add("11_state", "alternating_empty_full", format_case(88, [
        "Z^!Z" if i % 2 == 0 else "Zv!Z" for i in range(100)
    ]))

    suite.add("12_numeric", "small_arities_all_single", format_case(6, [
        "Z", "P", "D", "A", "Z^P", "Z^D", "P^D", "Z^P^D",
        "Z^A", "P^A", "D^A", "Z^P^A", "Z^D^A", "P^D^A", "Z^P^D^A",
        "!(Z^P^D^A)",
    ]))
    suite.add("12_numeric", "mod_edge_n19", format_case(19, minterm_expressions()))
    suite.add("12_numeric", "mod_edge_n21", format_case(21, minterm_expressions()))
    suite.add("12_numeric", "mod_edge_n60", format_case(60, minterm_expressions()))
    suite.add("12_numeric", "mod_edge_n100_combos", format_case(100, [
        "ZvPvDvA", "!(ZvPvDvA)", "Z^P^D^A", "D\\A", "A\\D",
        "(ZvP)\\(DvA)", "(DvA)\\(ZvP)", "!D^!A", "D^!A", "!D^A",
    ]))

    for run_id, arity in enumerate((100, 99, 98, 50)):
        rng_long = random.Random(777000 + run_id * 131)
        long_exprs = [exact_len_expression(rng_long, 100) for _ in range(100)]
        suite.add("13_long_run", f"r{run_id:02d}_n{arity}", format_case(arity, long_exprs))

    rng_ext = random.Random(555444)
    extreme_exprs = []
    for i in range(100):
        if i % 4 == 0:
            extreme_exprs.append("!" * 99 + LETTERS[i % 4])
        elif i % 4 == 1:
            extreme_exprs.append("(" * 49 + LETTERS[i % 4] + ")" * 49)
        elif i % 4 == 2:
            extreme_exprs.append("!(" * 33 + LETTERS[i % 4] + ")" * 33)
        else:
            extreme_exprs.append(exact_len_expression(rng_ext, 100))
    suite.add("14_extreme", "combined_max", format_case(100, extreme_exprs))

    suite.add("15_envelope", "no_trailing_newline",
              "2\n6\nZ\nZ^P\n!A\n!(AvP)^D\nAvZvP\\A\n!A^(Z\\(Dv!P))", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs",
              "\t0002 \t\n\t0006\t\r\n\tZ\t\r\nZ^P  \r\n  !A\r\n!(AvP)^D\r\nAvZvP\\A\r\n!A^(Z\\(Dv!P))", raw=True)
    suite.add("15_envelope", "large_blank_gaps",
              "\n\n\n00100\n\n\n00004\n\n\tZ\t\n\n\tP\t\n\n\tD\t\n\n\tA\t\n\n", raw=True)

    rec_exprs = [
        "(" * 49 + "Z" + ")" * 49,
        "(" * 49 + "P" + ")" * 49,
        "(" * 49 + "D" + ")" * 49,
        "(" * 49 + "A" + ")" * 49,
        "!" * 99 + "Z",
        "!" * 99 + "P",
        "!" * 99 + "D",
        "!" * 99 + "A",
        "!(" * 33 + "Z" + ")" * 33,
        "!(" * 33 + "A" + ")" * 33,
        "(" * 48 + "!Z" + ")" * 48,
        "(" * 47 + "Z^P" + ")" * 47,
    ]
    suite.add("16_recursion", "max_depth", format_case(100, rec_exprs))

    suite.skip("17_memory", "Statement caps n <= 100, q <= 100, and expression length <= 100, limiting input to 10108 bytes and state to 16 atom counts with no large allocation.")
    suite.skip("18_precision", "Statement asks for exact integer counts modulo 1000003 with no floating-point values, division, or rounding tolerances.")
    suite.skip("19_collision", "Statement fixes the alphabet to four set letters Z, P, D, A and five operators, mapped directly to a 16-bit mask with no hash table.")
    suite.skip("20_heuristic_trap", "Every set expression has one exact boolean value over 16 disjoint clone atoms, with no optimization objective or heuristic choice.")

    return suite


def main():
    suite = build_suite()
    report = suite.write()
    print(f"CLONES: wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()

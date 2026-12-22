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

CODE = "YOKOH"

SAMPLE = """4 3
A=a
A=
S=ASb
S=Ab
2 5
S=aSb
S=
1 5
S=S
1 0
S=S
1 0
A=
2 0
A=
S=AA
4 5
A=aB
A=b
B=SA
S=A
4 20
S=AAAAAAAAAA
A=aA
A=bA
A=
0 0
"""

SAMPLE_OUT = "abb\n-\n-\n-\n-\n\naabbb\naaaaaaaaaaaaaaaaaaaa\n"


def parse_datasets(text):
    lines = text.split("\n")
    datasets = []
    cursor = 0

    def meaningful(index):
        while index < len(lines):
            stripped = lines[index].strip()
            if stripped:
                return index + 1, stripped
            index += 1
        return index, ""

    while True:
        cursor, header = meaningful(cursor)
        if not header:
            break
        numbers = header.split()
        rule_count = int(numbers[0])
        length_limit = int(numbers[1])
        if rule_count == 0 and length_limit == 0:
            break
        rules = []
        for _ in range(rule_count):
            cursor, line = meaningful(cursor)
            lhs = line[0]
            rhs = line[2:].strip() if len(line) > 2 else ""
            rules.append((lhs, rhs))
        datasets.append((rules, length_limit))
    return datasets


def solve_dataset(rules, length_limit):
    best = {}
    by_symbol = {}
    for index, (_, rhs) in enumerate(rules):
        for symbol in set(rhs):
            if "A" <= symbol <= "Z":
                by_symbol.setdefault(symbol, []).append(index)

    def update(index):
        lhs, rhs = rules[index]
        rows = [dict() for _ in range(len(rhs) + 1)]
        rows[0][0] = ""
        for row, symbol in enumerate(rhs):
            if not rows[row]:
                break
            if "A" <= symbol <= "Z":
                for used, prefix in rows[row].items():
                    for extra in range(length_limit + 1):
                        piece = best.get((symbol, extra))
                        if piece is None or used + extra > length_limit:
                            continue
                        candidate = prefix + piece
                        old = rows[row + 1].get(used + extra)
                        if old is None or candidate < old:
                            rows[row + 1][used + extra] = candidate
            else:
                for used, prefix in rows[row].items():
                    if used + 1 <= length_limit:
                        candidate = prefix + symbol
                        old = rows[row + 1].get(used + 1)
                        if old is None or candidate < old:
                            rows[row + 1][used + 1] = candidate
        improved = False
        for length, value in rows[len(rhs)].items():
            old = best.get((lhs, length))
            if old is None or value < old:
                best[(lhs, length)] = value
                improved = True
        return improved

    queue = []
    queued = set()

    def enqueue(symbol):
        if symbol not in queued:
            queued.add(symbol)
            queue.append(symbol)

    for index in range(len(rules)):
        if update(index):
            enqueue(rules[index][0])
    head = 0
    while head < len(queue):
        symbol = queue[head]
        head += 1
        queued.discard(symbol)
        for index in by_symbol.get(symbol, []):
            if update(index):
                enqueue(rules[index][0])
    return best.get(("S", length_limit), "-")

def oracle(text):
    lines = [solve_dataset(rules, length_limit)
             for rules, length_limit in parse_datasets(text)]
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def dataset(rules, length_limit):
    body = "".join(f"{lhs}={rhs}\n" for lhs, rhs in rules)
    return f"{len(rules)} {length_limit}\n" + body


def bundle(items):
    return "".join(dataset(rules, length_limit) for rules, length_limit in items) + "0 0\n"


def chain_rules(steps, final):
    letters = [chr(ord("A") + index) for index in range(steps)]
    rules = [("S", letters[0])]
    for index in range(steps - 1):
        rules.append((letters[index], letters[index + 1]))
    rules.append((letters[steps - 1], final))
    return rules


def padded_grammar(answer_length, rule_count, steps=3, seed=0):
    rng = random.Random(seed)
    letters = [chr(ord("A") + index) for index in range(steps)]
    remaining = answer_length
    chunks = []
    for index in range(steps):
        if index < steps - 1:
            run = min(9, remaining)
        else:
            run = remaining
        remaining -= run
        chunks.append("".join(rng.choice("abc") for _ in range(run)))
    if steps == 1:
        chain = [("S", chunks[0])]
    else:
        chain = [("S", letters[0] + chunks[0])]
        for index in range(1, steps):
            if index == steps - 1:
                chain.append((letters[index - 1], chunks[index]))
            else:
                chain.append((letters[index - 1], letters[index] + chunks[index]))
    rules = list(chain)
    spare = [chr(ord("A") + index) for index in range(26)
             if chr(ord("A") + index) not in set(letters) | {"S"}]
    while len(rules) < rule_count:
        if spare:
            rules.append((spare.pop(), "q"))
        else:
            rules.append(chain[len(rules) % len(chain)])
    return rules


def work_grammar(rule_count):
    rules = [("S", "SS"), ("S", "a"), ("S", "")]
    spare = [chr(ord("A") + index) for index in range(25)]
    while len(rules) < rule_count:
        if spare:
            rules.append((spare.pop(), "z"))
        else:
            rules.append(("S", "SS"))
    return rules


def shuffled_perms(seed, count, letters):
    rng = random.Random(seed)
    out = []
    for _ in range(count):
        perm = letters[:]
        rng.shuffle(perm)
        out.append("".join(perm))
    return out


def nullable_permutation_grammar(seed=0):
    nulls = [chr(ord("A") + index) for index in range(10)]
    rules = [(letter, "") for letter in nulls]
    for perm in shuffled_perms(seed, 40, nulls):
        rules.append(("S", perm))
    return rules


def dense_unit_grammar(seed=0):
    nulls = [chr(ord("A") + index) for index in range(10)]
    rules = [(letter, "") for letter in nulls]
    cycle = [chr(ord("A") + index) for index in range(26)]
    for index in range(26):
        rules.append((cycle[index], cycle[(index + 1) % 26]))
    for perm in shuffled_perms(seed, 14, nulls):
        rules.append(("S", perm))
    return rules


def random_wild_grammar(rng):
    pool = ["S"] + [chr(ord("A") + index) for index in range(rng.randint(1, 3))]
    rule_count = rng.randint(1, 6)
    rules = []
    for _ in range(rule_count):
        lhs = rng.choice(pool)
        rhs_length = rng.randint(0, 4)
        rhs = "".join(rng.choice("ab" + "".join(pool)) for _ in range(rhs_length))
        rules.append((lhs, rhs))
    return rules


def random_tame_grammar(rng, length_limit):
    if rng.random() < 0.5:
        steps = rng.randint(1, max(1, min(length_limit, 20)))
        letters = [chr(ord("A") + index) for index in range(steps)]
        rules = [("S", letters[0])]
        for index in range(steps - 1):
            rules.append((letters[index], letters[index + 1] + rng.choice("ab")))
        rules.append((letters[steps - 1], rng.choice(["", "a", "b"])))
        return rules
    rules = [("S", "AB"), ("A", "aA"), ("A", ""), ("B", "bB"), ("B", "")]
    if rng.random() < 0.5:
        rules.append(("A", "bA"))
    return rules


def random_block(rng, per_seed):
    items = []
    for index in range(per_seed):
        if index % 2 == 0:
            length_limit = rng.randint(0, 8)
            rules = random_wild_grammar(rng)
        else:
            length_limit = rng.randint(9, 20)
            rules = random_tame_grammar(rng, length_limit)
        items.append((rules, length_limit))
    return bundle(items)


def exhaustive_items():
    templates = [("S", "a"), ("S", "b"), ("S", ""), ("S", "SS")]
    for mask in range(1 << len(templates)):
        rules = [templates[index] for index in range(len(templates)) if (mask >> index) & 1]
        for length_limit in range(5):
            if not rules and length_limit == 0:
                continue
            yield (rules, length_limit)


def exhaustive_inputs():
    items = list(exhaustive_items())
    yield ("all_templates", bundle(items))


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=400000, max_output_bytes=30000)

    assert oracle(SAMPLE) == SAMPLE_OUT, oracle(SAMPLE)
    assert solve_dataset([("S", "a")], 1) == "a"
    assert solve_dataset([("S", "")], 0) == ""
    assert solve_dataset([("S", "")], 1) == "-"
    assert solve_dataset([("S", "SS"), ("S", "a")], 3) == "aaa"
    assert solve_dataset([("S", "AB"), ("A", "a"), ("B", "b")], 2) == "ab"

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        dataset([("S", "a")], 1),
        dataset([("S", "")], 1),
        dataset([("S", "")], 0),
        dataset([("S", "a")], 0),
        dataset([], 1),
        dataset([], 2),
        dataset([("S", "S")], 0),
        dataset([("S", "AB"), ("A", "a"), ("B", "")], 1),
    ])

    suite.add_many("03_boundary", [
        dataset([("S", "AB"), ("A", "a" * 10), ("B", "a" * 10)], 20),
        dataset([("S", "AB"), ("A", "a" * 10), ("B", "a" * 10)], 19),
        dataset([("S", "A"), ("A", "B"), ("B", "")], 0),
        dataset([], 20),
        dataset([("S", "a" * 10)], 10),
        dataset([("S", "a" * 10)], 11),
        dataset(padded_grammar(20, 50), 20),
    ])

    suite.add_many("04_structured", [
        dataset([("S", "A"), ("A", "a"), ("A", "b")], 1),
        dataset([("A", "b"), ("A", "a"), ("S", "A")], 1),
        dataset([("S", "S"), ("S", "S"), ("S", "a")], 1),
        dataset([("S", "AA"), ("A", "a"), ("A", "b")], 2),
        dataset([("S", "ABC"), ("A", "a"), ("B", "b"), ("C", "c")], 3),
        dataset([("S", "AB"), ("A", "a"), ("B", "A")], 2),
    ])

    suite.add_many("05_adversarial", [
        dataset(chain_rules(25, "a" * 10), 20),
        dataset(chain_rules(25, "a" * 10), 10),
        dataset([("S", "SS"), ("S", "a")], 20),
        dataset([("S", "A"), ("A", "S"), ("A", "")], 0),
        dataset([("S", "A"), ("A", "S"), ("A", "")], 1),
        dataset([("S", "SA"), ("S", "a"), ("A", "")], 20),
        dataset(nullable_permutation_grammar(0), 20),
        dataset(dense_unit_grammar(0), 20),
        dataset(dense_unit_grammar(1), 19),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    rng = random.Random(777)
    big_input_items = [(padded_grammar(20, 50, seed=index), 20) for index in range(1000)]
    suite.add("08_max_input", "many_full_grammars", bundle(big_input_items))
    nullable_items = [(nullable_permutation_grammar(index), 20) for index in range(700)]
    suite.add("08_max_input", "nullable_heavy", bundle(nullable_items))
    unit_items = [(dense_unit_grammar(index), 20) for index in range(1100)]
    suite.add("08_max_input", "dense_unit_cycles", bundle(unit_items))

    long_output_items = [(padded_grammar(20, 6, seed=index), 20) for index in range(1400)]
    suite.add("09_max_output", "many_long_names", bundle(long_output_items))

    suite.add_many("10_format", [
        " 4  3 \n A=a \n A= \n S=ASb \n S=Ab \n 0 0 \n",
        "4\t3\nA=a\nA=\nS=ASb\nS=Ab\n0 0\n",
        "4 3\r\nA=a\r\nA=\r\nS=ASb\r\nS=Ab\r\n0 0\r\n",
        "\n\n4 3\n\nA=a\n\nA=\nS=ASb\nS=Ab\n\n0 0\n",
    ])

    repeated = dataset([("S", "ASb"), ("S", "Ab"), ("A", "a"), ("A", "")], 3)
    other = dataset([("S", "AB"), ("A", "a"), ("B", "b")], 2)
    suite.add_many("11_state", [
        repeated + repeated + "0 0\n",
        repeated + other + repeated + other + "0 0\n",
        repeated * 10 + "0 0\n",
    ])

    suite.add_many("12_numeric", [
        dataset([("S", "AB"), ("A", "a" * 10), ("B", "b" * 10)], 20),
        dataset([("S", "AB"), ("A", "a" * 10), ("B", "")], 10),
        dataset([("S", "ABCDEFGHIJ")] + [(letter, letter.lower()) for letter in "ABCDEFGHIJ"], 10),
        dataset([("S", "A"), ("A", "")], 0),
        dataset([("S", "A"), ("A", "")], 1),
        dataset([("S", "A"), ("A", "S"), ("A", "a")], 20),
    ])

    suite.add("13_long_run", "max_work_many_times",
              bundle([(work_grammar(50), 20) for _ in range(200)]))
    suite.add("13_long_run", "dense_unit_many_times",
              bundle([(dense_unit_grammar(100 + index), 20) for index in range(200)]))

    suite.add("14_extreme", "combined_maxima",
              bundle([(padded_grammar(20, 50, seed=1000 + index), 20)
                      for index in range(400)]))

    suite.add("15_envelope", "no_trailing_newline",
              "4 3\nA=a\nA=\nS=ASb\nS=Ab\n0 0", raw=True)
    suite.add("15_envelope", "crlf_rules",
              "2 4\r\nS=aSb\r\nS=\r\n0 0\r\n")
    suite.add("15_envelope", "trailing_spaces",
              "4 3   \nA=a   \nA=   \nS=ASb   \nS=Ab   \n0 0   \n")
    suite.add("15_envelope", "blank_only_separators",
              "\n\n4 3\n\nA=a\n\nA=\n\nS=ASb\n\nS=Ab\n\n0 0\n\n")
    suite.add("15_envelope", "leading_zero_header",
              "004 003\nA=a\nA=\nS=ASb\nS=Ab\n00 00\n")
    suite.add("15_envelope", "longest_rule_token",
              "3 20\nS=AAAAAAAAAA\nA=aaaaaaaaaa\nA=\n0 0\n")

    suite.add("17_memory", "full_table_many_times",
              bundle([([("S", "SS"), ("S", "a"), ("S", "")] + [("S", "SS")] * 47, 20)
                      for _ in range(80)]))

    suite.skip("16_recursion",
               "the solution is an iterative fixpoint over lengths; the grammar depth is bounded by the length limit, so no recursive call exists")
    suite.skip("18_precision",
               "the solution compares lowercase strings and integer lengths; the statement has no floating point")
    suite.skip("19_collision",
               "the solution indexes flat arrays by nonterminal and length; no hash container is involved")
    suite.skip("20_heuristic_trap",
               "the fixpoint takes the exact lexicographic minimum for every length; there is no heuristic choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()

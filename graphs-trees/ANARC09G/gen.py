#!/usr/bin/env python3
import itertools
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

CODE = "ANARC09G"
MAX_COMPANIES = 234
MAX_TRANSACTIONS = 100000
MAX_INPUT_TARGET = 700000
MAX_OUTPUT_TARGET = 6500
SAMPLE = "3 6\n1 2\n1 3\n3 1\n2 1\n1 2\n2 3\n0 0\n"


def oracle(text):
    tokens = text.split()
    cursor = 0
    lines = []
    case_number = 1
    while cursor + 1 < len(tokens):
        company_count = int(tokens[cursor])
        transaction_count = int(tokens[cursor + 1])
        cursor += 2
        if company_count == 0 and transaction_count == 0:
            break
        adjacency = [0] * (company_count + 1)
        rejected = 0
        for _ in range(transaction_count):
            buyer = int(tokens[cursor])
            target = int(tokens[cursor + 1])
            cursor += 2
            if buyer == target:
                rejected += 1
                continue
            seen = 1 << target
            frontier = seen
            while frontier:
                next_frontier = 0
                pending = frontier
                while pending:
                    lowest = pending & -pending
                    node = lowest.bit_length() - 1
                    next_frontier |= adjacency[node]
                    pending ^= lowest
                next_frontier &= ~seen
                seen |= next_frontier
                frontier = next_frontier
            if (seen >> buyer) & 1:
                rejected += 1
            else:
                adjacency[buyer] |= 1 << target
        lines.append(f"{case_number}. {rejected}")
        case_number += 1
    return "\n".join(lines) + ("\n" if lines else "")


def encode(cases):
    parts = []
    for company_count, edges in cases:
        parts.append(f"{company_count} {len(edges)}\n")
        parts.extend(f"{buyer} {target}\n" for buyer, target in edges)
    parts.append("0 0\n")
    return "".join(parts)


def ascending_chain(company_count):
    return [(node, node + 1) for node in range(1, company_count)]


def descending_chain(company_count):
    return [(node, node - 1) for node in range(company_count, 1, -1)]


def two_component_edges(transaction_count):
    half = MAX_COMPANIES // 2
    edges = [(node, node - 1) for node in range(half, 1, -1)]
    edges += [(node, node - 1) for node in range(MAX_COMPANIES, half + 1, -1)]
    edges += [(1, half + 1)] * (transaction_count - len(edges))
    return edges


def chain_repeat_edges(transaction_count):
    edges = ascending_chain(MAX_COMPANIES)
    edges += [(MAX_COMPANIES // 2, MAX_COMPANIES // 2 + 1)] * (transaction_count - len(edges))
    return edges


def random_edges(rng, company_count, edge_count):
    return [(rng.randint(1, company_count), rng.randint(1, company_count))
            for _ in range(edge_count)]


def random_block(rng, per_seed):
    roll = rng.random()
    if roll < 0.3:
        company_count = rng.randint(2, 5)
    elif roll < 0.6:
        company_count = rng.randint(6, 60)
    else:
        company_count = rng.randint(61, MAX_COMPANIES)
    edge_count = per_seed + rng.randint(0, 100)
    return encode([(company_count, random_edges(rng, company_count, edge_count))])


def exhaustive_inputs():
    for company_count, edge_length in ((2, 4), (3, 3)):
        cases = []
        for sequence in itertools.product(range(1, company_count + 1), repeat=2 * edge_length):
            edges = list(zip(sequence[0::2], sequence[1::2]))
            cases.append((company_count, edges))
        yield f"n{company_count}_edges{edge_length}", encode(cases)


def max_input_text():
    rng = random.Random(9001)
    return encode([(MAX_COMPANIES, random_edges(rng, MAX_COMPANIES, MAX_TRANSACTIONS))])


def max_output_text():
    cases = [(2, [(1, 2)])] * 1000
    return encode(cases)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_TARGET, max_output_bytes=MAX_OUTPUT_TARGET)

    assert oracle(SAMPLE) == "1. 2\n"
    assert oracle("0 0\n") == ""
    assert oracle("1 1\n1 1\n0 0\n") == "1. 1\n"
    assert oracle("2 2\n1 2\n2 1\n0 0\n") == "1. 1\n"

    suite.sample(SAMPLE)

    suite.add("02_tiny", "self_purchase", encode([(1, [(1, 1)])]))
    suite.add("02_tiny", "single_edge", encode([(2, [(1, 2)])]))
    suite.add("02_tiny", "mutual_pair", encode([(2, [(1, 2), (2, 1)])]))
    suite.add("02_tiny", "all_self_five", encode([(1, [(1, 1)] * 5)]))
    suite.add("02_tiny", "two_cases", encode([(1, [(1, 1)]), (2, [(1, 2)])]))

    suite.add("03_boundary", "min_to_max", encode([(MAX_COMPANIES, [(1, MAX_COMPANIES)])]))
    suite.add("03_boundary", "max_to_min", encode([(MAX_COMPANIES, [(MAX_COMPANIES, 1)])]))
    suite.add("03_boundary", "max_self_twice", encode([(MAX_COMPANIES, [(MAX_COMPANIES, MAX_COMPANIES)] * 2)]))
    suite.add("03_boundary", "bounce", encode([(MAX_COMPANIES, [(1, MAX_COMPANIES), (MAX_COMPANIES, 1)])]))
    suite.add("03_boundary", "company_one_many_self", encode([(1, [(1, 1)] * 100)]))

    suite.add("04_structured", "ascending_chain", encode([(50, ascending_chain(50))]))
    suite.add("04_structured", "descending_chain", encode([(50, descending_chain(50))]))
    suite.add("04_structured", "star_into_one", encode([(50, [(node, 1) for node in range(2, 51)])]))
    suite.add("04_structured", "complete_dag", encode([(20, [(left, right) for left in range(1, 21) for right in range(left + 1, 21)])]))
    suite.add("04_structured", "repeated_same_edge", encode([(10, [(3, 7)] * 50)]))
    suite.add("04_structured", "alternating_pairs", encode([(10, [(1, 2), (2, 1)] * 25)]))

    suite.add("05_adversarial", "two_component_repeat", encode([(MAX_COMPANIES, two_component_edges(2000))]))
    suite.add("05_adversarial", "complete_both_ways", encode([(30, [(left, right) for left in range(1, 31) for right in range(1, 31)])]))
    suite.add("05_adversarial", "chain_then_back_edge", encode([(MAX_COMPANIES, ascending_chain(MAX_COMPANIES) + [(MAX_COMPANIES, 1)])]))
    suite.add("05_adversarial", "chain_then_redundant", encode([(MAX_COMPANIES, chain_repeat_edges(5000))]))
    suite.add("05_adversarial", "self_then_chain", encode([(MAX_COMPANIES, [(7, 7)] * 500 + ascending_chain(MAX_COMPANIES))]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "random_max", max_input_text())

    suite.add("09_max_output", "thousand_cases", max_output_text())

    suite.add("10_format", "extra_spaces", " 2 2 \n 1 2 \n 2 1 \n 0 0 \n")
    suite.add("10_format", "blank_lines", "\n2 2\n\n1 2\n\n2 1\n\n0 0\n\n")
    suite.add("10_format", "tabs", "2\t2\n1\t2\n2\t1\n0\t0\n")
    suite.add("10_format", "carriage_returns", "2 2\r\n1 2\r\n2 1\r\n0 0\r\n")
    suite.add("10_format", "repeated_cases", encode([(2, [(1, 2)]), (2, [(1, 2)])]))

    suite.add("11_state", "same_case_fifty", encode([(5, [(1, 2), (2, 3), (3, 1)])] * 50))
    suite.add("11_state", "alternating_blocks", encode([(5, [(1, 2), (2, 3), (3, 1)]), (5, [(3, 1), (1, 2), (2, 3)])] * 25))
    suite.add("11_state", "repeat_after_other", encode([(6, [(1, 4)]), (6, [(2, 5), (5, 2)]), (6, [(1, 4)])]))

    suite.add("12_numeric", "max_rejects", encode([(MAX_COMPANIES, [(MAX_COMPANIES, MAX_COMPANIES)] * 1000)]))
    suite.add("12_numeric", "extremes", encode([(MAX_COMPANIES, [(1, MAX_COMPANIES), (MAX_COMPANIES, 1), (1, 1), (MAX_COMPANIES, MAX_COMPANIES)])]))
    suite.add("12_numeric", "long_chain", encode([(MAX_COMPANIES, ascending_chain(MAX_COMPANIES))]))
    suite.add("12_numeric", "reverse_chain", encode([(MAX_COMPANIES, descending_chain(MAX_COMPANIES))]))

    suite.add("13_long_run", "two_max_cases",
              encode([(MAX_COMPANIES, two_component_edges(MAX_TRANSACTIONS)),
                      (MAX_COMPANIES, chain_repeat_edges(MAX_TRANSACTIONS))]))

    suite.add("14_extreme", "combined_maxima",
              encode([(MAX_COMPANIES, [(MAX_COMPANIES, MAX_COMPANIES)] * MAX_TRANSACTIONS),
                      (MAX_COMPANIES, two_component_edges(MAX_TRANSACTIONS))]))

    suite.add("15_envelope", "no_trailing_newline", "2 1\n1 2\n0 0", raw=True)
    suite.add("15_envelope", "leading_zeros", "0002 0001\n0001 0002\n00 00\n")
    suite.add("15_envelope", "tabs_and_blanks", "\n\n2\t1\n\n1\t2\n\n0\t0\n\n")
    suite.add("15_envelope", "crlf_trailing_spaces", "2 1 \r\n1 2 \r\n0 0 \r\n")
    suite.add("15_envelope", "spaced_terminator", "2 1\n1 2\n 0   0 \n")

    suite.add("20_heuristic_trap", "undirected_shortcut", encode([(3, [(1, 2), (1, 3), (2, 3)])]))
    suite.add("20_heuristic_trap", "shared_target", encode([(4, [(1, 2), (3, 2), (1, 3), (3, 4)])]))
    suite.add("20_heuristic_trap", "diamond_not_cycle", encode([(5, [(1, 2), (3, 2), (1, 3), (2, 4), (3, 5)])]))

    suite.skip("16_recursion",
               "The reachability update is iterative and the statement caps companies at 234, so no deep recursion occurs.")
    suite.skip("17_memory",
               "Companies are at most 234, so the reachability table is a fixed 234 by 4 machine words; the statement creates no large allocation.")
    suite.skip("18_precision",
               "The statement deals only with whole company indices and rejection counts, so no floating-point value exists.")
    suite.skip("19_collision",
               "The solution indexes a dense bitset array, and the statement defines no hash keys, so hash collisions cannot occur.")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()

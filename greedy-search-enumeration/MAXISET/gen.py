#!/usr/bin/env python3
import itertools
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CXX_SOURCE = r"""
#include <bits/stdc++.h>
using namespace std;
static vector<int> rightBest;
static vector<int> leftWeight;
static vector<int> leftForbidden;
static vector<char> leftIndependent;
static vector<int> leftNeighborMask;
static vector<int> leftForbiddenMask;
int main() {
    int testCount;
    if (!(cin >> testCount)) return 0;
    for (int caseIndex = 0; caseIndex < testCount; caseIndex++) {
        int vertexCount, edgeCount;
        cin >> vertexCount >> edgeCount;
        vector<int> weight(vertexCount);
        for (int i = 0; i < vertexCount; i++) cin >> weight[i];
        vector<long long> adjacency(vertexCount, 0);
        for (int i = 0; i < edgeCount; i++) {
            int a, b; cin >> a >> b;
            adjacency[a] |= 1LL << b;
            adjacency[b] |= 1LL << a;
        }
        int queryCount; cin >> queryCount;
        if (caseIndex > 0) cout << "\n";
        for (int queryIndex = 0; queryIndex < queryCount; queryIndex++) {
            int memberCount; cin >> memberCount;
            vector<int> members(memberCount);
            for (int i = 0; i < memberCount; i++) cin >> members[i];
            int leftSize = memberCount / 2;
            int rightSize = memberCount - leftSize;
            int rightMasks = 1 << rightSize;
            int leftMasks = 1 << leftSize;
            vector<int> rightWeight(rightSize);
            vector<int> rightNeighbor(rightSize, 0);
            for (int i = 0; i < rightSize; i++) {
                int vertex = members[leftSize + i];
                rightWeight[i] = weight[vertex];
                int neighborMask = 0;
                for (int j = 0; j < rightSize; j++) {
                    if (i == j) continue;
                    if ((adjacency[vertex] >> members[leftSize + j]) & 1LL) neighborMask |= 1 << j;
                }
                rightNeighbor[i] = neighborMask;
            }
            rightBest.assign(rightMasks, 0);
            for (int mask = 1; mask < rightMasks; mask++) {
                int lowBit = mask & -mask;
                int index = __builtin_ctz(lowBit);
                int remaining = mask ^ lowBit;
                int takeValue = rightWeight[index] + rightBest[remaining & ~rightNeighbor[index]];
                rightBest[mask] = max(takeValue, rightBest[remaining]);
            }
            leftNeighborMask.assign(leftSize, 0);
            leftForbiddenMask.assign(leftSize, 0);
            for (int i = 0; i < leftSize; i++) {
                int vertex = members[i];
                for (int j = 0; j < leftSize; j++) {
                    if (i == j) continue;
                    if ((adjacency[vertex] >> members[j]) & 1LL) leftNeighborMask[i] |= 1 << j;
                }
                for (int j = 0; j < rightSize; j++) {
                    if ((adjacency[vertex] >> members[leftSize + j]) & 1LL) leftForbiddenMask[i] |= 1 << j;
                }
            }
            leftWeight.assign(leftMasks, 0);
            leftForbidden.assign(leftMasks, 0);
            leftIndependent.assign(leftMasks, 0);
            leftIndependent[0] = 1;
            int answer = 0;
            for (int mask = 0; mask < leftMasks; mask++) {
                if (mask > 0) {
                    int lowBit = mask & -mask;
                    int index = __builtin_ctz(lowBit);
                    int remaining = mask ^ lowBit;
                    leftWeight[mask] = leftWeight[remaining] + weight[members[index]];
                    leftForbidden[mask] = leftForbidden[remaining] | leftForbiddenMask[index];
                    leftIndependent[mask] = leftIndependent[remaining] && ((leftNeighborMask[index] & remaining) == 0);
                }
                if (leftIndependent[mask]) {
                    int allowed = rightMasks - 1;
                    for (int j = 0; j < rightSize; j++) {
                        if ((leftForbidden[mask] >> j) & 1) allowed &= ~(1 << j);
                    }
                    answer = max(answer, leftWeight[mask] + rightBest[allowed]);
                }
            }
            cout << answer << "\n";
        }
    }
    return 0;
}
"""

_ORACLE_BINARY = None


def oracle_binary():
    global _ORACLE_BINARY
    if _ORACLE_BINARY is not None:
        return _ORACLE_BINARY
    base = Path("/tmp/opencode") if Path("/tmp/opencode").is_dir() else Path(tempfile.gettempdir())
    directory = base / "spoj_maxiset_oracle"
    directory.mkdir(exist_ok=True)
    source = directory / "oracle.cpp"
    binary = directory / "oracle"
    if not binary.exists() or source.stat().st_mtime > binary.stat().st_mtime:
        source.write_text(CXX_SOURCE)
        subprocess.run(["g++", "-O2", "-std=c++17", "-o", str(binary), str(source)], check=True)
    _ORACLE_BINARY = binary
    return binary


def cpp_oracle(text):
    result = subprocess.run([str(oracle_binary())], input=text.encode(), capture_output=True, timeout=600)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode())
    return result.stdout.decode()


def brute_case(weights, edges, members):
    best = 0
    member_set = set(members)
    for size in range(len(members) + 1):
        for subset in itertools.combinations(members, size):
            chosen = set(subset)
            if any(u in chosen and v in chosen for u, v in edges
                   if u in member_set and v in member_set):
                continue
            total = sum(weights[vertex] for vertex in subset)
            if total > best:
                best = total
    return best


def brute_oracle(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    case_count = tokens[position]
    position += 1
    answers = []
    for case_index in range(case_count):
        vertex_count = tokens[position]
        edge_count = tokens[position + 1]
        position += 2
        weights = tokens[position:position + vertex_count]
        position += vertex_count
        edges = []
        for _ in range(edge_count):
            edges.append((tokens[position], tokens[position + 1]))
            position += 2
        query_count = tokens[position]
        position += 1
        if case_index:
            answers.append("")
        for _ in range(query_count):
            member_count = tokens[position]
            members = tokens[position + 1:position + 1 + member_count]
            position += 1 + member_count
            answers.append(str(brute_case(weights, edges, members)))
    return "\n".join(answers) + "\n"


SAMPLE = """2
5 1
1 2 3 4 5
0 1
3
3 0 1 2
3 1 2 3
2 0 1
3 3
1 2 3
0 1
0 2
1 2
1
3 0 1 2
"""
SAMPLE_OUT = """5
9
2

3
"""
assert brute_oracle(SAMPLE) == SAMPLE_OUT
assert cpp_oracle(SAMPLE) == SAMPLE_OUT
assert brute_oracle("1\n2 1\n4 7\n0 1\n1\n2 0 1\n") == "7\n"
assert cpp_oracle("1\n2 1\n4 7\n0 1\n1\n2 0 1\n") == "7\n"
assert brute_oracle("1\n3 0\n1 2 3\n1\n3 0 1 2\n") == "6\n"
assert cpp_oracle("1\n3 0\n1 2 3\n1\n3 0 1 2\n") == "6\n"


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    vertex_count = int(tokens[1]) if case_count > 0 else 0
    if case_count <= 5 and vertex_count <= 8:
        return brute_oracle(text)
    return cpp_oracle(text)


def case_text(cases):
    parts = [str(len(cases))]
    for weights, edges, queries in cases:
        parts.append(f"{len(weights)} {len(edges)}")
        parts.append(" ".join(str(value) for value in weights))
        for first, second in edges:
            parts.append(f"{first} {second}")
        parts.append(str(len(queries)))
        for members in queries:
            parts.append(str(len(members)) + (" " + " ".join(str(value) for value in members) if members else ""))
    return "\n".join(parts) + "\n"


def random_case(rng, vertex_count, edge_probability, query_count):
    weights = [rng.randint(1, 1000) for _ in range(vertex_count)]
    edges = [(first, second) for first in range(vertex_count)
             for second in range(first + 1, vertex_count)
             if rng.random() < edge_probability]
    queries = []
    for _ in range(query_count):
        size = rng.randint(0, vertex_count)
        queries.append(rng.sample(range(vertex_count), size))
    return weights, edges, queries


def main():
    cases = []

    def add(cls, label, text, expected=None, seed="", raw=False):
        cases.append((cls, label, text, expected, seed, raw))

    add("01_sample", "sample", SAMPLE, SAMPLE_OUT, raw=True)
    add("02_tiny", "one_vertex", case_text([([7], [], [[]])]))
    add("02_tiny", "two_vertices", case_text([([4, 7], [(0, 1)], [[0, 1], [0], [1]])]))
    add("02_tiny", "no_edges", case_text([([1, 2, 3], [], [[0, 1, 2], [1, 2]])]))
    add("02_tiny", "all_edges", case_text([([5, 6, 7], [(0, 1), (0, 2), (1, 2)], [[0, 1, 2]])]))

    add("03_boundary", "max_vertices", case_text([(list(range(1, 41)), [], [list(range(40))])]))
    add("03_boundary", "max_weight", case_text([([1000] * 40, [], [list(range(40))])]))
    add("03_boundary", "min_query", case_text([([9, 8, 7], [(0, 1)], [[0], [1], [2]])]))
    add("03_boundary", "empty_query", case_text([([5, 6], [], [[]])]))
    add("03_boundary", "max_edges", case_text([(list(range(1, 31)),
                                                [(a, b) for a in range(30) for b in range(a + 1, 30)],
                                                [list(range(30))])]))

    add("04_structured", "path", case_text([(list(range(1, 21)),
                                             [(index, index + 1) for index in range(19)],
                                             [list(range(20))])]))
    add("04_structured", "star", case_text([(list(range(1, 21)),
                                             [(0, index) for index in range(1, 20)],
                                             [list(range(20))])]))
    add("04_structured", "bipartite", case_text([([1] * 20,
                                                  [(index, index + 10) for index in range(10)],
                                                  [list(range(20))])]))
    add("04_structured", "duplicates", case_text([([5, 5, 5, 5], [(0, 1), (2, 3)],
                                                   [[0, 1, 2, 3], [0, 2], [1, 3]])]))
    add("04_structured", "all_same", case_text([([3] * 10, [(0, 1)], [list(range(10))])]))

    add("05_adversarial", "complete", case_text([(list(range(1, 41)),
                                                  [(a, b) for a in range(40) for b in range(a + 1, 40)],
                                                  [list(range(40))])]))
    add("05_adversarial", "empty", case_text([([2] * 40, [], [list(range(40))])]))
    add("05_adversarial", "half_graph", case_text([([1] * 40,
                                                    [(a, b) for a in range(20) for b in range(20, 40)],
                                                    [list(range(40))])]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        for block in range(10):
            block_cases = []
            for _ in range(10):
                vertex_count = rng.randint(1, 20)
                edge_probability = rng.choice([0.0, 0.2, 0.5, 0.8])
                block_cases.append(random_case(rng, vertex_count, edge_probability, 20))
            add("06_random", f"s{seed:02d}_{block:02d}", case_text(block_cases), seed=seed)

    exhaustive = []
    for edge_bits in range(1 << 6):
        vertex_count = 4
        edges = []
        for first in range(vertex_count):
            for second in range(first + 1, vertex_count):
                index = first * 3 + second - 1
                if (edge_bits >> index) & 1:
                    edges.append((first, second))
        queries = [list(subset) for size in range(5)
                   for subset in itertools.combinations(range(vertex_count), size)]
        exhaustive.append(([1, 2, 3, 4], edges, queries))
    for chunk in range(0, len(exhaustive), 20):
        add("07_exhaustive", f"graphs{chunk:02d}", case_text(exhaustive[chunk:chunk + 20]))

    full_queries = [list(range(30)) for _ in range(1000)]
    add("08_max_input", "dataset_one_max", case_text([
        ([(index * 37 + case) % 1000 + 1 for index in range(30)],
         [(a, b) for a in range(30) for b in range(a + 1, 30) if (a * 31 + b * 17 + case) % 3 == 0],
         full_queries)
        for case in range(20)]))

    add("09_max_output", "dataset_two_output", case_text([
        ([(index * 53 + case) % 1000 + 1 for index in range(30)],
         [(a, b) for a in range(30) for b in range(a + 1, 30) if (a * 13 + b * 29 + case) % 4 == 0],
         [list(range(30)) for _ in range(1000)])
        for case in range(20)]))

    add("10_format", "blank_lines", "\n2\n5 1\n1 2 3 4 5\n0 1\n3\n3 0 1 2\n3 1 2 3\n2 0 1\n\n3 3\n1 2 3\n0 1\n0 2\n1 2\n1\n3 0 1 2\n", raw=True)
    add("10_format", "spaces", "2\n 5  1\n 1 2 3 4 5\n 0 1\n 3\n 3 0 1 2\n 3 1 2 3\n 2 0 1\n 3 3\n 1 2 3\n 0 1\n 0 2\n 1 2\n 1\n 3 0 1 2\n", raw=True)
    add("10_format", "crlf", "2\r\n5 1\r\n1 2 3 4 5\r\n0 1\r\n3\r\n3 0 1 2\r\n3 1 2 3\r\n2 0 1\r\n3 3\r\n1 2 3\r\n0 1\r\n0 2\r\n1 2\r\n1\r\n3 0 1 2\r\n", raw=True)
    add("11_state", "repeat", case_text([([1, 2, 3], [(0, 1)], [[0, 1, 2]])] * 20))
    add("11_state", "mixed", case_text([([1, 2], [], [[0, 1]]), ([1, 2], [(0, 1)], [[0, 1]])] * 10))
    add("12_numeric", "max_sum", case_text([([1000] * 40, [], [list(range(39))])]))
    add("12_numeric", "max_edge_weight", case_text([([1000, 999, 998, 997], [(0, 1), (1, 2), (2, 3)], [list(range(4))])]))
    add("13_long_run", "dataset_two_repeat", case_text([
        ([(index * 17 + case) % 1000 + 1 for index in range(40)],
         [(a, b) for a in range(40) for b in range(a + 1, 40) if (a * 7 + b * 11 + case) % 2 == 0],
         [list(range(40)) for _ in range(100)])
        for case in range(10)]))
    add("14_extreme", "combined", case_text([
        ([1000] * 30,
         [(a, b) for a in range(30) for b in range(a + 1, 30) if (a + b) % 2 == 0],
         [list(range(30)) for _ in range(1000)])
        for _ in range(20)]))
    add("15_envelope", "no_newline", "1\n2 1\n4 7\n0 1\n1\n2 0 1", raw=True)
    add("15_envelope", "tabs", "1\n2\t1\n4\t7\n0\t1\n1\n2\t0\t1\n", raw=True)
    add("15_envelope", "leading_zeros", "1\n02 01\n04 07\n00 01\n1\n02 00 01\n", raw=True)
    add("15_envelope", "crlf", "1\r\n2 1\r\n4 7\r\n0 1\r\n1\r\n2 0 1\r\n", raw=True)
    add("17_memory", "max_table", case_text([(list(range(1, 41)),
                                              [(a, b) for a in range(40) for b in range(a + 1, 40) if (a + b) % 3 == 0],
                                              [list(range(40)) for _ in range(100)])]))

    expected_outputs = []
    for cls, label, text, expected, seed, raw in cases:
        if expected is None:
            expected = oracle(text)
        expected_outputs.append(expected)
    max_input = max(len(text.encode("utf-8")) for (cls, _, text, _, _, _), value in zip(cases, expected_outputs) if cls == "08_max_input")
    max_output = max(len(value.encode("utf-8")) for (cls, _, _, _, _, _), value in zip(cases, expected_outputs) if cls == "09_max_output")

    suite = Suite("MAXISET", oracle, ROOT, level=2,
                  max_input_bytes=max_input, max_output_bytes=max_output)
    for (cls, label, text, expected, seed, raw), computed in zip(cases, expected_outputs):
        suite.add(cls, label, text, seed=seed,
                  expected=expected if expected is not None else computed, raw=raw)
    suite.skip("16_recursion", "The meet-in-the-middle oracle and the solution are iterative; no recursion exists in the input.")
    suite.skip("18_precision", "All weights and answers are exact integers; the statement has no floating point.")
    suite.skip("19_collision", "The solution uses integer bitmasks and no hash container.")
    suite.skip("20_heuristic_trap", "The half-graph dynamic program is exact; no greedy choice is made.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()

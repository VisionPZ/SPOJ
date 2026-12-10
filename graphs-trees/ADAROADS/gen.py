#!/usr/bin/env python3
import hashlib
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_VERTICES = 200000
MAX_ROADS = 500000
MAX_COST = 10 ** 9
HELPER_SOURCE = r'''#include <bits/stdc++.h>
using namespace std;
struct DynamicMST {
  int nodeCount;
  vector<int> leftChild, rightChild, parent, maxIndex, stackBuffer;
  vector<long long> value, maxValue;
  vector<char> reversed;
  vector<int> edgeLeft, edgeRight;
  long long total;
  void init(int vertices, int edges) {
    nodeCount = vertices + edges + 2;
    leftChild.assign(nodeCount, 0);
    rightChild.assign(nodeCount, 0);
    parent.assign(nodeCount, 0);
    reversed.assign(nodeCount, 0);
    value.assign(nodeCount, -1);
    maxValue.assign(nodeCount, -1);
    maxIndex.resize(nodeCount);
    for (int i = 0; i < nodeCount; i++) maxIndex[i] = i;
    edgeLeft.assign(nodeCount, 0);
    edgeRight.assign(nodeCount, 0);
    stackBuffer.assign(nodeCount, 0);
    total = 0;
  }
  bool isRoot(int node) {
    int p = parent[node];
    return p == 0 || (leftChild[p] != node && rightChild[p] != node);
  }
  void pushUp(int node) {
    maxValue[node] = value[node];
    maxIndex[node] = node;
    int child = leftChild[node];
    if (child && maxValue[child] > maxValue[node]) {
      maxValue[node] = maxValue[child];
      maxIndex[node] = maxIndex[child];
    }
    child = rightChild[node];
    if (child && maxValue[child] > maxValue[node]) {
      maxValue[node] = maxValue[child];
      maxIndex[node] = maxIndex[child];
    }
  }
  void applyReverse(int node) {
    if (!node) return;
    swap(leftChild[node], rightChild[node]);
    reversed[node] ^= 1;
  }
  void pushDown(int node) {
    if (!reversed[node]) return;
    applyReverse(leftChild[node]);
    applyReverse(rightChild[node]);
    reversed[node] = 0;
  }
  void rotateNode(int node) {
    int p = parent[node], g = parent[p];
    if (leftChild[p] == node) {
      int middle = rightChild[node];
      leftChild[p] = middle;
      if (middle) parent[middle] = p;
      rightChild[node] = p;
    } else {
      int middle = leftChild[node];
      rightChild[p] = middle;
      if (middle) parent[middle] = p;
      leftChild[node] = p;
    }
    parent[p] = node;
    parent[node] = g;
    if (g) {
      if (leftChild[g] == p) leftChild[g] = node;
      else if (rightChild[g] == p) rightChild[g] = node;
    }
    pushUp(p);
    pushUp(node);
  }
  void splayNode(int node) {
    int top = 0, current = node;
    stackBuffer[top++] = current;
    while (!isRoot(current)) {
      current = parent[current];
      stackBuffer[top++] = current;
    }
    while (top) pushDown(stackBuffer[--top]);
    while (!isRoot(node)) {
      int p = parent[node], g = parent[p];
      if (!isRoot(p)) {
        if ((leftChild[p] == node) == (leftChild[g] == p)) rotateNode(p);
        else rotateNode(node);
      }
      rotateNode(node);
    }
  }
  void accessNode(int node) {
    int last = 0;
    for (int current = node; current; current = parent[current]) {
      splayNode(current);
      rightChild[current] = last;
      pushUp(current);
      last = current;
    }
    splayNode(node);
  }
  void makeRoot(int node) {
    accessNode(node);
    applyReverse(node);
  }
  int findRoot(int node) {
    accessNode(node);
    while (leftChild[node]) {
      pushDown(node);
      node = leftChild[node];
    }
    splayNode(node);
    return node;
  }
  void linkNodes(int first, int second) {
    makeRoot(first);
    parent[first] = second;
  }
  void cutNodes(int first, int second) {
    makeRoot(first);
    accessNode(second);
    if (leftChild[second] == first && rightChild[first] == 0) {
      leftChild[second] = 0;
      parent[first] = 0;
      pushUp(second);
    }
  }
  long long addEdge(int first, int second, long long weight, int edgeNode) {
    leftChild[edgeNode] = 0;
    rightChild[edgeNode] = 0;
    parent[edgeNode] = 0;
    reversed[edgeNode] = 0;
    value[edgeNode] = weight;
    maxValue[edgeNode] = weight;
    maxIndex[edgeNode] = edgeNode;
    edgeLeft[edgeNode] = first;
    edgeRight[edgeNode] = second;
    if (findRoot(first) != findRoot(second)) {
      linkNodes(edgeNode, first);
      linkNodes(edgeNode, second);
      total += weight;
    } else {
      makeRoot(first);
      accessNode(second);
      long long removed = maxValue[second];
      int removedNode = maxIndex[second];
      if (removed > weight) {
        cutNodes(removedNode, edgeLeft[removedNode]);
        cutNodes(removedNode, edgeRight[removedNode]);
        linkNodes(edgeNode, first);
        linkNodes(edgeNode, second);
        total += weight - removed;
      }
    }
    return total;
  }
};
static string inputData;
static size_t scanPosition;
static long long nextLong() {
  while (scanPosition < inputData.size() &&
         (inputData[scanPosition] < '0' || inputData[scanPosition] > '9')) scanPosition++;
  long long result = 0;
  while (scanPosition < inputData.size() && inputData[scanPosition] >= '0' &&
         inputData[scanPosition] <= '9') {
    result = result * 10 + (inputData[scanPosition] - '0');
    scanPosition++;
  }
  return result;
}
struct DisjointSet {
  vector<int> parent;
  void reset(int count) { parent.assign(count, -1); }
  int find(int node) {
    if (parent[node] < 0) { parent[node] = node; return node; }
    while (parent[node] != node) {
      parent[node] = parent[parent[node]];
      node = parent[node];
    }
    return node;
  }
  bool unite(int first, int second) {
    first = find(first); second = find(second);
    if (first == second) return false;
    parent[first] = second;
    return true;
  }
};
static string outputBuffer;
static void writeAnswer(long long total) {
  outputBuffer += to_string(total);
  outputBuffer += '\n';
  if (outputBuffer.size() >= (1u << 20)) {
    fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}
int main(int argc, char** argv) {
  bool rawMode = argc > 1 && argv[1][0] == 'r';
  {
    char block[1 << 16];
    size_t got;
    while ((got = fread(block, 1, sizeof(block), stdin)) > 0) inputData.append(block, got);
  }
  int vertexCount = (int)nextLong();
  int edgeCount = (int)nextLong();
  if (edgeCount <= 1500) {
    vector<array<long long, 3>> edges;
    vector<int> order;
    DisjointSet dsu;
    long long last = 0;
    for (int index = 0; index < edgeCount; index++) {
      long long rawA = nextLong(), rawB = nextLong(), rawC = nextLong();
      long long first, second, weight;
      if (rawMode) { first = rawA; second = rawB; weight = rawC; }
      else { first = rawA ^ last; second = rawB ^ last; weight = rawC ^ last; }
      edges.push_back({first, second, weight});
      order.resize(index + 1);
      for (int j = 0; j <= index; j++) order[j] = j;
      sort(order.begin(), order.end(), [&](int x, int y) {
        if (edges[x][2] != edges[y][2]) return edges[x][2] < edges[y][2];
        return x < y;
      });
      dsu.reset(vertexCount);
      long long total = 0;
      for (int edgeIndex : order) {
        if (dsu.unite((int)edges[edgeIndex][0], (int)edges[edgeIndex][1])) {
          total += edges[edgeIndex][2];
        }
      }
      last = total;
      writeAnswer(total);
    }
  } else {
    DynamicMST mst;
    mst.init(vertexCount, edgeCount);
    long long last = 0;
    for (int index = 0; index < edgeCount; index++) {
      long long rawA = nextLong(), rawB = nextLong(), rawC = nextLong();
      long long first, second, weight;
      if (rawMode) { first = rawA; second = rawB; weight = rawC; }
      else { first = rawA ^ last; second = rawB ^ last; weight = rawC ^ last; }
      last = mst.addEdge((int)first + 1, (int)second + 1, weight, vertexCount + index + 1);
      writeAnswer(last);
    }
  }
  if (!outputBuffer.empty()) fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  return 0;
}'''
HELPER_DIGEST = hashlib.sha256(HELPER_SOURCE.encode()).hexdigest()[:16]
HELPER_BINARY = Path("/tmp") / ("adaroads_oracle_" + HELPER_DIGEST)
HELPER_SOURCE_PATH = Path("/tmp") / ("adaroads_oracle_" + HELPER_DIGEST + ".cpp")


def build_helper():
    if HELPER_BINARY.exists():
        return
    HELPER_SOURCE_PATH.write_text(HELPER_SOURCE)
    result = subprocess.run(["g++", "-O2", "-o", str(HELPER_BINARY),
                             str(HELPER_SOURCE_PATH)], capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode()[:2000])


build_helper()


def run_helper(mode, text):
    result = subprocess.run([str(HELPER_BINARY), mode], input=text.encode(),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode()[:2000])
    return result.stdout.decode()


def oracle(text):
    return run_helper("decode", text)


def raw_body(vertex_count, edges):
    return f"{vertex_count} {len(edges)}\n" + "".join(
        f"{first} {second} {cost}\n" for first, second, cost in edges)


def kruskal_total(vertex_count, edges):
    parent = list(range(vertex_count))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    total = 0
    for first, second, cost in sorted(edges, key=lambda edge: edge[2]):
        first_root = find(first)
        second_root = find(second)
        if first_root != second_root:
            parent[first_root] = second_root
            total += cost
    return total


def brute(text):
    tokens = [int(value) for value in text.split()]
    vertex_count = tokens[0]
    road_count = tokens[1]
    cursor = 2
    last = 0
    edges = []
    answers = []
    for _ in range(road_count):
        first = tokens[cursor] ^ last
        second = tokens[cursor + 1] ^ last
        cost = tokens[cursor + 2] ^ last
        cursor += 3
        edges.append((first, second, cost))
        last = kruskal_total(vertex_count, edges)
        answers.append(str(last))
    return "\n".join(answers) + "\n" if answers else ""


def encode_case(vertex_count, edges):
    answers = run_helper("raw", raw_body(vertex_count, edges)).split()
    last = 0
    encoded = []
    for (first, second, cost), answer in zip(edges, answers):
        encoded.append(f"{first ^ last} {second ^ last} {cost ^ last}")
        last = int(answer)
    text = f"{vertex_count} {len(edges)}\n" + "\n".join(encoded) + "\n"
    expected = "\n".join(answers) + "\n" if answers else ""
    return text, expected


def add_case(cls, label, vertex_count, edges, seed=""):
    text, expected = encode_case(vertex_count, edges)
    suite.add(cls, label, text, seed=seed, expected=expected)


SAMPLE = """5 5
4 3 6
6 7 4
8 9 10
8 12 9
8 10 11
"""
SAMPLE_OUT = """6
8
8
9
5
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert brute(SAMPLE) == SAMPLE_OUT
assert oracle("2 0\n") == ""
assert oracle("2 1\n0 1 5\n") == "5\n"

check_rng = random.Random(20261203)
for _ in range(120):
    vertex_count = check_rng.randint(1, 10)
    road_count = check_rng.randint(0, 20)
    edges = [(check_rng.randrange(vertex_count), check_rng.randrange(vertex_count),
              check_rng.randint(0, 1000)) for _ in range(road_count)]
    text, expected = encode_case(vertex_count, edges)
    assert oracle(text) == expected
    assert brute(text) == expected, (text, expected)

suite = Suite("ADAROADS", oracle, ROOT, level=2,
              max_input_bytes=11200000, max_output_bytes=3380000)
suite.sample(SAMPLE)

add_case("02_tiny", "empty", 2, [])
add_case("02_tiny", "self_loop", 1, [(0, 0, 0)])
add_case("02_tiny", "one_zero", 2, [(0, 1, 0)])
add_case("02_tiny", "one_max", 2, [(0, 1, MAX_COST)])
add_case("02_tiny", "two_roads_down", 2, [(0, 1, 5), (0, 1, 3)])
add_case("02_tiny", "two_roads_up", 2, [(0, 1, 3), (0, 1, 5)])
add_case("02_tiny", "triangle", 3, [(0, 1, 1), (1, 2, 2), (0, 2, 3)])
add_case("02_tiny", "triangle_shortcut", 3, [(0, 1, 5), (1, 2, 4), (0, 2, 3)])
add_case("02_tiny", "double_self_loop", 1, [(0, 0, 7), (0, 0, 9)])
add_case("02_tiny", "encoded_pair", 2, [(0, 1, 4), (0, 1, 2)])

add_case("03_boundary", "reverse_one_road", 200000, [(199999, 0, 0)])
add_case("03_boundary", "two_max_roads", 2, [(0, 1, MAX_COST), (1, 0, MAX_COST)])
add_case("03_boundary", "empty_graph", 1, [])
add_case("03_boundary", "three_parallel", 2,
         [(0, 1, MAX_COST), (0, 1, MAX_COST - 1), (0, 1, 0)])
add_case("03_boundary", "one_road_max", 200000, [(0, 199999, MAX_COST)])

add_case("04_structured", "chain_up", 5,
         [(0, 1, 1), (1, 2, 2), (2, 3, 3), (3, 4, 4)])
add_case("04_structured", "chain_down", 5,
         [(0, 4, 4), (3, 4, 3), (2, 3, 2), (1, 2, 1)])
add_case("04_structured", "complete_equal", 5,
         [(0, 1, 7), (0, 2, 7), (0, 3, 7), (0, 4, 7), (1, 2, 7), (1, 3, 7),
          (1, 4, 7), (2, 3, 7), (2, 4, 7), (3, 4, 7)])
add_case("04_structured", "cycle_square", 4,
         [(0, 1, 1), (1, 2, 2), (2, 3, 3), (3, 0, 4), (0, 2, 5), (1, 3, 6)])
add_case("04_structured", "ring", 5,
         [(0, 1, 10), (1, 2, 20), (2, 3, 30), (3, 4, 40), (4, 0, 5)])
add_case("04_structured", "sorted_chain", 100,
         [(index, index + 1, index + 1) for index in range(99)])
add_case("04_structured", "reverse_chain", 100,
         [(index + 1, index, 100 - index) for index in range(99)])
add_case("04_structured", "all_equal", 50,
         [(index % 50, (index * 7 + 1) % 50, 1000) for index in range(200)])
add_case("04_structured", "star", 100, [(0, index, index) for index in range(1, 100)])

adversarial_edges = [(index, index + 1, MAX_COST - index) for index in range(99)]
adversarial_edges.extend([(0, 99 - index, 1000 + index) for index in range(50)])
add_case("05_adversarial", "decreasing_replacements", 100, adversarial_edges)
add_case("05_adversarial", "complete_decreasing", 60,
         [(first, second, MAX_COST - first * 1000 - second)
          for first in range(60) for second in range(first + 1, 60)][:300])
add_case("05_adversarial", "parallel_edges", 2,
         [(0, 1, MAX_COST - index) for index in range(500)])
add_case("05_adversarial", "path_shortcut", 200,
         [(index, index + 1, MAX_COST) for index in range(199)] +
         [(0, 199, 1), (0, 100, 2), (100, 199, 3)])
add_case("05_adversarial", "zigzag", 100,
         [(index % 2, 2 + index, MAX_COST - index) for index in range(98)] +
         [(0, 1, 1), (1, 99, 2)])


def random_block(rng, per_seed):
    vertex_count = rng.randint(2, 12)
    edges = []
    for _ in range(per_seed):
        first = rng.randrange(vertex_count)
        second = rng.randrange(vertex_count)
        if rng.random() < 0.1:
            second = first
        style = rng.random()
        if style < 0.15:
            cost = 0
        elif style < 0.3:
            cost = rng.randint(0, 10)
        elif style < 0.75:
            cost = rng.randint(0, 1000000)
        else:
            cost = rng.randint(0, MAX_COST)
        edges.append((first, second, cost))
    text, _ = encode_case(vertex_count, edges)
    return text


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for vertex_count in (4,):
        for road_count in (1, 2):
            for first_choice in range(vertex_count):
                for second_choice in range(vertex_count):
                    for cost in (0, 1):
                        edges = [(first_choice, second_choice, cost)]
                        if road_count == 2:
                            edges.append(((first_choice + 1) % vertex_count,
                                          (second_choice + 1) % vertex_count,
                                          (cost + 1) % 2))
                        label = (f"n{vertex_count}_m{road_count}_"
                                 f"{first_choice}{second_choice}{cost}")
                        text, _ = encode_case(vertex_count, edges)
                        yield label, text


suite.exhaustive_cases(exhaustive_cases)

max_edges = [(index, index + 1, 0) for index in range(MAX_VERTICES - 1)]
max_rng = random.Random(20261204)
while len(max_edges) < MAX_ROADS:
    first = max_rng.randrange(MAX_VERTICES)
    second = max_rng.randrange(MAX_VERTICES)
    if second == first:
        second = (first + 1) % MAX_VERTICES
    max_edges.append((first, second, MAX_COST))
add_case("08_max_input", "half_million_roads", MAX_VERTICES, max_edges)

output_edges = [(index, index + 1, MAX_COST) for index in range(999)]
while len(output_edges) < 260000:
    output_edges.append((0, 1, MAX_COST))
add_case("09_max_output", "long_totals", 1000, output_edges)

suite.add_many("10_format", [
    "2 1\r\n0 1 5\r\n",
    "  2   1 \n 0 1 5 \n",
    "2\t1\n0\t1\t5\n",
    "\n2 1\n\n0 1 5\n\n",
    "2 1\n0 1 5",
])

add_case("11_state", "same_road_four", 3,
         [(0, 1, 5), (0, 1, 5), (0, 1, 5), (0, 1, 5)])
add_case("11_state", "mixed_four", 3,
         [(0, 1, 5), (1, 2, 4), (0, 2, 3), (0, 1, 2)])
add_case("11_state", "descending_four", 2,
         [(0, 1, 9), (0, 1, 8), (0, 1, 7), (0, 1, 6)])
add_case("11_state", "repeat_block", 10,
         [(index, (index + 1) % 10, index) for index in range(10)] * 3)
add_case("11_state", "mixed_block", 8,
         [(index % 4, (index + 1) % 4, (index * 37) % 100) for index in range(60)])

add_case("12_numeric", "max_total", 50000,
         [(index, index + 1, MAX_COST) for index in range(49999)])
add_case("12_numeric", "max_total_then_zero", 1000,
         [(index, index + 1, MAX_COST) for index in range(999)] + [(0, 999, 0)])
add_case("12_numeric", "zero_cost_chain", 1000,
         [(index, index + 1, 0) for index in range(999)])

long_edges = [(index, index + 1, MAX_COST) for index in range(19999)]
long_rng = random.Random(20261205)
for index in range(80001):
    first = long_rng.randrange(20000)
    second = long_rng.randrange(20000)
    if second == first:
        second = (first + 1) % 20000
    cost = MAX_COST - 1 - (index * 7919) % MAX_COST
    long_edges.append((first, second, cost))
add_case("13_long_run", "many_replacements", 20000, long_edges)

extreme_edges = [(index, index + 1, MAX_COST) for index in range(MAX_VERTICES - 1)]
extreme_rng = random.Random(20261206)
while len(extreme_edges) < 150000:
    first = extreme_rng.randrange(MAX_VERTICES)
    second = extreme_rng.randrange(MAX_VERTICES)
    if second == first:
        second = (first + 1) % MAX_VERTICES
    extreme_edges.append((first, second, extreme_rng.randint(0, MAX_COST)))
add_case("14_extreme", "max_vertices_and_roads", MAX_VERTICES, extreme_edges)

suite.add("15_envelope", "no_final_newline", "3 1\n0 2 7", raw=True)
suite.add("15_envelope", "tabs", "3\t1\n0\t2\t7\n", raw=True)
suite.add("15_envelope", "crlf", "3 1\r\n0 2 7\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "003 001\n000 002 007\n", raw=True)
suite.add("15_envelope", "blank_separators", "\n3 1\n\n0 2 7\n\n", raw=True)

memory_edges = [(index, index + 1, MAX_COST) for index in range(49999)]
memory_edges.extend([(0, 49999, 1), (1, 49999, 2)])
add_case("17_memory", "max_tree", 50000, memory_edges)

add_case("20_heuristic_trap", "later_shortcut_wins", 4,
         [(0, 1, 1000), (1, 2, 1000), (2, 3, 1000), (0, 3, 1)])
add_case("20_heuristic_trap", "first_edge_is_wrong", 3,
         [(0, 1, 100), (1, 2, 100), (0, 2, 1)])
add_case("20_heuristic_trap", "heavy_chain_replaced", 5,
         [(0, 1, 9), (1, 2, 9), (2, 3, 9), (3, 4, 9), (0, 4, 1), (1, 3, 2)])
suite.skip("16_recursion", "The forest update is an iterative splay loop; the statement defines no recursive structure or depth limit.")
suite.skip("18_precision", "Road endpoints and costs are integers and the answer is an exact sum; no floating point exists.")
suite.skip("19_collision", "The input is a sequence of roads with integer endpoints; no hash container or chosen key family exists.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")

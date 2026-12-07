# PK11I — Paths in a Tree (SPOJ)

<https://www.spoj.com/problems/PK11I/>

## Problem

A tree carries one arrow on each edge. Add the fewest special paths so that every node can reach every other node. A special path walks tree edges against their arrows and never repeats a node or an edge inside one path. Different special paths may share nodes and edges.

Restated: reverse every arrow. A special path becomes a directed path of the reversed tree, and each tree edge must lie on at least one such path. The task is the smallest number of directed paths that covers every edge.

Input starts with the number of test cases. Each case gives the node count, then one directed edge per line as `u v`. Nodes are numbered from 0 to N-1. Output `Case i: answer`, one line per case.

| item | bound |
|---|---|
| test cases | up to 30 |
| nodes per case | 2 to 20000 |
| judge limit | 906 ms, 1536 MB |
| source limit | 50000 B |

Sample input:

```
2
4
0 1
1 2
1 3
5
0 1
1 2
1 3
0 4
```

Sample output:

```
Case 1: 2
Case 2: 3
```

## Idea

Picture a park where every path is a one-way street. A special path is a return route painted against the arrows. Every street needs a return route, and return routes can overlap.

The cheapest set of return routes is not the number of streets with more arrivals than departures. A busy junction can reuse one outgoing street for many return routes, so counting degree surpluses overcounts. The fan example below needs 2 routes while the surplus count says 3.

The right measure is a closed set of nodes. Give each node the weight (arrivals minus departures). A set is closed when every arrow that leaves a member ends inside the set. The answer is the largest total weight of a closed set. A two-state tree DP finds it in one pass: `dpIncluded` joins a node to the set and forces its out-neighbors in, while `dpExcluded` leaves it out and frees them.

The cost line is one linear pass per case. Each node and each arc is visited a constant number of times, so the running time is O(N) and the working memory is O(N) for a case with N nodes.

## Why It Works

1. To travel back across an edge, some special path must traverse that edge against its arrow, so every edge must be covered.
2. A special path never repeats a node, so it is a simple directed path in the reversed tree.
3. Take a set A closed under following arrows. A special path that leaves A can never return, because returning would use an arrow from A to outside in reverse, which closure forbids. So one path covers at most one edge that enters A.
4. The edges entering A are therefore a lower bound on the number of paths. The best A gives the strongest bound.
5. The bound is tight. Treat each path as one unit of flow on the reversed edges; every edge needs at least one unit. The fewest paths equals the smallest number of path starts, and min-cut duality turns that optimum into the closed-set maximum.
6. The DP evaluates every closed set once. Joining a node forces each out-neighbor in; leaving it out frees them. The root answer is the better of its two states.

| term | meaning |
|---|---|
| `edgeWeight` | arrivals minus departures at a node |
| closed set | every arrow leaving a member ends in the set |
| `dpIncluded` | best subtree weight when the subtree root joins the set |
| `dpExcluded` | best subtree weight when the subtree root stays out |
| `answer` | best total weight over every closed set |

The fan example has edges `2->0`, `3->0`, `0->1`, `1->4`, `1->5`. Its weights are `0:+1`, `1:-1`, `2:-1`, `3:-1`, `4:+1`, `5:+1`. The DP fills the six nodes from the leaves up.

| node | `dpExcluded` | `dpIncluded` |
|---|---|---|
| 2 | 0 | -1 |
| 3 | 0 | -1 |
| 4 | 0 | 1 |
| 5 | 0 | 1 |
| 1 | 2 | 1 |
| 0 | 2 | 2 |

The answer is 2. Two special paths cover all five reversed edges: `4->1->0->2` and `5->1->0->3`. They share the middle edge `1->0`, which is the saving that the degree count misses.

## Code

**Input buffer.** The whole stream is read once with `fread`, and `scanPosition` walks the bytes.

```cpp
int main() {
  std::size_t total = 0;
  while (total < static_cast<std::size_t>(kInputCapacity)) {
    std::size_t got = std::fread(inputBytes + total, 1,
                                 static_cast<std::size_t>(kInputCapacity) - total,
                                 stdin);
    if (got == 0) {
      break;
    }
    total += got;
  }
  inputLength = static_cast<int>(total);
  scanPosition = 0;
  outputLength = 0;
  int caseCount = nextInteger();
```

`nextInteger` skips separators and builds each value from its digits.

```cpp
int nextInteger() {
  while (scanPosition < inputLength) {
    char symbol = inputBytes[scanPosition];
    if (symbol >= '0' && symbol <= '9') {
      break;
    }
    ++scanPosition;
  }
  int value = 0;
  while (scanPosition < inputLength) {
    char symbol = inputBytes[scanPosition];
    if (symbol < '0' || symbol > '9') {
      break;
    }
    value = value * 10 + (symbol - '0');
    ++scanPosition;
  }
  return value;
}
```

**Output buffer.** `appendCharacter` flushes one large block at a time, and `appendInteger` writes digits without string allocation.

```cpp
void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBytes, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void appendCharacter(char symbol) {
  if (outputLength == kOutputCapacity) {
    flushOutput();
  }
  outputBytes[outputLength] = symbol;
  ++outputLength;
}

void appendInteger(int value) {
  char digits[12];
  int digitCount = 0;
  if (value == 0) {
    digits[digitCount] = '0';
    ++digitCount;
  }
  while (value > 0) {
    digits[digitCount] = static_cast<char>('0' + value % 10);
    ++digitCount;
    value /= 10;
  }
  while (digitCount > 0) {
    --digitCount;
    appendCharacter(digits[digitCount]);
  }
}
```

**Adjacency and weights.** Each input edge adds a down entry and an up entry. The weight is arrivals minus departures.

```cpp
    int nodeCount = nextInteger();
    int edgeCount = nodeCount - 1;
    for (int node = 0; node < nodeCount; ++node) {
      edgeWeight[node] = 0;
      headEdge[node] = -1;
      parentNode[node] = -1;
    }
    int arcCount = 0;
    for (int edge = 0; edge < edgeCount; ++edge) {
      int fromNode = nextInteger();
      int toNode = nextInteger();
      --edgeWeight[fromNode];
      ++edgeWeight[toNode];
      edgeTarget[arcCount] = toNode;
      edgeDownward[arcCount] = 1;
      edgeLink[arcCount] = headEdge[fromNode];
      headEdge[fromNode] = arcCount;
      ++arcCount;
      edgeTarget[arcCount] = fromNode;
      edgeDownward[arcCount] = 0;
      edgeLink[arcCount] = headEdge[toNode];
      headEdge[toNode] = arcCount;
      ++arcCount;
    }
```

**Rooted order.** An iterative walk avoids recursion depth. `parentDownward` records whether the parent arrow points down to the child.

```cpp
    parentNode[0] = 0;
    visitOrder[0] = 0;
    int orderCount = 1;
    for (int scan = 0; scan < orderCount; ++scan) {
      int node = visitOrder[scan];
      for (int arc = headEdge[node]; arc >= 0; arc = edgeLink[arc]) {
        int other = edgeTarget[arc];
        if (parentNode[other] < 0) {
          parentNode[other] = node;
          parentDownward[other] = edgeDownward[arc];
          visitOrder[orderCount] = other;
          ++orderCount;
        }
      }
    }
```

**Closure DP.** A down arrow forces the child in when the parent is in. An up arrow forces the child out when the parent is out.

```cpp
    for (int position = orderCount - 1; position >= 0; --position) {
      int node = visitOrder[position];
      int excluded = 0;
      int included = edgeWeight[node];
      for (int arc = headEdge[node]; arc >= 0; arc = edgeLink[arc]) {
        int other = edgeTarget[arc];
        if (parentNode[other] != node) {
          continue;
        }
        if (edgeDownward[arc]) {
          excluded += better(dpExcluded[other], dpIncluded[other]);
          included += dpIncluded[other];
        } else {
          excluded += dpExcluded[other];
          included += better(dpExcluded[other], dpIncluded[other]);
        }
      }
      dpExcluded[node] = excluded;
      dpIncluded[node] = included;
    }
```

**Answer.** The root answer is the better of its two states, and the final `flushOutput` empties the buffer.

```cpp
    int answer = better(dpExcluded[0], dpIncluded[0]);
    appendText("Case ");
    appendInteger(caseIndex);
    appendText(": ");
    appendInteger(answer);
    appendCharacter('\n');
  }
  flushOutput();
  return 0;
}
```

## Complexity

Each phase touches every node and edge a constant number of times.

| phase | time | space |
|---|---|---|
| input read | one pass over all bytes | input buffer |
| adjacency build | one update per edge | two edge arrays |
| rooted order | one visit per node and edge | parent and order arrays |
| closure DP | one visit per node and edge | two DP arrays |

| measure | Big O |
|---|---|
| time | O(N) per case |
| space | O(N) per case |

N is the node count. Searching all sets of special paths is exponential, while the closure DP settles the count in one linear pass.

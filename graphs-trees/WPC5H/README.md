# WPC5H — Nymphs from H10 (SPOJ)

<https://www.spoj.com/problems/WPC5H/>

## Problem

You are given a tree (a connected graph with no cycles) of `n` galaxies, each starting with zero nymphs. Queries either add `k` nymphs to every galaxy on the unique path between two galaxies, or ask for the current nymph counts of two galaxies.

Input starts with `T`, the number of test cases. Each case gives `n`, then `n - 1` undirected edges `a b`, then `Q`, then `Q` queries `a b k`. When `k >= 0`, add `k` to every node on the path from `a` to `b` and print nothing. When `k = -1`, print the counts at `a` and `b` separated by a single space on a new line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases (`T`) | `1 <= T <= 10` |
| Galaxies (`n`) | `2 <= n <= 50,000` |
| Queries (`Q`) | `2 <= Q <= 50,000` |
| Nodes (`a`, `b`) | `0 <= a, b <= n - 1`, `a != b` |
| Query value (`k`) | `-1 <= k <= 100` |
| Time limit | `1.146 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The tight `1.146 s` limit across up to `500,000` queries demands sub-linear work per query and fast buffered I/O.

The sample case:

```
1
3
0 1
1 2
2
1 2 2
0 2 -1
```

```
0 2
```

## Idea

Think of a path update like sticking a `+k` receipt at both ends of a hiking trail and two `-k` receipts above the split point so each hiker's bag totals the receipts inside its subtree.

Root the tree at node `0` and record each node's entry time (`entryPos`) and subtree size (`subtreeSize`) in heavy-first depth-first order. Every subtree then forms one contiguous slice of a Fenwick tree (a compact prefix-sum array supporting point adds and prefix sums in `O(log n)` time). Heavy-light decomposition (splitting the tree into heavy chains) finds the lowest common ancestor (`lca`) in `O(log n)` time with no recursion and no sparse table.

A naive walk along the path from `a` to `b` touches up to `O(n)` nodes per update, which takes `O(n * Q)` time per case.

Four point updates and two prefix sums handle every path update and every point query in `O(log n)` time.

## Why It Works

Four facts guarantee exact answers with zero recursion.

1. Adding `+k` at `a` and `b`, `-k` at `c = lca(a, b)`, and `-k` at `parent[c]` (when `c` is not the root) makes the subtree sum at node `u` equal the total nymphs added along paths passing through `u`.
2. Any node strictly above `c` contains all four marks (`+k + k - k - k = 0`), while `c` itself contains `a`, `b`, and `c` (`+k + k - k = +k`).
3. Any node strictly between `c` and `a` (or `b`) contains only that endpoint (`+k`), and any node off the path contains none (`0`).
4. Visiting the heavy child first in depth-first order keeps every subtree inside `[entryPos[u], entryPos[u] + subtreeSize[u] - 1]` and limits light-edge jumps in `computeLca` to at most `log2(n)`.

The key variables and formulas:

| Term | Meaning |
|---|---|
| `parentNode[u]` | parent of `u` when rooted at `0` (`-1` for root) |
| `nodeDepth[u]` | distance in edges from root `0` to `u` |
| `subtreeSize[u]` | total number of nodes in the subtree rooted at `u` |
| `heavyChild[u]` | child of `u` with the largest subtree (`-1` for a leaf) |
| `chainHead[u]` | topmost node on the heavy chain containing `u` |
| `entryPos[u]` | 1-based depth-first arrival index of `u` |
| `fenwickTree` | Fenwick tree storing point differences by `entryPos` |

Every query translates directly to array indices without allocating extra per-case structures.

A script-generated trace on the sample-style 5-node tree (`0-1`, `0-2`, `1-3`, `1-4`):

```
node: [0, 1, 2, 3, 4]
parent: [-1, 0, 0, 1, 1]
depth: [0, 1, 1, 2, 2]
heavy: [1, 3, -1, -1, -1]
head: [0, 0, 2, 0, 4]
tin: [1, 2, 5, 3, 4]
sz: [5, 3, 1, 1, 1]
update (3, 4, +5) lca=1 above=0 -> vals=[0, 5, 0, 5, 5]
query (0, 3) -> 0 5
update (2, 4, +3) lca=0 above=-1 -> vals=[3, 8, 3, 5, 8]
query (1, 2) -> 8 3
```

The second update has `lca=0`, so it skips the `above=-1` subtraction and updates only `2`, `4`, and `0`.

## Code

**Chunked input scanner.** Reads stdin in 256 KiB blocks and parses signed integers without stream overhead.

```cpp
static int readByte() {
    if (inputPos >= inputSize) {
        inputSize = std::fread(inputBuffer, 1, ioBlockBytes, stdin);
        inputPos = 0;
        if (inputSize == 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(inputBuffer[inputPos++]);
}
```

The loop handles `k = -1`, arbitrary leading zeros, extra whitespace, and missing trailing newlines. Total cost is one pass over all input bytes.

**Heavy-light decomposition and Euler order.** Builds parents, depths, subtree sizes, heavy children, chain heads, and 1-based entry positions iteratively.

```cpp
static void buildDecomposition(int nodeCount) {
    parentNode[0] = -1;
    nodeDepth[0] = 0;
    orderList[0] = 0;
    int orderLength = 1;
    for (int queueIdx = 0; queueIdx < orderLength; ++queueIdx) {
        int currentNode = orderList[queueIdx];
        int nextDepth = nodeDepth[currentNode] + 1;
        for (int edgeIdx = edgeHead[currentNode]; edgeIdx != -1; edgeIdx = edgeNext[edgeIdx]) {
            int neighborNode = edgeTo[edgeIdx];
            if (neighborNode == parentNode[currentNode]) {
                continue;
            }
            parentNode[neighborNode] = currentNode;
            nodeDepth[neighborNode] = nextDepth;
            orderList[orderLength++] = neighborNode;
        }
    }
    for (int idx = orderLength - 1; idx >= 0; --idx) {
        int currentNode = orderList[idx];
        int totalSize = 1;
        int bestChild = -1;
        int bestSize = 0;
        for (int edgeIdx = edgeHead[currentNode]; edgeIdx != -1; edgeIdx = edgeNext[edgeIdx]) {
            int neighborNode = edgeTo[edgeIdx];
            if (neighborNode == parentNode[currentNode]) {
                continue;
            }
            int childSize = subtreeSize[neighborNode];
            totalSize += childSize;
            if (childSize > bestSize) {
                bestSize = childSize;
                bestChild = neighborNode;
            }
        }
        subtreeSize[currentNode] = totalSize;
        heavyChild[currentNode] = bestChild;
    }
    chainHead[0] = 0;
    nodeStack[0] = 0;
    int stackSize = 1;
    int visitTimer = 0;
    while (stackSize > 0) {
        int currentNode = nodeStack[--stackSize];
        entryPos[currentNode] = ++visitTimer;
        int bestChild = heavyChild[currentNode];
        for (int edgeIdx = edgeHead[currentNode]; edgeIdx != -1; edgeIdx = edgeNext[edgeIdx]) {
            int neighborNode = edgeTo[edgeIdx];
            if (neighborNode == parentNode[currentNode] || neighborNode == bestChild) {
                continue;
            }
            chainHead[neighborNode] = neighborNode;
            nodeStack[stackSize++] = neighborNode;
        }
        if (bestChild != -1) {
            chainHead[bestChild] = chainHead[currentNode];
            nodeStack[stackSize++] = bestChild;
        }
    }
    (void)nodeCount;
}
```

The iterative queue and explicit stack prevent stack overflow on a 50,000-node chain. Each node and edge is visited a constant number of times, giving `O(n)` work.

**LCA lookup and subtree query.** Finds the lowest common ancestor by jumping chain heads and sums a node's subtree slice in the Fenwick tree.

```cpp
static int computeLca(int firstNode, int secondNode) {
    while (chainHead[firstNode] != chainHead[secondNode]) {
        if (nodeDepth[chainHead[firstNode]] > nodeDepth[chainHead[secondNode]]) {
            firstNode = parentNode[chainHead[firstNode]];
        } else {
            secondNode = parentNode[chainHead[secondNode]];
        }
    }
    return nodeDepth[firstNode] < nodeDepth[secondNode] ? firstNode : secondNode;
}

static int queryNodeValue(int targetNode) {
    int leftPos = entryPos[targetNode];
    int rightPos = leftPos + subtreeSize[targetNode] - 1;
    return fenwickSum(rightPos) - fenwickSum(leftPos - 1);
}
```

Jumping the deeper chain head always drops strictly closer to the root. Both functions run in `O(log n)` time with zero heap allocations.

**Query dispatch.** Routes each query to a buffered pair write, a skip when `k = 0`, or four Fenwick difference updates.

```cpp
            if (deltaValue == -1) {
                appendPair(queryNodeValue(firstNode), queryNodeValue(secondNode));
            } else if (deltaValue > 0) {
                int lcaNode = computeLca(firstNode, secondNode);
                fenwickAdd(entryPos[firstNode], deltaValue, nodeCount);
                fenwickAdd(entryPos[secondNode], deltaValue, nodeCount);
                fenwickAdd(entryPos[lcaNode], -deltaValue, nodeCount);
                int aboveLca = parentNode[lcaNode];
                if (aboveLca != -1) {
                    fenwickAdd(entryPos[aboveLca], -deltaValue, nodeCount);
                }
            }
```

The `aboveLca != -1` guard stops an out-of-bounds write when `lcaNode` is root `0`. Each query costs `O(log n)` time, and buffered writes flush only when the 256 KiB output block fills.

## Complexity

The cost breaks down across four phases per test case.

| Phase | Time | Space |
|---|---|---|
| Input read and parse | `O(n + Q)` bytes | `O(1)` fixed 256 KiB buffer |
| Build tree and HLD | `O(n)` | `O(n)` flat arrays |
| Process `Q` queries | `O(Q log n)` | `O(n)` Fenwick tree |
| Output formatting | `O(Q)` digits | `O(1)` fixed 256 KiB buffer |

Flat global arrays keep total memory around `3.3 MB`, well inside the `1536 MB` limit.

The overall asymptotic bounds per test case:

| Measure | Big O |
|---|---|
| Time | `O(n + Q log n)` |
| Space | `O(n)` |

Walking each path directly would take `O(n * Q)` time per test case, which times out on large chains. Replacing path walks with four Fenwick updates turns each query into a fast `O(log n)` step.

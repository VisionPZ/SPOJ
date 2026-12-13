# PYRA - Pyramids (SPOJ)

<https://www.spoj.com/problems/PYRA/>

## Problem

A tower is a stack of `1×1×K` blocks. The basement block is the longest one; on top of it stand child towers in a row, with a gap of 1 between neighbouring bases and a margin of 1 from each edge of the basement. Every tower ends in a `1×1×1` block at its top. A rooted tree encodes one structure: the root is the basement, its descendants are the towers standing on it, and the leaves are the `1×1×1` tops. Given the tree, compute the total volume of the structure.

| item | bound |
|---|---|
| cases t | 1 to 25 |
| nodes n | 1 to 10^4 |
| judge limit | 1000 ms, source 50000 B, 1536 MB |

Sample input:

```
2
7
0 1
2 0
0 3
2 4
5 2
6 3
3
1 2
1 0
```

Sample output:

```
25
9
```

## Idea

Every node owns one block, and its length K must hold the blocks of its children in a row: a margin of 1 at each end and a gap of 1 between neighbours. For a node with children `c1..cm`:

```
K(v) = 1 + (K(c1) + 1) + ... + (K(cm) + 1)
```

A leaf has no towers on top and is the `1×1×1` top block, so `K = 1`. The total volume is the sum of K over all nodes, because each node is exactly one block and its volume is `1·1·K = K`.

## Why It Works

1. The children occupy `K(ci)` of the basement each, the gaps occupy `m-1`, and the two margins occupy 2, so the basement needs `K(v) ≥ ΣK(ci) + (m-1) + 2 = 1 + Σ(K(ci) + 1)`.
2. The structure is tight: the distances are exactly 1, so the inequality is an equality and the recurrence above is forced, not just a lower bound.
3. The basement is the longest block of its tower: `K(v) - K(ci) = 1 + Σj≠i (K(cj) + 1) ≥ 2` for any child.
4. Summing K over all nodes counts each block once and nothing else, so it equals the total volume of the structure.
5. By induction `K(v) = 2·size(v) - 1`, where `size(v)` is the number of nodes in the subtree of v, so the answer is `2·Σ size(v) - n`. A chain maximizes `Σ size(v)`, which is why the largest answer is `n²`.

| term | meaning |
|---|---|
| `K(v)` | length of the block owned by node v |
| `size(v)` | number of nodes in the subtree rooted at v |
| `length[]` | K of each node, accumulated bottom-up |
| `total` | sum of K over all nodes |

## Code

**Input reader.** The whole input is read with `fread` and parsed as integers; whitespace of any kind (spaces, tabs, newlines, CRLF) is skipped.

```cpp
  size_t position = 0;
  auto nextValue = [&input, &position]() -> int {
    while (position < input.size() && input[position] <= ' ') position++;
    int value = 0;
    while (position < input.size() && input[position] >= '0' &&
           input[position] <= '9') {
      value = value * 10 + (input[position] - '0');
      position++;
    }
    return value;
  };
```

**Tree rooting.** The tree is rooted at node 0 with an iterative BFS, so a chain of 10^4 nodes does not overflow the stack.

```cpp
    std::vector<int> parent(static_cast<size_t>(nodeCount), -1);
    std::vector<int> order;
    order.reserve(static_cast<size_t>(nodeCount));
    parent[0] = -2;
    order.push_back(0);
    for (size_t index = 0; index < order.size(); index++) {
      const int node = order[index];
      for (const int neighbour : adjacency[static_cast<size_t>(node)]) {
        if (parent[static_cast<size_t>(neighbour)] == -1) {
          parent[static_cast<size_t>(neighbour)] = node;
          order.push_back(neighbour);
        }
      }
    }
```

**Bottom-up recurrence.** The BFS order is processed backwards, so every child adds its K plus one gap to its parent before the parent is added to the total.

```cpp
    std::vector<long long> length(static_cast<size_t>(nodeCount), 1);
    long long total = 0;
    for (size_t index = order.size(); index-- > 0;) {
      const int node = order[index];
      total += length[static_cast<size_t>(node)];
      const int ancestor = parent[static_cast<size_t>(node)];
      if (ancestor >= 0) {
        length[static_cast<size_t>(ancestor)] +=
            length[static_cast<size_t>(node)] + 1;
      }
    }
    std::printf("%lld\n", total);
```

## Complexity

| phase | time | space |
|---|---|---|
| read and parse | O(input bytes) | one input buffer |
| build adjacency | O(n) | O(n) edges |
| root and accumulate | O(n) | O(n) arrays |
| per case | O(n) | O(n) |

| measure | Big O |
|---|---|
| time | O(n) per test |
| space | O(n) |

With t tests the total is O(Σn) time. The answer is at most `n² = 10^8`, and 64-bit accumulation keeps the sum safe for every legal input.

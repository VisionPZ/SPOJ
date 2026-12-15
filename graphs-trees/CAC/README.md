# CAC - Cactus (SPOJ)

<https://www.spoj.com/problems/CAC/>

## Problem

A cactus is a connected graph in which every block is an edge or a simple cycle. Count its spanning trees.

| item | bound |
|---|---|
| cases T | no cap in the statement |
| N | 3 to 81 |
| E | 2 to 120 |
| vertices | 1 to N |

Sample:

```
2
3 3
1 2
2 3
1 3
5 5
1 2
2 3
2 4
3 4
4 5
```

Output:

```
Case 1: 3
Case 2: 3
```

## Idea

The blocks of a cactus are independent: a bridge contributes one choice, a cycle of length k contributes k choices (drop any one of its k edges). The answer is the product of all cycle lengths. A DFS finds each cycle: an edge from u to an ancestor v that is not the parent edge closes a cycle of length `depth[u] - depth[v] + 1`. The product is kept in base-`10^9` limbs because 81 vertices allow 40 triangles, and `3^40` already exceeds a signed 64-bit integer.

## Why It Works

1. A spanning tree of the graph restricted to one block is a spanning tree of that block, and the blocks are joined in a tree, so the choices multiply.
2. A bridge lies in every spanning tree, contributing factor 1.
3. A spanning tree of a k-cycle is the cycle minus exactly one edge, giving k choices.
4. In a cactus every back edge closes exactly one simple cycle, so the DFS visits each cycle once and multiplies its length.
5. With 81 vertices the largest product is `3^40 = 12157665459056928801`, above `2^63 - 1`, so the product is stored as base-`10^9` limbs instead of a 64-bit integer.

| term | meaning |
|---|---|
| `depthOf[v]` | DFS depth of v |
| `parentEdgeOf[u]` | edge from u to its DFS parent |
| `limbs` | base-`10^9` digits of the answer |

## Code

```cpp
    } else if (id != parentEdgeOf[u] && depthOf[v] < depthOf[u]) {
      multiply(depthOf[u] - depthOf[v] + 1);
    }
```

```cpp
    unsigned long long value =
        static_cast<unsigned long long>(limbs[index]) * static_cast<unsigned int>(factor) + carry;
    limbs[index] = static_cast<unsigned int>(value % 1000000000ULL);
    carry = value / 1000000000ULL;
```

```cpp
    if (reached != vertexCount) {
      std::printf("0\n");
    } else {
      std::printf("%u", limbs[limbCount - 1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N + E) | O(N + E) |
| big-int product | O(cycles x limbs) | O(limbs) |

| measure | Big O |
|---|---|
| time | linear in the input per case |
| space | O(N + E) |

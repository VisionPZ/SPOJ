# TTOP — Tree Topology (SPOJ)

<https://www.spoj.com/problems/TTOP/>

## Problem

Given an integer $N$ with $1 \le N \le 1000000$, consider every labeled tree on nodes $\{1, \dots, N\}$ rooted at $1$. Two trees match when every non-root node has the same parent in both trees.

A permutation of $\{1, \dots, N\}$ is valid for a tree if every ancestor appears before all of its descendants. Let $P(t)$ be the number of valid permutations of tree $t$. Output $\sum_t P(t) \bmod 1000000007$.

## Idea

Swap the order of summation and count pairs $(t, \pi)$ where $\pi$ is a valid permutation of the rooted tree $t$. For every permutation $\pi$ that starts with $1$, count how many rooted trees make $\pi$ valid.

Since node $1$ is the ancestor of every other node, $\pi_1$ must equal $1$. There are $(N - 1)!$ such permutations. For each fixed $\pi$, node $\pi_i$ for $i \ge 2$ can choose any earlier node among $\pi_1, \dots, \pi_{i-1}$ as its parent.

The table below lists small values of $N$ alongside the closed-form count.

| $N$ | Valid permutations starting with $1$ | Trees per permutation | $\sum_t P(t)$ |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 1 |
| 2 | 1 | 1 | 1 |
| 3 | 2 | 2 | 4 |
| 4 | 6 | 6 | 36 |
| 5 | 24 | 24 | 576 |

Every fixed permutation supports the same number of trees, so the total equals $((N - 1)!)^2 \bmod 1000000007$.

## Why It Works

A parent map on $\{1, \dots, N\}$ with root $1$ forms a rooted tree compatible with $\pi$ if and only if each node $\pi_i$ ($i \ge 2$) has its parent in $\{\pi_1, \dots, \pi_{i-1}\}$.

- **Necessity:** Every parent is an ancestor, so in any valid permutation the parent must appear before its child.
- **Sufficiency:** Pointing each node to an earlier node in $\pi$ forbids cycles and links every node to $\pi_1 = 1$, forming a rooted tree. Walking any root-to-node path then moves strictly forward in $\pi$, so every ancestor precedes its descendants.

Node $\pi_i$ has exactly $i - 1$ independent parent choices for $i = 2, \dots, N$. The product across all $i$ equals $(N - 1)!$. Multiplying by the $(N - 1)!$ permutations with $\pi_1 = 1$ yields $((N - 1)!)^2$.

The prime modulus $M = 1000000007$ satisfies $(M - 1)^2 < 2^{60} < 2^{63} - 1$, so signed 64-bit multiplication never overflows.

## Code

The Nim program reads standard input in chunks, parses $N$, multiplies the factors $2$ through $N - 1$ modulo $1000000007$, squares the product, and writes the result with buffered output.

```nim
proc countTopologies(nodeCount: int64): int64 =
  var factorial = 1'i64
  var factor = 2'i64
  while factor < nodeCount:
    factorial = (factorial * factor) mod Modulus
    inc factor
  result = (factorial * factorial) mod Modulus
```

## Complexity

Let $N$ be the input integer.

- **Time:** $O(N)$ to multiply the factors $2$ through $N - 1$ once modulo $1000000007$.
- **Space:** $O(1)$ auxiliary working memory beyond the fixed I/O chunk buffers.

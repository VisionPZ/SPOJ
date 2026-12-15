# RPAR - Raining parabolas (SPOJ)

<https://www.spoj.com/problems/RPAR/>

## Problem

N blocks (N up to 100000) start at height 0. Heights are kept modulo 10007. Each of M queries is one of:

| query | meaning |
|---|---|
| `0 x0 x1 a b c` | add `a*i^2 + b*i + c` to every block i in `[x0, x1]` |
| `1 x0 x1` | print the sum of heights in `[x0, x1]` modulo 10007 |

| item | bound |
|---|---|
| N | 1 to 100000 |
| M | 1 to 100000 |
| a, b, c | 0 to 10006 |

Sample:

```
10 2
0 0 9 1 0 0
1 0 3
```

Output:

```
14
```

## Idea

A lazy segment tree where every node stores the sum of its range and a pending quadratic `(a, b, c)` that still has to descend to its children. Prefix sums of `i` and `i*i` modulo 10007 let a full-cover update compute its total contribution in O(1), and lazy polynomials compose by adding their coefficients.

## Why It Works

1. On a node covering `[left, right]`, adding `a*i^2 + b*i + c` changes the stored sum by `a*sum(i^2) + b*sum(i) + c*count`, all modulo 10007, and the range sums of `i` and `i^2` come from precomputed prefixes.
2. Two pending polynomials on the same range add coefficient-wise, because `(a1*i^2 + b1*i + c1) + (a2*i^2 + b2*i + c2)` is again quadratic with summed coefficients.
3. Pushing a node's pending polynomial onto a child applies it over the child's whole range, so the child uses its own index sums and the arithmetic stays exact.
4. A query combines child sums modulo 10007; since heights are always reduced modulo 10007, the reported range sum is the required residue.

## Code

```cpp
    long long delta = (long long)a * sum_sq + (long long)b * sum_i + (long long)c * count;
    seg_sum[node] = (int)((seg_sum[node] + delta) % MOD);
```

```cpp
    if (ql <= left && right <= qr) {
        apply(node, left, right, a, b, c);
        return;
    }
```

```cpp
    lazy_a[node] = (lazy_a[node] + a) % MOD;
    lazy_b[node] = (lazy_b[node] + b) % MOD;
    lazy_c[node] = (lazy_c[node] + c) % MOD;
```

## Complexity

| phase | time | space |
|---|---|---|
| prefix tables | O(N) | O(N) |
| update | O(log N) | O(N) |
| query | O(log N) | O(N) |

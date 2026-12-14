# IITKWPCG - Help the old King (SPOJ)

<https://www.spoj.com/problems/IITKWPCG/>

## Problem

A country of `n` cities and `m` roads must stay connected after repairs. Each road costs a power of two, the repaired roads' costs are multiplied, and the minimum possible product is required. Output the number of divisors of that minimum product.

| item | bound |
|---|---|
| cases `T` | up to 5 |
| cities `n` | up to 100000 |
| roads `m` | up to 200000 |
| road cost `c` | 2 to 10^18, a power of two |

Sample input:

```
4
2 1
1 2 16
3 2
2 3 32
1 2 16
3 3
2 3 32
1 2 16
1 3 64
5 5
1 2 2
2 3 2
1 3 4
3 4 16
3 5 8
```

Output:

```
5
10
10
10
```

## Idea

Every cost is `2^e`, so a product of repaired costs is `2^S` with `S` the sum of the exponents `e`. Minimizing the product is minimizing `S`, which is a minimum spanning tree problem with edge weight `e = ctz(c)`. Kruskal sorts the roads by `e` and unites endpoints. The answer is `S + 1`, the number of divisors of `2^S`.

## Why It Works

1. For costs `2^e`, the product over a repaired set equals `2^(sum of e)`, so the smallest product is exactly the smallest exponent sum.
2. A connected repaired network contains a spanning tree, and every extra road multiplies the cost by at least 2, so an optimum is a spanning tree.
3. Kruskal returns a minimum spanning tree: the lightest edge crossing any cut is safe, and the disjoint set tracks the components exactly.
4. The divisors of `2^S` are `2^0` through `2^S`, exactly `S + 1` of them.

| term | meaning |
|---|---|
| `exponent` | position of the set bit in the power-of-two cost |
| `total` | exponent sum of the minimum spanning tree |

## Code

```cpp
            edges[index].exponent =
                __builtin_ctzll(static_cast<unsigned long long>(cost));
```

```cpp
        std::sort(edges.begin(), edges.end(),
                  [](const Edge &left, const Edge &right) {
                      return left.exponent < right.exponent;
                  });
```

```cpp
        for (const Edge &edge : edges) {
            if (components.unite(edge.from, edge.to)) {
                total += edge.exponent;
                ++used;
                if (used == cities - 1) {
                    break;
                }
            }
        }
        std::printf("%lld\n", total + 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| sorting the roads | O(m log m) | O(m) |
| Kruskal with disjoint set | O(m alpha(n)) | O(n) |
| one test case | O(m log m) | O(n + m) |

| measure | Big O |
|---|---|
| time | m log m per test case |
| space | O(n + m) |

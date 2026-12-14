# FAMWEALT - Family Wealth (SPOJ)

<https://www.spoj.com/problems/FAMWEALT/>

## Problem

A family is a binary tree numbered row-wise: root 1, children 2 and 3, and so on. Left children are male, right children are female, and the root is female. A male node passes half of its wealth to each child. A female node passes half of its wealth to both children together (a quarter each), but a male child doubles what it receives. Given that node x holds wealth W, find the wealth of node y, printed with six decimals.

| item | bound |
|---|---|
| cases t | up to 20 |
| x, y | 1 to 1000000 |
| W | 1 to 1000 |

Sample:

```
2
11 3 1
4 6 4
```

Output:

```
4.000000
2.000000
```

## Idea

Every edge scales wealth by a power of two, so track only the exponent. A male parent (even index) halves: factor 2^-1. A female parent (odd index) gives a quarter, and a male child (even index) doubles it back to a half: factor 2^-1 unless both parent and child are odd, where the factor is 2^-2. Let k(v) be the sum of those exponents along the path from the root to v, so wealth(v) = wealth(root) * 2^-k(v). From node x: wealth(root) = W * 2^k(x), hence the answer is W * 2^(k(x)-k(y)).

## Why It Works

1. A male node with wealth v hands v/2 to each child, an exact factor of 2^-1 per edge.
2. A female node hands v/4 to each child; the male child converts it to 2 * (v/4) = v/2, so only a female-to-female edge costs 2^-2.
3. Multiplying the edge factors along a path gives 2^-k(v), and walking to the root then down to y composes to W * 2^(k(x)-k(y)).
4. The result is a dyadic rational with at most 36 halvings and W below 2^10, so it is exact in a double and the six decimals are correctly rounded.

## Code

```cpp
    if (parent % 2 == 1 && node % 2 == 1) {
      exponent += 2;
    } else {
      exponent += 1;
    }
```

```cpp
    double value = static_cast<double>(wealth);
    if (shift >= 0) {
      value *= static_cast<double>(1LL << shift);
    } else {
      value /= static_cast<double>(1LL << (-shift));
    }
    std::printf("%.6f\n", value);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log x + log y) | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic in the node indices |
| space | O(1) |

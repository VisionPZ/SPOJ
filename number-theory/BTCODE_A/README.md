# BTCODE_A - A (SPOJ)

<https://www.spoj.com/problems/BTCODE_A/>

## Problem

Given two points (xs, ys) and (xd, yd) in the plane, decide whether the second is reachable from the first by zero or more of these moves:

| move | result |
|---|---|
| swap | (y, x) |
| negate | (x, -y) |
| add | (x + y, y) |
| double | (2x, y) |

| item | bound |
|---|---|
| cases T | up to 25 |
| coordinates | -10^10 to 10^10 |
| intermediate coordinates | unbounded |

Sample:

```
1
1 1 2 2
```

Output:

```
YES
```

## Idea

Let g = gcd(|x|, |y|). Swap, negate and add preserve g exactly, while double turns g into either g or 2g, so g can only grow by powers of two. The first three moves are the generators of GL2(Z), which acts transitively on points with a fixed gcd. Hence (xd, yd) is reachable exactly when gcd(xd, yd) = gcd(xs, ys) * 2^k for some k >= 0, with (0, 0) reachable only from itself.

## Why It Works

1. The moves swap, negate and add generate every 2x2 unimodular integer matrix, so any point can be carried to (g, 0) where g is its gcd.
2. The swap move applied around a double of x also doubles y, so from (g, 0) we reach (g * 2^k, 0) for any k.
3. From (g * 2^k, 0) the unimodular moves reach every point whose gcd is g * 2^k.
4. No move lowers the gcd and add keeps it fixed, so a target whose gcd is not g * 2^k is impossible.
5. (0, 0) maps to itself under every move, and a nonzero point never maps to (0, 0) because each move is invertible over the rationals.

| term | meaning |
|---|---|
| `sourceGcd` | gcd of the source coordinates |
| `targetGcd` | gcd of the target coordinates |
| `ratio` | targetGcd / sourceGcd |

## Code

```cpp
  while (b != 0) {
    long long remainder = a % b;
    a = b;
    b = remainder;
  }
  return a;
```

```cpp
      long long ratio = targetGcd / sourceGcd;
      reachable = (ratio & (ratio - 1)) == 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log M) | O(1) |

| measure | Big O |
|---|---|
| time | O(T log M), M = largest coordinate |
| space | O(1) |

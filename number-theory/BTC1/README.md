# BTC1 — Tiny Bitcoin Key (SPOJ)

<https://www.spoj.com/problems/BTC1/>

## Problem

On the curve `y^2 = x^3 + 7 (mod p)` with `p = 2147482663` and generator `G = (1, 1134517394)` of order `N = 2147530387`, print the compressed public key `k*G` for each private key k given as 8 hexadecimal digits.

A compressed key is `02` or `03` (depending on the parity of y) followed by x as 8 hexadecimal digits.

| item | bound |
|---|---|
| keys T | 1 to 2000 |
| scalar k | 1 to N-1 |
| field | 64-bit numbers, prime modulus |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5
00000001
00000002
00000003
5ead085c
8000b692
```

Output:

```
0200000001
0243fffdf3
021e5afa66
020f6d5199
0300000001
```

## Idea

Affine point addition on the curve, then scalar multiplication by double-and-add over the 32 bits of k. The modular inverse is a Fermat power `d^(p-2)`, and products are taken in 128 bits so a 64-bit field element squared never overflows.

## Why It Works

1. The chord-and-tangent formulas with `lambda = (y2-y1)/(x2-x1)` or `3x^2/(2y)` are exactly the group law on the curve.
2. Opposite y coordinates sum to the point at infinity, handled as the first case.
3. Double-and-add computes k*G because every scalar is a sum of its binary powers and the group operation is associative.
4. The prefix is the parity of y and x fits 32 bits because `p < 2^32`, so 8 hexadecimal digits always suffice.

| term | meaning |
|---|---|
| `Point` | affine (x, y) or the point at infinity |
| `multiplyMod` | 128-bit product reduced modulo p |
| `inverseMod` | Fermat inverse `d^(p-2)` |
| `multiplyPoint` | double-and-add scalar multiplication |

## Code

**Point addition.** The formulas branch on equal x coordinates, which covers inverses and doubling.

```cpp
static Point addPoints(const Point &first, const Point &second) {
  if (first.atInfinity) return second;
  if (second.atInfinity) return first;
  Whole numerator;
  Whole denominator;
  if (first.x == second.x) {
    if (addMod(first.y, second.y) == 0) return {0, 0, true};
    numerator = multiplyMod(3, multiplyMod(first.x, first.x));
    denominator = multiplyMod(2, first.y);
  } else {
    numerator = subtractMod(second.y, first.y);
    denominator = subtractMod(second.x, first.x);
  }
  const Whole lambda = multiplyMod(numerator, inverseMod(denominator));
  const Whole x = subtractMod(subtractMod(multiplyMod(lambda, lambda), first.x), second.x);
  const Whole y = subtractMod(multiplyMod(lambda, subtractMod(first.x, x)), first.y);
  return {x, y, false};
}
```

**Scalar multiplication.** Each bit doubles the base and adds it to the result.

```cpp
static Point multiplyPoint(Point base, Whole scalar) {
  Point result{0, 0, true};
  while (scalar) {
    if (scalar & 1) result = addPoints(result, base);
    base = addPoints(base, base);
    scalar >>= 1;
  }
  return result;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one point addition | O(log p) for the inverse | O(1) |
| one key | O(log k log p) | O(1) |
| all keys | O(T log k log p) | O(1) |

| measure | Big O |
|---|---|
| time | O(T log N log p) |
| space | O(1) |

At 2000 keys this is roughly a hundred thousand point additions.

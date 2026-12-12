# PARKET1 - Parquet (SPOJ)

<https://www.spoj.com/problems/PARKET1/>

## Problem

A room of L by W square decimeters has a red border of one block and a brown interior. Given the red count R and the brown count B, recover the dimensions, greater side first.

| item | bound |
|---|---|
| R | 8 to 5000 |
| B | 1 to 2000000 |

Sample:

```
8 1
```

Output:

```
3 3
```

## Idea

The border has `R = 2L + 2W - 4` blocks and the interior has `B = (L - 2)(W - 2)`, so `L + W = (R + 4) / 2` and `L * W = R + B`. Solve the quadratic with an integer square root.

## Why It Works

1. Counting the perimeter cells of an L by W grid once gives `2L + 2W - 4`.
2. The interior is the `(L - 2)` by `(W - 2)` grid, and the two regions partition the room, so `L * W = R + B`.
3. With sum S and product P known, L and W are the roots of `x^2 - Sx + P`, whose discriminant is `S^2 - 4P`.
4. The integer loop finds `floor(sqrt(discriminant))` exactly, with no floating-point rounding, and the test data guarantees the discriminant is a perfect square.

| term | meaning |
|---|---|
| `sum` | L + W |
| `product` | L * W |
| `discriminant` | `sum^2 - 4 * product` |
| `root` | integer square root of the discriminant |

## Code

Sum, product and discriminant:

```cpp
  long long sum = (red + 4) / 2;
  long long product = red + brown;
  long long discriminant = sum * sum - 4 * product;
```

Integer square root and the two roots:

```cpp
  long long root = 0;
  while ((root + 1) * (root + 1) <= discriminant) root++;
  long long longSide = (sum + root) / 2;
  long long shortSide = (sum - root) / 2;
  std::printf("%lld %lld\n", longSide, shortSide);
```

## Complexity

| phase | time | space |
|---|---|---|
| square root | O(sqrt(R)) | O(1) |

| measure | Big O |
|---|---|
| time | O(sqrt(R + B)) |
| space | O(1) |

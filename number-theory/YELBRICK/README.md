# YELBRICK - Yellow Brick Road (SPOJ)

<https://www.spoj.com/problems/YELBRICK/>

## Problem

Each supplier provides one stone with dimensions Ai x Bi x Ci (1..1000). All stones must be cut into identical cubes with an integer side, and the number of cubes must be minimal. For each test case (N suppliers, terminated by a line with 0), print that minimum.

| item | bound |
|---|---|
| N per case | 2 to 1000 |
| each dimension | 1 to 1000 |
| test cases | until a line with 0 |

Sample:

```
2
1 2 3
4 5 6
2
4 4 4
2 2 2
0
```

Output:

```
126
9
```

## Idea

Every cube side must divide every dimension of every stone, so the largest usable side is the gcd of all 3N dimensions. That side minimizes the cube count, and the count is the total volume divided by side cubed.

## Why It Works

1. A cube of side s tiles a stone only when s divides each of its three dimensions, so s must divide all 3N numbers.
2. The gcd is the largest such s, and any divisor of the gcd also works, so the gcd gives the fewest cubes.
3. The total volume is fixed, so the number of cubes is exactly `volume / s^3`.
4. Volumes reach 1000 * 1000 * 1000 * 1000 = 10^12, so the sum needs 64 bits.

| term | meaning |
|---|---|
| `side` | gcd of all dimensions |
| `volume` | sum of Ai * Bi * Ci |

## Code

```cpp
      side = std::gcd(side, std::gcd(width, std::gcd(height, depth)));
```

```cpp
      volume += static_cast<long long>(width) * height * depth;
```

```cpp
    long long cube = static_cast<long long>(side) * side * side;
    std::printf("%lld\n", volume / cube);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log 1000) | O(1) |
| all cases | O(total suppliers) | O(1) |

# LCPC12E - Johnnys Empire (SPOJ)

<https://www.spoj.com/problems/LCPC12E/>

## Problem

Two kingdoms: a brother's circular kingdom of radius R centered at `(x1, y1)`, and Johnny's square kingdom of side L centered at `(x2, y2)`. Johnny extends his square into the circle that passes through its four corners. When the two circles cross, the wall between the kingdoms is the common chord of the circles. Otherwise there is no war.

Input contract: the first line holds T. Each of the next T lines holds six numbers `x1 y1 x2 y2 R L`. Output contract: one line per case, `k. S`, where k is the case number and S is the wall length with exactly three decimals, or `No problem`.

| item | bound |
|---|---|
| coordinates, R, L | absolute value below 10^9 |
| T | not bounded in the statement |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample:

```
3
0.0 0.0 10.0 0 3 3
0.0 0.0 4.121 0 3 3
-1 3 1 -1 2 7.071
```

Output:

```
1. No problem
2. 2.971
3. 3.994
```

## Idea

A square's corner is half a diagonal from its center, so the extended circle has radius `L / sqrt(2)` around the square's center. Picture two coins on a table: they cross exactly when the distance between their centers is less than the sum of the radii and more than their difference.

The wall is the part of the center line's perpendicular that lies inside both coins, the common chord. Half of it is a leg of a right triangle whose hypotenuse is a radius, so the length follows from the center distance.

The program reads the six numbers per case, computes the center distance and the two radii, prints `No problem` when the circles miss each other, and prints the chord length otherwise.

## Why It Works

1. The extended circle is the circumscribed circle of the square: its radius is `L / sqrt(2)`.
2. Two circles meet in two points exactly when `|R - r| < d < R + r`, with `d` the center distance. At the boundary they touch in one point.
3. For the common chord, `chord^2 = ((R + r)^2 - d^2) * (d^2 - (R - r)^2) / d^2`. Each squared difference factors into a product, so the code never subtracts two nearly equal large numbers.
4. The wall is that chord, so its length is the square root of the product divided by `d`.

| term | meaning |
|---|---|
| `R` | brother's radius |
| `r` | Johnny's radius, `L / sqrt(2)` |
| `d` | distance between the two centers |
| `chord` | wall length |

Worked example, sample case 2: `R = 3`, `L = 3` gives `r = 2.121`, and the centers `(0, 0)` and `(4.121, 0)` give `d = 4.121`. Since `0.879 < 4.121 < 5.121`, the chord is `sqrt((5.121^2 - 4.121^2) * (4.121^2 - 0.879^2)) / 4.121`, which rounds to `2.971`.

## Code

The radii and the center distance, with long double for the large coordinate range:

```cpp
    long double offsetX = johnnyX - brotherX;
    long double offsetY = johnnyY - brotherY;
    long double centerDistance = std::sqrt(offsetX * offsetX + offsetY * offsetY);
    long double johnnyRadius = squareSide / std::sqrt(2.0L);
```

A miss, a touch, or one circle inside the other means no wall:

```cpp
    if (centerDistance >= radiusSum || centerDistance <= radiusGap) {
      std::printf("%d. No problem\n", caseIndex);
      continue;
    }
```

The chord from the factored form, so each factor stays accurate:

```cpp
    long double sumFactor = (radiusSum - centerDistance) * (radiusSum + centerDistance);
    long double gapFactor = (centerDistance - radiusGap) * (centerDistance + radiusGap);
    long double wallLength = std::sqrt(sumFactor * gapFactor) / centerDistance;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| all cases | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(T), a constant amount of arithmetic per case |
| space | O(1), six scalars per case |

Each case does a fixed number of square roots and products, so the total cost is linear in the number of cases. A solution that rebuilt or searched geometry per case would be slower for the same answer.

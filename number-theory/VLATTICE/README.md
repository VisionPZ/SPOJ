# VLATTICE - Visible Lattice Points (SPOJ)

<https://www.spoj.com/problems/VLATTICE/>

## Problem

A lattice cube spans the corners (0,0,0) to (N,N,N). Count the lattice points visible from (0,0,0), where a point is visible when no other lattice point lies on the segment joining it to the origin.

The input gives T cases, each with one integer N. The output gives one count per case.

| item | bound |
|---|---|
| cases T | up to 50 |
| N | 1 to 1000000 |
| time limit | 1.368 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample:

```
3
1
2
5
```

Output:

```
7
19
175
```

## Idea

Imagine pegs on every lattice corner and your eye at the origin corner: a peg is hidden exactly when another peg stands directly in front of it on the same line of sight.

A point (x,y,z) is hidden exactly when a common divisor g > 1 divides all three coordinates, because then (x/g, y/g, z/g) is a nearer lattice point on the segment. So the visible points are the points whose coordinates have greatest common divisor 1.

The count of those primitive points is done with Möbius inversion: one sieve builds the Möbius function, prefix sums answer any range of it in constant time, and each query walks the distinct values of N/d in O(sqrt N) steps.

## Why It Works

1. A point P is hidden exactly when some g > 1 divides x, y and z, since then P/g is a nearer lattice point on the segment.
2. So the visible points are exactly the points with gcd(x, y, z) = 1.
3. Split them by zero coordinates: 3 axis points, 3·(2·Phi(N) − 1) face points with Phi(N) = phi(1) + ... + phi(N), and C(N) interior points with all coordinates positive.
4. The total is 6·Phi(N) + C(N).
5. Inclusion-exclusion gives C(N) = sum of mu(d)·floor(N/d)³ and Phi(N) = sum of mu(d)·floor(N/d)·(floor(N/d)+1)/2 over d.
6. Merging both sums gives answer = sum of mu(d)·(3m(m+1) + m³) with m = floor(N/d).
7. Equal quotients m fill a contiguous range of d, so a prefix sum of mu collapses each range in one step.

| term | meaning |
|---|---|
| `mobius` | Möbius function mu(d) |
| `prefixMobius` | running sum of mu, one range in O(1) |
| `quotient` | m = floor(N / left) |
| `muSum` | sum of mu over one range of d |

Worked example, one case per N:

| N | axes | faces | interior | total |
|---|---|---|---|---|
| 1 | 3 | 3 | 1 | 7 |
| 2 | 3 | 9 | 7 | 19 |
| 5 | 3 | 57 | 115 | 175 |

For N = 2 the interior count is 2³ − 1³ = 7, the faces add 9, and the axes add 3.

## Code

Linear sieve that fills `mobius` and `composite` up to the largest N:

```cpp
        for (int prime : primes) {
            long long multiple = 1LL * prime * value;
            if (multiple > limit) {
                break;
            }
            composite[multiple] = 1;
            if (value % prime == 0) {
                mobius[multiple] = 0;
                break;
            }
            mobius[multiple] = -mobius[value];
        }
```

Prefix sums turn a range of mu into one subtraction:

```cpp
    for (int value = 1; value <= limit; ++value) {
        prefixMobius[value] = prefixMobius[value - 1] + mobius[value];
    }
```

One query walks the distinct quotients, each range in constant time:

```cpp
        for (long long left = 1; left <= n;) {
            long long quotient = n / left;
            long long right = n / quotient;
            long long muSum = prefixMobius[right] - prefixMobius[left - 1];
            long long cube = quotient * quotient * quotient;
            answer += muSum * (3 * quotient * (quotient + 1) + cube);
            left = right + 1;
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(maxN) | O(maxN) |
| prefix sums | O(maxN) | O(maxN) |
| one query | O(sqrt N) | O(1) |

| measure | Big O |
|---|---|
| time | O(maxN + T·sqrt N) |
| space | O(maxN) |

The naive count visits every point of the cube, which is O(N³) per case. The sieve pays O(N) once and each query then costs about 2·sqrt(N) ranges.

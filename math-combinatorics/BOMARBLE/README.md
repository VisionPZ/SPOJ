# BOMARBLE - Marbles in Pentagons (SPOJ)

<https://www.spoj.com/problems/BOMARBLE/>

## Problem

Pentagons are drawn inside pentagons, marbles placed at segment midpoints and intersections. One pentagon needs 5 marbles, two need 12, three need 22. For each N up to 1000 print the marbles needed, ending at 0.

| item | bound |
|---|---|
| N | 1 to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
2
3
0
```

Output:

```
5
12
22
```

## Idea

The counts 5, 12, 22 have constant second difference 3, so they form the quadratic with leading coefficient 3/2: `(3N + 2)(N + 1)/2`.

## Why It Works

1. Each new pentagon adds a ring of segments, and the number of segments in a ring grows linearly, so the totals are quadratic in N.
2. A quadratic is determined by three values, and the statement gives exactly three.
3. Solving for the coefficients gives `(3N^2 + 5N + 2)/2`, which is the product above.

| term | meaning |
|---|---|
| `pentagonCount` | N |
| `marbles` | the answer |

## Code

```cpp
    const long long marbles = (3LL * pentagonCount + 2) * (pentagonCount + 1) / 2;
    std::printf("%lld\n", marbles);
```

## Complexity

| phase | time | space |
|---|---|---|
| one value | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(input values) |
| space | O(1) |

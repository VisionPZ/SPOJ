# SNOOKER - Snooker (SPOJ)

<https://www.spoj.com/problems/SNOOKER/>

## Problem

A rectangular table of M by N integer units has pockets at its four corners. From every integer point on the boundary, except the corners, the ball can be hit at 45 degrees to the side in two directions. Count the (point, direction) pairs whose ball eventually drops into a pocket.

| item | bound |
|---|---|
| M, N | 2 to 100000 |
| test cases | at most 300 |
| terminator | M = N = 0 |

Sample:

```
2 2
2 4
3 5
0 0
```

Output:

```
0
4
24
```

## Idea

Unfold the reflections: the folded table becomes the plane tiled by copies of the rectangle, and the ball becomes a straight diagonal line. A pocket is reached exactly when that line passes through a corner (a*M, b*N) of the tiling. Along a diagonal line x - y = c or x + y = c such a lattice corner exists exactly when c is a multiple of g = gcd(M, N).

On a vertical side x is a multiple of g, so both diagonal directions reach a pocket iff y is a multiple of g: N/g + 1 points, minus the two corners, times 2 directions. The horizontal sides mirror this count, giving the closed form 4*(M/g + N/g - 2).

## Why It Works

1. Reflection across a side keeps speed and the 45-degree slope, so unfolding every bounce into a mirrored copy of the rectangle turns the whole trajectory into one straight line.
2. A corner of any unfolded copy folds back onto one of the four pockets, so the ball drops iff the line hits some lattice point (a*M, b*N).
3. A 45-degree line has constant x - y or x + y; the values a*M - b*N and a*M + b*N run over the multiples of gcd(M, N), hence the condition c = 0 (mod g).
4. Each vertical side contributes 2*(N/g - 1) ways and each horizontal side 2*(M/g - 1) ways, so the total is 4*(M/g + N/g - 2).
5. A square table has g = M = N and correctly yields 0, since every 45-degree path cycles forever.

## Code

```cpp
    int g = gcd(m, n);
    long long ways = 4LL * (m / g + n / g - 2);
    std::printf("%lld\n", ways);
```

```cpp
static int gcd(int a, int b) {
  while (b != 0) {
    int remainder = a % b;
    a = b;
    b = remainder;
  }
  return a;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log min(M, N)) | O(1) |
| all cases | O(T log min(M, N)) | O(1) |

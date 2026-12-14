# HONDA - Honda (SPOJ)

<https://www.spoj.com/problems/HONDA/>

## Problem

Honda walks from his house (Hx, Hy) to Kagawa's house (Kx, Ky). On the way he must buy chips at a shop on the x-axis and juice at a shop on the y-axis; each shop is a point that may sit at any real coordinate of its axis. Find the shortest total distance.

| item | bound |
|---|---|
| cases T | below 10000 |
| Hx, Hy, Kx, Ky | 1 to 9999 |

Sample:

```
5
1 1 2 2
2 1 1 2
1 1 1 3
4 5 10 12
1345 123 123 2
```

Output:

```
Case 1: 4.242641
Case 2: 4.242641
Case 3: 4.472136
Case 4: 22.022716
Case 5: 1473.312255
```

## Idea

A route is `H -> A -> B -> K` with `A = (a, 0)` and `B = (0, b)`. Reflect `K` over the y-axis and then over the x-axis: both reflections preserve distances to the axis they mirror, so `|AB| + |BK|` becomes `|AB| + |BK'|` and finally `|HA| + |AK''|` with `K'' = (-Kx, -Ky)`. The triangle inequality then gives `|HA| + |AK''| >= |HK''| = sqrt((Hx+Kx)^2 + (Hy+Ky)^2)`, and the bound is attained exactly when the crossing of `H -> K''` with the x-axis lies at `a >= 0`, i.e. when `Hx*Ky >= Hy*Kx`.

Visiting the shops in the opposite order (juice first) unfolds to the same straight segment `H -> K''`, and it attains the bound exactly when `Hy*Kx >= Hx*Ky`. One of the two inequalities always holds, so every case reaches the bound and the answer is always `sqrt((Hx+Kx)^2 + (Hy+Ky)^2)`.

## Why It Works

1. Reflection keeps the distance from a point to the mirroring axis, so the length of any route equals the length of its unfolded polyline ending at `K'' = (-Kx, -Ky)`.
2. A polyline from `H` to `K''` is at least as long as the straight segment `HK''`, which is `sqrt((Hx+Kx)^2 + (Hy+Ky)^2)`.
3. Equality for the chips-then-juice order requires the x-axis crossing `a = (Hx*Ky - Hy*Kx)/(Hy+Ky)` to be non-negative, i.e. `Hx*Ky >= Hy*Kx`.
4. Equality for the juice-then-chips order requires the y-axis crossing `b = (Hy*Kx - Hx*Ky)/(Hx+Kx)` to be non-negative, i.e. `Hy*Kx >= Hx*Ky`.
5. For any four numbers one of the two products is at least the other, so one order always realizes the straight segment and the minimum equals `HK''`.

| term | meaning |
|---|---|
| `sx` | `Hx + Kx`, the horizontal span of the unfolded segment |
| `sy` | `Hy + Ky`, the vertical span of the unfolded segment |

## Code

```cpp
    double sx = static_cast<double>(hx + kx);
    double sy = static_cast<double>(hy + ky);
    std::printf("Case %d: %.6f\n", index, std::sqrt(sx * sx + sy * sy));
```

```cpp
    if (std::scanf("%lld %lld %lld %lld", &hx, &hy, &kx, &ky) != 4) return 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |

# RPLH - Melon Launcher (SPOJ)

<https://www.spoj.com/problems/RPLH/>

## Problem

A launcher fires a melon at speed `Sp` m/s from an angle between 0 and 45 degrees at a target `Ta` meters away, under gravity 9.806 m/s². For each of T cases print `Scenario #i: D`, where D is the required angle in degrees with 2 decimals, or -1 when the target is unreachable.

| item | bound |
|---|---|
| cases T | not bounded by the statement |
| target Ta | 1 to 9999 |
| speed Sp | 1 to 9999 |
| judge limit | 1 s |

Sample:

```
3
10 10
10 9
8 9
```

Output:

```
Scenario #1: 39.35
Scenario #2: -1
Scenario #3: 37.79
```

## Idea

The horizontal range of a projectile launched at angle θ is `Ta = Sp²·sin(2θ)/9.806`, so `sin(2θ) = Ta·9.806/Sp²`. When that ratio exceeds 1 the target is unreachable; otherwise `θ = asin(ratio)·180/π/2`, with π taken as `2·acos(0.0)`.

## Why It Works

1. The range equation `R = v²·sin(2θ)/g` is solved for `sin(2θ) = R·g/v²`.
2. `sin(2θ) ≤ 1`, so a ratio above 1 has no real angle and the answer is -1.
3. `asin` lies in [-π/2, π/2]; halving it gives [0, 45] degrees, exactly the launcher's rotation range.
4. The other root, `90° - asin(ratio)/2`, is above 45 degrees whenever the target is reachable, so it is never legal.

| term | meaning |
|---|---|
| `ratio` | `sin(2θ)` required by the target |
| `angle` | launch angle in degrees |

## Code

```cpp
    const double ratio = static_cast<double>(target) * gravity /
                         static_cast<double>(speed * speed);
```

```cpp
    if (ratio > 1.0) {
      std::printf("Scenario #%d: -1\n", index);
    } else {
      const double angle = std::asin(ratio) * 180.0 / pi / 2.0;
      std::printf("Scenario #%d: %.2f\n", index, angle);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |

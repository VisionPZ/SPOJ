# FTHEELF - Feanor The Elf (SPOJ)

<https://www.spoj.com/problems/FTHEELF/>

## Problem

An arrow is thrown from a tower of height H with initial speed V, under gravity g = 9.8 m/s². For every line `V H` (the last line `-1 -1` ends the input) print the maximum horizontal distance from the tower base at which the arrow hits the ground, with 6 decimals.

| item | bound |
|---|---|
| V | 0 to 1000 |
| H | 0 to 1000 |
| terminator | -1 -1 |

Sample:

```
1 0
10 0
100 0
1000 0
-1 -1
```

Output:

```
0.102041
10.204082
1020.408163
102040.816327
```

## Idea

Pick the launch angle that maximizes the range. With vertical speed Vy the arrow lands at t = (Vy + √(Vy² + 2gH))/g, and the horizontal distance is Vx·t with Vx² + Vy² = V². Maximizing over Vy gives the closed form R = (V/g)·√(V² + 2gH).

## Why It Works

1. The vertical position is y(t) = Vy·t − g·t²/2, so y = −H gives t = (Vy + √(Vy² + 2gH))/g.
2. The horizontal position at that time is x = Vx·t, with Vx = √(V² − Vy²).
3. All trajectories with speed V stay below the safety parabola y = V²/(2g) − g·x²/(2V²), and the tangent trajectory touches it.
4. Setting y = −H on that parabola gives x = (V/g)·√(V² + 2gH), so no launch angle reaches farther.

| term | meaning |
|---|---|
| `speed` | V |
| `height` | H |
| `gravity` | g = 9.8 |

## Code

```cpp
    double radius = (speed / gravity) *
                    std::sqrt((double)speed * speed + 2.0 * gravity * height);
```

```cpp
    std::printf("%.6f\n", radius);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |

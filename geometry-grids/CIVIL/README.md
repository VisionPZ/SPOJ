# CIVIL - Civil Engineering (SPOJ)

<https://www.spoj.com/problems/CIVIL/>

## Problem

A mountain is a symmetric parabolic hill of height h and width w, tangent to the flat ground at both base points. A horizontal tunnel is dug at height t. Each metre of road leading along the mountain surface to the tunnel mouths costs 1, and each metre of tunnel costs f times as much. Find the tunnel height t minimizing the total cost.

| item | bound |
|---|---|
| h, w, f | strictly positive floating point numbers |
| terminator | a line with three zeros, not processed |
| output | t with exactly three digits after the decimal point |

Sample:

```
1 2 1.5
9033.66 29752.4 1.56382
0 0 0
```

Output:

```
0.313
8852.956
```

## Idea

Measure the mouth by `s = sqrt(t/h)`. From the base at x = 0 to the peak at x = w/2 the mountain is `y = 4h x^2 / w^2`, so at height t the tunnel mouth sits at `x = (w/2) s`. One side of road is therefore the arc length `∫ sqrt(w²/4 + 4h²u²) du` from 0 to s, and the tunnel is `w (1-s)` long:

```
C(s) = 2 ∫₀ˢ sqrt(w²/4 + 4h²u²) du + f w (1 - s)
```

Differentiating gives `C'(s) = 2 sqrt(w²/4 + 4h²s²) - f w`. The root is

```
s² = (f² - 1) w² / (16 h²)   →   t = h s² = (f² - 1) w² / (16 h)
```

## Why It Works

1. The mountain side `y = 4h x²/w²` has zero slope at the base and height h at the peak, exactly the stated parabolic profile.
2. At height t the horizontal cut is `x = (w/2) sqrt(t/h)` on each side, so the tunnel length is `w (1-s)` and the two road pieces are the parabola arc lengths.
3. `C''(s) = 8h²s / sqrt(w²/4 + 4h²s²) > 0`, so C is convex and the unique stationary point is the global minimum on the legal range.
4. For f ≤ 1, `C'(0) = w(1-f) ≥ 0`, so the minimum is `s = 0`, i.e. `t = 0`; the formula is clamped to that.
5. The statement guarantees a tunnel cheaper than driving over the top, so for f > 1 the root satisfies `s < 1`, i.e. `t < h`.
6. The judge rounds exact ties upward (`0.3125 → 0.313`), while `printf` rounds ties to even, so a `1e-9` nudge restores the expected half-up behaviour.

| term | meaning |
|---|---|
| `s` | `sqrt(t/h)`, normalized tunnel height |
| `C(s)` | total cost for normalized height s |

## Code

```cpp
  while (std::scanf("%lf %lf %lf", &h, &w, &f) == 3) {
```

```cpp
    double height = (f * f - 1.0) * w * w / (16.0 * h);
```

```cpp
    if (height < 0.0) height = 0.0;
    if (height > h) height = h;
```

```cpp
    std::printf("%.3f\n", height + 1e-9);
```

## Complexity

| measure | Big O |
|---|---|
| time per test case | O(1) |
| total time | O(number of test cases) |
| space | O(1) |

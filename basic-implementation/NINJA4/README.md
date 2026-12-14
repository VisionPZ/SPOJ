# NINJA4 - Ninja 4 (SPOJ)

<https://www.spoj.com/problems/NINJA4/>

## Problem

A device starts at the origin `(0, 0)` and makes `N` turns. Turn `i` moves `i` units in a cycling direction: right, up, left, down, right, up, and so on. Given `N`, output the final position.

| item | bound |
|---|---|
| cases T | up to 100 |
| N | 1 to 10^9 |

Sample:

```
2
3
4
```

Output:

```
-2 2
-2 -2
```

## Idea

Group the turns in blocks of four. Block `k` (0-based) contains turns `4k+1` to `4k+4`:

- `4k+1` right, `4k+2` up, `4k+3` left, `4k+4` down.
- Horizontal part: `+(4k+1) - (4k+3) = -2`.
- Vertical part: `+(4k+2) - (4k+4) = -2`.

So every complete block moves the device by `(-2, -2)`. After `q = N / 4` blocks the position is `(-2q, -2q)`, and the remainder `r = N % 4` appends turns `4q+1` (right), `4q+2` (up), `4q+3` (left) as needed.

## Why It Works

1. Directions repeat with period 4, so turns in one block always pair right/left and up/down.
2. Inside block `k` the right and left moves cancel to `-2`, and the up and down moves cancel to `-2`, independent of `k`.
3. After `q` full blocks the device sits at `(-2q, -2q)`; the leftover `r` turns are exactly `4q+1` right, `4q+2` up, `4q+3` left.
4. Each turn is added once, so the closed form equals the step-by-step simulation (checked in `gen.py` against a brute force for `N` up to 2000).

| term | meaning |
|---|---|
| `blocks` | `N / 4`, number of complete four-turn blocks |
| `remainder` | `N % 4`, leftover turns |

## Code

```cpp
        long long blocks = turns / 4;
        int remainder = static_cast<int>(turns % 4);
        long long x = -2 * blocks;
        long long y = -2 * blocks;
```

```cpp
        if (remainder >= 1) {
            x += 4 * blocks + 1;
        }
        if (remainder >= 2) {
            y += 4 * blocks + 2;
        }
        if (remainder >= 3) {
            x -= 4 * blocks + 3;
        }
```

```cpp
        std::printf("%lld %lld\n", x, y);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) for T test cases |
| space | O(1) |

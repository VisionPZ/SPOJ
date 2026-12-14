# GOALFR - Goal for Raúl (SPOJ)

<https://www.spoj.com/problems/GOALFR/>

## Problem

The pitch is the rectangle x ∈ [-52.5, 52.5], y ∈ [-34, 34] and Real Madrid shoots into the right goal, whose posts are the points (52.5, -3.66) and (52.5, 3.66). For each test case the input gives the ball position and the goalkeeper position with an action radius r: the keeper can reach every point at distance at most r from his position. Print `Goal!` when some straight shot from the ball into the goal is never within reach of the keeper, otherwise `No goal...`.

| item | bound |
|---|---|
| N | number of cases, first line |
| coordinates | real numbers |
| radius | real number, can exceed the pitch |

Sample:

```
2

15.0 -20.0
42.5 2.0 5.0

20.0 11.0
34.0 6.0 5.0
```

Output:

```
Goal!
No goal...
```

## Idea

A shot is fixed by its goal point G on the segment between the posts. It is blocked when the segment from the ball B to G passes within distance r of the keeper K. The set of points G whose segment meets the keeper's disc is the intersection of a line with the cone of rays from B through the disc, raised beyond the disc, and that set is convex, so on the goal line it is a single interval. Therefore the whole goal is blocked exactly when both posts are blocked: if both endpoints belong to the interval, every goal point between them does too, and if one post is free, shooting at it scores.

## Why It Works

1. The blocked goal points are `{ G : segment BG touches the disc }` = `{ B + t(P - B) : P in disc, t >= 1 }` intersected with the goal line.
2. That set is convex: for `x1 = B + t1(P1 - B)` and `x2 = B + t2(P2 - B)` with `t1, t2 >= 1`, every convex combination is `B + t(P - B)` with `t >= 1` and `P` a convex combination of disc points.
3. A convex set meets a line in an interval, so it contains the goal segment exactly when it contains both posts.
4. For one segment the distance to K is `|KB|` when the projection falls before B, `|KG|` when it falls after G, and `|cross(G - B, K - B)| / |G - B|` in between; blocked means that squared distance is at most r².

| term | meaning |
|---|---|
| `B` | ball position |
| `K` | goalkeeper position |
| `r` | goalkeeper action radius |
| `G` | goal point between the posts |

## Code

```cpp
        long double t = (wx * dx + wy * dy) / len2;
        if (t <= 0.0L) {
            dist2 = wx * wx + wy * wy;
        } else if (t >= 1.0L) {
            long double vx = keeper.x - goal.x;
            long double vy = keeper.y - goal.y;
            dist2 = vx * vx + vy * vy;
        } else {
            long double c = dx * wy - dy * wx;
            dist2 = c * c / len2;
        }
```

```cpp
        bool blocked = reaches(ball, lower, keeper, radius) &&
                       reaches(ball, upper, keeper, radius);
        std::printf("%s\n", blocked ? "No goal..." : "Goal!");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| whole input | O(N) | O(1) |

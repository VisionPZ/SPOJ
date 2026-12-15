# JC15A - Cannon (SPOJ)

<https://www.spoj.com/problems/JC15A/>

## Problem

A cannon at position CP must hit a target at TP on a line. The cannon ball moves with speed CBS relative to the wind, and the wind blows with speed WS either left (WD = L) or right (WD = R). The ball can be fired either way, and its ground velocity is the wind velocity plus its velocity relative to the wind. Print the minimum time to hit the target with six decimals, or `Impossible`.

| item | bound |
|---|---|
| CP, TP | 0 to 100 |
| CBS, WS | 0 to 100 |
| WD | L or R |

Sample:

```
2 10 2 1 L
```

Output:

```
8.000000
```

## Idea

The fastest shot points the relative velocity at the target. For a target on the right the ground speed is `wind + CBS`; for a target on the left it is `CBS - wind`. Any other shot gives a smaller, or negative, speed toward the target, so the answer is the distance divided by that best speed, or `Impossible` when the best speed is not positive. CP == TP takes zero time.

## Why It Works

1. Ground velocity is the sum of the wind velocity and the relative velocity, and the relative velocity has magnitude CBS and can point either way.
2. For TP > CP only rightward motion helps: firing right gives `wind + CBS`, firing left gives `wind - CBS`, and the first is at least the second.
3. For TP < CP only leftward motion helps: firing left gives `CBS - wind`, firing right gives `-wind - CBS`, and the first is at least the second.
4. If the best speed toward the target is not positive, no shot ever reaches it, so the answer is `Impossible`.
5. Otherwise the ball covers the distance at constant speed, so the time is distance divided by speed and is printed with six decimals.

## Code

```cpp
    int speed = (dx > 0) ? wind + cbs : cbs - wind;
```

```cpp
    double t = static_cast<double>(dx > 0 ? dx : -dx) / speed;
    std::printf("%.6f\n", t);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

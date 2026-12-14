# HANDS - Clock Hands (SPOJ)

<https://www.spoj.com/problems/HANDS/>

## Problem

The minute and hour hands of a clock pass over each other at moments spread through the day. Given a start time and an end time as `hh:mm` on a 24-hour clock, count how many times the two hands overlap in the interval. An overlap exactly at the start time is not counted, an overlap exactly at the end time is. Times satisfy `00:00 <= start < end <= 23:59`.

Sample:

```
5
00:00
03:00

00:00
00:10

06:00
12:00

11:59
12:01

00:00
12:00
```

Output:

```
2
0
6
1
11
```

## Idea

In `t` minutes after midnight the minute hand is at `6t` degrees and the hour hand at `t/2` degrees. They overlap when the difference is a whole turn:

`6t - t/2 = 360k`, that is `11t/2 = 360k`, that is `t = 720k/11`.

So the overlaps are the rational minutes `720k/11` for `k = 0, 1, ..., 21`. A time `t` lies in `(start, end]` exactly when `11*start < 720k <= 11*end`, and the number of integers `k` with `720k <= X` is `floor(X/720)`. Therefore:

`answer = floor(11*end/720) - floor(11*start/720)`

Both times are first converted to minutes from midnight.

## Why It Works

1. The hands coincide once every `360 / (6 - 0.5) = 720/11` minutes, starting at `k = 0` at midnight, so every overlap time is `720k/11`.
2. The overlaps up to a moment `X` are exactly the `k` with `720k <= 11X`, which is `floor(11X/720)` of them.
3. Subtracting the count up to `start` removes all overlaps at or before the start, including one exactly at `start`, and keeps every overlap up to and including `end`.
4. Integer arithmetic on `11*time` is exact, so the rational overlap times never need rounding: `k = 11` at `12:00` is the only interior overlap landing on a whole minute, and the formula handles it exactly.

## Code

Reading one test case (`solution.cpp`):

```cpp
        int sh = 0;
        int sm = 0;
        int eh = 0;
        int em = 0;
        if (std::scanf("%d:%d", &sh, &sm) != 2) {
            return 0;
        }
        if (std::scanf("%d:%d", &eh, &em) != 2) {
            return 0;
        }
```

Converting to minutes and counting overlaps:

```cpp
        const int start = sh * 60 + sm;
        const int end = eh * 60 + em;
        std::printf("%d\n", (11 * end) / 720 - (11 * start) / 720);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(1) | O(1) |
| whole input | O(t) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of test cases |
| space | O(1) |

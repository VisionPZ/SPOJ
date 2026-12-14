# PRUBALL - Two glass balls (SPOJ)

<https://www.spoj.com/problems/PRUBALL/>

## Problem

Given B identical glass balls and an M-story building, find the minimum number of drops that guarantees locating the lowest breaking floor in the worst case. Input has P data sets, each with a problem number, B (1 to 50) and M (1 to 1000); output repeats the problem number followed by the optimal worst-case drop count.

Sample:

```
4
1 2 10
2 2 100
3 2 300
4 25 900
```

Output:

```
1 4
2 14
3 24
4 10
```

## Idea

Let `reachable[b][d]` be the largest number of floors that can be resolved with `b` balls and `d` drops. Dropping one ball from floor `reachable[b-1][d-1] + 1` either breaks it, leaving `b-1` balls and `d-1` drops for the floors below, or leaves it intact, leaving `b` balls and `d-1` drops for the floors above. Hence `reachable[b][d] = reachable[b][d-1] + reachable[b-1][d-1] + 1`. The answer for `M` floors is the smallest `d` with `reachable[B][d] >= M`.

## Why It Works

1. With `b` balls and `d` drops, the first drop at floor `f` must satisfy `f - 1 <= reachable[b-1][d-1]` and `M - f <= reachable[b][d-1]`, so at most `reachable[b-1][d-1] + reachable[b][d-1] + 1` floors are decidable.
2. That bound is attained by dropping exactly at `reachable[b-1][d-1] + 1`, which splits the remaining uncertainty into the two subranges covered by the induction hypothesis.
3. Base cases hold: `reachable[0][d] = 0` and `reachable[b][0] = 0`.
4. Values are capped at 1000, since every query asks for at most 1000 floors, which also keeps the table in `int` range.

| term | meaning |
|---|---|
| `b` | balls still available |
| `d` | drops already spent |
| `reachable[b][d]` | floors guaranteed decidable |

## Code

```cpp
      int value = reachable[balls][drops - 1] + reachable[balls - 1][drops - 1] + 1;
      reachable[balls][drops] = value > 1000 ? 1000 : value;
```

```cpp
    int drops = 1;
    while (reachable[balls][drops] < floors) drops++;
    std::printf("%d %d\n", number, drops);
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(50 * 1000) | O(50 * 1000) |
| one data set | O(drops) <= O(1000) | O(1) |
| whole input | O(50 * 1000 + P * 1000) | O(50 * 1000) |

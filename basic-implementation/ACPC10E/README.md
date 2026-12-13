# ACPC10E — Sometimes, a penalty is good! (SPOJ)

<https://www.spoj.com/problems/ACPC10E/>

## Problem

`G` groups of `T` teams play a round robin inside each group. The top `A` teams of every group, plus `D` teams that skip the groups stage, reach the knockout stage. If that total is not a power of two, the missing teams are added until it is. For each test case print

```
G*A/T+D=X+Y
```

with the input numbers plugged in literally, where `X` is the total number of games played and `Y` is the number of teams added. The input is a sequence of `G T A D` lines closed by `-1 -1 -1 -1`.

Constraints and limits for the task:

| item | bound |
|---|---|
| groups | `G > 0` |
| teams per group | `T ≥ 1` |
| advancing per group | `0 < A ≤ T` |
| direct entrants | `D ≥ 0` |
| every value | at most `2^16 = 65536` |
| judge limit | 2633 ms, 1536 MB, source limit 50000 B |

Sample input and output:

```
8 4 2 0
8 4 2 1
-1 -1 -1 -1
```

```
8*2/4+0=63+0
8*2/4+1=79+15
```

The first case has `8 * 4 * 3 / 2 = 48` group games and `16` knockout teams, so `48 + 15 = 63` games. The second has `17` knockout teams, so `15` are added to reach `32`, and `48 + 31 = 79` games.

## Idea

The games split into two independent parts. Inside one group of `T` teams every pair meets once, which is `T * (T - 1) / 2` games, so the groups stage plays `G` times that. The knockout stage receives `G * A + D` teams; if `P` is the smallest power of two not below that number, the stage is a single-elimination bracket over `P` teams, which always plays exactly `P - 1` games, and `Y = P - G * A - D` teams were added.

`P` is found by starting at `1` and doubling while it is below the knockout count, which is exact integer arithmetic with no logarithms or floating point.

The running total `X` can reach about `1.4 * 10^14` for `G = T = 2^16`, so both the group product and the knockout count are computed in 64-bit integers.

## Why It Works

1. Every unordered pair of teams in a group plays exactly one game, and there are `T * (T - 1) / 2` such pairs, times `G` groups.
2. The knockout count `n = G * A + D` is at least `1`, because `G > 0` and `A > 0`.
3. Doubling from `1` stops at the smallest power of two `P ≥ n`, so `Y = P - n ≥ 0` and `P - Y = n`.
4. A knockout bracket over `P` teams pairs teams round by round until one champion is left; each game removes exactly one team, so it plays `P - 1` games.
5. `X = G * T * (T - 1) / 2 + P - 1` combines both stages, and every product fits a signed 64-bit integer.
6. The printed prefix repeats `G`, `A`, `T`, `D` exactly as read, matching the required `G*A/T+D` layout.

## Code

**Stage rounding.** `main` builds the group total, the knockout entry count, and the next power of two.

```cpp
        long long group_games =
            static_cast<long long>(groups) * teams * (teams - 1) / 2;
        long long knockout_teams =
            static_cast<long long>(groups) * advancing + direct;
        long long stage = 1;
        while (stage < knockout_teams) {
            stage <<= 1;
        }
        long long added = stage - knockout_teams;
        long long games = group_games + stage - 1;
```

**Input and output.** The read loop stops on the `-1` dummy line and each result is printed with the literal input numbers.

```cpp
    while (std::scanf("%d %d %d %d", &groups, &teams, &advancing, &direct) == 4) {
        if (groups == -1 && teams == -1 && advancing == -1 && direct == -1) {
            break;
        }
```

```cpp
        std::printf("%d*%d/%d+%d=%lld+%lld\n", groups, advancing, teams, direct,
                    games, added);
```

## Complexity

| metric | cost |
|---|---|
| time | O(C + log n) |
| space | O(1) |

For `C` test cases the program reads four integers per case and doubles at most 33 times, with constant working space.

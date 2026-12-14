# C1TABOVI - Tabovi (SPOJ)

<https://www.spoj.com/problems/C1TABOVI/>

## Problem

N lines start with `P_i` tabs and must end with `K_i` tabs. One command selects any block of consecutive lines and adds one tab to every line of the block, or deletes one tab from every line; a line can never lose more tabs than it currently has. Find the minimum number of commands.

| item | bound |
|---|---|
| lines N | up to 1000 |
| tabs `P_i`, `K_i` | 0 to 80 |

Sample:

```
3
3 4 5
6 7 8
```

Output:

```
3
```

## Idea

Let `delta_i = K_i - P_i`. Split it into the tabs that must be added, `a_i = max(delta_i, 0)`, and the tabs that must be removed, `r_i = max(-delta_i, 0)`.

A command works on an interval in one direction only, so the two parts are counted independently. For a non-negative profile `a`, the minimum number of interval `+1` commands is

`a_1 + sum over i of max(0, a_i - a_i-1)`

because every rise of the profile must start that many new commands, and starting a command at every rise is feasible. The same formula applied to `r` gives the deletions, and the answer is the sum of the two counts.

## Why It Works

1. View `a` as a skyline of unit layers. A `+1` interval command fills one layer over one interval, and a layer that starts at position `i` needs its own command there, so at least `max(0, a_i - a_i-1)` commands start at `i` (with `a_0 = 0`).
2. Starting a command at each rise and ending it where the profile drops realizes `a` with exactly that many commands, so the bound is tight.
3. Additions and deletions never mix inside one command, so the total minimum is the sum of the two independent minima.
4. The schedule is legal: delete `r_i <= P_i` tabs first (the line keeps `min(P_i, K_i) >= 0`), then add `a_i` tabs to reach `K_i`.

## Code

```cpp
    int delta = target - current[index];
    int add = delta > 0 ? delta : 0;
    int remove = delta < 0 ? -delta : 0;
```

```cpp
    if (add > added) commands += add - added;
    if (remove > removed) commands += remove - removed;
```

## Complexity

| phase | time | space |
|---|---|---|
| read P and K, count commands | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the number of lines |
| space | O(N) for the starting tab counts |

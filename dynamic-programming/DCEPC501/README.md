# DCEPC501 - Save the Toys (SPOJ)

<https://www.spoj.com/problems/DCEPC501/>

## Problem

Toys in a closet have prices. Leonard, moving from the first toy, takes 1, 2 or 3 toys; Sheldon then takes the same number (or all remaining if fewer). This repeats until none are left. Maximize Leonard's total.

| item | bound |
|---|---|
| cases T | up to 10 |
| toys N | up to 100000 |
| price | up to 1000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
4
5 4 3 2
6
10 8 7 11 15 20
```

Output:

```
12
53
```

## Idea

Work backwards: `best[i]` is the best Leonard can still get from position i. He takes x toys, gets their sum, and play resumes at `i + 2x` (his turn again after Sheldon's equal share).

## Why It Works

1. Moves always consume `2x` toys, so the state is just the position.
2. Leonard's choice among 1, 2, 3 is a maximum over three independent continuations.
3. Filling positions from the end uses only already-computed states.
4. `best[0]` is the value of the whole game.

| term | meaning |
|---|---|
| `prefix` | price prefix sums |
| `best[i]` | optimal total from position i |

## Code

```cpp
      for (int take = 1; take <= 3 && index + take <= toyCount; take++) {
        const long long mine = prefix[index + take] - prefix[index];
        const int next = index + 2 * take;
        value = std::max(value, mine + (next <= toyCount ? best[next] : 0));
      }
      best[index] = value;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N) per case |
| space | O(N) |

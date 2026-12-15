# TAP2015C - CompuTenis (SPOJ)

<https://www.spoj.com/problems/TAP2015C/>

## Problem

A match is won by the first player to win S sets. A set is won by the first player reaching at least J games with a lead of at least D games. Given the record of N games ('A' or 'B') of a complete match, print the sets won by each player. Test cases come until EOF.

| item | bound |
|---|---|
| N | 1 to 100000 |
| S | 1 to 10 |
| J | 1 to 100 |
| D | 1 to J |

Sample:

```
10 5 2 1
AAAAAAAAAA
21 3 3 2
AABABBBABBBABABABBABB
```

Output:

```
5 0
1 3
```

## Idea

Replay the record game by game, keeping the games won by each player inside the current set and the sets won by each player. After each game, if a player has at least J games and leads by at least D, that player takes the set, both game counters reset, and the set counter increases. The replay stops as soon as a player reaches S sets.

## Why It Works

1. The statement's set rule is exactly the predicate `games >= J and games - opponent >= D`, evaluated after every game, and only the player with the positive lead can satisfy the lead part.
2. A set is awarded at the first game where the predicate holds, which matches "as many games as is required"; resetting both counters starts the next set from 0-0.
3. The match ends at the first moment a set counter equals S, which matches "won by the player who first wins S sets".
4. The record is guaranteed to describe a complete match, so at the end one counter equals S and the pair is the requested result.

| term | meaning |
|---|---|
| `aGames`, `bGames` | games won in the current set |
| `aSets`, `bSets` | sets won so far |
| `record` | the N-game string |

## Code

```cpp
    for (int i = 0; i < n; i++) {
      if (record[i] == 'A') {
        aGames++;
      } else {
        bGames++;
      }
```

```cpp
      if (aGames >= j && aGames - bGames >= d) {
        aSets++;
        aGames = 0;
        bGames = 0;
      } else if (bGames >= j && bGames - aGames >= d) {
        bSets++;
        aGames = 0;
        bGames = 0;
      }
```

```cpp
      if (aSets == s || bSets == s) {
        break;
      }
    }
    std::printf("%d %d\n", aSets, bSets);
```

## Complexity

| phase | time | space |
|---|---|---|
| one game | O(1) | O(1) |
| one test case | O(N) | O(N) for the record |
| whole input | O(sum of N) | O(max N) |

| measure | Big O |
|---|---|
| time | O(total games) |
| space | O(max N) |

# DIEHARD - Die Hard (SPOJ)

<https://www.spoj.com/problems/DIEHARD/>

## Problem

Start with health H and armor A. Each unit of time you must move to a place
different from the current one: air gives +3 health and +2 armor, water gives
-5 health and -10 armor, fire gives -20 health and +5 armor. Health or armor
at or below zero means death. Find the maximum time you can survive.

| item | bound |
|---|---|
| test cases | 1 to 10 |
| health H | 1 to 1000 |
| armor A | 1 to 1000 |

Sample:

```
3
2 10
4 4
20 8
```

Output:

```
1
1
5
```

## Idea

The future depends only on `(health, armor, last place)`, so a memoized search
over that state tries all three places except the last one and keeps the best
continuation. States are cached in a hash map keyed by a bit-packed triple.

## Why It Works

1. Two states with the same health, armor and last place have exactly the same
   possible futures, so one memo value serves all paths reaching it.
2. Every move either lowers health by at least 5 or is an air move, and two
   consecutive moves change health by at most -2 and armor by at most +7, so
   no cycle can continue forever and the recursion terminates.
3. A move is only taken when it leaves both health and armor strictly
   positive, which is exactly the survival rule.
4. The first move has no restriction, modelled by `last = -1`.

| term | meaning |
|---|---|
| `last` | place of the previous move, -1 at the start |
| `memo` | best remaining time for a packed state |

## Code

```cpp
    int best = 0;
    for (int place = 0; place < 3; ++place) {
        if (place == last) {
            continue;
        }
```

```cpp
        if (next_health > 0 && next_armor > 0) {
            best = std::max(best, 1 + survival(next_health, next_armor, place));
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(states) | O(states) |

| measure | Big O |
|---|---|
| time | number of reachable (health, armor, last) states |
| space | one memo entry per reachable state |

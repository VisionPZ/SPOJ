# OFFSIDE - Offside (SPOJ)

<https://www.spoj.com/problems/OFFSIDE/>

## Problem

For each play, given the distances of A attacking and D defending players to
the goal line, decide whether any attacker is offside. An attacker is offside
when he is nearer to the goal line than the second-last opponent; he is onside
when level with the second-last opponent or level with the last two.
Input ends with `0 0`.

| item | bound |
|---|---|
| attackers A | 2 to 11 |
| defenders D | 2 to 11 |
| distances | 1 to 10000 |

Sample:

```
2 3
500 700
700 500 500
2 2
200 400
200 1000
3 4
530 510 490
480 470 50 310
0 0
```

Output:

```
N
Y
N
```

## Idea

Only the nearest attacker and the two smallest defender distances matter.
Track the minimum attacker distance and the two smallest defender distances in
one pass each, then answer `Y` exactly when `nearest_attacker < second_last`.

## Why It Works

1. The offside line is the second-last opponent, i.e. the second smallest
   defender distance.
2. An attacker is offside when strictly nearer to the goal than that line;
   equality means level, which is onside.
3. When the two smallest defender distances are equal, the second smallest
   equals the smallest, so an attacker level with the last two is not flagged.
4. Every other attacker is farther than the nearest one, so checking the
   nearest attacker is enough.

| term | meaning |
|---|---|
| `nearest_attacker` | smallest attacking distance |
| `second_last` | second smallest defending distance |

## Code

```cpp
        int last = 1000001;
        int second_last = 1000001;
        for (int i = 0; i < defenders; ++i) {
            int distance;
            if (scanf("%d", &distance) != 1) {
                return 0;
            }
            if (distance < last) {
                second_last = last;
                last = distance;
            } else if (distance < second_last) {
                second_last = distance;
            }
        }
```

```cpp
        printf("%s\n", nearest_attacker < second_last ? "Y" : "N");
```

## Complexity

| phase | time | space |
|---|---|---|
| one play | O(A + D) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the players of each case |
| space | constant |

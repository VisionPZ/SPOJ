# DOTAA — DOTA (SPOJ)

<https://www.spoj.com/problems/DOTAA/>

## Problem

n heroes with healths H_i cross m towers, and each tower deals D damage once to one hero. A hero dies when his health is at most 0. Decide whether all heroes can arrive alive.

| item | bound |
|---|---|
| cases t | up to 500 |
| heroes n | up to 500 |
| D, H | 1 to 20000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
6 3 400
500
500
500
500
500
500
6 5 400
800
800
801
200
200
200
6 3 400
401
401
400
200
400
200
```

Output:

```
YES
NO
NO
```

## Idea

A hero with health H survives k hits exactly when `H - k*D > 0`, so he can absorb `floor((H-1)/D)` towers. Sum this capacity over all heroes and compare with m.

## Why It Works

1. Damage never interacts between heroes, so each hit can be charged to any hero with spare capacity.
2. The capacity of a hero is exactly the number of hits that leave him above zero.
3. Hits can be distributed freely, so all heroes survive exactly when the total capacity is at least the number of towers.

| term | meaning |
|---|---|
| `capacity` | total absorbable hits |
| `(health - 1) / damage` | hits one hero can take |

## Code

```cpp
    for (int index = 0; index < heroCount; index++) {
      int health;
      if (std::scanf("%d", &health) != 1) return 0;
      capacity += (health - 1) / damage;
    }
    std::printf("%s\n", capacity >= towerCount ? "YES" : "NO");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | O(total heroes) |
| space | O(1) |

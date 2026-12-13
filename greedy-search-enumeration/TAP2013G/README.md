# TAP2013G - War (SPOJ)

<https://www.spoj.com/problems/TAP2013G/>

## Problem

Two empires each field S soldiers with combat skills. Quadradonia fights in a
fixed order and Nlogonia may arrange its army freely. In each battle the higher
skill wins, equal skills draw. Maximize the number of battles Nlogonia wins.

| item | bound |
|---|---|
| S | 1 to 100000 |
| skills | 1 to 1000000000 |

Sample:

```
3
2 1 1000000000
1 1 2
```

Output:

```
1
```

## Idea

Only the multiset of enemy skills matters, because Nlogonia chooses its own
order. Sort both armies ascending and sweep the smallest unused enemy: if the
smallest unused soldier beats it, take the win; otherwise that soldier cannot
beat anyone left, so spend it as a sacrifice.

## Why It Works

1. A soldier that fails to beat the smallest remaining enemy cannot beat any
   remaining enemy, so it can never contribute a win and may be discarded.
2. If the smallest unused soldier does beat the smallest enemy, pairing them is
   safe: any winning matching for that enemy can be swapped to this pair
   without lowering the total.
3. Induction over the sweep yields a matching with the maximum number of wins.
4. Sorting is enough because Nlogonia's arrangement is exactly a choice of a
   perfect matching between the two armies.

| term | meaning |
|---|---|
| `soldierCount` | S |
| `wins` | battles Nlogonia wins |
| `opponent` | smallest still-unbeaten Quadradonian |

## Code

```cpp
  std::sort(quadradonia.begin(), quadradonia.end());
  std::sort(nlogonia.begin(), nlogonia.end());
```

```cpp
  for (int index = 0; index < soldierCount; index++) {
    if (nlogonia[index] > quadradonia[opponent]) {
      wins++;
      opponent++;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sorting | O(S log S) | O(S) |
| sweep | O(S) | O(1) |
| total | O(S log S) | O(S) |

# KOIREP - Representatives (SPOJ)

<https://www.spoj.com/problems/KOIREP/>

## Problem

N classes each have M students with abilities up to 10^9 (N, M up to 1000). Pick exactly one representative per class so that the difference between the strongest and weakest chosen ability is minimal.

| item | bound |
|---|---|
| N | 1 to 1000 |
| M | 1 to 1000 |
| ability | 0 to 10^9 |

Sample:

```
3 4
12 16 67 43
7 17 68 48
14 15 77 54
```

Output:

```
2
```

## Idea

A selection is characterized by its smallest and largest chosen ability: every class must own an element inside that interval. Sort all N*M pairs `(ability, class)` and slide a window over the sorted order, keeping a per-class count. The window is a candidate as soon as all N classes are covered, and shrinking it from the left while coverage holds finds the smallest such interval.

## Why It Works

1. Any feasible selection of one student per class spans an interval that contains at least one element of every class.
2. Conversely, any interval containing an element of every class allows choosing one representative per class inside it, with difference no larger than the interval width.
3. The optimal difference therefore equals the minimum width of a sorted-order window that covers all classes.
4. For each right end, the covering window with the largest left end gives the smallest width, which is exactly what the shrink loop produces.

| term | meaning |
|---|---|
| `covered` | number of classes present in the current window |
| `counts` | occurrences of each class in the window |

## Code

```cpp
    std::sort(abilities.begin(), abilities.end());
```

```cpp
      while (covered == classCount) {
        long long difference =
            static_cast<long long>(abilities[right].first) - abilities[left].first;
        if (best < 0 || difference < best) best = difference;
        int leftClass = abilities[left].second;
        counts[leftClass]--;
        if (counts[leftClass] == 0) covered--;
        left++;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| sort | O(N*M log(N*M)) | O(N*M) |
| sliding window | O(N*M) | O(N) |

| measure | Big O |
|---|---|
| time | O(N*M log(N*M)) |
| space | O(N*M) |

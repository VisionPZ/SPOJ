# SOLDIER - Help the soldier (SPOJ)

<https://www.spoj.com/problems/SOLDIER/>

## Problem

Igor must buy exactly one item of each of six equipment types (1 helmet, 2 vest, 3 trousers, 4 boots, 5 tunic, 6 firearm) without exceeding his budget `T`. The value of the purchase is the quality of its worst item, and he wants that value as large as possible.

The first line holds `N` and `T`; each of the next `N` lines holds a type, a price and a quality. Print the best achievable minimum quality, or 0 when no complete set fits.

| item | bound |
|---|---|
| items N | 6 < N < 101 |
| budget T | 0 < T < 1001 |
| price and quality | 0 < p[i], q[i] < T |

Sample input:

```
7 53
5 8 2
2 4 8
6 8 13
1 13 12
4 5 1
3 2 7
3 13 5
```

Sample output:

```
1
```

## Idea

Binary search the answer. For a candidate quality `Q`, keep the cheapest item of every type whose quality is at least `Q`, add the six prices, and accept `Q` when all six types exist and the sum fits the budget.

The answer must be one of the item qualities, so the search runs over the sorted distinct qualities. Feasibility only shrinks as `Q` grows, so the largest feasible `Q` is found in `O(log N)` feasibility checks of `O(N)` each.

## Why It Works

1. The value of a purchase is the minimum quality of its six items, so it equals the quality of one chosen item.
2. For a fixed bar `Q`, a purchase with minimum at least `Q` exists exactly when every type has an item with quality at least `Q`.
3. Among qualifying items, taking the cheapest of each type minimizes the total price, so the budget test at `Q` is exact.
4. If `Q` is feasible then every smaller bar is feasible with the same items, so feasible bars form a prefix.
5. Binary search returns the largest feasible bar, and 0 covers the case where none is feasible.

| term | meaning |
|---|---|
| `candidates` | sorted distinct positive qualities |
| `threshold` | bar tested by the current binary search step |
| `cheapest[type]` | lowest price of a qualifying item of that type |
| `total` | sum of the six cheapest prices |

## Code

Input is read with every `scanf` result checked; a truncated line ends the item loop instead of reading stale values.

```cpp
  for (int index = 0; index < itemCount; index++) {
    int type = 0;
    int price = 0;
    int quality = 0;
    if (std::scanf("%d %d %d", &type, &price, &quality) != 3) break;
    if (type < 1 || type > 6) continue;
    types.push_back(type);
    prices.push_back(price);
    qualities.push_back(quality);
  }
```

The search space is the sorted distinct positive qualities:

```cpp
  std::vector<int> candidates;
  for (int quality : qualities) {
    if (quality > 0) candidates.push_back(quality);
  }
  std::sort(candidates.begin(), candidates.end());
  candidates.erase(std::unique(candidates.begin(), candidates.end()), candidates.end());
```

Each binary search step prices the six types at the current bar:

```cpp
    long long cheapest[7];
    for (int type = 1; type <= 6; type++) cheapest[type] = LLONG_MAX;
    for (int index = 0; index < static_cast<int>(qualities.size()); index++) {
      if (qualities[index] < threshold) continue;
      int type = types[index];
      if (prices[index] < cheapest[type]) cheapest[type] = prices[index];
    }
    long long total = 0;
    bool complete = true;
    for (int type = 1; type <= 6; type++) {
      if (cheapest[type] == LLONG_MAX) {
        complete = false;
        break;
      }
      total += cheapest[type];
    }
    if (complete && total <= budget) {
      best = threshold;
      low = middle + 1;
    } else {
      high = middle - 1;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| read and filter items | O(N) | O(N) |
| sort distinct qualities | O(N log N) | O(N) |
| binary search | O(log N) checks of O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |

The input cap keeps this at a few thousand operations, far under the judge limit.

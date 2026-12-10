# FIRM — Goods (SPOJ)

<https://www.spoj.com/problems/FIRM/>

## Problem

There are `n` dealers, and each dealer owns one unique bundle of goods. The input gives, for every dealer, the dealer who currently owns the bundle that he wants. Only pair exchanges are allowed: two dealers swap all their goods. A dealer may take part in at most one exchange per day. The task is to find the minimum number of days and one valid schedule of exchanges.

Input: `n`, then `n` integers. The `i`-th integer is the current owner of the bundle required by dealer `i`.

Output: the minimum number of days `m`, then `m` lines. Each line starts with the number of exchanges that day, followed by pairs such as `3-5`.

| Quantity | Bound |
|---|---|
| Dealers | `n <= 5000` |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
7
2 1 3 5 6 7 4
```

Sample output:

```text
2
3 1-2 4-5 7-6
1 5-7
```

## Idea

The required owners form a permutation. A permutation that is already the identity needs zero days, a permutation made only of two-cycles needs one day, and every other permutation needs exactly two days.

A day is a set of disjoint swaps, so one day's action is an involution: applying it twice does nothing. Every permutation is the product of two involutions, so two days suffice. A cycle of length three or more cannot be fixed in one day, so two days are also necessary.

The construction is simple. For a cycle `a, b, c, d, ...`, day one swaps `a-b`, then pairs the remaining cycle entries from the two ends inward. Day two pairs the entries starting one position later, again from the ends inward.

## Why It Works

1. A cycle of length one is already correct.
2. A two-cycle is fixed by one swap, and all two-cycles are disjoint, so they share one day.
3. A cycle of length `L >= 3` needs at least `L - 1` swaps. One day cannot contain all of them, so at least two days are required.
4. The two constructions below multiply to the required cycle, and the swaps inside each day are disjoint.
5. Cycles are independent, so all cycles can run on the same two days.

| Symbol | Meaning |
|---|---|
| `requiredOwner[i]` | dealer who currently owns the bundle dealer `i` wants |
| `cycle` | one orbit of the permutation |
| `exchanges[day]` | disjoint swaps performed on that day |

For the sample, the permutation is one two-cycle `1 2` and one five-cycle `4 5 6 7 3`. Day one swaps `1-2`, `4-5`, and `6-7`. Day two swaps `5-7`. Dealer 1 gets bundle 2, dealer 2 gets bundle 1, dealer 4 gets bundle 5, dealer 5 gets bundle 6, dealer 6 gets bundle 7, dealer 7 gets bundle 4, and dealer 3 keeps bundle 3. The schedule uses two days, which is minimal because the five-cycle cannot finish in one day.

## Code

The cycle walk follows `requiredOwner` until it returns to the start.

```cpp
    for (int dealer = 0; dealer < dealerCount; ++dealer) {
        if (visited[dealer]) {
            continue;
        }
        std::vector<int> cycle;
        int current = dealer;
        while (!visited[current]) {
            visited[current] = true;
            cycle.push_back(current);
            current = requiredOwner[current];
        }
        if (static_cast<int>(cycle.size()) > maximumCycleLength) {
            maximumCycleLength = static_cast<int>(cycle.size());
        }
        if (cycle.size() > 1) {
            if (static_cast<int>(cycle.size()) == 2) {
                addExchange(0, cycle[0], cycle[1]);
            } else {
                buildFirstDay(cycle);
                buildSecondDay(cycle);
            }
        }
    }
```

The first day swaps the first two entries, then pairs the rest from the outside inward.

```cpp
void buildFirstDay(const std::vector<int> &cycle) {
    addExchange(0, cycle[0], cycle[1]);
    int left = 2;
    int right = static_cast<int>(cycle.size()) - 1;
    while (left < right) {
        addExchange(0, cycle[left], cycle[right]);
        ++left;
        --right;
    }
}
```

The second day starts one position later and uses the same inward pairing.

```cpp
void buildSecondDay(const std::vector<int> &cycle) {
    int left = 1;
    int right = static_cast<int>(cycle.size()) - 1;
    while (left < right) {
        addExchange(1, cycle[left], cycle[right]);
        ++left;
        --right;
    }
}
```

The day writer prints the count first and one `a-b` token per exchange.

```cpp
void writeDay(int day) {
    writeInteger(static_cast<int>(exchanges[day].size()));
    for (size_t index = 0; index < exchanges[day].size(); ++index) {
        writeByte(' ');
        writeInteger(exchanges[day][index].first + 1);
        writeByte('-');
        writeInteger(exchanges[day][index].second + 1);
    }
    writeByte('\n');
}
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Find all cycles | `O(n)` | `O(n)` |
| Build both days | `O(n)` | `O(n)` |
| Write the schedule | `O(n)` | `O(n)` |

Total time is `O(n)` and total space is `O(n)`. Trying day counts above two would add search, while the permutation always finishes in at most two days.

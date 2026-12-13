# BACKUP - Backup (SPOJ)

<https://www.spoj.com/problems/BACKUP/>

## Problem

Offices sit on one street, and you must pair 2k of them into k cable pairs so the sum of the pair distances is minimal. Each office belongs to at most one pair.

Input starts with the test count T. Each case gives n and k, then n sorted distinct positions. Output the minimal total cable length per case.

| item | bound |
|---|---|
| offices n | 2 to 100000 |
| cables k | 1 to n/2 |
| position s | 0 to 1000000000, sorted and distinct |

Sample input:

```
1
5 2
1
3
4
6
12
```

Sample output:

```
4
```

## Idea

In an optimal pairing every pair is two neighbouring offices, so the only choice is which gaps between neighbours to take: k gaps with no two consecutive.

Sorting is already done by the statement. Let `g[i] = s[i+1] - s[i]`. The task becomes: pick k gaps, no two adjacent, with minimal sum. A greedy that always takes the smallest gap fails, because taking it may block two slightly larger ones. The fix is a regret heap: take the smallest gap `x`, then reinsert `left + right - x` at its place, which represents undoing `x` and taking both neighbours instead.

The structure is a doubly linked list over the gaps with sentinels of value infinity at both ends, plus a min-heap of (value, index). Removed entries are skipped lazily, so every gap is merged at most once.

## Why It Works

1. For four offices `a < b < c < d`, pairing `(a,c)` and `(b,d)` costs `(c-a) + (d-b)`, which is `2(c-b)` more than the adjacent pairing `(a,b)`, `(c,d)`; nested pairs `(a,d)`, `(b,c)` lose by the same amount. So a pair that skips an office can always be re-paired without increasing the total, and an optimal solution pairs neighbours.
2. Neighbouring pairs share no office exactly when their gaps are non-consecutive, so the problem is k non-adjacent gaps with minimal sum.
3. After the heap takes `x` with neighbours `l` and `r`, the entry `l + r - x` is the exact cost change of the alternative "drop x, take l and r". Every later take is either a fresh gap or such a swap, so after k takes the total is a valid k-selection cost.
4. Conversely every k-selection can be reached: a merged entry encodes a whole odd block, and choosing it toggles the block between its two best internal patterns. The heap always offers the cheapest next toggle, so the k-step total is the minimum.

| term | meaning |
|---|---|
| `value[i]` | current gap or merged block cost |
| `previous`, `following` | linked list links, sentinels at both ends |
| `removed[i]` | heap entry is stale and must be skipped |
| `total` | cable length accumulated over k takes |

Positions reach 10^9, so gaps and merged values are held in 64-bit integers; merged values are clamped at infinity to keep the sentinel arithmetic from overflowing.

## Code

**Core loop.** Take the cheapest live gap, add it, and merge it with its neighbours.

```cpp
      Entry best = queue.top();
      queue.pop();
      total += best.first;
      int index = best.second;
      int left = previous[index];
      int right = following[index];
      value[index] = value[left] + value[right] - best.first;
```

**Regret reinsertion.** The merged value replaces the gap and its neighbours leave the list.

```cpp
      removed[left] = 1;
      removed[right] = 1;
      previous[index] = previous[left];
      following[previous[index]] = index;
      following[index] = following[right];
      previous[following[index]] = index;
      queue.push(Entry(value[index], index));
```

**Input.** Every read is checked.

```cpp
    if (std::scanf("%d %d", &officeCount, &cableCount) != 2) return 1;
    std::vector<long long> position(officeCount);
    for (int index = 0; index < officeCount; index++) {
      if (std::scanf("%lld", &position[index]) != 1) return 1;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| input | O(n) per case | O(n) |
| heap build | O(n) per case | O(n) |
| k regret steps | O(k log n) per case | O(n) |

| measure | Big O |
|---|---|
| time | O(n log n) per case |
| space | O(n) |

Every gap enters the heap once and is reinserted at most once after a merge, so the heap work is O(n log n).

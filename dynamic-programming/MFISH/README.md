# MFISH - Catch Fish (SPOJ)

<https://www.spoj.com/problems/MFISH/>

## Problem

A river has N fields in a row, field i holding a known amount of fish. M ships must all be placed; ship j is anchored at field B and has length D, so it covers D consecutive fields including B. No two ships may share a field. Maximize the total fish covered.

| item | bound |
|---|---|
| N | up to 100000 |
| fish per field | 1 to 100 |
| M | up to N |
| anchor B | a field number |
| length D | a ship that fits |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
11
2 5 3 4 7 6 2 1 3 8 5
2
8 3
3 2
```

Output:

```
20
```

## Idea

Sort the ships by anchor. For two ships with anchors `b1 <= b2` and intervals `[s1, e1]`, `[s2, e2]`, we have `s1 <= b1 <= b2 <= e2`, so the only way to be disjoint is `e1 < s2`: the ships must appear left to right in anchor order.

Let `G(x)` be the best total after the first i ships when every ship ends at or before x. For the next ship `(b, d)` a placement ending at x starts at `x - d + 1`, so its fish is `prefix[x] - prefix[x - d]`, and the earlier ships must end by `x - d`, giving `G(x - d)`. Valid ends are `x` in `[max(b, d), min(N, b + d - 1)]`. The new state is the running maximum of those candidates, `-inf` before the first end and constant after the last one. `G` is a nondecreasing step function kept as an ordered map of intervals, so each point query and range assignment is `O(log N)`.

## Why It Works

1. The ordering lemma holds because both intervals contain their anchor, so `s1 <= b2 <= e2`; disjointness then forces `e1 < s2`.
2. With the ships in anchor order, a placement of ship i ending at x leaves exactly the prefix `x - d` available to the previous ships, which is what `G(x - d)` encodes.
3. `G` after each ship is a nondecreasing step function: it is `-inf` before the ship's first possible end, is the running maximum of the candidates between the first and last end, and stays constant afterwards.
4. The map stores `G` exactly as intervals `[start, next start)`, so `split` restores a boundary, `assign` replaces a range, and `query` reads one point without approximation.
5. After all ships `G(N)` is the maximum over every legal placement, because every legal placement ends at some x <= N and is counted in the recurrence.

| term | meaning |
|---|---|
| `G(x)` | best fish with the processed ships ending at or before x |
| `prefix` | prefix sums of the fish amounts |
| `state` | interval map holding the step function `G` |

## Code

```cpp
  auto assign = [&split, &state](int from, int to, long long value) {
    if (from > to) return;
    auto first = split(from);
    auto last = split(to + 1);
    state.erase(first, last);
    state.emplace_hint(last, from, value);
  };
```

```cpp
    for (int end = firstEnd; end <= lastEnd; end++) {
      long long previous = query(end - length);
      if (previous > kNegative / 2) {
        long long window = prefix[end] - prefix[end - length];
        best = std::max(best, previous + window);
      }
      assign(end, end, best);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one ship with length D | O(D log N) | O(1) extra |
| all ships | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |

The ships are disjoint on N fields, so the lengths sum to at most N and the per-end work over all ships is O(N) map operations in total, each O(log N). The prefix array and the interval map hold O(N) and O(M) entries.

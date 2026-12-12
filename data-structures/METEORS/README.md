# METEORS - Meteor showers (SPOJ)

<https://www.spoj.com/problems/METEORS/>

## Problem

m sectors in a circle, each owned by one of n states. State i needs p_i samples. Shower t adds a_t samples to every sector of one circular range. For each state, print the index of the first shower after which its sectors hold at least p_i samples, or `NIE` if that never happens.

| item | bound |
|---|---|
| n, m, k | up to 300000 |
| p_i, a_t | up to 10^9 |

Sample:

```
3 5
1 3 2 1 3
10 5 7
3
4 2 4
1 3 1
3 5 2
```

Output:

```
3
NIE
1
```

## Idea

Parallel binary search over the shower index. A Fenwick tree over sectors stores the active showers as range additions; every state's collected samples are the sum of point queries over the sectors it owns. One divide-and-conquer pass splits the states by whether the midpoint shower block already satisfies them.

## Why It Works

1. The samples a state collects after the first t showers are monotone in t, so each state has a single earliest satisfying shower.
2. At a node covering answer range `[low, high]`, only showers `low..mid` are applied on top of the already-accounted prefix, so a state whose sum reaches its remaining need belongs to the left half.
3. States that do not reach it subtract the block sum and continue in the right half, keeping every residual exact.
4. A circular range is a normal range plus a wrap range, so two interval updates on the Fenwick tree represent each shower.
5. States whose total over all showers is below p_i can never finish and print `NIE`.

| term | meaning |
|---|---|
| `fenwick` | range-add, point-query tree over sectors |
| `remaining` | samples a state still needs at the current node |
| `sectorStart`, `groupedSectors` | sectors grouped by owning state |
| `answer` | earliest shower index, 0 for `NIE` |

## Code

Applying or rolling back one shower, including the wrap-around case:

```cpp
static void apply(const Shower& shower, long long sign) {
  long long value = sign * shower.amount;
  if (shower.left <= shower.right) {
    add(shower.left, value);
    if (shower.right + 1 <= sectorCount) add(shower.right + 1, -value);
  } else {
    add(shower.left, value);
    add(1, value);
    if (shower.right + 1 <= sectorCount) add(shower.right + 1, -value);
  }
}
```

Splitting the states at the midpoint, with an early exit once a state is satisfied:

```cpp
  for (int id : ids) {
    long long collected = 0;
    for (int position = sectorStart[id]; position < sectorStart[id + 1]; position++) {
      collected += query(groupedSectors[position]);
      if (collected >= remaining[id]) break;
    }
    if (collected >= remaining[id]) {
      leftIds.push_back(id);
    } else {
      remaining[id] -= collected;
      rightIds.push_back(id);
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one divide-and-conquer level | O((k + m) log m) | O(m + n) |
| all levels | O((k + m) log k log m) | O(m + n) |

| measure | Big O |
|---|---|
| time | O((k + m) log k log m) |
| space | O(m + n) |

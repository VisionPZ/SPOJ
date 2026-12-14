# SVADA - Svada (SPOJ)

<https://www.spoj.com/problems/SVADA/>

## Problem

Two groups of monkeys work a garden in turns: the first group picks coconuts from trees, then the second group opens them. Each monkey has a warm-up delay before its first coconut and a fixed period between coconuts. Given the total time T both groups spent, find when the second group arrived.

The input is T, then N and N pairs (Ak, Bk) for the pickers, then M and M pairs (Ck, Dk) for the openers. The output is one integer: the seconds between the arrival of the first group and the arrival of the second group.

| item | bound |
|---|---|
| T | 1 to 1 000 000 000 |
| N, M | 1 to 100 |
| Ak, Bk, Ck, Dk | 1 to 1 000 000 000 |

| judge limit | value |
|---|---|
| time | 1 s |
| memory | 1536 MB |
| source | 50000 B |

Sample:

```
20
2
3 2
1 3
3
3 1
4 1
5 1
```

Output:

```
13
```

## Idea

The picking time and the opening time are two halves of one race, like a relay: the picking team runs its leg, hands the baton to the opening team, and the total race time T is the sum of both legs. The baton is the number of coconuts K, so T pins down K, and K is found by binary search.

For a fixed K, the moment the K-th coconut is picked is the K-th smallest value among Ak, Ak+Bk, ... over all pickers. Count how many coconuts are ready by a candidate time x: `(x - Ak) / Bk + 1` for each monkey with x >= Ak. That count grows with x, so a second binary search finds the smallest x reaching K. The same routine gives the K-th opening time.

Then binary search K: the sum of the two K-th times never decreases, so take the largest K whose sum is at most T; in a real garden that sum is exactly T. The answer is the pick time for that K.

The naive way simulates coconut after coconut with a heap; K reaches 5·10^10 at the limits, so that path is hopeless, while one count pass costs O(N+M).

## Why It Works

1. With K coconuts, the last pick is the K-th smallest pick event and the last open is the K-th smallest open event, and T is the sum of the two.
2. A monkey with delay A and period B has produced `(x - A) / B + 1` coconuts by time x when x >= A, so the count is exact.
3. The count is nondecreasing in x, so binary search returns the exact K-th event time.
4. Both K-th times are nondecreasing in K, so the largest K with sum at most T is the true count, and its pick time is the arrival time.

| term | meaning |
|---|---|
| `totalTime` | T, the total garden time |
| `coconutCount` | candidate K |
| `pickTime` | K-th pick event |
| `openTime` | K-th open event |

Worked example with the sample, T = 20:

| K | pick time | open time | sum |
|---|---|---|---|
| 9 | 11 | 6 | 17 |
| 10 | 13 | 7 | 20 |
| 11 | 13 | 7 | 20 |
| 12 | 15 | 7 | 22 |

The largest K with sum at most 20 is K = 11, and its pick time is 13, the sample answer.

## Code

Counting coconuts by a deadline, the O(N+M) inner step:

```cpp
static long long producedBy(long long time, const long long* start,
                            const long long* step, int monkeyCount) {
  long long produced = 0;
  for (int index = 0; index < monkeyCount; index++) {
    if (time >= start[index]) {
      produced += (time - start[index]) / step[index] + 1;
    }
  }
  return produced;
}
```

Binary search for the K-th event time, one count pass per step:

```cpp
  while (low < high) {
    long long middle = low + (high - low) / 2;
    if (producedBy(middle, start, step, monkeyCount) >= coconutCount) {
      high = middle;
    } else {
      low = middle + 1;
    }
  }
```

Binary search for the coconut count, one pick search and one open search per step:

```cpp
  while (low + 1 < high) {
    long long middle = low + (high - low) / 2;
    long long pickTime =
        finishTime(middle, firstStart, firstStep, firstCount, totalTime);
    long long openTime =
        finishTime(middle, secondStart, secondStep, secondCount, totalTime);
    if (pickTime + openTime <= totalTime) {
      low = middle;
    } else {
      high = middle;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| count by deadline | O(N+M) | O(1) |
| K-th pick or open time | O((N+M) log T) | O(1) |
| search over K | O((N+M) log T log(100T)) | O(1) |
| total | O((N+M) log T log(100T)) | O(N+M) |

| measure | Big O |
|---|---|
| time | (N+M) log T log(100T) |
| space | O(N+M) for the monkey tables |

The naive event simulation is O(K log(N+M)) with K up to 5·10^10, which is why the counting search replaces it.

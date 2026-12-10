# MAJOR — Majority (SPOJ)

<https://www.spoj.com/problems/MAJOR/>

## Problem

For each case of n numbers (n up to 10^6, values -1000 to 1000), decide whether some value appears more than n/2 times. Print `YES value` or `NO`.

| item | bound |
|---|---|
| cases t | up to 100 |
| n | 0 to 10^6 |
| values | -1000 to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
4
2 1 2 2
6
1 1 1 2 2 2
5
1 2 4 5 1
```

Output:

```
YES 2
NO
NO
```

## Idea

Values are small and bounded, so count each one in a 2001-entry array offset by 1000. Any value with count above n/2 wins; at most one can.

## Why It Works

1. Every value maps to exactly one counter slot, so the counts are exact.
2. The majority condition is strictly more than half, matching `count > n/2`.
3. Two values cannot both exceed half the total.
4. An empty case has no value above zero, so it prints NO.

| term | meaning |
|---|---|
| `counts` | occurrences of each value shifted by 1000 |
| `answer` | the majority value, if any |

## Code

```cpp
    int answer = 0;
    bool found = false;
    for (int index = 0; index < 2001; index++) {
      if (counts[index] > elementCount / 2) {
        answer = index - 1000;
        found = true;
        break;
      }
    }
    if (found) {
      std::printf("YES %d\n", answer);
    } else {
      std::printf("NO\n");
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n + 2001) | O(1) |

| measure | Big O |
|---|---|
| time | O(total elements) |
| space | O(1) |

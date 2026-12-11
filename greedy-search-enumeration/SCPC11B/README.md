# SCPC11B - Alaska Highway (SPOJ)

<https://www.spoj.com/problems/SCPC11B/>

## Problem

A 1422-mile highway with charging stations (the car charges fully, range 200 miles). For each scenario of station positions decide whether the car can drive from Dawson Creek (0) to Delta Junction (1422) and back, printing POSSIBLE or IMPOSSIBLE, ending at a line with 0.

| item | bound |
|---|---|
| stations per scenario | positive, distinct, 0..1422 |
| range | 200 miles |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
0
900
8
1400
1200
1000
800
600
400
200
0
0
```

Output:

```
IMPOSSIBLE
POSSIBLE
```

## Idea

Sort the station positions together with 0 and check that every consecutive gap is at most 200. Then the last stretch matters twice: from the last station the car reaches 1422 with `200 - p` miles left and must drive `p` miles back, so `2p` must not exceed 200.

## Why It Works

1. Between two consecutive stations the car cannot recharge, so the gap must be at most the range.
2. Conversely, if every gap is at most 200 the car reaches each station in turn and the destination.
3. There is no station at 1422, so the return leg is covered by the remaining charge, which is only enough when the final gap is at most 100.

| term | meaning |
|---|---|
| `positions` | stations plus both endpoints, sorted |
| gaps | consecutive differences |

## Code

```cpp
    std::sort(positions.begin(), positions.end());
    bool possible = true;
    for (std::size_t index = 1; index < positions.size(); index++) {
      if (positions[index] - positions[index - 1] > 200) {
        possible = false;
        break;
      }
    }
    if (2 * (1422 - positions.back()) > 200) possible = false;
```

## Complexity

| phase | time | space |
|---|---|---|
| one scenario | O(n log n) | O(n) |

| measure | Big O |
|---|---|
| time | O(n log n) per scenario |
| space | O(n) |

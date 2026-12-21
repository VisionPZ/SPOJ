# STJEPAN — Beer Machines (SPOJ)

<https://www.spoj.com/problems/STJEPAN/>

## Problem

A village has N beer machines on a line. Machine i stands at position P_i and brews one liter in T_i seconds. M tourists arrive one at a time at position A_i. Tourist i wants L_i liters, can walk at most D_i units, and pays the walking distance plus the brewing time. Pick the machine that minimizes that total for each tourist, then sum the minima. A tourist who reaches no machine contributes 0.

Input holds N and M on the first line, then five lines of four integers. The five lines describe the arrays P, T, A, L and D. Each line holds `X0 A B C`, and element i of its array is `X_i = 1 + ((X_{i-1} * A + B) mod C)`, starting from `X0`.

Output is one integer: the total time.

| Item | Bound |
|---|---|
| Machines N | 2 to 250000 |
| Tourists M | 1 to 500000 |
| Generator values X0, A, B, C | 1 to 10^9 |
| Generated array values | 1 to 10^9 |
| Answer | fits in signed 64-bit |
| Judge limit | 1.277 s, 1536 MB, 50000 B source |

The sample input:

```
3 4
1 4 3 6
2 4 4 10
3 8 1 10
3 1 8 7
1 3 2 6
```

The sample output:

```
53
```

One of the four tourists reaches no machine and adds 0.

## Idea

A tourist's choice is a shopping trip: walk to the shop, then wait while the beer brews. The total is distance plus brewing time, and the program must find the cheapest shop for every trip.

The aha moment: split the line at the tourist. For a machine on the left, the cost is `A + (L * T - P)`; for a machine on the right it is `-A + (L * T + P)`. Each bracket is a straight line evaluated at `L`, so the best machine in a window is a minimum over lines. A segment tree over machine positions stores a lower envelope (convex hull) of those lines in every node. A tourist window touches `O(log N)` nodes, and each node answers with its best line.

Each machine lands in `O(log N)` nodes, and each tourist range touches `O(log N)` nodes. Sorting tourists by decreasing `L` lets a moving pointer sweep each hull instead of binary searching it, so pointer work is charged once per hull line. The total is `O(N log N + M log N)`. Scanning all machines for every tourist costs `O(N * M)`, which is 1.25 * 10^11 pair checks at the maxima.

The takeaway: sorting by slope turns a range-minimum-of-lines problem into a linear sweep per node.

## Why It Works

1. For `P <= A` the distance is `A - P`, so the cost is `A + (L * T - P)`. The bracket is a line in `L` with slope `T` and intercept `-P`.
2. For `P >= A` the distance is `P - A`, so the cost is `-A + (L * T + P)`, a line with slope `T` and intercept `+P`.
3. A machine at `P = A` sits in both sides and gives the same value, so taking the smaller side never double counts.
4. For equal `P` only the smallest `T` can win, because `L >= 1`. The hull build drops the rest.
5. Lines sorted by slope form a convex lower envelope. The middle line is useless when its two intersections are out of order, tested without division as `(b1 - b2) * (m3 - m2) <= (b2 - b3) * (m2 - m1)`.
6. On a convex envelope the best line index for `x = L` moves only forward as `L` decreases. Tourists sorted by decreasing `L` therefore need one pointer pass.
7. A range `[l, r)` splits into `O(log N)` segment-tree nodes. The minimum over each node's hull is the range minimum.
8. Tourists are independent, so the answer is the sum of per-tourist minima, with 0 when both sides are empty.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `costLeft` | `A + min(L * T - P)` over machines with `P <= A` and `A - P <= D` |
| `costRight` | `-A + min(L * T + P)` over machines with `P >= A` and `P - A <= D` |
| `cost` | `min(costLeft, costRight)`, or 0 when no machine is in reach |
| `totalTime` | sum of `cost` over all tourists |
| `hull` | lower envelope of lines `y = T * x + b`, queried at `x = L` |
| `intercept` | `-P` on the left hull, `+P` on the right hull |

The table shows how one geometric minimum becomes two line minima.

A script trace for the sample follows:

```
machines sorted by P: [(2, 3), (4, 3), (6, 7)]
tourists (A, L, D): [(6, 5, 6), (10, 7, 3), (2, 2, 6), (8, 4, 3)]

tourist 1: A=6 L=5 D=6
  left  window [0, 6] machines [(2, 3), (4, 3), (6, 7)]
  right window [6, 12] machines [(6, 7)]
  left candidate  A + min(L*T - P) = 6 + 11 = 17
  right candidate -A + min(L*T + P) = -6 + 41 = 35
  chosen = 17
tourist 2: A=10 L=7 D=3
  left  window [7, 10] machines []
  right window [10, 13] machines []
  chosen = 0
tourist 3: A=2 L=2 D=6
  left  window [-4, 2] machines [(2, 3)]
  right window [2, 8] machines [(2, 3), (4, 3), (6, 7)]
  left candidate  A + min(L*T - P) = 2 + 4 = 6
  right candidate -A + min(L*T + P) = -2 + 8 = 6
  chosen = 6
tourist 4: A=8 L=4 D=3
  left  window [5, 8] machines [(6, 7)]
  right window [8, 11] machines []
  left candidate  A + min(L*T - P) = 8 + 22 = 30
  chosen = 30

total = 53
```

The trace sums to the judge's 53.

## Code

**Input read.** `scanf` parses the header and the five generator lines.

```cpp
    int machineCount = 0;
    int touristCount = 0;
    if (scanf("%d %d", &machineCount, &touristCount) != 2) return 0;
    Int generatorParameters[5][4];
    for (int arrayIndex = 0; arrayIndex < 5; ++arrayIndex) {
        for (int parameterIndex = 0; parameterIndex < 4; ++parameterIndex) {
            if (scanf("%lld", &generatorParameters[arrayIndex][parameterIndex]) != 1) return 0;
        }
    }
```

The header fixes both array lengths. The five lines share one format. Whitespace, tabs and CRLF are all separators, so the cost is one pass over at most 184 input bytes.

**Array generation.** The same recurrence fills P, T, A, L and D.

```cpp
static vector<Int> generateSequence(const Int parameters[4], int count) {
    vector<Int> values(count);
    Int currentValue = parameters[0];
    for (int index = 0; index < count; ++index) {
        currentValue = 1 + (currentValue * parameters[1] + parameters[2]) % parameters[3];
        values[index] = currentValue;
    }
    return values;
}
```

Each element costs one multiply, one add and one modulo. The product stays below 10^18, inside 64-bit range. Five calls generate at most 10^6 values.

**Range lookup.** Binary search turns a position interval into an index interval.

```cpp
static int firstAtLeast(const vector<Int>& values, Int key) {
    return int(lower_bound(values.begin(), values.end(), key) - values.begin());
}

static int firstAbove(const vector<Int>& values, Int key) {
    return int(upper_bound(values.begin(), values.end(), key) - values.begin());
}
```

Each call costs `O(log N)`. A lower key can be negative, and the search handles it without clamping.

**Line distribution.** Machines enter in slope order, so every node list is sorted.

```cpp
    vector<int> lineCount(nodeCount, 0);
    for (int timeRank = 0; timeRank < machineCount; ++timeRank) {
        int machine = orderByTime[timeRank];
        for (int node = segmentBase + leafOf[machine]; node >= 1; node >>= 1) ++lineCount[node];
    }
    vector<int> lineOffset(nodeCount + 1, 0);
    for (int node = 0; node < nodeCount; ++node) lineOffset[node + 1] = lineOffset[node] + lineCount[node];
    vector<int> lineCursor(lineOffset.begin(), lineOffset.end() - 1);
    vector<int> linePool(lineOffset[nodeCount]);
    for (int timeRank = 0; timeRank < machineCount; ++timeRank) {
        int machine = orderByTime[timeRank];
        for (int node = segmentBase + leafOf[machine]; node >= 1; node >>= 1)
            linePool[lineCursor[node]++] = machine;
    }
```

Counts size the pools, then one pass fills them. Each machine is written to at most 19 nodes, so the phase is `O(N log N)`.

**Hull build.** A cross-product test removes every useless line.

```cpp
        while (hullLength >= 2) {
            const Line& first = destination[segmentOffset + hullLength - 2];
            const Line& second = destination[segmentOffset + hullLength - 1];
            if (((Int)first.intercept - second.intercept) * (slope - second.slope) <=
                ((Int)second.intercept - intercept) * (second.slope - first.slope)) {
                --hullLength;
            } else {
                break;
            }
        }
```

Every line is pushed once and popped at most once, so a node's hull costs linear time in its lines. The cross products stay below 4 * 10^18 and fit in signed 64-bit.

**Pointer sweep.** The best line index only grows while `L` shrinks.

```cpp
    auto hullValue = [&](const vector<Line>& hull, int hullLength,
                         int& pointer, int hullStart, Int liters) -> Int {
        Int current = hull[hullStart + pointer].slope * liters + hull[hullStart + pointer].intercept;
        while (pointer + 1 < hullLength) {
            Int next = hull[hullStart + pointer + 1].slope * liters +
                       hull[hullStart + pointer + 1].intercept;
            if (next > current) break;
            ++pointer;
            current = next;
        }
        return current;
    };
```

The pointer is permanent, so it never moves back for a later tourist at the same node. One evaluation per advance, and each advance is charged once.

**Range walk.** One loop per side visits the canonical nodes.

```cpp
        for (int node = firstAtLeast(sortedPosition, position - walk) + segmentBase,
                 stop = firstAbove(sortedPosition, position) + segmentBase;
             node < stop;) {
            if (node & 1) {
                NodeState& nodeState = state[node];
                if (nodeState.leftSize > 0) {
                    Int candidate = position + hullValue(leftHull, nodeState.leftSize,
                                                         nodeState.leftPointer, nodeState.lineStart, liters);
                    if (candidate < best) best = candidate;
                }
                ++node;
            }
            if (stop & 1) {
                --stop;
                NodeState& stopState = state[stop];
                if (stopState.leftSize > 0) {
                    Int candidate = position + hullValue(leftHull, stopState.leftSize,
                                                         stopState.leftPointer, stopState.lineStart, liters);
                    if (candidate < best) best = candidate;
                }
            }
            node >>= 1;
            stop >>= 1;
        }
```

The loop visits `O(log N)` nodes. The left range `[A-D, A]` uses the left hull, and the mirrored loop over `[A, A+D]` uses the right hull. Both ranges come from the two binary searches.

**Total.** Empty sides keep the infinity sentinel and add nothing.

```cpp
    Int totalTime = 0;
    for (int query = 0; query < touristCount; ++query) {
        if (bestCost[query] < infinityValue) totalTime += bestCost[query];
    }
```

The statement guarantees the sum fits in signed 64-bit. The sentinel `4 * 10^18` is above any legal single-tourist cost.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Generate arrays | `O(N + M)` | `O(N + M)` |
| Sort machines and tourists | `O(N log N + M log M)` | `O(N + M)` |
| Pool lines | `O(N log N)` | `O(N log N)` |
| Build hulls | `O(N log N)` | `O(N log N)` |
| Answer queries | `O((N + M) log N)` | `O(N + M)` |

The table separates the one-time sorting from the per-node linear sweeps.

| Measure | Big O |
|---|---|
| Time | `O(N log N + M log M + M log N)` |
| Space | `O(N log N + M)` |

A per-tourist scan over all machines is `O(N * M)`, which is why the hulls are worth their bookkeeping.

# SSORT - Sorting is not easy (SPOJ)

<https://www.spoj.com/problems/SSORT/>

## Problem

A sequence of n distinct positive integers (n > 1, each value < 1000) must be sorted in ascending order. One operation interchanges two positions and costs the sum of the two values involved. For every test case, print the minimum total cost, numbered as `Case k: cost` followed by a blank line. Input ends with a line containing a single zero.

| item | bound |
|---|---|
| n | 2 to 999 (values are distinct and below 1000) |
| values | 1 to 999 |
| test cases | until the terminating 0 |
| time limit | 0.5 s |
| source limit | 50000 bytes |
| memory limit | 1536 MB |

Sample:

```
3
3 2 1
4
8 1 2 4
5
1 8 9 7 6
6
8 4 5 3 2 7
0
```

Output:

```
Case 1: 4

Case 2: 17

Case 3: 41

Case 4: 34

```

## Idea

Sorting a permutation decomposes it into disjoint cycles: position i holds the value that belongs at position j, which holds the value for position k, and so on back to i. Cycles are independent, because a swap never mixes elements of two cycles once each cycle is handled on its own.

For a cycle of length L with element sum S and minimum m, there are two ways to resolve it:

1. Rotate inside the cycle using its own minimum: L-1 swaps, cost `S + (L-2)*m`.
2. Bring in the global minimum g, rotate with it, then put it back: cost `S + m + (L+1)*g`.

The cheaper of the two is used for each cycle, and fixed points (L = 1) cost nothing.

## Why It Works

1. Any swap either splits a cycle or merges two cycles, so the goal (all cycles of length 1) needs at least L-1 swaps inside a cycle of length L.
2. Using the cycle minimum m, every other element is moved into place exactly once with L-1 swaps, and each swap costs at most the element plus m, giving S + (L-2)*m.
3. Alternatively, swapping g with m, rotating the L-1 remaining elements with g, and swapping g back costs S + m + (L+1)*g; this wins when g is much smaller than m.
4. No strategy can beat the minimum of these two bounds per cycle, and the cycles are independent, so summing the per-cycle minima is optimal.

| term | meaning |
|---|---|
| `cycleSum` | sum of the values in one cycle |
| `smallest` | minimum value in one cycle |
| `globalMinimum` | minimum of the whole test case |
| `length` | number of positions in one cycle |

## Code

The rank array maps each position to the sorted position of its value, so following it walks exactly one cycle:

```cpp
      while (!seen[current]) {
        seen[current] = 1;
        length++;
        cycleSum += values[current];
        smallest = std::min(smallest, values[current]);
        current = rank[current];
      }
```

Both repair strategies are compared and the cheaper one is added:

```cpp
        long long localCost =
            cycleSum + static_cast<long long>(length - 2) * smallest;
        long long borrowedCost = cycleSum + smallest +
                                 static_cast<long long>(length + 1) *
                                     globalMinimum;
        total += std::min(localCost, borrowedCost);
```

Output keeps the required blank line after every case:

```cpp
    std::printf("Case %d: %lld\n\n", caseNumber, total);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n log n) | O(n) |
| whole input | O(total n log n) | O(max n) |

| measure | Big O |
|---|---|
| time | O(n log n) per case, dominated by sorting the values |
| space | O(n) for the values, sorted order, ranks and visited marks |

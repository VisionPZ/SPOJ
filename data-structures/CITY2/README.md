# CITY2 - Skyscrapers (SPOJ)

<https://www.spoj.com/problems/CITY2/>

## Problem

A skyline is split into N vertical pieces, each with the visible height of the building in that piece (0 means nothing is visible). Every building is a rectangle standing on the horizon and may span consecutive pieces, but a piece shows at most one building. Find the minimum possible number of buildings.

| item | bound |
|---|---|
| pieces N per case | 1 to 100000 |
| heights | 0 to 999999999 |
| cases | until end of input |

Sample:

```
3
1 2 3
3
1 2 1
```

Output:

```
Case 1: 3
Case 2: 2
```

## Idea

A building is visible in a piece exactly while its height is the current visible height, so a new building must start whenever the height rises above everything still open. Keep a stack of the heights of buildings that are currently open, increasing from bottom to top:

- pop every open height greater than the current one, because those buildings have ended;
- if the current height is positive and the stack top is not equal to it, a new building starts: push it and count it;
- if the stack top equals the current height, the same building simply continues.

## Why It Works

1. Open buildings cannot have a taller building behind them in the stack order: after the pops, the stack holds a strictly increasing sequence of heights that are still visible.
2. A height equal to the stack top is a continuation of that building, so it starts nothing new.
3. A height above the stack top (or any positive height on an empty stack) cannot belong to an already open building, so at least one new building must start there.
4. Starting exactly one building at each such position is feasible: give it the height of the current piece and close it at the first later piece that pops it.

| term | meaning |
|---|---|
| `stack` | heights of buildings still open |
| `buildings` | number of buildings started so far |

## Code

```cpp
      while (!stack.empty() && stack.back() > height) stack.pop_back();
      if (height > 0 && (stack.empty() || stack.back() < height)) {
        stack.push_back(height);
        buildings++;
      }
```

```cpp
    std::printf("Case %d: %d\n", ++caseNumber, buildings);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the input, each height pushed and popped once |
| space | O(N) for the stack |

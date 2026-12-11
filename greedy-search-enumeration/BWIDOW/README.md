# BWIDOW - Black Widow Rings (SPOJ)

<https://www.spoj.com/problems/BWIDOW/>

## Problem

N rings each have an inner radius r and an outer radius R. A ring passes through another only if its outer radius is smaller than the other's inner radius. Find a ring that every other ring passes through (its index, 1-based), or -1.

| item | bound |
|---|---|
| cases T | up to 100 |
| rings N | 2 to 1000 |
| radii | below 10^7 |

Sample:

```
2
3
2 3
6 8
3 5
3
4 5
5 8
3 10
```

Output:

```
2
-1
```

## Idea

The distraction ring must have an inner radius larger than every other ring's outer radius, so it must be the unique ring with the maximum inner radius. Check that uniqueness and that all other outer radii are smaller.

## Why It Works

1. If ring i is the distraction, every other ring j has `outer(j) < inner(i)`, hence `inner(j) < outer(j) < inner(i)`: i has the strictly largest inner radius, and it is unique.
2. Conversely, if the maximum inner radius is unique and exceeds all other outer radii, that ring works.
3. Ties on the maximum inner radius make every candidate fail, because each would need to pass through the other while its own outer radius exceeds its inner one.

| term | meaning |
|---|---|
| `largestInner` | maximum inner radius |
| `candidate` | its ring index |
| `occurrences` | how many rings reach it |

## Code

```cpp
    bool possible = occurrences == 1;
    if (possible) {
      for (int index = 0; index < ringCount; index++) {
        if (index != candidate && outer[index] >= largestInner) {
          possible = false;
          break;
        }
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N) per case |
| space | O(N) |

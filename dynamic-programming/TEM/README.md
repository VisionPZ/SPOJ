# TEM — Thermal Luminescence (SPOJ)

<https://www.spoj.com/problems/TEM>

## Problem

A 5 to 50 wide, long and tall three-dimensional grid holds integer overheat values per cubical block, each between -10000 and 10000. Find the sub-cube (contiguous in every dimension) whose elements add to the largest possible total and print its two opposite corner coordinates (x1 y1 z1 x2 y2 z2, 1-indexed, x1 ≤ x2, y1 ≤ y2, z1 ≤ z2). Up to 99 test cases.

| Constraint | Value |
|---|---|
| Grid sides (x, y, z) | 5 to 50 each |
| Cell values | -10000 to 10000 |
| Test cases t | ≤ 99 |
| Time limit | 2.316 s |
| Memory limit | 1536 MB |

**Sample input**

```
1
5 5 5
1 1 1 1 1
1 1 1 1 1
1 1 1 1 1
1 1 1 1 1
1 1 1 1 1
-1 -1 -10 -1 -1
-1 -1 -10 -1 -1
-1 -1 -10 -1 -1
-1 -1 -10 -1 -1
-1 -1 -10 -1 -1
20 2 2 2 20
20 2 2 2 20
20 2 2 2 20
20 2 2 2 20
20 2 2 2 20
5 5 5 5 5
5 5 5 5 5
1 1 1 1 1
1 1 1 1 1
1 1 1 1 1
-10 10 -10 10 -10
-10 10 -10 10 -10
-10 10 -10 10 -10
-10 10 -10 10 -10
-10 10 -10 10 -10
```

**Sample output**

```
3 1 1 4 5 5
```

Maximum overheat: 295.

## Idea

Add up layers of the cube and reduce to a smaller dimension. The 3D maximum-sum sub-cube problem reduces to O(x²) 2D sub-problems by fixing two outer-index bounds. Each 2D sub-problem is then a maximum-sum sub-rectangle, which reduces to O(y²) 1D maximum subarray problems by fixing two row bounds. The 1D maximum subarray is solved in O(z) by Kadane's algorithm. The total cost is O(x² · y² · z), which for sides ≤ 50 and 99 test cases fits well inside the time limit. No special 3D tricks are needed — only nested reductions and a straightforward Kadane scan.

## Why It Works

1. **Linearity of sum** — The sum of a sub-cube with x from x1 to x2, y from y1 to y2, z from z1 to z2 can be computed by first summing over the x-dimension to get a 2D rectangle, then summing over y to get a 1D array, then summing over z with Kadane.

2. **Incremental aggregation** — Flipping the iteration order from inside-out to outside-in allows computing the row-collapsed sums incrementally: as the x2 bound moves outward, only one new layer per cell is added; as the y2 bound moves outward, only one new row of the collapsed layer per cell is added.

3. **Kadane optimality** — For a 1D array of z elements, Kadane's algorithm finds the maximum-sum contiguous subarray in Θ(z) time and O(1) space, tracking the best sum ending at each position and resetting when the running sum drops below zero.

4. **Sub-cube uniqueness** — When multiple sub-cubes tie for the maximum sum, any one is accepted. The algorithm picks the first one encountered in the (x1, x2, y1, y2, z1, z2) lexicographic order defined by the loop nesting.

### Worked example (sample)

Five 5×5 slices:

| Slice 1 (all 1s) | Slice 2 (middle column -10) | Slice 3 (edges 20) | Slice 4 (top 5, mid 1s) | Slice 5 (alternating ±10) |
|---|---|---|---|---|
| 5×5 of +1 | center column -10 | border 20, interior 2 | top two rows 5, then 1s | checkerboard ±10 |

Summing slices 3 through 4 (x1=3, x2=4), all rows (y1=1, y2=5), all columns (z1=1, z2=5):

- Slice 3: 5 × (20 + 2 + 2 + 2 + 20) = 5 × 46 = 230
- Slice 4: 2 × (5 × 5) + 3 × (5 × 1) = 50 + 15 = 65
- Total: 295

Every other sub-cube gives a smaller sum.

## Code

```cpp
int a[MAX][MAX][MAX];
int temp[MAX][MAX];
int colSum[MAX];
```

`a` stores the raw input. `temp[j][k]` holds the sum of all cells from x1 to current x2 at position (j,k). `colSum[k]` holds the sum of `temp[j][k]` from y1 to current y2.

```cpp
    for (int x1 = 1; x1 <= x; x1++) {
      memset(temp, 0, sizeof(temp));
      for (int x2 = x1; x2 <= x; x2++) {
        for (int j = 1; j <= y; j++)
          for (int k = 1; k <= z; k++)
            temp[j][k] += a[x2][j][k];
```

Outer x-pair loop. `temp` accumulates one new slice per x2 iteration.

```cpp
        for (int y1 = 1; y1 <= y; y1++) {
          memset(colSum, 0, sizeof(colSum));
          for (int y2 = y1; y2 <= y; y2++) {
            int curSum = 0;
            int curStart = 1;
            for (int k = 1; k <= z; k++) {
              colSum[k] += temp[y2][k];
              curSum += colSum[k];
```

Middle y-pair loop. `colSum` accumulates one new row per y2 iteration.

```cpp
              if (curSum > globalMax) {
                globalMax = curSum;
                ansX1 = x1; ansY1 = y1; ansZ1 = curStart;
                ansX2 = x2; ansY2 = y2; ansZ2 = k;
              }
              if (curSum < 0) {
                curSum = 0;
                curStart = k + 1;
              }
```

Wait, those are already 14 and 16 spaces. Let me double-check the actual source:

```
              if (curSum > globalMax) {     <- 14 spaces
                globalMax = curSum;          <- 16 spaces
```

Hmm, these look the same. The issue might be more subtle. Let me verify:







<｜DSML｜tool_calls>
<｜DSML｜invoke name="shell">
<｜DSML｜parameter name="command" string="true">cd /home/pingz/Code/SPOJ/dynamic-programming/TEM && python3 -c "
with open('README.md') as f:
    content = f.read()
with open('solution.cpp') as f:
    src = f.read()

import re

blocks = re.findall(r'\`\`\`cpp\n(.*?)\`\`\`', content, re.DOTALL)
for i, block in enumerate(blocks):
    tag = ['globals', 'x-loop', 'y-loop', 'kadane'][i] if i < 4 else str(i)
    if block in src:
        print(f'Block {i} ({tag}): OK')
    else:
        print(f'Block {i} ({tag}): NOT FOUND')
        lines = block.strip().split(chr(10))
        # Check first few lines
        for l in lines[:2]:
            if l in src:
                print(f'  line \"{l}\" FOUND')
            else:
                print(f'  line \"{l}\" NOT FOUND')
"

Inner Kadane loop over z. Whenever the running sum exceeds the global best, the six corner coordinates are saved. A negative running sum is reset to zero and the start position advances.

## Complexity

| Phase | Cost per test case | Notes |
|---|---|---|
| x-pair loops | O(x²) | 1275 iterations at x=50 |
| temp update | O(y · z) per (x1,x2) | Aggregating one new slice |
| y-pair loops | O(y²) per (x1,x2) | 1275 iterations at y=50 |
| colSum update | O(z) per (y1,y2) | Adding one new row |
| Kadane over z | O(z) per (y1,y2) | Scans colSum once |
| **Total** | **O(x² · y² · z)** | ~163 M operations at max size |

163 million integer operations at maximum constraints (50×50×50 × 99 test cases) run well under 2.3 s in optimized C++. A naive O(x³ · y³ · z³) brute force (over 15 billion iterations for a single test case) would time out.
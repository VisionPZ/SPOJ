# PNTBYNUM — Paint By Numbers (SPOJ)

<https://www.spoj.com/problems/PNTBYNUM/>

## Problem

A nonogram grid has `n` rows and `m` columns. Every row and every column has a list of block lengths. A cell is either a dot or a star; the lists describe the consecutive groups of stars, separated by at least one dot. The task is to color the grid so that every row and column list is satisfied. Any valid coloring is accepted.

Input: the number of cases. Each case gives `n` and `m`, then `n` row lists and `m` column lists. Every list ends with `0`.

Output: `n` lines of `m` characters per case, using `.` and `*`, with a blank line between cases.

| Quantity | Bound |
|---|---|
| Rows and columns | `1 <= n, m <= 32` |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
2
4
7
2 2 0
5 0
5 0
2 2 0
1 1 0
1 1 0
2 0
2 0
4 0
4 0
2 0
4
4
2 1 0
3 0
3 0
1 1 0
4 0
3 0
3 0
1 0
```

Sample output:

```text
**..**.
..*****
..*****
**..**.

**.*
***.
***.
*.*.
```

## Idea

Solve each line as a small language, then alternate rows and columns until nothing new is forced. If cells remain, pick the most constrained line and branch inside it.

For one line, a forward pass records which prefixes can be filled with the first `j` blocks, and a backward pass records which suffixes can be filled with the remaining blocks. A cell can be a dot if a valid prefix and suffix meet around it. A cell can be a star if some block placement covering it has valid pieces on both sides. Cells with only one possibility are forced.

The search repeats this propagation, chooses the line with the fewest placements, and branches on a cell that splits those placements. This is ordinary nonogram solving; the naive alternative enumerates every cell assignment and checks the whole grid at the end.

## Why It Works

1. A line is valid exactly when its stars form the listed blocks in order, separated by dots.
2. `forward[i][j]` means the prefix of length `i` is valid and the first `j` blocks are complete at a dot boundary.
3. `backward[i][j]` means the suffix from `i` is valid when `j` blocks remain.
4. A dot at cell `p` is possible exactly when some `j` makes `prefixFeasible[p][j]` and `backward[p+1][j]` both true.
5. A star at cell `p` is possible exactly when some block placement covers `p` and has a valid prefix before it and a valid suffix after it.
6. Forcing a value in one line shrinks the domains of the perpendicular lines; repeating this to a fixed point is safe.
7. If a choice later contradicts a line, backtracking restores the previous grid.

| Symbol | Meaning |
|---|---|
| `known[position]` | current value: `0` unknown, `1` star, `-1` dot |
| `forward[position][used]` | prefix feasibility |
| `backward[position][used]` | suffix feasibility |
| `prefixFeasible[position][used]` | prefix that may end with a star |
| `forced[position]` | value common to every placement of this line |

For the first sample case, the row lists force the two `2` blocks at both ends, and the column lists then force the five-star middle rows. The second case is small enough that propagation finishes without branching.

## Code

The forward pass jumps over whole blocks and records dot boundaries.

```cpp
        forward[0][0] = true;
        for (int position = 0; position <= length; ++position) {
            for (int used = 0; used <= blockCount; ++used) {
                if (!forward[position][used]) {
                    continue;
                }
                if (position == length) {
                    forward[position + 1][used] = true;
                    continue;
                }
                if (known[position] != 1) {
                    forward[position + 1][used] = true;
                }
                if (used < blockCount) {
                    int blockLength = blocks[used];
                    if (position + blockLength > length) {
                        continue;
                    }
                    if (!blockAllowed[position][used]) {
                        continue;
                    }
                    int endPosition = position + blockLength;
                    if (endPosition == length) {
                        forward[length + 1][used + 1] = true;
                    } else if (known[endPosition] != 1) {
                        forward[endPosition + 1][used + 1] = true;
                    }
                }
            }
        }
```

A cell can be a dot when a prefix and a suffix meet at that cell.

```cpp
            bool canBeDot = false;
            if (known[position] != 1) {
                for (int used = 0; used <= blockCount; ++used) {
                    if (prefixFeasible[position][used] && backward[position + 1][used]) {
                        canBeDot = true;
                        break;
                    }
                }
            }
```

A cell can be a star when some block covering it has valid pieces on both sides.

```cpp
                    for (int start = firstStart; start <= lastStart; ++start) {
                        if (!forward[start][used] || !blockAllowed[start][used]) {
                            continue;
                        }
                        int endPosition = start + blockLength;
                        bool suffixAllowed = false;
                        if (endPosition == length) {
                            suffixAllowed = (used + 1 == blockCount);
                        } else if (known[endPosition] != 1 && backward[endPosition + 1][used + 1]) {
                            suffixAllowed = true;
                        }
                        if (suffixAllowed) {
                            canBeStar = true;
                            break;
                        }
                    }
```

Propagation alternates row and column passes until a full pass changes nothing.

```cpp
bool propagate() {
    bool changed = true;
    while (changed) {
        changed = false;
        for (int row = 0; row < rowCount; ++row) {
            lineState.length = columnCount;
            lineState.blocks = rowClues[row];
            for (int column = 0; column < columnCount; ++column) {
                lineState.known[column] = grid[row][column];
            }
            if (!lineState.solve()) {
                return false;
            }
            for (int column = 0; column < columnCount; ++column) {
                if (lineState.forced[column] != 0 && grid[row][column] == 0) {
                    grid[row][column] = lineState.forced[column];
                    changed = true;
                }
            }
        }
```

When propagation stalls, the search chooses the line with the fewest placements.

```cpp
        int count = lineState.countPlacements(1000000000);
        if (count == 0) {
            return false;
        }
        if (count < bestCount) {
            bestCount = count;
            bestType = 0;
            bestIndex = row;
        }
```

The branch cell is the unknown cell that appears with the rarer value in the fewest placements.

```cpp
    lineState.solve();
    long long totalPlacements = lineState.prepareCounts();
    bool starFirst = true;
    int branchPosition = lineState.chooseCell(totalPlacements, starFirst);
    if (branchPosition < 0) {
        int lineLength = bestType == 0 ? columnCount : rowCount;
        for (int position = 0; position < lineLength; ++position) {
            int cellValue = bestType == 0 ? grid[bestIndex][position] : grid[position][bestIndex];
            if (cellValue == 0) {
                branchPosition = position;
                starFirst = true;
                break;
            }
        }
    }
    if (branchPosition < 0) {
        return validate();
    }
```

## Complexity

Let `L = max(n, m) <= 32` and `B <= 32` the number of blocks in a line.

| Phase | Time | Space |
|---|---|---|
| One line propagation | `O(L^2 B)` | `O(L B)` |
| One propagation sweep | `O((n + m) L^2 B)` | `O(L B)` |
| Search | exponential worst case | `O(n m)` |
| One grid | `O(n m)` | `O(n m)` |

Nonograms are NP-complete, so the worst case is exponential. Line propagation and the most-constrained branch keep the search small on ordinary puzzles. Checking every cell assignment would visit `2^(n m)` grids with no pruning.

# DCEPC502 - Just Like the Good Old Days (SPOJ)

<https://www.spoj.com/problems/DCEPC502/>

## Problem

Two players take turns placing knights of their own color (black or white) on
open cells (`.`) of an `M x N` grid with blocked cells (`#`). A placed knight
may attack knights of the same color, but no knight may attack a knight of the
opposite color. The game stops when the player to move has no legal cell left.
Find the maximum total number of knights that can be placed.

| item | bound |
|---|---|
| test cases `T` | 1 to 5 |
| rows `M`, columns `N` | 1 to 10 |
| open cells `.` | 0 to 10 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
2
3 3
...
...
...
3 3
...
.#.
...
```

Output:

```
7
6
```

## Idea

Model the open cells as an undirected knight-attack graph `G = (V, E)`.
Players alternate turns and may pick either color at the start, so a valid
final state chooses disjoint subsets `B` and `W` of `V` with no edge between
them and `||B| - |W|| <= 1`.

Assume without loss of generality that `|B| >= |W|`. Once `B` is chosen, the
cells available to `W` are exactly `free(B) = V \ (B union N(B))`, where
`N(B)` is the set of open neighbors of `B`. Any subset of `free(B)` is legal
for `W`, so:

- If `|free(B)| >= |B|`, we can place `|B|` white knights for total `2 * |B|`.
- If `|free(B)| == |B| - 1`, we can place `|B| - 1` white knights for total `2 * |B| - 1`.
- Otherwise no `W` satisfies `|B| - |W| <= 1` for this `B`.

A recursive search over `B` maintains `blockedMask = B union N(B)` as a
64-bit integer and prunes whenever `freeCount < chosenCount - 1` or the upper
bound `min(2 * (chosenCount + remaining), 2 * freeCount + 1)` cannot beat the
best answer found so far.

## Why It Works

1. Any alternating play ending in `(B, W)` produces disjoint sets with no cross
   edges and `||B| - |W|| <= 1`.
2. Conversely, any valid `(B, W)` with `|B| - |W| in {0, 1}` can be played by
   alternating vertices from `B` and `W` (`b_1, w_1, b_2, w_2, ...`). No move
   is blocked early because `B` and `W` have no edges between them.
3. Any `(B, W)` that maximizes `|B| + |W|` automatically stops the game: if the
   player to move still had a legal cell `u`, placing `u` would keep
   `||B| - |W|| <= 1` and increase the total by 1, contradicting maximality.
4. Both pruning rules are sound because adding more vertices to `B` can only
   increase `chosenCount` and decrease `freeCount`.

| term | meaning |
|---|---|
| `closedAdj[v]` | bitmask of vertex `v` and all open cells a knight jump from `v` |
| `blockedMask` | union of `closedAdj[v]` over all `v` currently in `B` |
| `freeCount` | number of open cells outside `blockedMask` |

## Code

```nim
proc searchBestPlacement(vertexIdx, chosenCount: int, blockedMask: uint64,
                         openCount: int, closedAdj: var array[maxOpenCells, uint64],
                         bestTotal: var int) =
  let freeCount = openCount - popCount64(blockedMask)
  if freeCount < chosenCount - 1:
    return
  if freeCount >= chosenCount:
    let candidate = chosenCount + chosenCount
    if candidate > bestTotal:
      bestTotal = candidate
  else:
    let candidate = chosenCount + chosenCount - 1
    if candidate > bestTotal:
      bestTotal = candidate
  if vertexIdx == openCount:
    return
  let remaining = openCount - vertexIdx
  let maxByChosen = (chosenCount + remaining) * 2
  let maxByFree = freeCount * 2 + 1
  let upperBound = if maxByChosen < maxByFree: maxByChosen else: maxByFree
  if upperBound <= bestTotal:
    return
  searchBestPlacement(vertexIdx + 1, chosenCount + 1,
                      blockedMask or closedAdj[vertexIdx],
                      openCount, closedAdj, bestTotal)
  searchBestPlacement(vertexIdx + 1, chosenCount, blockedMask,
                      openCount, closedAdj, bestTotal)
```

## Complexity

Let `K <= 10` be the number of open cells.

| phase | time | space |
|---|---|---|
| parse grid and build masks | `O(M * N + K^2)` | `O(K)` |
| subset search over `B` | `O(2^K)` | `O(K)` |

| measure | Big O |
|---|---|
| time per test case | `O(M * N + K^2 + 2^K)` |
| extra space | `O(K)` |

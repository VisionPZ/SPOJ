# CHEFJUL — Happy Days (SPOJ)

<https://www.spoj.com/problems/CHEFJUL/>

## Problem

Johnny keeps a set of bridges that links every island to every other by exactly one path, and counts how many such sets he can form. Some bridges are favorites and are always kept. Count the distinct valid bridge sets, or print 0 when the favorites already close a loop.

Input starts with the number of test cases `t`. Each case gives `n` islands, an `n` by `n` matrix of `0`/`1` characters (`1` means a bridge), then `p` and the `p` favorite bridge pairs. Output is one line per case with the count.

| Item | Bound |
|---|---|
| Test cases `t` | 1 to 5 |
| Islands `n` | 2 to 30 |
| Favorite bridges `p` | 1 to min(6, n-1) |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

    1
    4
    0111
    1011
    1101
    1110
    2
    1 2
    3 4

The sample output:

    4

## Idea

Think of the bridges as wires and the islands as rooms: a valid set is the cheapest wiring that still connects every room with no loop, which is a spanning tree. Favorite bridges are wires you must keep.

Glue together the two ends of every favorite bridge. If a favorite closes a loop, no wiring can contain all of them, so the answer is 0. After gluing, each valid wiring is a spanning tree of the smaller graph. Kirchhoff's matrix-tree theorem turns that count into one determinant: build the Laplacian (degrees on the diagonal, minus one per bridge), delete a row and column, and take the determinant. The determinant costs `O(n^3)` integer steps per case and uses exact big integers, because the count can exceed 2^128. Listing every bridge subset instead would cost `O(2^(n*n))`, hopeless at `n = 30`.

The takeaway: mandatory edges are a contraction, and counting trees is a determinant.

## Why It Works

1. A connected bridge set with exactly one path between any two islands is a spanning tree.
2. Every spanning tree that contains all favorite bridges survives the contraction, and every tree of the glued graph lifts back to one.
3. A favorite bridge whose ends are already glued closes a cycle, and no tree contains a cycle, so the count is 0.
4. The matrix-tree theorem says the number of spanning trees equals any cofactor of the Laplacian.
5. Bareiss elimination computes an integer determinant exactly, with one exact division per pivot and no rounding.
6. When gluing leaves a single island, the favorites are already a spanning tree, so the count is 1.

The main terms:

| Step | Value | Meaning |
|---|---|---|
| Glue favorites | `c = n - p` groups when acyclic | one group per contracted component |
| Laplacian | `L[i][i]` = bridges leaving group i | degrees and adjacency |
| Matrix-tree | `det(L without one row and column)` | number of spanning trees |
| Answer | exact integer | can reach about `30^28`, so big integers are required |

A worked example on the sample: four islands form a complete graph, with favorites 1-2 and 3-4. Gluing gives group A = 1,2 and group B = 3,4. Four bridges cross between A and B (1-3, 1-4, 2-3, 2-4), and a tree on two groups picks exactly one of them. The answer is 4, matching the sample.

## Code

The exact integer determinant, the heart of the count:

```
def determinant(matrix):
    size = len(matrix)
    if size == 0:
        return 1
    work = [row[:] for row in matrix]
    sign = 1
    previous = 1
    for pivot_index in range(size - 1):
        if work[pivot_index][pivot_index] == 0:
            swap_row = -1
            for row_index in range(pivot_index + 1, size):
                if work[row_index][pivot_index] != 0:
                    swap_row = row_index
                    break
            if swap_row == -1:
                return 0
            work[pivot_index], work[swap_row] = work[swap_row], work[pivot_index]
            sign = -sign
        pivot = work[pivot_index][pivot_index]
        for row_index in range(pivot_index + 1, size):
            for col_index in range(pivot_index + 1, size):
                work[row_index][col_index] = (
                    work[row_index][col_index] * pivot
                    - work[row_index][pivot_index] * work[pivot_index][col_index]
                ) // previous
        previous = pivot
    return sign * work[size - 1][size - 1]
```

Gluing the favorite bridges and rejecting a favorite cycle:

```
def count_configurations(island_count, connectivity, favorites):
    parent = list(range(island_count))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for first, second in favorites:
        root_first = find(first)
        root_second = find(second)
        if root_first == root_second:
            return 0
        parent[root_first] = root_second
```

Building the Laplacian of the glued graph and taking one cofactor:

```
    laplacian = [[0] * component_count for _ in range(component_count)]
    for first in range(island_count):
        for second in range(first + 1, island_count):
            if connectivity[first][second] or connectivity[second][first]:
                first_component = component_index[first]
                second_component = component_index[second]
                if first_component == second_component:
                    continue
                laplacian[first_component][first_component] += 1
                laplacian[second_component][second_component] += 1
                laplacian[first_component][second_component] -= 1
                laplacian[second_component][first_component] -= 1

    minor = [row[:-1] for row in laplacian[:-1]]
    return determinant(minor)
```

The bulk parser reads the whole stream once and walks it by index:

```
    raw = sys.stdin.buffer.read().decode()
    length = len(raw)
    position = 0

    def read_integer():
        nonlocal position
        while position < length and not raw[position].isdigit():
            position += 1
        value = 0
        while position < length and raw[position].isdigit():
            value = value * 10 + (ord(raw[position]) - 48)
            position += 1
        return value
```

## Complexity

Per case, gluing costs `O(n)` with union-find, the Laplacian costs `O(n^2)`, and the determinant costs `O(n^3)` big-integer operations. Space is `O(n^2)` for the matrix.

Total: `O(t * n^3)` time and `O(n^2)` space, with `n <= 30` and `t <= 5`.

Big O: `O(t * n^3)` time, `O(n^2)` space.

The naive form enumerates bridge subsets and checks connectivity, which is exponential in the number of bridges.

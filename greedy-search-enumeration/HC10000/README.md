# HC10000 — Hofstadter–Conway 10000 dollar sequence (SPOJ)

<https://www.spoj.com/problems/HC10000/>

## Problem

Each query gives an index n, and the program prints the sum of the first n terms of the Hofstadter–Conway sequence, reduced modulo 10^9. A term points back at earlier terms, so a direct loop cannot reach n = 10^18.

The input holds one case count T, then T lines with one index each. The output holds one sum per line, in the same order.

| item | bound |
|---|---|
| tests T | 1 to 10000 |
| index n | 1 to 1000000000000000000 |
| modulus | 1000000000 |
| judge limit | 2 s (minimum of the 2 s–12 s range), 1536 MB |

The sequence starts a(1) = a(2) = 1 and a(i) = a(a(i−1)) + a(i−a(i−1)) for i ≥ 3.

Sample input:

```
10
1
2
3
4
5
10
100
1000
1000000
1000000000
```

Sample output:

```
1
2
4
6
9
32
2818
269446
334706485
137951847
```

## Idea

The sequence is a family tree in disguise: give index i the parent a(i). The children of a node sit in one block of consecutive indices, so a stored subtree shape answers every query that cuts through a copy of it.

Level L holds the indices from 2^(L−1)+1 to 2^L, and every index on that level has a value near 2^(L−2). A node with d children hands out child counts 1, 2, …, d, and only the last child of a last-on-level node gets d+1. So a subtree depends on three small numbers only: its height, its root degree and a last-on-level flag.

Two integers are stored per shape. `levelCount` holds how many nodes the shape has on its deepest level. `weightSum` holds the sum of each deepest node's local rank times its own child count. A query adds the closed-form sum of all full levels, then walks one path down the tree. At each level it adds the complete sibling subtrees it passes and steps into the one child that holds the cut.

A term-by-term sum costs 10^18 steps for the largest index. The walk pays about 1800 small steps, and the tables are built once for all queries.

## Why It Works

1. Index 2^L has value 2^(L−1), so level L runs from 2^(L−1)+1 to 2^L and holds 2^(L−1) nodes.
2. Values on level L sit in (2^(L−2), 2^(L−1)], so a node on level L has value 2^(L−2) + 1 + its parent's zero-based rank on level L−1.
3. A node with d children gives child counts 1, 2, …, d. The last child of a last-on-level node gets d+1 instead of d.
4. Facts 2 and 3 fix every subtree shape from three numbers, so one stored copy serves every query that reaches it.
5. A full level adds k·(2^(L−2)+1) plus the parent ranks of its first k nodes, and the ranks of a full level are a closed form.
6. When the walk enters a child, `parentLevelStart` moves by the deepest-level counts of the siblings it passed. That single number keeps every parent rank correct.

| stored value | meaning |
|---|---|
| `levelCount` | nodes of a shape on its deepest level |
| `weightSum` | sum of local rank × child count over those nodes |
| `parentLevelStart` | block start of the level holding the parents of the deepest nodes |
| `powerTotal` | sum of the first 2^e terms, for every level count e |

Counts stay exact, so the cut test compares whole nodes. Weighted sums stay reduced modulo 10^9, so products fit in 64 bits.

The script example uses n = 13. The terms run 1, 1, 2, 2, 3, 4, 4, 4, 5, 6, 7, 7, 8, so the sum is 54. Level 4 starts at index 9, and its base value is 4. The first five nodes of level 4 are 5, 6, 7, 7, 8. Their parents are 5, 6, 7, 7, 8, which sit at ranks 0, 1, 2, 2, 3 on level 3. So the walk returns 8, and 21 + 5·5 + 8 = 54.

## Code

**Shape limits.** Three numbers size every table: the tallest subtree, the largest root degree, and the two flag values.

```cpp
constexpr int kMaxHeight = 62;
constexpr int kBuildDegree = 62;
constexpr int kDegreeSpan = kBuildDegree + 2;
constexpr int64_t kModulus = 1000000000;
```

The stack depth of a query never passes 60, and a root degree never passes 62.
A shape with height h has h+1 levels below its root.
The flat slot is `(height * kDegreeSpan + degree) * 2 + onLastLevel`.

**Stored shape.** Children merge left to right, and the running offset keeps each local rank right.

```cpp
          int childOnLast = (child == degree && onLastLevel == 1) ? 1 : 0;
          int childDegree = childOnLast == 1 ? child + 1 : child;
          int siblingSlot = shapeSlot(height - 1, childDegree, childOnLast);
          int64_t childLeaves = levelCount[shapeSlot(height, childDegree, childOnLast)];
          weight = (weight + weightSum[siblingSlot] +
                    (offset % kModulus) * (childLeaves % kModulus)) % kModulus;
          offset += levelCount[siblingSlot];
```

`offset` counts the deepest-level nodes of the siblings already merged.
Only the last child of a last-on-level node gains one degree.
Each shape costs one pass over its children, and the whole build costs one pass per query level.

**Complete subtree.** Two reads turn a stored shape into its contribution.

```cpp
      int64_t whole = (parentLevelStart % kModulus) * (leafCount % kModulus) % kModulus;
      if (height > 0) {
        whole = (whole + weightSum[shapeSlot(height - 1, degree, onLastLevel)]) % kModulus;
      }
      return (total + whole) % kModulus;
```

The first term places every deepest node at its shifted rank.
The second term adds the local ranks of the parents.
Both factors stay below 10^9, so the product fits in 64 bits.

**One query.** Find the child that holds the cut, add the passed siblings, then enter it.

```cpp
      total = (total + (runningStart % kModulus) * (childLeaves % kModulus) +
               weightSum[siblingSlot]) %
              kModulus;
      runningStart += levelCount[siblingSlot];
      consumedLeaves += childLeaves;
```

`runningStart` is the block start for the next sibling, so it grows by one sibling count per step.
`consumedLeaves` counts the deepest nodes already taken.
The loop stops at the child that holds the cut, and the walk repeats one level lower.

**Answer assembly.** Full levels come from `powerTotal`, and the last level comes from the walk.

```cpp
  int64_t halfCount = static_cast<int64_t>(1) << (generation - 1);
  int64_t leaves = target - halfCount;
  int64_t levelSum =
      (leaves % kModulus) * ((levelBase[generation] + 1) % kModulus) % kModulus;
  return (powerTotal[generation - 1] + levelSum +
          parentPositionPrefix(generation - 1, 2, 1, leaves)) %
         kModulus;
```

`generation` is the level of the target, found by one halving loop.
`halfCount` is the index of the last node of the level above, and `leaves` is the count taken from the target level.
The walk starts at node 2, the only node of level 1.

**Output.** One digit pair per step, then one block write.

```cpp
  while (value > 0) {
    digits[digitCount++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
```

Digits land reversed in a small local array and leave in the right order.
The main loop calls `putNumber` once per case, and the buffer flushes at 128 KiB.
The input side reads all of stdin once and scans it with one index.

## Complexity

L denotes the level of the largest index, at most 60.

| phase | time | space |
|---|---|---|
| table build | one pass per shape and child pair | two arrays of 63·64·2 entries |
| one query | one level per step, one child scan per level | a handful of scalars |
| output | one line per case | 128 KiB block buffer |

The tables are built once and shared by all cases, so T identical queries cost nothing extra in setup.

| measure | Big O |
|---|---|
| time | O(L^3 + T·L^2) |
| space | O(L^2) |

A term-by-term sum would cost O(n) per query, which is 10^18 steps.

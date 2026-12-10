# ADATOMEL — Ada and Tomel (SPOJ)
<https://www.spoj.com/problems/ADATOMEL/>

## Problem

For each query, take the union of three paths in a rooted tree and count the distinct fruit flavors on it. The tree is built from a parent list, and every node carries one flavor from 1 to K. Paths include both endpoints.

The first line gives `nodeCount`, `flavorCount`, and `queryCount`. The next line has `nodeCount - 1` parent numbers, then one line of flavors. Each of the next `queryCount` lines holds six node numbers: two endpoints per path. Print one count per query.

| item | bound |
|---|---|
| nodes and queries | 1 to 300000 |
| flavors K | 1 to 1000 |
| node numbers | 0 to `nodeCount - 1` |
| judge limit | 2000 ms, 1536 MB |

Node i has parent `Pi` with `Pi < i`. Node 0 is the root.

Sample input:

```
5 2 5
0 0 0 2
1 1 1 1 2
3 2 3 1 1 4
1 0 2 4 2 3
2 1 4 3 1 0
1 3 3 0 3 1
4 2 0 3 4 1
```

Sample output:

```
2
2
2
1
2
```

## Idea

A random recursive tree is short and bushy, like a wide shrub whose branches never grow tall. When `maxDepth <= 128`, walking parent pointers directly to the lowest common ancestor with a per-query timestamp array touches only a few dozen nodes in L1 cache and uses zero preprocessing. If a tree is deeper than 128, Heavy-Light Decomposition (HLD) flattens every path into logarithmic contiguous intervals, and a block-16 iterative segment tree of 64-bit flavor bitsets answers each interval in O(log(N/16)) word ORs while keeping memory under 10 MB. Building a full binary-lifting bitset table for all 19 levels would waste over 700 MB of memory and thrash cache. Walk shallow trees directly, and decompose deep trees with HLD plus blocked bitsets.

## Why It Works

1. A random recursive tree of N = 300000 nodes has expected height e * ln(N) ≈ 34, so direct parent climbing visits under 100 nodes per query.
2. Stamping `seenStamp[flavorIdx] = queryId` marks each flavor in O(1) time without clearing the array between queries, and stops early once `distinctFlavors == flavorCount`.
3. For trees with `maxDepth > 128`, Heavy-Light Decomposition splits any path into at most O(log N) contiguous segments on `flatFlavor`.
4. Grouping `flatFlavor` into blocks of 16 nodes shrinks the iterative segment tree to `2 * ceil(N / 16)` bitset nodes, scanning at most 30 edge elements per segment directly and ORing whole blocks through the tree.
5. Both paths exit early as soon as all `flavorCount` flavors are found.

| term | meaning |
|---|---|
| `seenStamp` | per-flavor query timestamp array used on shallow trees |
| `chainHead` | top node of each heavy chain for deep trees |
| `flatIndex` | contiguous array position assigned to each node by HLD |
| `segTree` | iterative segment tree of 64-bit flavor bitsets over 16-node blocks |

The two branches share one bulk reader and one output buffer.

A script-generated trace of the first sample uses flavors 1 for nodes 0 to 3 and flavor 2 for node 4:

| query | three paths | flavors found | answer |
|---|---|---|---|
| 3-2, 3-1, 1-4 | 3-2; 3-2-1-0; 1-0-2-4 | 1, 2 | 2 |
| 1-0, 2-4, 2-3 | 1-0; 2-4; 2-3 | 1, 2 | 2 |
| 2-1, 4-3, 1-0 | 2-1; 4-2-3; 1-0 | 1, 2 | 2 |
| 1-3, 3-0, 3-1 | 1-0-2-3; 3-2-0; 3-2-1 | 1 | 1 |
| 4-2, 0-3, 4-1 | 4-2; 0-2-3; 4-2-1 | 1, 2 | 2 |

The last column matches the sample output.

## Code

**Shallow-tree direct walk.** When `maxDepth <= 128`, both endpoints climb parent pointers until they meet, stamping flavors in L1 cache.

```cpp
  if (maxDepth <= shallowDepthLimit) {
    std::vector<int> seenStamp(flavorCount, 0);
    for (int queryId = 1; queryId <= queryCount; ++queryId) {
      int firstBegin = nextInt(inputData, scanPos);
      int firstEnd = nextInt(inputData, scanPos);
      int secondBegin = nextInt(inputData, scanPos);
      int secondEnd = nextInt(inputData, scanPos);
      int thirdBegin = nextInt(inputData, scanPos);
      int thirdEnd = nextInt(inputData, scanPos);
      int distinctFlavors = 0;
      auto walkPath = [&](int leftNode, int rightNode) {
        while (nodeDepth[leftNode] > nodeDepth[rightNode]) {
          int flavorIdx = nodeFlavor[leftNode];
          if (seenStamp[flavorIdx] != queryId) {
            seenStamp[flavorIdx] = queryId;
            distinctFlavors += 1;
            if (distinctFlavors == flavorCount) {
              return;
            }
          }
          leftNode = parentNode[leftNode];
        }
        while (nodeDepth[rightNode] > nodeDepth[leftNode]) {
          int flavorIdx = nodeFlavor[rightNode];
          if (seenStamp[flavorIdx] != queryId) {
            seenStamp[flavorIdx] = queryId;
            distinctFlavors += 1;
            if (distinctFlavors == flavorCount) {
              return;
            }
          }
          rightNode = parentNode[rightNode];
        }
        while (leftNode != rightNode) {
          int leftFlavor = nodeFlavor[leftNode];
          if (seenStamp[leftFlavor] != queryId) {
            seenStamp[leftFlavor] = queryId;
            distinctFlavors += 1;
            if (distinctFlavors == flavorCount) {
              return;
            }
          }
          int rightFlavor = nodeFlavor[rightNode];
          if (seenStamp[rightFlavor] != queryId) {
            seenStamp[rightFlavor] = queryId;
            distinctFlavors += 1;
            if (distinctFlavors == flavorCount) {
              return;
            }
          }
          leftNode = parentNode[leftNode];
          rightNode = parentNode[rightNode];
        }
        int meetFlavor = nodeFlavor[leftNode];
        if (seenStamp[meetFlavor] != queryId) {
          seenStamp[meetFlavor] = queryId;
          distinctFlavors += 1;
        }
      };
      walkPath(firstBegin, firstEnd);
      if (distinctFlavors < flavorCount) {
        walkPath(secondBegin, secondEnd);
      }
      if (distinctFlavors < flavorCount) {
        walkPath(thirdBegin, thirdEnd);
      }
      appendInt(outputBuffer, distinctFlavors);
    }
```

Stamping `seenStamp` with `queryId` avoids zeroing the array between queries.
Early exit stops walking as soon as every flavor in `1..K` is seen.

**Deep-tree HLD and blocked segment tree.** When `maxDepth > 128`, iterative HLD flattens chains and a block-16 segment tree merges bitsets over contiguous intervals.

```cpp
    auto mergeRange = [&](int leftPos, int rightPos) {
      int leftBlock = leftPos / blockSize;
      int rightBlock = rightPos / blockSize;
      if (leftBlock == rightBlock) {
        for (int posIdx = leftPos; posIdx <= rightPos; ++posIdx) {
          uint16_t flavorIdx = flatFlavor[posIdx];
          queryWords[flavorIdx >> 6] |= 1ULL << (flavorIdx & 63);
        }
        return;
      }
      int leftEnd = (leftBlock + 1) * blockSize;
      for (int posIdx = leftPos; posIdx < leftEnd; ++posIdx) {
        uint16_t flavorIdx = flatFlavor[posIdx];
        queryWords[flavorIdx >> 6] |= 1ULL << (flavorIdx & 63);
      }
      int rightStart = rightBlock * blockSize;
      for (int posIdx = rightStart; posIdx <= rightPos; ++posIdx) {
        uint16_t flavorIdx = flatFlavor[posIdx];
        queryWords[flavorIdx >> 6] |= 1ULL << (flavorIdx & 63);
      }
      int segLeft = leftBlock + 1 + segSize;
      int segRight = rightBlock - 1 + segSize;
      while (segLeft <= segRight) {
        if ((segLeft & 1) != 0) {
          const uint64_t *srcWords = &segTree[static_cast<size_t>(segLeft) * wordCount];
          for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
            queryWords[wordIdx] |= srcWords[wordIdx];
          }
          segLeft += 1;
        }
        if ((segRight & 1) == 0) {
          const uint64_t *srcWords = &segTree[static_cast<size_t>(segRight) * wordCount];
          for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
            queryWords[wordIdx] |= srcWords[wordIdx];
          }
          segRight -= 1;
        }
        segLeft >>= 1;
        segRight >>= 1;
      }
    };
```

Partial boundary blocks scan at most `blockSize - 1` nodes directly, and full interior blocks combine via iterative bottom-up segment tree ORs.

## Complexity

Let `W = ceil(K / 64)` (at most 16) and `H` be the tree height.

| phase | time | space |
|---|---|---|
| shallow tree (`H <= 128`) | O(N + Q * H) | O(N + K) |
| deep tree build (`H > 128`) | O(N + (N / 16) * W) | O(N + (N / 16) * W) |
| deep tree queries | O(Q * log N * (16 + W * log(N / 16))) | O(W) |

Memory stays under 15 MB even at maximum `N = 300000` and `K = 1000`.

| measure | Big O |
|---|---|
| time (random tree) | O(N + Q * log N) |
| time (worst-case tree) | O(N + Q * (K / 64) * log^2 N) |
| space | O(N * (1 + K / 1024)) |

A full binary-lifting bitset table needs O(N * (K / 64) * log N) time and over 700 MB of memory. Direct climbing on shallow trees and blocked HLD on deep trees keep both time and memory small.

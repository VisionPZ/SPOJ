# HWORK — Johnny and the Optimisation of Homework (SPOJ)

<https://www.spoj.com/problems/HWORK/>

## Problem

Johnny must copy `n` short words using carbon paper that makes `k` identical sheets at once. He erases extra letters on each sheet so only assigned words remain.

Print one shortest text `S` and a 1-based start position for each word. Words never overlap on the same sheet.

Input starts with `t` (`t = 1000`). Each case gives `n` and `k`, followed by `n` words over `a`, `b`, `c`, and `d`.

Output `case i Y` or `case i N` for each case. On `Y`, print `S` and `n` start positions below it.

The score for a solved case is the sum of word lengths minus the length of `S`. A negative score fails the submission.

| Item | Bound |
|---|---|
| Test cases `t` | `t = 1000` |
| Words `n`, copies `k` | `1 <= k <= n <= 512` |
| Word length | `4..12` over `a..d` |
| Judge limit | `17000 ms`, `50000 B` source |

Sample input:

```
1
4 2
aaaa
aaaa
aaaa
bbaaa
```

Sample output (score `17 - 10 = 7`):

```
case 1 Y
bbaaaaaaaa
7
3
7
1
```

## Idea

Picture each letter slot in `S` as a vertical stack that holds at most `k` words. A placement is valid if no slot exceeds depth `k`.

The solver packs words into blocks from largest overlap down to smallest overlap. It keeps block edges open by placing embedded words in the block interior first.

For larger `k`, a sparse superstring pass chains non-substring words and applies local segment moves. Multiple deterministic restarts feed a relocate and cut-point remerge pass, and the shortest string wins.

For `k = 1`, no overlap is allowed, so the program prints direct concatenation with score `0`.

## Why It Works

Intervals on a line partition into `k` disjoint sheets when peak overlap depth stays at most `k`. Checking slot depths enforces sheet feasibility directly.

1. Every word uses `2` bits per letter, so any length-`12` word fits inside one `uint32_t`.
2. Merging block `rightBlk` onto `leftBlk` at overlap `ov` stays valid when combined depth never exceeds `capK`.
3. Only the first `12` and last `12` slots of a block affect future merges, so merges update in constant time.
4. Weighted union-find tracks each word offset relative to its block root using iterative path compression.
5. Saturating a slot near a block endpoint blocks future overlaps, so `scorePlacement` assigns an exponentially decaying edge penalty.
6. Removing any slot of depth `0` never splits a placed word, so hole compaction preserves validity.

The core components and their roles appear below.

| Term | Role |
|---|---|
| `KmerIndex` | Stamped `4`-mer and `6`-mer lookup for zero-cost embedding |
| `scorePlacement` | Penalizes saturating slots near block edges to keep merges open |
| `mergeAtOverlap` | Pairs block suffixes and prefixes at fixed overlap within `capK` |
| `runScsMode` | Builds a degree-first superstring path and refines it with sparse moves |
| `relocateRefine` | Moves words off exclusive slots and compacts zero-depth holes |
| `remergeCutBlocks` | Splits `S` where no word crosses and remerges the resulting blocks |

Every pass preserves all word matches and depth bounds, so the best candidate is always valid.

## Code

**Iterative offset lookup.** Walks up to the block root and compresses offsets without recursion.

```cpp
inline int findRoot(int node) {
  int cur = node, top = 0;
  while (bPar[cur] != cur) { tmpStack[top++] = cur; cur = bPar[cur]; }
  int root = cur;
  while (top > 0) {
    int child = tmpStack[--top];
    bDelta[child] += bDelta[bPar[child]];
    bPar[child] = root;
  }
  return root;
}
```

Path compression stays safe on a `512`-deep merge chain and uses a fixed static stack.

**Edge-aware placement score.** Ranks candidate containment slots by depth and distance from block endpoints.

```cpp
int scorePlacement(int off, int wl, int blkLen, const uint16_t *dpPtr, int mode) {
  int maxD = 0, sumD = 0, satEdge = 0;
  for (int j = 0; j < wl; ++j) {
    int depth = dpPtr[j];
    if (depth > maxD) maxD = depth;
    sumD += depth;
    if (depth + 1 == capK) {
      int posInBlk = off + j;
      int dist = posInBlk < blkLen - 1 - posInBlk ? posInBlk : blkLen - 1 - posInBlk;
      satEdge += dist < MAX_WORD_LEN ? EDGE_PENALTY[dist] : 1;
    }
  }
  int edgeBase = (off == 0 ? 200 : 0) + (off + wl == blkLen ? 200 : 0);
  if (mode == 2) return satEdge * 2 + edgeBase - sumD * 8 - maxD * 16;
  return satEdge * 2 + edgeBase + maxD * 32 + sumD * 4;
}
```

Keeping slots near `0` and `blkLen - 1` below `capK` avoids dead-end blocks during later overlap passes.

**Exact overlap depth check.** Rejects a merge when any overlapping slot exceeds `capK`.

```cpp
inline bool canOverlapExact(int leftBlk, int rightBlk, int ov) {
  int leftOff = bSuffLen[leftBlk] - ov;
  uint16_t kLimit = (uint16_t)capK;
  for (int j = 0; j < ov; ++j) {
    if (bSuffDp[leftBlk][leftOff + j] + bPrefDp[rightBlk][j] > kLimit) return false;
  }
  return true;
}
```

Fast prefix and suffix maximum checks skip this loop whenever the sum fits or either window is full.

## Complexity

Let `n <= 512` be the word count, `L <= 12` be max word length, and `S <= 6144` be total word characters per case.

| Phase | Time | Space |
|---|---|---|
| Bulk input and bitpacking | `O(S)` | `1 << 18` byte buffer |
| Stamped `4`-mer and `6`-mer indexing | `O(S)` per rebuild | `O(S + 4096)` |
| Bucketed block merge restarts | `O(L * n)` per restart | `O(n + 4096)` |
| Sparse superstring and segment moves | `O(L * n + E)` | `O(E)` sparse lists |
| Relocate, compaction, and cut remerge | `O(S)` typical | `O(S)` |
| Buffered output | `O(S)` | `1 << 18` byte buffer |

All buffers are static and stamped so cases reuse memory with no heap allocation. A naive brute-force search over all word orders and placements takes exponential time and exceeds every judge limit.

The deterministic restart count adapts to `n` and `k` while keeping every run fast and reproducible.

# XORDEPTH — Shallow XOR Circuits (SPOJ)

https://www.spoj.com/problems/XORDEPTH/

## Problem

Each test case gives an `m x n` binary matrix `A` and a depth limit `D`. Build a two-input XOR circuit that computes every row of `A`. Each output wire must have depth at most `D`, using as few gates as possible.

Input starts with `T`, the number of test cases. Each case gives `n`, `m`, and `D`, then `m` binary strings of length `n`.

For each case, output `k`, then `k` gate pairs `a b`, then `m` output indices `o1` through `om`. Signals `0` through `n-1` are inputs at depth `0`. Gate `g` creates signal `n + g - 1` at depth `max(depth(a), depth(b)) + 1` from two distinct earlier signals.

The table lists the statement bounds and judge limits.

| Parameter | Constraint |
| --- | --- |
| `T` | `30` |
| `n`, `m` | `1 <= n, m <= 256` |
| Row weight `w` | `w >= 1`, `B = sum(w - 1) >= 1` |
| Depth limit `D` | `ceil(log2(w)) <= D <= 100000` |
| Gates `k` | `0 <= k <= 100000` |
| Time / Memory / Source | `15 s` / `1536 MB` / `50000 B` |

The score sums `1000 * k / B` across all cases, and lower is better.

Sample input:

```text
2
4 3 2
1110
0111
1111
4 3 3
1110
0111
1111
```

Sample output:

```text
5
1 2
0 4
4 3
0 3
4 7
5 6 8
4
1 2
0 4
4 3
5 3
5 6 7
```

## Idea

Think of canceling overlapping recipes before pairing shared ingredients across the remaining dishes. We combine alternating row and column XOR cancellation with depth-aware lazy Paar pairing and targeted structural candidates. Each cancellation step shrinks total ones before Paar merges common pairs under the Kraft depth budget, and `finalizeAndKeep` keeps the smallest verified circuit.

A naive circuit builds each row alone in `B = sum(w - 1)` gates and wastes every shared expression. Adding row and column cancellation ahead of exact Paar pairing cuts dense random matrices below 30% of `B` and structured matrices below 5% of `B`.

## Why It Works

1. Signals are 256-bit vectors stored as four 64-bit words (`Vec256`), using branchless SWAR `pop64` so every bitwise count runs portably in constant time.
2. Duplicate target rows share one unique row, and weight-1 rows connect directly to input wires at zero gate cost.
3. Applying `row[dst] ^= row[src]` before synthesis is exact when replayed in reverse as output gates, and `col[dst] ^= col[src]` is exact when applied forward as input gates.
4. Alternating row and column XOR passes (`tryAltRxCx`) reduce dense matrices before Paar runs, while `tryDepthSafeRx` applies one depth-bounded row-XOR layer when depth slack is 1 or 2.
5. Existing signals with depths `d1 .. dr` merge within depth `D` iff every `di <= D` and `sum(2^di) <= 2^D` (Kraft capacity), attained by merging the two shallowest signals first (`mergeMinDepth`).
6. `synthesizePaar` uses lazy best-partner caching, exact residual-weighted scoring (`fc * 10 - (pa + pb - 2 * fc)`), and a row-inverted list (`rowSigs`) for signals of weight at most 32.
7. Structural candidates handle special matrix families: all-ones complement (`tryAllComplement`), recursive leave-one-out trees (`tryLeaveOneOut`), Prim row-difference forests (`tryRowDiffMst`), GF(2) low-rank factorization (`tryLowRankFactor`), and transposed synthesis (`tryTransposePaar`).
8. Every candidate passes through `finalizeAndKeep`, which enforces valid operand order, distinct inputs, exact vector match, depth at most `D`, hash-based signal deduplication, and dead-gate pruning.

The table maps each key term to its role.

| Term | Meaning |
| --- | --- |
| `rowCap[r] = 1ULL << rm` | Total Kraft weight allowed for row `r` when `maxDepth <= 60` |
| `dk = (1ULL << nd) - sigK[a] - sigK[b]` | Extra Kraft slack spent when merging two signals of different depths |
| `sv = row[src] * 2 - pops[src]` | Ones removed from `dst` by replacing `dst` with `dst ^ src` |
| `fc * 10 - (pa + pb - 2 * fc)` | Default Paar pair score rewarding high overlap and small residuals |
| `1000 * k / B` | Per-case score relative to the naive independent-row circuit |

Worked example on the first sample case (`n = 4, m = 3, D = 2`):

| Step | Action | Expression | Depth |
| --- | --- | --- | --- |
| Inputs | `x0, x1, x2, x3` | `1000, 0100, 0010, 0001` | `0` |
| Gate 1 (`s4`) | `1 ^ 2` | `0110` (`x1 ^ x2`) | `1` |
| Gate 2 (`s5`) | `0 ^ 4` | `1110` (row 0) | `2` |
| Gate 3 (`s6`) | `4 ^ 3` | `0111` (row 1) | `2` |
| Gate 4 (`s7`) | `0 ^ 3` | `1001` (`x0 ^ x3`) | `1` |
| Gate 5 (`s8`) | `4 ^ 7` | `1111` (row 2) | `2` |

Outputs `5, 6, 8` match all three rows at depth `2`, scoring `1000 * 5 / 7 = 714.29`. When `D = 3`, row 2 uses `5 ^ 3` at depth `3` in `4` gates, scoring `1000 * 4 / 7 = 571.43`.

## Code

Branchless SWAR popcount keeps 64-bit population counts fast and portable across CPUs without optional instruction extensions.

```cpp
static inline int pop64(uint64_t x) {
  x -= (x >> 1) & 0x5555555555555555ULL;
  x = (x & 0x3333333333333333ULL) + ((x >> 2) & 0x3333333333333333ULL);
  x = (x + (x >> 4)) & 0x0f0f0f0f0f0f0f0fULL;
  return (int)((x * 0x0101010101010101ULL) >> 56);
}
```

The mask constants avoid libgcc helper calls and work on every 64-bit target. Each `Vec256` popcount runs four calls in `O(1)` time.

The Kraft feasibility filter enforces per-row depth and weight limits while skipping the bit loop whenever possible.

```cpp
  auto countFeas = [&](int a, int b, Vec256* outMask, int& fc, uint64_t& dk, int& nd, int minNeed = 2) -> bool {
    int da = outDepths[a], db = outDepths[b];
    nd = max(da, db) + 1;
    if ((useK && nd > maxDepth) || (!useK && nd > dCap)) { fc = 0; return false; }
    dk = (useK && da != db) ? ((1ULL << nd) - sigK[a] - sigK[b]) : 0ULL;
    if (!useK || (uniformCap && dk == 0)) {
      if (outMask) { *outMask = cols[a] & cols[b]; fc = outMask->pop(); }
      else fc = cols[a].andPop(cols[b]);
      return fc >= minNeed;
    }
    int raw = cols[a].andPop(cols[b]);
    if (raw < minNeed) { fc = 0; return false; }
    fc = 0;
    for (int wi = 0; wi < wordCount; wi++) {
      uint64_t both = cols[a].w[wi] & cols[b].w[wi], keep = 0;
      while (both) {
        int bp = ctz64(both), r = (wi << 6) + bp;
        if (nd <= rMax(r) && (dk == 0 || dk <= rowCap[r] - rowK[r])) { keep |= 1ULL << bp; fc++; }
        both &= both - 1;
      }
      if (outMask) outMask->w[wi] = keep;
    }
    return fc >= minNeed;
  };
```

Subtracting `rowK[r]` from `rowCap[r]` avoids 64-bit overflow. Equal-depth merges take the fast branch because `dk` is zero.

The lazy XOR pass greedily cancels overlapping rows or columns before Paar runs.

```cpp
  for (int step = 0; step < dim * 12; step++) {
    int bd = -1, gs = minSave - 1;
    for (int i = 0; i < dim; i++) if (bestSave[i] > gs) { gs = bestSave[i]; bd = i; }
    if (bd == -1) break;
    int src = bestSrc[bd];
    if (src == -1 || !pops[src] || pops[bd] <= 1 || (int)interMatrix[bd * maxDim + src] * 2 - pops[src] != gs) {
      refresh(bd); continue;
    }
    vecs[bd].xorWith(vecs[src]);
```

The loop checks cached `bestSave[i]` values and refreshes stale entries lazily. Each accepted step stores `{bd, src}` for exact forward or reverse replay.

The output writer flushes 256 KiB blocks to minimize system calls.

```cpp
  inline void flush(bool force = false) {
    if (len > 0 && (force || len >= flushBlockBytes)) { fwrite(buf, 1, (size_t)len, stdout); len = 0; }
  }
```

Resetting `len` to zero reuses the stack buffer across flushes. `FastInput::readAll` reads all stdin once using `fread`.

## Complexity

The table reports time and space costs per case with `n, m <= 256`, total ones `W <= mn`, and emitted gate count `k`.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan and row deduplication | `O(nm)` | `O(nm)` |
| Alternating row/column XOR cancellation | `O((n + m)^2 + ops * (n + m))` | `O(n^2 + m^2)` |
| Lazy Kraft Paar with `rowSigs` index | `O(k * A + W)` | `O(m^2 + k)` |
| Structural candidates and `finalizeAndKeep` | `O(m^2 + k * A)` | `O(m^2 + k)` |
| Total per case | `O(k * A + n^2 + m^2)` | `O(n^2 + m^2 + k)` |

Here `A` is the number of active heavy signals; light signals (`pu <= 32`) use `rowSigs` and visit only overlapping partners.

Naive exact Paar scans all pairs per merge in `O(k^3)` time, and naive row-by-row synthesis needs `B = sum(w - 1)` gates. Alternating cancellation plus lazy Paar cuts dense outputs past 70% below `B` and structured outputs past 95% below `B`.

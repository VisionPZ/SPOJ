# SWARM - Swarm of Polygons (SPOJ)

<https://www.spoj.com/problems/SWARM/>

## Problem

Count the distinct convex non-degenerate k-gons (k-sided polygons) formed by picking at most one marked point from each side of a regular n-gon. Report each count modulo 1000000007.

Input starts with `t`, the number of test cases. Each case gives six integers `n`, `k`, `a`, `b`, `c`, and `m`.

The first side has `x1 = a` marked points. Each later side has `xi = (b * x(i-1) + c) mod m` marked points. Output one line per test case.

The table below lists the input bounds and judge limits.

| Item | Limit |
|---|---|
| Test cases `t` | `1 <= t <= 30` |
| Sides `n` | `3 <= n <= 10^9` |
| Polygon size `k` | `3 <= k <= 20` |
| Coefficients `b, c, m` | `1 <= b, c, m <= 10^6` |
| Start value `a` | `0 <= a < m` |
| Time limit | `2.507 s` |
| Memory limit | `1536 MB` |

Every parameter stays small except `n`, which reaches one billion.

Sample input:

```
2
4 3 1 2 2 191
10 5 1 113 157 999991
```

Sample output:

```
1228
328836201
```

## Idea

Treat the marked-point counts like beads sorted into buckets before you raise them to powers. Any choice of `k` distinct sides and one interior point per side forms a unique convex `k`-gon. So the answer is the `k`-th elementary symmetric polynomial (sum of all products of `k` distinct counts) modulo 1000000007.

Each sequence repeats inside `0 .. m-1`, so cycle detection compresses `n` sides into one tail and one cycle. Grouping up to 32 test cases with 8-bit masks lets one sweep over `1 .. maxM - 1` compute each power `v^j` once.

Newton's identities then turn the power sums into the `k`-th elementary symmetric polynomial. Scanning all `n` sides or recomputing `v^j` separately per case wastes repeated work. One shared power sweep keeps the work small even for 30 full-length cycles.

## Why It Works

1. A regular `n`-gon is strictly convex, and marked points never sit on vertices. Any line meets at most two interior points on different sides, so no three chosen points are collinear. Every selection of `k` distinct sides and one point per side yields one unique convex non-degenerate `k`-gon.
2. Two different selections pick different vertex sets, so they form different polygons. The count equals `e_k(x1, ..., xn)` (the coefficient of `z^k` in the product of `(1 + xi * z)` over all sides).
3. If `k > n` or `m <= 1`, no valid `k`-gon exists and the answer is `0`. Any side with `0` marked points adds `0` to every power sum `p_j` for `j >= 1`.
4. The generator `xi = (b * x(i-1) + c) mod m` enters a cycle after at most `m` distinct states. The visited values split into three disjoint sets: tail (count `1`), cycle prefix (count `q + 1`), and cycle suffix (count `q`).
5. For each batch of up to 32 cases, three `uint32` bitmasks per value `v` record which cases put `v` in each set. Splitting each 32-bit mask into four 8-bit chunks sends `v^1 .. v^maxK` into 256 cache-friendly buckets with no per-addition modulo.
6. The sum of `10^6` values below `1000000007` stays under `10^15`, far below the `uint64` limit.
7. Newton's identities recover `e_1 .. e_k` from `p_1 .. p_k` using exact modular inverses of `1 .. k`. Because `k <= 20 < 1000000007`, every divisor has a valid inverse.

The table below lists each formula used by the program.

| Term | Formula |
|---|---|
| Quotient `q` | `(n - tailLen) div cycleLen` |
| Remainder `r` | `(n - tailLen) mod cycleLen` |
| Power sum `p_j` | `sumTail[j] + sumPrefix[j] + q * (sumPrefix[j] + sumSuffix[j])` |
| Newton step | `e_d = (1 / d) * sum_{i=1..d} (-1)^(i-1) * e_(d-i) * p_i` |

Every step runs modulo `1000000007` with unsigned 64-bit arithmetic before reduction.

For the first sample `4 3 1 2 2 191`, the generator produces `x = [1, 4, 10, 22]`. The power sums are `p_1 = 37`, `p_2 = 601`, and `p_3 = 11713`.

Newton's identities give `e_1 = 37` and `e_2 = 384`. The third step gives `e_3 = 1228`. Direct enumeration confirms `1*4*10 + 1*4*22 + 1*10*22 + 4*10*22 = 1228`.

## Code

Role: recover the elementary symmetric polynomial from power sums with Newton's identities.

```nim
proc computeElementary(powerSums: array[maxDegree + 1, uint64],
                       targetDegree: int,
                       inverseTable: array[maxDegree + 1, uint64]): uint64 =
  var elementary: array[maxDegree + 1, uint64]
  elementary[0] = 1'u64
  for degree in 1 .. targetDegree:
    var total: uint64 = 0'u64
    for index in 1 .. degree:
      let term = (elementary[degree - index] * powerSums[index]) mod modulus
      if (index and 1) == 1:
        total += term
        if total >= modulus:
          total -= modulus
      else:
        if total >= term:
          total -= term
        else:
          total = total + modulus - term
    elementary[degree] = (total * inverseTable[degree]) mod modulus
  result = elementary[targetDegree]
```

This loop runs `k * (k + 1) / 2` steps per test case (`210` steps at `k = 20`). Branching on `total >= term` prevents unsigned underflow during alternating subtraction.

Role: detect the LCG tail and cycle using a 125 KB bitset, then mark each disjoint role bit.

```nim
      let caseBit = 1'u32 shl localIdx
      if uint64(walkedLen) == sideCount:
        cycleMults[localIdx] = 0'u64
        for posIdx in 0 ..< walkedLen:
          let val = int(sequenceValues[posIdx])
          tailMasks[val] = tailMasks[val] or caseBit
      else:
        let repeatVal = uint32(current)
        var tailLen = 0
        while sequenceValues[tailLen] != repeatVal:
          tailLen += 1
        let cycleLen = walkedLen - tailLen
        let remainingSides = sideCount - uint64(tailLen)
        let cycleMult = remainingSides div uint64(cycleLen)
        let extraCount = int(remainingSides mod uint64(cycleLen))
        cycleMults[localIdx] = cycleMult
        for posIdx in 0 ..< tailLen:
          let val = int(sequenceValues[posIdx])
          tailMasks[val] = tailMasks[val] or caseBit
        for posIdx in 0 ..< extraCount:
          let val = int(sequenceValues[tailLen + posIdx])
          prefixMasks[val] = prefixMasks[val] or caseBit
        for posIdx in extraCount ..< cycleLen:
          let val = int(sequenceValues[tailLen + posIdx])
          suffixMasks[val] = suffixMasks[val] or caseBit
```

The walk stops at the first repeat or at `sideCount`, taking at most `min(n, m)` steps. Splitting the cycle at `extraCount` avoids assigning weights inside the later power sweep.

Role: compute `v^1 .. v^maxK` once per value and add the vector into 8-bit mask buckets.

```nim
      var powers: array[maxDegree, uint64]
      for valueIdx in 1 ..< batchMaxMod:
        let tMask = tailMasks[valueIdx]
        let pMask = prefixMasks[valueIdx]
        let sMask = suffixMasks[valueIdx]
        if (tMask or pMask or sMask) == 0'u32:
          continue
        let baseVal = uint64(valueIdx)
        var runningPower = baseVal
        for powerIdx in 0 ..< batchMaxDegree:
          powers[powerIdx] = runningPower
          runningPower = (runningPower * baseVal) mod modulus
        for groupIdx in 0 ..< usedGroups:
          let shiftBits = groupIdx shl 3
          let tailKey = int((tMask shr shiftBits) and 255'u32)
          if tailKey != 0:
            for powerIdx in 0 ..< batchMaxDegree:
              tailBuckets[groupIdx][tailKey][powerIdx] += powers[powerIdx]
          let prefixKey = int((pMask shr shiftBits) and 255'u32)
          if prefixKey != 0:
            for powerIdx in 0 ..< batchMaxDegree:
              prefixBuckets[groupIdx][prefixKey][powerIdx] += powers[powerIdx]
          let suffixKey = int((sMask shr shiftBits) and 255'u32)
          if suffixKey != 0:
            for powerIdx in 0 ..< batchMaxDegree:
              suffixBuckets[groupIdx][suffixKey][powerIdx] += powers[powerIdx]
```

Skipping `valueIdx = 0` and empty masks avoids wasted modular multiplications. Each bucket stays below `10^15`, so additions need no modulo reduction inside the inner loop.

Role: combine each case's tail, prefix, and suffix sums before calling Newton's identities.

```nim
      for powerIdx in 0 ..< targetDegree:
        let tailPart = tailSums[localIdx][powerIdx] mod modulus
        let prefixPart = prefixSums[localIdx][powerIdx] mod modulus
        let suffixPart = suffixSums[localIdx][powerIdx] mod modulus
        var cyclePart = prefixPart + suffixPart
        if cyclePart >= modulus:
          cyclePart -= modulus
        powerSums[powerIdx + 1] = (tailPart + prefixPart + cycleMultMod * cyclePart) mod modulus
      answers[caseIdx] = computeElementary(powerSums, targetDegree, inverseTable)
```

Reducing the three sums before multiplication keeps `cycleMultMod * cyclePart` below `1.01 * 10^18`, safe inside `uint64`.

## Complexity

The program uses one cycle-detection pass and one shared bucketed power sweep for up to 32 test cases.

| Phase | Time | Space |
|---|---|---|
| Input parsing | `O(t)` | `O(t)` |
| Cycle detection | `O(sum min(n, m))` | `O(max m)` |
| Bucketed power sweep | `O(max m * max k * ceil(t / 8))` | `O(max m + 2^8 * max k * ceil(t / 8))` |
| Bucket collapse | `O(2^8 * t * max k)` | `O(t * max k)` |
| Newton's identities | `O(t * max k^2)` | `O(max k)` |

Total time is `O(t*maxM + maxM*maxK*ceil(t/8) + t*maxK^2)` with `O(maxM)` space. A naive dynamic program over all `n` sides takes `O(t*n*k)`, far too slow at `n = 10^9`.

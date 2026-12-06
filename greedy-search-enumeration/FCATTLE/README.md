# FCATTLE — Farmers Cattle (SPOJ)

<https://www.spoj.com/problems/FCATTLE/>

## Problem

Choose one rectangular pasture of area at most `A` so the cow survives the most days. Each day the cow needs one herb of the type listed in the medicine sequence, and each chosen cell feeds the cow once. Ties go to the rectangle with the smallest top row, then left column, then bottom row, then right column.

Each case starts with `R C A`. The next line lists medicine types up to -1. Then `R` rows of `C` herb types follow. Three zeros end the input. Output five integers: `days r1 c1 r2 c2`.

| item | bound |
|---|---|
| rows R and columns C | 1 to 200 |
| rectangle area | at most A, with A > 1 |
| medicine types and herbs | non-negative integers |
| judge limit | 1000 ms, 1536 MB |

The sample input:

```
3 4 6
12 30 12 100 22 -1
30 12 5 3
12 30 100 5
22 3 22 100
3 4 6
2 30 12 100 22 -1
30 12 5 3
12 30 100 5
22 3 22 100
3 4 6
12 30 12 100 22 -1
30 12 5 3
12 30 100 5
22 12 22 100
0 0 0
```

The sample output:

```
4 1 1 2 3
0 1 1 1 1
5 1 2 3 3
```

## Idea

Binary search the maximum number of survival days `D`, then locate the lexicographically smallest rectangle that supplies `medicine[0..D-1]`.

Any valid rectangle fits inside one of the maximal `(h, w)` shapes with `h * w <= A` and `h <= R`, `w <= C`. For a fixed `D`, sliding each maximal shape across the grid in a snake path updates only `min(h, w)` cells per step and tracks how many required herb types are still short. When a valid rectangle is found, we extend `D` greedily with the herbs already inside that window so the binary search finishes in only a few probes.

Once `bestDays` is known, one pass over the maximal shapes finds the smallest valid top row `bestR1`. With `bestR1` fixed, a two-pointer scan over each left column `c1` grows `r2` while shrinking `c2 = min(C - 1, c1 + A div h - 1)`, stopping at the first valid `(c1, r2)` and trimming `c2` to its minimum.

## Why It Works

1. If a rectangle of area at most `A` supports `D` days, it also supports every `d < D`, so the maximum survival length is monotonic and can be binary searched.
2. Any rectangle of size `h x w` with `h * w <= A` is contained in a maximal `(hMax, wMax)` shape with `hMax * wMax <= A` and top row no greater than `r1`.
3. Sliding an `h x w` window in a snake pattern along the shorter side updates only `2 * min(h, w)` cells per position, and `missing == 0` tests feasibility in constant time.
4. For the minimum feasible top row `bestR1`, scanning `c1` in increasing order and growing `r2` while shrinking `c2` to stay within area `A` visits each cell at most twice per `c1`.
5. The first valid `(c1, r2)` found has the smallest `c1` and then smallest `r2`, and shrinking `c2` while `missing == 0` yields the smallest `c2`.

| term | meaning |
|---|---|
| `uniq` | sorted distinct herb values from the medicine prefix |
| `gridType` | compressed herb type for each grid cell, or `-1` |
| `shapeH`, `shapeW` | maximal `(h, w)` rectangle dimensions under area `A` |
| `need`, `have` | required and current herb counts in the active window |
| `checkFeasible` | snake-slides maximal shapes to test `D` days and extend it |

The table maps each array to the role it plays.

A worked trace for rectangle rows 1-2, columns 1-3 of the first sample case:

| type | herbs | needed for 4 days | needed for 5 days |
|---|---|---|---|
| 12 | 2 | 2 | 2 |
| 30 | 2 | 1 | 1 |
| 100 | 1 | 1 | 1 |
| 22 | 0 | 0 | 1 |

Type 22 is missing for day 5, so the rectangle feeds the cow for 4 days.

## Code

**Input, compression, and maximal shapes.** Read the grid, truncate the medicine sequence at the area limit or first shortage in the whole grid, and collect maximal `(h, w)` shapes.

```nim
{.push checks: off.}
{.passC: "-O3".}

import algorithm

const flushBlockBytes = 1 shl 17
const maxCells = 40005

var inputData = readAll(stdin)
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var sign = 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return sign * value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var gridValues: array[maxCells, int]
var gridType: array[maxCells, int]
var medType: array[maxCells, int]
var totalInGrid: array[maxCells, int]
var prefixCount: array[maxCells, int]
var need: array[maxCells, int]
var have: array[maxCells, int]
var shapeH: array[405, int]
var shapeW: array[405, int]

proc findType(uniq: seq[int], val: int): int =
  var lo = 0
  var hi = uniq.len - 1
  while lo <= hi:
    let mid = (lo + hi) shr 1
    if uniq[mid] == val:
      return mid
    elif uniq[mid] < val:
      lo = mid + 1
    else:
      hi = mid - 1
  return -1

while true:
  let R = nextInt(inputData, scanPos)
  let C = nextInt(inputData, scanPos)
  let rawA = nextInt(inputData, scanPos)
  if R == 0 and C == 0 and rawA == 0:
    break
  let totalCells = R * C
  let A = if rawA > totalCells: totalCells else: rawA
  var medicines = newSeq[int]()
  var mv = nextInt(inputData, scanPos)
  while mv != -1:
    if medicines.len < A:
      medicines.add mv
    mv = nextInt(inputData, scanPos)
  for idx in 0 ..< totalCells:
    gridValues[idx] = nextInt(inputData, scanPos)
  if medicines.len == 0:
    appendOutput("0 1 1 1 1\n")
    continue

  var uniq = medicines
  uniq.sort(system.cmp[int])
  var typeCount = 0
  for i in 0 ..< uniq.len:
    if typeCount == 0 or uniq[i] != uniq[typeCount - 1]:
      uniq[typeCount] = uniq[i]
      typeCount += 1
  uniq.setLen(typeCount)

  for t in 0 ..< typeCount:
    totalInGrid[t] = 0
    prefixCount[t] = 0
  for idx in 0 ..< totalCells:
    let t = findType(uniq, gridValues[idx])
    gridType[idx] = t
    if t >= 0:
      totalInGrid[t] += 1

  var medLen = 0
  for i in 0 ..< medicines.len:
    let t = findType(uniq, medicines[i])
    prefixCount[t] += 1
    if prefixCount[t] > totalInGrid[t]:
      break
    medType[medLen] = t
    medLen += 1

  if medLen == 0:
    appendOutput("0 1 1 1 1\n")
    continue

  var shapeCount = 0
  let maxH = min(R, A)
  for h in 1 .. maxH:
    let w = min(C, A div h)
    if h == maxH or min(C, A div (h + 1)) < w:
      shapeH[shapeCount] = h
      shapeW[shapeCount] = w
      shapeCount += 1

  for i in 1 ..< shapeCount:
    let curH = shapeH[i]
    let curW = shapeW[i]
    let curArea = curH * curW
    var j = i - 1
    while j >= 0 and shapeH[j] * shapeW[j] < curArea:
      shapeH[j + 1] = shapeH[j]
      shapeW[j + 1] = shapeW[j]
      j -= 1
    shapeH[j + 1] = curH
    shapeW[j + 1] = curW
```

Shapes are sorted by area descending so large feasible rectangles are found immediately.

**Binary search with snake-sliding feasibility.** Test whether `D` days fit in any maximal shape, extending `D` greedily on a hit.

```nim
  proc setupNeed(D: int): int =
    for t in 0 ..< typeCount:
      need[t] = 0
    var req = 0
    for i in 0 ..< D:
      let t = medType[i]
      if need[t] == 0:
        req += 1
      need[t] += 1
    return req

  proc extendDays(D: int): int =
    var d = D
    while d < medLen:
      let t = medType[d]
      if have[t] > need[t]:
        need[t] += 1
        d += 1
      else:
        break
    return d

  proc checkFeasible(D: int): int =
    let reqTypes = setupNeed(D)
    for si in 0 ..< shapeCount:
      let h = shapeH[si]
      let w = shapeW[si]
      if h * w < D:
        break
      for t in 0 ..< typeCount:
        have[t] = 0
      var missing = reqTypes
      for r in 0 ..< h:
        let base = r * C
        for c in 0 ..< w:
          let t = gridType[base + c]
          if t >= 0:
            have[t] += 1
            if have[t] == need[t]:
              missing -= 1
      if missing == 0:
        return extendDays(D)
      if h <= w:
        var r = 0
        var c = 0
        var dir = 1
        while true:
          while (dir == 1 and c + w < C) or (dir == -1 and c > 0):
            let remC = if dir == 1: c else: c + w - 1
            let addC = if dir == 1: c + w else: c - 1
            for row in r ..< r + h:
              let base = row * C
              let rt = gridType[base + remC]
              if rt >= 0:
                if have[rt] == need[rt]:
                  missing += 1
                have[rt] -= 1
              let at = gridType[base + addC]
              if at >= 0:
                have[at] += 1
                if have[at] == need[at]:
                  missing -= 1
            c += dir
            if missing == 0:
              return extendDays(D)
          if r + h >= R:
            break
          let remBase = r * C
          let addBase = (r + h) * C
          for col in c ..< c + w:
            let rt = gridType[remBase + col]
            if rt >= 0:
              if have[rt] == need[rt]:
                missing += 1
              have[rt] -= 1
            let at = gridType[addBase + col]
            if at >= 0:
              have[at] += 1
              if have[at] == need[at]:
                missing -= 1
          r += 1
          dir = -dir
          if missing == 0:
            return extendDays(D)
      else:
        var r = 0
        var c = 0
        var dir = 1
        while true:
          while (dir == 1 and r + h < R) or (dir == -1 and r > 0):
            let delR = if dir == 1: r else: r + h - 1
            let insR = if dir == 1: r + h else: r - 1
            let remBase = delR * C
            let addBase = insR * C
            for col in c ..< c + w:
              let rt = gridType[remBase + col]
              if rt >= 0:
                if have[rt] == need[rt]:
                  missing += 1
                have[rt] -= 1
              let at = gridType[addBase + col]
              if at >= 0:
                have[at] += 1
                if have[at] == need[at]:
                  missing -= 1
            r += dir
            if missing == 0:
              return extendDays(D)
          if c + w >= C:
            break
          for row in r ..< r + h:
            let base = row * C
            let rt = gridType[base + c]
            if rt >= 0:
              if have[rt] == need[rt]:
                missing += 1
              have[rt] -= 1
            let at = gridType[base + c + w]
            if at >= 0:
              have[at] += 1
              if have[at] == need[at]:
                missing -= 1
          c += 1
          dir = -dir
          if missing == 0:
            return extendDays(D)
    return -1

  var lo = 0
  var hi = medLen
  while lo < hi:
    let mid = (lo + hi + 1) shr 1
    let got = checkFeasible(mid)
    if got >= mid:
      lo = got
    else:
      hi = mid - 1
  let bestDays = lo
  if bestDays == 0:
    appendOutput("0 1 1 1 1\n")
    continue
```

Sliding along the shorter dimension keeps each step at `O(min(h, w))`.

**Lexicographic tie-breaking and output.** Find the minimum top row `bestR1`, then sweep `c1` with a two-pointer over `(r2, c2)`.

```nim
  let reqTypes = setupNeed(bestDays)
  var bestR1 = R
  for si in 0 ..< shapeCount:
    let h = shapeH[si]
    let w = shapeW[si]
    if h * w < bestDays:
      break
    let maxR = min(R - h, bestR1 - 1)
    if maxR < 0:
      continue
    for t in 0 ..< typeCount:
      have[t] = 0
    var missing = reqTypes
    for r in 0 ..< h:
      let base = r * C
      for c in 0 ..< w:
        let t = gridType[base + c]
        if t >= 0:
          have[t] += 1
          if have[t] == need[t]:
            missing -= 1
    if missing == 0:
      bestR1 = 0
      break
    if h <= w:
      var r = 0
      var c = 0
      var dir = 1
      var found = false
      while not found:
        while (dir == 1 and c + w < C) or (dir == -1 and c > 0):
          let remC = if dir == 1: c else: c + w - 1
          let addC = if dir == 1: c + w else: c - 1
          for row in r ..< r + h:
            let base = row * C
            let rt = gridType[base + remC]
            if rt >= 0:
              if have[rt] == need[rt]:
                missing += 1
              have[rt] -= 1
            let at = gridType[base + addC]
            if at >= 0:
              have[at] += 1
              if have[at] == need[at]:
                missing -= 1
          c += dir
          if missing == 0:
            bestR1 = r
            found = true
            break
        if found or r >= maxR:
          break
        let remBase = r * C
        let addBase = (r + h) * C
        for col in c ..< c + w:
          let rt = gridType[remBase + col]
          if rt >= 0:
            if have[rt] == need[rt]:
              missing += 1
            have[rt] -= 1
          let at = gridType[addBase + col]
          if at >= 0:
            have[at] += 1
            if have[at] == need[at]:
              missing -= 1
        r += 1
        dir = -dir
        if missing == 0:
          bestR1 = r
          found = true
    else:
      var r = 0
      var c = 0
      var dir = 1
      var curMaxR = maxR
      while true:
        while (dir == 1 and r < curMaxR) or (dir == -1 and r > 0):
          let delR = if dir == 1: r else: r + h - 1
          let insR = if dir == 1: r + h else: r - 1
          let remBase = delR * C
          let addBase = insR * C
          for col in c ..< c + w:
            let rt = gridType[remBase + col]
            if rt >= 0:
              if have[rt] == need[rt]:
                missing += 1
              have[rt] -= 1
            let at = gridType[addBase + col]
            if at >= 0:
              have[at] += 1
              if have[at] == need[at]:
                missing -= 1
          r += dir
          if missing == 0 and r < bestR1:
            bestR1 = r
            curMaxR = min(curMaxR, bestR1 - 1)
            if bestR1 == 0:
              break
        if bestR1 == 0 or c + w >= C:
          break
        for row in r ..< r + h:
          let base = row * C
          let rt = gridType[base + c]
          if rt >= 0:
            if have[rt] == need[rt]:
              missing += 1
            have[rt] -= 1
          let at = gridType[base + c + w]
          if at >= 0:
            have[at] += 1
            if have[at] == need[at]:
              missing -= 1
        c += 1
        dir = -dir
        if missing == 0 and r < bestR1:
          bestR1 = r
          curMaxR = min(curMaxR, bestR1 - 1)
        if r > curMaxR:
          while r > curMaxR and r > 0:
            let remBase = (r + h - 1) * C
            let addBase = (r - 1) * C
            for col in c ..< c + w:
              let rt = gridType[remBase + col]
              if rt >= 0:
                if have[rt] == need[rt]:
                  missing += 1
                have[rt] -= 1
              let at = gridType[addBase + col]
              if at >= 0:
                have[at] += 1
                if have[at] == need[at]:
                  missing -= 1
            r -= 1
            if missing == 0 and r < bestR1:
              bestR1 = r
              curMaxR = min(curMaxR, bestR1 - 1)
          dir = 1
    if bestR1 == 0:
      break

  var bestC1 = 0
  var bestR2 = bestR1
  var bestC2 = 0
  var foundRect = false
  let r2Limit = min(R - 1, bestR1 + A - 1)
  for c1 in 0 ..< C:
    for t in 0 ..< typeCount:
      have[t] = 0
    var missing = reqTypes
    var c2 = min(C - 1, c1 + A - 1)
    let firstBase = bestR1 * C
    for col in c1 .. c2:
      let t = gridType[firstBase + col]
      if t >= 0:
        have[t] += 1
        if have[t] == need[t]:
          missing -= 1
    for r2 in bestR1 .. r2Limit:
      if r2 > bestR1:
        let h = r2 - bestR1 + 1
        let newC2 = min(C - 1, c1 + (A div h) - 1)
        if newC2 < c2:
          for row in bestR1 ..< r2:
            let base = row * C
            for col in newC2 + 1 .. c2:
              let t = gridType[base + col]
              if t >= 0:
                if have[t] == need[t]:
                  missing += 1
                have[t] -= 1
          c2 = newC2
        let rowBase = r2 * C
        for col in c1 .. c2:
          let t = gridType[rowBase + col]
          if t >= 0:
            have[t] += 1
            if have[t] == need[t]:
              missing -= 1
      if missing == 0:
        while c2 > c1:
          for row in bestR1 .. r2:
            let t = gridType[row * C + c2]
            if t >= 0:
              if have[t] == need[t]:
                missing += 1
              have[t] -= 1
          if missing > 0:
            break
          c2 -= 1
        bestC1 = c1
        bestR2 = r2
        bestC2 = c2
        foundRect = true
        break
    if foundRect:
      break

  appendOutput($bestDays & " " & $(bestR1 + 1) & " " & $(bestC1 + 1) & " " &
               $(bestR2 + 1) & " " & $(bestC2 + 1) & "\n")

stdout.write outputBuffer
outputBuffer.setLen 0
```

The five fields appear in the exact output order, converted back to 1-based coordinates.

## Complexity

Binary search runs `O(log A)` feasibility checks, each snake-sliding the maximal `(h, w)` shapes.

| phase | time | space |
|---|---|---|
| compression | `O((R*C + L) log A)` | `O(R*C)` |
| feasibility check | `O(R * C * sum min(h, w))` over maximal shapes | `O(A)` |
| tie-break scan | one `bestR1` pass + `O(C * R * C)` worst-case | `O(A)` |
| output | one append per case | block buffer |

| measure | Big O |
|---|---|
| time per case | `O(R * C * sqrt(A) * log A)` typical, bounded by maximal shapes |
| space per case | `O(R * C)` |

Replacing the per-cell segment tree scan with binary search and 2D snake sliding avoids `O(R^2 * C^2 * log K)` updates.

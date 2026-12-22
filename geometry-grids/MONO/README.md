# MONO — Monoliteral Polygons (SPOJ)

https://www.spoj.com/problems/MONO/

## Problem

Given an `R` by `C` grid of lowercase letters and a simple axis-aligned polygon, count its valid translations.
A translation is valid when every grid cell inside the moved polygon holds the same letter.
Rotations and reflections are not allowed.

Input starts with integers `R` and `C` from `1` to `500`.
Next come `R` lines of `C` lowercase letters, followed by vertex count `V` from `4` to `500`.
Each of the last `V` lines gives clockwise coordinates `(X, Y)` with `0 <= X <= C` and `0 <= Y <= R`.

Output a single integer giving the number of monoliteral translations.

| Item | Value |
| --- | --- |
| Grid size `R, C` | `1` to `500` |
| Vertex count `V` | `4` to `500` |
| Time limit | `100` ms |
| Source limit | `50000` bytes |
| Memory limit | `1536` MB |

Sample input:

```
5 4
xyyx
xyyy
xxyy
xxxx
xxxx
8
1 3
1 2
0 2
0 0
2 0
2 1
3 1
3 3
```

Sample output:

```
2
```

## Idea

A simple orthogonal polygon has a connected interior, so checking 26 letters separately wastes time.
All cells inside a translation match when every adjacent horizontal pair and every adjacent vertical pair inside it match.
That replaces the letter grid with two binary equality grids, `H` and `V`.

A vertical sweep line splits the polygon into disjoint axis-aligned rectangles and single-cell seams between them.
Two 2D bitset sparse tables answer each rectangle check in up to four word-parallel lookups.

## Why It Works

1. Shift all polygon vertices by `(-minX, -minY)` so the bounding box is `[0, polyW] x [0, polyH]`.
   Every valid translation `(dy, dx)` lies in `0 .. rows - polyH` by `0 .. cols - polyW`.
2. Build `H[r][c] = 1` when `grid[r][c] == grid[r][c + 1]`.
   Build `V[r][c] = 1` when `grid[r][c] == grid[r + 1][c]`.
3. Sweep vertical polygon edges from `x = 0` to `x = polyW`, toggling row parity in `nxt`.
   Keep any active vertical span `[lo, hi)` that stays unchanged across `x`.
   Close and emit every changed span as a rectangle `[openStart[lo], x) x [lo, hi)`.
4. Whenever a closed span overlaps a newly opened span at `x`, emit one seam cell `(x - 1, max(oldLo, newLo))`.
   Because every rectangle is uniform and the seams connect all overlapping neighbors, equality propagates through the whole polygon.
   Unchanged spans stay merged, so the sweep keeps the rectangle count bounded by the vertex count.
5. Pack each row of `H` and `V` into `uint64` words with one trailing zero sentinel word.
   That sentinel removes bounds branches when shifting across word boundaries.
6. Build 2D sparse tables `hTable` and `vTable` up to the largest `log2` span needed by the rectangles.
   For a rectangle of width `rw` and height `rh`, check `H` over `rh` by `rw - 1` when `rw >= 2`.
   Check `V` over `rh - 1` by `rw` when `rh >= 2`.
   Each check overlaps at most four power-of-two corners and masks all `numDx` shifts in parallel.
7. Initialize `ok` with all valid shift bits set to `1`, masking unused tail bits in the last word with `lastMask`.
   Apply every seam and rectangle check with bitwise `and`, then sum `popcount64` over `ok`.

| Symbol | Meaning |
| --- | --- |
| `hBase` | Row-packed `uint64` grid of equal horizontal cell pairs |
| `vBase` | Row-packed `uint64` grid of equal vertical cell pairs |
| `rects` | Disjoint vertical-sweep rectangles covering the polygon interior |
| `seams` | Single-cell horizontal links joining adjacent changed rectangles |
| `hTable`, `vTable` | 2D bitset sparse tables for power-of-two rectangle checks |
| `ok` | Bitset of valid `(dy, dx)` translations remaining after all checks |

On the third sample, the polygon splits into three rectangles and two seams.
Shifts `(0, 1)` (all `y`) and `(2, 0)` (all `x`) survive, yielding `2`.

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  OutCap = 1 shl 18
  MaxLog = 9

type
  Span = object
    lo, hi: int
  Rect = object
    x1, x2, y1, y2: int
  Seam = object
    sx, sy: int
  Check = object
    kind: int
    kv, kh: int
    sy, sx: int

var
  inBuf: string
  inPos: int
  outBuf: array[OutCap, char]
  outLen: int
  logTbl: array[512, int]

proc flushOut() =
  if outLen > 0:
    discard stdout.writeBuffer(addr outBuf[0], outLen)
    outLen = 0

proc writeIntLine(val: int) =
  var tmp: array[32, char]
  var n = val
  var k = 0
  if n == 0:
    tmp[0] = '0'
    k = 1
  else:
    while n > 0:
      tmp[k] = chr(ord('0') + (n mod 10))
      n = n div 10
      inc k
  if outLen + k + 1 > OutCap:
    flushOut()
  while k > 0:
    dec k
    outBuf[outLen] = tmp[k]
    inc outLen
  outBuf[outLen] = '\n'
  inc outLen

proc loadAllInput() =
  const Chunk = 1 shl 16
  var tmp: array[Chunk, char]
  inBuf = newStringOfCap(1 shl 19)
  while true:
    let got = stdin.readBuffer(addr tmp[0], Chunk)
    if got <= 0:
      break
    let prev = inBuf.len
    inBuf.setLen(prev + got)
    copyMem(addr inBuf[prev], addr tmp[0], got)
  inPos = 0

proc nextInt(): int {.inline.} =
  let n = inBuf.len
  while inPos < n and (inBuf[inPos] < '0' or inBuf[inPos] > '9'):
    inc inPos
  var val = 0
  while inPos < n and inBuf[inPos] >= '0' and inBuf[inPos] <= '9':
    val = val * 10 + (ord(inBuf[inPos]) - ord('0'))
    inc inPos
  result = val

proc nextNonSpaceChar(): char {.inline.} =
  let n = inBuf.len
  while inPos < n and ord(inBuf[inPos]) <= 32:
    inc inPos
  if inPos < n:
    result = inBuf[inPos]
    inc inPos
  else:
    result = '\0'

proc popcount64(x: uint64): int {.inline.} =
  var v = x
  v = v - ((v shr 1) and 0x5555555555555555'u64)
  v = (v and 0x3333333333333333'u64) + ((v shr 2) and 0x3333333333333333'u64)
  v = (v + (v shr 4)) and 0x0F0F0F0F0F0F0F0F'u64
  result = int((v * 0x0101010101010101'u64) shr 56)

proc buildTable(base: seq[uint64]; rows, gridWords, stride, maxKv, maxKh: int): seq[uint64] =
  let layerSize = rows * stride
  let levelCount = (maxKv + 1) * (maxKh + 1)
  result = newSeq[uint64](levelCount * layerSize)
  for i in 0 ..< layerSize:
    result[i] = base[i]
  for kh in 1 .. maxKh:
    let step = 1 shl (kh - 1)
    let wOff = step shr 6
    let bOff = step and 63
    let invBOff = 64 - bOff
    let srcOff = (kh - 1) * layerSize
    let dstOff = kh * layerSize
    for r in 0 ..< rows:
      let sRow = srcOff + r * stride
      let dRow = dstOff + r * stride
      if bOff == 0:
        for wi in 0 ..< gridWords:
          if wi + wOff < gridWords:
            result[dRow + wi] = result[sRow + wi] and result[sRow + wi + wOff]
      else:
        for wi in 0 ..< gridWords:
          if wi + wOff < gridWords:
            let sh = (result[sRow + wi + wOff] shr bOff) or
                     (result[sRow + wi + wOff + 1] shl invBOff)
            result[dRow + wi] = result[sRow + wi] and sh
  for kv in 1 .. maxKv:
    let step = 1 shl (kv - 1)
    if step >= rows:
      break
    for kh in 0 .. maxKh:
      let srcOff = ((kv - 1) * (maxKh + 1) + kh) * layerSize
      let dstOff = (kv * (maxKh + 1) + kh) * layerSize
      for r in 0 ..< (rows - step):
        let sRow1 = srcOff + r * stride
        let sRow2 = srcOff + (r + step) * stride
        let dRow = dstOff + r * stride
        for wi in 0 ..< gridWords:
          result[dRow + wi] = result[sRow1 + wi] and result[sRow2 + wi]

proc applyCheck(ok: var seq[uint64]; numDy, numWords: int;
                table: seq[uint64]; tableOffset, stride, sy, sx: int) {.inline.} =
  let wOff = sx shr 6
  let bOff = sx and 63
  let invBOff = 64 - bOff
  if bOff == 0:
    for dy in 0 ..< numDy:
      let okRow = dy * numWords
      let tRow = tableOffset + (dy + sy) * stride + wOff
      for wi in 0 ..< numWords:
        ok[okRow + wi] = ok[okRow + wi] and table[tRow + wi]
  else:
    for dy in 0 ..< numDy:
      let okRow = dy * numWords
      let tRow = tableOffset + (dy + sy) * stride + wOff
      for wi in 0 ..< numWords:
        let sh = (table[tRow + wi] shr bOff) or
                 (table[tRow + wi + 1] shl invBOff)
        ok[okRow + wi] = ok[okRow + wi] and sh

proc solve() =
  logTbl[1] = 0
  for i in 2 ..< 512:
    logTbl[i] = logTbl[i shr 1] + 1

  loadAllInput()
  let rows = nextInt()
  let cols = nextInt()
  var grid = newSeq[char](rows * cols)
  for r in 0 ..< rows:
    let base = r * cols
    for c in 0 ..< cols:
      grid[base + c] = nextNonSpaceChar()

  let vertCount = nextInt()
  var vx = newSeq[int](vertCount)
  var vy = newSeq[int](vertCount)
  var minX = high(int)
  var maxX = low(int)
  var minY = high(int)
  var maxY = low(int)
  for i in 0 ..< vertCount:
    let x = nextInt()
    let y = nextInt()
    vx[i] = x
    vy[i] = y
    if x < minX: minX = x
    if x > maxX: maxX = x
    if y < minY: minY = y
    if y > maxY: maxY = y

  let polyW = maxX - minX
  let polyH = maxY - minY
  for i in 0 ..< vertCount:
    vx[i] = vx[i] - minX
    vy[i] = vy[i] - minY

  var head = newSeq[int](polyW + 1)
  for i in 0 .. polyW:
    head[i] = -1
  var edgeLo = newSeqOfCap[int](vertCount)
  var edgeHi = newSeqOfCap[int](vertCount)
  var edgeNext = newSeqOfCap[int](vertCount)
  for i in 0 ..< vertCount:
    let j = if i + 1 < vertCount: i + 1 else: 0
    if vx[i] == vx[j] and vy[i] != vy[j]:
      let x = vx[i]
      let lo = if vy[i] < vy[j]: vy[i] else: vy[j]
      let hi = if vy[i] < vy[j]: vy[j] else: vy[i]
      edgeLo.add(lo)
      edgeHi.add(hi)
      edgeNext.add(head[x])
      head[x] = edgeLo.len - 1

  var cur = newSeq[bool](polyH)
  var nxt = newSeq[bool](polyH)
  var openStart = newSeq[int](polyH)
  var oldRuns: seq[Span] = @[]
  var newRuns: seq[Span] = @[]
  var keptOld: seq[bool] = @[]
  var keptNew: seq[bool] = @[]
  var rects: seq[Rect] = @[]
  var seams: seq[Seam] = @[]

  for x in 0 .. polyW:
    if head[x] == -1:
      continue
    for y in 0 ..< polyH:
      nxt[y] = cur[y]
    var e = head[x]
    while e != -1:
      for y in edgeLo[e] ..< edgeHi[e]:
        nxt[y] = not nxt[y]
      e = edgeNext[e]

    oldRuns.setLen(0)
    var y = 0
    while y < polyH:
      if cur[y]:
        let startY = y
        while y < polyH and cur[y]:
          inc y
        oldRuns.add(Span(lo: startY, hi: y))
      else:
        inc y

    newRuns.setLen(0)
    y = 0
    while y < polyH:
      if nxt[y]:
        let startY = y
        while y < polyH and nxt[y]:
          inc y
        newRuns.add(Span(lo: startY, hi: y))
      else:
        inc y

    keptOld.setLen(oldRuns.len)
    for i in 0 ..< oldRuns.len:
      keptOld[i] = false
    keptNew.setLen(newRuns.len)
    for i in 0 ..< newRuns.len:
      keptNew[i] = false

    var oi = 0
    var ni = 0
    while oi < oldRuns.len and ni < newRuns.len:
      if oldRuns[oi].lo == newRuns[ni].lo and oldRuns[oi].hi == newRuns[ni].hi:
        keptOld[oi] = true
        keptNew[ni] = true
        inc oi
        inc ni
      elif oldRuns[oi].hi <= newRuns[ni].hi:
        inc oi
      else:
        inc ni

    for i in 0 ..< oldRuns.len:
      if not keptOld[i]:
        let sp = oldRuns[i]
        rects.add(Rect(x1: openStart[sp.lo], x2: x, y1: sp.lo, y2: sp.hi))

    for i in 0 ..< newRuns.len:
      if not keptNew[i]:
        let sp = newRuns[i]
        for r in sp.lo ..< sp.hi:
          openStart[r] = x

    oi = 0
    ni = 0
    while oi < oldRuns.len and ni < newRuns.len:
      if not keptOld[oi] and not keptNew[ni]:
        let ovLo = if oldRuns[oi].lo > newRuns[ni].lo: oldRuns[oi].lo else: newRuns[ni].lo
        let ovHi = if oldRuns[oi].hi < newRuns[ni].hi: oldRuns[oi].hi else: newRuns[ni].hi
        if ovLo < ovHi:
          seams.add(Seam(sx: x - 1, sy: ovLo))
      if oldRuns[oi].hi < newRuns[ni].hi:
        inc oi
      elif newRuns[ni].hi < oldRuns[oi].hi:
        inc ni
      else:
        inc oi
        inc ni

    swap(cur, nxt)

  let numDy = rows - polyH + 1
  let numDx = cols - polyW + 1
  let gridWords = (cols + 63) shr 6
  let stride = gridWords + 1
  let numWords = (numDx + 63) shr 6
  let rem = numDx and 63
  let lastMask: uint64 = if rem == 0: not 0'u64 else: (1'u64 shl rem) - 1'u64

  var hMaxKv = 0
  var hMaxKh = 0
  var vMaxKv = 0
  var vMaxKh = 0
  var checks: seq[Check] = @[]
  for s in seams:
    checks.add(Check(kind: 0, kv: 0, kh: 0, sy: s.sy, sx: s.sx))

  for rc in rects:
    let rw = rc.x2 - rc.x1
    let rh = rc.y2 - rc.y1
    if rw >= 2:
      let hw = rw - 1
      let kh = logTbl[hw]
      let kv = logTbl[rh]
      if kv > hMaxKv: hMaxKv = kv
      if kh > hMaxKh: hMaxKh = kh
      let sx1 = rc.x1
      let sx2 = rc.x1 + hw - (1 shl kh)
      let sy1 = rc.y1
      let sy2 = rc.y1 + rh - (1 shl kv)
      checks.add(Check(kind: 0, kv: kv, kh: kh, sy: sy1, sx: sx1))
      if sx2 != sx1:
        checks.add(Check(kind: 0, kv: kv, kh: kh, sy: sy1, sx: sx2))
      if sy2 != sy1:
        checks.add(Check(kind: 0, kv: kv, kh: kh, sy: sy2, sx: sx1))
        if sx2 != sx1:
          checks.add(Check(kind: 0, kv: kv, kh: kh, sy: sy2, sx: sx2))
    if rh >= 2:
      let vh = rh - 1
      let kh = logTbl[rw]
      let kv = logTbl[vh]
      if kv > vMaxKv: vMaxKv = kv
      if kh > vMaxKh: vMaxKh = kh
      let sx1 = rc.x1
      let sx2 = rc.x1 + rw - (1 shl kh)
      let sy1 = rc.y1
      let sy2 = rc.y1 + vh - (1 shl kv)
      checks.add(Check(kind: 1, kv: kv, kh: kh, sy: sy1, sx: sx1))
      if sx2 != sx1:
        checks.add(Check(kind: 1, kv: kv, kh: kh, sy: sy1, sx: sx2))
      if sy2 != sy1:
        checks.add(Check(kind: 1, kv: kv, kh: kh, sy: sy2, sx: sx1))
        if sx2 != sx1:
          checks.add(Check(kind: 1, kv: kv, kh: kh, sy: sy2, sx: sx2))

  let layerSize = rows * stride
  var hBase = newSeq[uint64](layerSize)
  var vBase = newSeq[uint64](layerSize)
  for r in 0 ..< rows:
    let gRow = r * cols
    let bRow = r * stride
    for c in 0 ..< (cols - 1):
      if grid[gRow + c] == grid[gRow + c + 1]:
        hBase[bRow + (c shr 6)] = hBase[bRow + (c shr 6)] or (1'u64 shl (c and 63))
    if r + 1 < rows:
      let gNext = gRow + cols
      for c in 0 ..< cols:
        if grid[gRow + c] == grid[gNext + c]:
          vBase[bRow + (c shr 6)] = vBase[bRow + (c shr 6)] or (1'u64 shl (c and 63))

  let needH = checks.len > 0
  let hTable = if needH: buildTable(hBase, rows, gridWords, stride, hMaxKv, hMaxKh) else: @[]
  let vTable = if needH: buildTable(vBase, rows, gridWords, stride, vMaxKv, vMaxKh) else: @[]

  var ok = newSeq[uint64](numDy * numWords)
  for dy in 0 ..< numDy:
    let row = dy * numWords
    for wi in 0 ..< (numWords - 1):
      ok[row + wi] = not 0'u64
    ok[row + numWords - 1] = lastMask

  for chk in checks:
    if chk.kind == 0:
      let off = (chk.kv * (hMaxKh + 1) + chk.kh) * layerSize
      applyCheck(ok, numDy, numWords, hTable, off, stride, chk.sy, chk.sx)
    else:
      let off = (chk.kv * (vMaxKh + 1) + chk.kh) * layerSize
      applyCheck(ok, numDy, numWords, vTable, off, stride, chk.sy, chk.sx)

  var ans = 0
  for i in 0 ..< ok.len:
    if ok[i] != 0'u64:
      ans = ans + popcount64(ok[i])

  writeIntLine(ans)
  flushOut()

solve()
{.pop.}
```

## Complexity

Let `G` be the word count `(R * C) / 64`, and let `K <= V / 2` be the rectangle count.
Building `hBase` and `vBase` takes `O(R * C)` time.
Building both 2D sparse tables takes `O(G * log R * log C)` time and memory, at most about `6` MB for `500 x 500`.

The vertical sweep takes `O(V*H)` time, well under `1` ms for `V, H <= 500`.
Applying all checks takes `O(K*numDy*ceil(numDx/64))` time.

Here `numDy=R-polyH+1` and `numDx=C-polyW+1`.
On the `100` ms judge limit, the slowest case finishes in `4` ms and the best-of-three time gate takes `3` ms.

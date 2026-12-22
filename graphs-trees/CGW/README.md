# CGW - Construct the Great Wall (SPOJ)

https://www.spoj.com/problems/CGW/

## Problem

You are given an `H` by `W` grid map.
Each cell holds a city (`o`), an enemy (`x`), or empty land (`.`).
You must build one simple polygon along the grid edges that puts every city inside and every enemy outside.

Find the shortest possible perimeter of that polygon.
Print `-1` if no valid simple polygon exists.

Input starts with `T`, the number of test cases.
Each test case gives `H` and `W`, then `H` lines of `W` characters.
Every map contains at least one city.

Output one line per test case formatted as `Case #X: Y`.
Here `X` starts at `1`, and `Y` is the minimum perimeter or `-1`.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | 1 to 50 |
| Grid dimensions `H, W` | 1 to 8 |
| Time limit | 8441 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
3
3 3
.o.
.x.
o.o
4 4
....
.ox.
.xo.
....
5 5
.ooo.
.x...
..xoo
x.xoo
.ox.x
```

Sample output:

```
Case #1: 14
Case #2: -1
Case #3: 28
```

## Idea

Imagine sweeping a zigzag frontier line across the grid corners from top-left to bottom-right.
Every wall edge that crosses the frontier leaves an open plug encoded as `(` or `)` in 2 bits.
We store the minimum wall length for each active bracket pattern inside a stamped hash table.

At each corner, we keep degree 0 or degree 2 so the wall never pinches or branches.
For each cell above the frontier, we check whether the count of plugs to its right is odd or even.
An odd count puts the cell inside the polygon, and an even count puts it outside.

If the map is wider than tall, we transpose it first to shrink the frontier width.
Closing the last matching pair `()` updates the best answer if all remaining cells have no cities.

## Why It Works

1. A simple polygon along grid edges is one simple cycle in the `(H + 1)` by `(W + 1)` vertex graph.
   Because each vertex chooses degree 0 or degree 2, no pinch points or degree-4 crossings can appear.
2. Open path segments on the frontier never cross in the plane.
   Therefore their endpoints match like balanced brackets `(` and `)`, so at most `M_{W + 2}` patterns exist.
   For `W = 8`, the Motzkin number `M_10` is `2188`.
3. At `(r, c)`, slots `c+2..W+1` hold row `r-1` vertical edges right of cell `(r-1, c)`.
   The region beyond column `W` is always outside the polygon.
   So cell `(r - 1, c)` is inside if and only if those slots hold an odd number of active plugs.
4. Merging `((` flips the matching `)` to `(`, and merging `))` flips the matching `(` to `)`.
   Merging `)(` joins two chains without relabeling because the outer endpoints still match.
5. Closing `()` is accepted only when every other slot is empty and `(r, c)` lies strictly after `(lastCityRow + 1, lastCityCol)`.
   That guarantees one cycle with no holes and ensures every city cell was already checked as inside.
6. Each edge is charged once: opening `(down, right)` adds 2, extending one plug adds 1, and merging or closing adds 0.
   Transposing when `rows < cols` keeps `cols <= min(H, W)` without changing any polygon length.

This table lists the transition rules at vertex `(r, c)`.

| Incoming `(left, up)` | Action | Cost change |
| --- | --- | --- |
| `(0, 0)` | Leave empty, or open `(down, right)` | `+0` or `+2` |
| `(0, p)` or `(p, 0)` | Continue `p` down or right | `+1` |
| `(1, 1)` | Join ends and flip matching `)` to `(` | `+0` |
| `(2, 2)` | Join ends and flip matching `(` to `)` | `+0` |
| `(2, 1)` | Join two chains with no relabel | `+0` |
| `(1, 2)` | Close single cycle if past last city | `+0` |

This table traces the exact minimum perimeters for the sample cases.

| Case | Size | Answer | Reason |
| --- | --- | --- | --- |
| `#1` | `3 x 3` | `14` | Encloses 6 cells, avoiding the center enemy |
| `#2` | `4 x 4` | `-1` | Diagonal enemies block any simple cycle |
| `#3` | `5 x 5` | `28` | Encloses 14 cells with no pinch points |

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  TableCap = 8192
  TableMask = TableCap - 1
  InfLength = 1000000
  OutBufCap = 1 shl 18
  ReadChunk = 1 shl 16

type
  PlugTable = object
    keys: array[TableCap, uint32]
    vals: array[TableCap, int32]
    stamps: array[TableCap, int32]
    active: array[TableCap, int32]
    count: int32
    stamp: int32

var
  inputData: string
  inputLen: int
  inputPos: int
  outBuf: array[OutBufCap, char]
  outPos: int
  tables: array[2, PlugTable]
  grid: array[8, array[8, char]]
  transGrid: array[8, array[8, char]]

proc loadInput() =
  inputData = ""
  var chunk = newString(ReadChunk)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunk)
    if got <= 0:
      break
    let oldLen = inputData.len
    inputData.setLen(oldLen + got)
    copyMem(addr inputData[oldLen], addr chunk[0], got)
  inputLen = inputData.len
  inputPos = 0

proc nextInt(): int =
  while inputPos < inputLen and inputData[inputPos] <= ' ':
    inc inputPos
  var value = 0
  while inputPos < inputLen and inputData[inputPos] >= '0' and inputData[inputPos] <= '9':
    value = value * 10 + (ord(inputData[inputPos]) - ord('0'))
    inc inputPos
  value

proc nextCellChar(): char =
  while inputPos < inputLen and inputData[inputPos] <= ' ':
    inc inputPos
  if inputPos < inputLen:
    result = inputData[inputPos]
    inc inputPos
  else:
    result = '.'

proc flushOutput() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeChar(ch: char) =
  if outPos >= OutBufCap:
    flushOutput()
  outBuf[outPos] = ch
  inc outPos

proc writeText(text: string) =
  for i in 0 ..< text.len:
    writeChar(text[i])

proc writeSignedInt(number: int) =
  if number < 0:
    writeChar('-')
    writeSignedInt(-number)
    return
  if number == 0:
    writeChar('0')
    return
  var digits: array[16, char]
  var length = 0
  var rem = number
  while rem > 0:
    digits[length] = char(ord('0') + (rem mod 10))
    rem = rem div 10
    inc length
  while length > 0:
    dec length
    writeChar(digits[length])

proc hashState(state: uint32): int {.inline.} =
  var x = state
  x = x xor (x shr 16)
  x = x * 0x7feb352d'u32
  x = x xor (x shr 15)
  int(x) and TableMask

proc resetTable(tbl: var PlugTable) {.inline.} =
  inc tbl.stamp
  if tbl.stamp == high(int32):
    tbl.stamp = 1
    for i in 0 ..< TableCap:
      tbl.stamps[i] = 0
  tbl.count = 0

proc relaxState(tbl: var PlugTable, state: uint32, cost: int32) {.inline.} =
  var slot = hashState(state)
  while tbl.stamps[slot] == tbl.stamp:
    if tbl.keys[slot] == state:
      if cost < tbl.vals[slot]:
        tbl.vals[slot] = cost
      return
    slot = (slot + 1) and TableMask
  tbl.stamps[slot] = tbl.stamp
  tbl.keys[slot] = state
  tbl.vals[slot] = cost
  tbl.active[tbl.count] = int32(slot)
  inc tbl.count

proc matchRight(state: uint32, startIdx: int, widthLimit: int): uint32 {.inline.} =
  var depth = 1
  for idx in startIdx .. widthLimit:
    let plug = (state shr (idx shl 1)) and 3'u32
    if plug == 1'u32:
      inc depth
    elif plug == 2'u32:
      dec depth
      if depth == 0:
        return (state and not (3'u32 shl (idx shl 1))) or (1'u32 shl (idx shl 1))
  state

proc matchLeft(state: uint32, startIdx: int): uint32 {.inline.} =
  var depth = 1
  var idx = startIdx
  while idx >= 0:
    let plug = (state shr (idx shl 1)) and 3'u32
    if plug == 2'u32:
      inc depth
    elif plug == 1'u32:
      dec depth
      if depth == 0:
        return (state and not (3'u32 shl (idx shl 1))) or (2'u32 shl (idx shl 1))
    dec idx
  state

proc rightParity(state: uint32, startIdx: int): int {.inline.} =
  let tail = state shr (startIdx shl 1)
  var bits = (tail or (tail shr 1)) and 0x55555'u32
  bits = bits xor (bits shr 16)
  bits = bits xor (bits shr 8)
  bits = bits xor (bits shr 4)
  bits = bits xor (bits shr 2)
  int(bits and 1'u32)

proc solveCase(origRows, origCols: int): int =
  var rows = origRows
  var cols = origCols
  if rows < cols:
    for r in 0 ..< origRows:
      for c in 0 ..< origCols:
        transGrid[c][r] = grid[r][c]
    rows = origCols
    cols = origRows
    for r in 0 ..< rows:
      for c in 0 ..< cols:
        grid[r][c] = transGrid[r][c]

  var lastCityRow = -1
  var lastCityCol = -1
  for r in 0 ..< rows:
    for c in 0 ..< cols:
      if grid[r][c] == 'o':
        lastCityRow = r
        lastCityCol = c

  let lastCheckRow = lastCityRow + 1
  let lastCheckCol = lastCityCol
  let maxPlugIdx = cols + 1
  var curIdx = 0
  resetTable(tables[curIdx])
  relaxState(tables[curIdx], 0'u32, 0'i32)
  var bestLength = InfLength

  for r in 0 .. rows:
    let canDown = r < rows
    for c in 0 .. cols:
      let canRight = c < cols
      let nxtIdx = curIdx xor 1
      resetTable(tables[nxtIdx])
      let leftShift = c shl 1
      let upShift = (c + 1) shl 1
      let pairMask = not ((3'u32 shl leftShift) or (3'u32 shl upShift))
      let needCheck = (r >= 1) and (c < cols)
      let cellAbove = if needCheck: grid[r - 1][c] else: '.'
      let pastLastCity = (r > lastCheckRow) or ((r == lastCheckRow) and (c > lastCheckCol))
      let curCount = int(tables[curIdx].count)
      if curCount == 0:
        if bestLength >= InfLength:
          return -1
        return bestLength

      for i in 0 ..< curCount:
        let slot = int(tables[curIdx].active[i])
        let state = tables[curIdx].keys[slot]
        let cost = tables[curIdx].vals[slot]
        if int(cost) >= bestLength:
          continue

        if needCheck and cellAbove != '.':
          let inside = rightParity(state, c + 2)
          if cellAbove == 'o' and inside == 0:
            continue
          if cellAbove == 'x' and inside == 1:
            continue

        let leftPlug = (state shr leftShift) and 3'u32
        let upPlug = (state shr upShift) and 3'u32
        let cleared = state and pairMask

        if leftPlug == 0'u32 and upPlug == 0'u32:
          relaxState(tables[nxtIdx], cleared, cost)
          if canDown and canRight:
            let opened = cleared or (1'u32 shl leftShift) or (2'u32 shl upShift)
            relaxState(tables[nxtIdx], opened, cost + 2'i32)
        elif leftPlug == 0'u32:
          if canDown:
            relaxState(tables[nxtIdx], cleared or (upPlug shl leftShift), cost + 1'i32)
          if canRight:
            relaxState(tables[nxtIdx], cleared or (upPlug shl upShift), cost + 1'i32)
        elif upPlug == 0'u32:
          if canDown:
            relaxState(tables[nxtIdx], cleared or (leftPlug shl leftShift), cost + 1'i32)
          if canRight:
            relaxState(tables[nxtIdx], cleared or (leftPlug shl upShift), cost + 1'i32)
        elif leftPlug == 1'u32 and upPlug == 1'u32:
          let merged = matchRight(cleared, c + 2, maxPlugIdx)
          relaxState(tables[nxtIdx], merged, cost)
        elif leftPlug == 2'u32 and upPlug == 2'u32:
          let merged = matchLeft(cleared, c - 1)
          relaxState(tables[nxtIdx], merged, cost)
        elif leftPlug == 2'u32 and upPlug == 1'u32:
          relaxState(tables[nxtIdx], cleared, cost)
        else:
          if cleared == 0'u32 and pastLastCity:
            if int(cost) < bestLength:
              bestLength = int(cost)

      curIdx = nxtIdx

    if r < rows:
      let nxtIdx = curIdx xor 1
      resetTable(tables[nxtIdx])
      let curCount = int(tables[curIdx].count)
      for i in 0 ..< curCount:
        let slot = int(tables[curIdx].active[i])
        let state = tables[curIdx].keys[slot]
        let cost = tables[curIdx].vals[slot]
        if int(cost) < bestLength:
          relaxState(tables[nxtIdx], state shl 2, cost)
      curIdx = nxtIdx

  if bestLength >= InfLength:
    return -1
  bestLength

proc main() =
  loadInput()
  if inputLen == 0:
    return
  let testCount = nextInt()
  for caseNum in 1 .. testCount:
    let rows = nextInt()
    let cols = nextInt()
    for r in 0 ..< rows:
      for c in 0 ..< cols:
        grid[r][c] = nextCellChar()
    let answer = solveCase(rows, cols)
    writeText("Case #")
    writeSignedInt(caseNum)
    writeText(": ")
    writeSignedInt(answer)
    writeChar('\n')
  flushOutput()

main()
```

## Complexity

Let `m = min(H, W)` and `n = max(H, W)` after transposing the grid if needed.
At any frontier step, the number of valid bracket patterns is bounded by the Motzkin number `M_{m + 2}`.
For `m = 8`, `M_10 = 2188`.

- Time: `O(T * (n + 1) * (m + 1) * M_{m + 2} * m)` in the worst case.
- Space: `O(TableCap)` fixed static memory (two hash tables of 8192 entries each), plus the input and output buffers.

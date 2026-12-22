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

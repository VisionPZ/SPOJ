{.push checks: off.}
{.passC: "-O3".}

const
  maxRuns = 1005
  maxActiveRows = 3020
  rowSlots = 3
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  runStart: array[maxRuns, int64]
  runEnd: array[maxRuns, int64]
  runVal: array[maxRuns, int]
  activeRows: array[maxActiveRows, int64]
  rowSegRight: array[rowSlots, array[maxRuns, int64]]
  rowSegVal: array[rowSlots, array[maxRuns, int]]
  rowSegLen: array[rowSlots, int]
  rowBuiltFor: array[rowSlots, int64]
  probeIdx: array[rowSlots, array[3, int]]
  buildRunIdx: int
  hasPending: bool
  pendingVal: int
  pendingLen: int64

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(int(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendInt64(value: int64) =
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var revDigits: array[24, char]
  var digitCount = 0
  var rem = value
  while rem > 0'i64:
    let quot = rem div 10'i64
    revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeSingleInt(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  appendInt64(value)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc writePair(value: int; length: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  appendInt64(int64(value))
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt64(length)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc emitRun(value: int; length: int64) =
  if length <= 0'i64:
    return
  if hasPending and pendingVal == value:
    pendingLen += length
  else:
    if hasPending:
      writePair(pendingVal, pendingLen)
    hasPending = true
    pendingVal = value
    pendingLen = length

proc flushPending() =
  if hasPending:
    writePair(pendingVal, pendingLen)
    hasPending = false

proc ensureRow(targetRow: int64; width: int64; runCount: int): int =
  let slot = int(targetRow mod 3'i64)
  if rowBuiltFor[slot] == targetRow:
    return slot
  let rowStartPos = targetRow * width
  let rowEndPos = rowStartPos + width
  while buildRunIdx < runCount and runEnd[buildRunIdx] <= rowStartPos:
    inc buildRunIdx
  var segCount = 0
  var scanIdx = buildRunIdx
  while scanIdx < runCount and runStart[scanIdx] < rowEndPos:
    var segRight = runEnd[scanIdx] - rowStartPos
    if segRight > width:
      segRight = width
    rowSegRight[slot][segCount] = segRight
    rowSegVal[slot][segCount] = runVal[scanIdx]
    inc segCount
    inc scanIdx
  rowSegLen[slot] = segCount
  rowBuiltFor[slot] = targetRow
  return slot

proc processActiveRow(rowIdx: int64; totalRows: int64; width: int64; runCount: int) =
  var rowSlotsUsed: array[3, int]
  var rowSlotCount = 0
  let firstRow = if rowIdx > 0'i64: rowIdx - 1'i64 else: 0'i64
  let lastRow = if rowIdx + 1'i64 < totalRows: rowIdx + 1'i64 else: totalRows - 1'i64
  var curSlot = 0
  var neighborRow = firstRow
  while neighborRow <= lastRow:
    let slot = ensureRow(neighborRow, width, runCount)
    rowSlotsUsed[rowSlotCount] = slot
    if neighborRow == rowIdx:
      curSlot = slot
    probeIdx[slot][0] = 0
    probeIdx[slot][1] = 0
    probeIdx[slot][2] = 0
    inc rowSlotCount
    inc neighborRow

  var col = 0'i64
  while col < width:
    var step = width - col
    while rowSegRight[curSlot][probeIdx[curSlot][1]] <= col:
      inc probeIdx[curSlot][1]
    let centerVal = rowSegVal[curSlot][probeIdx[curSlot][1]]
    let centerJump = rowSegRight[curSlot][probeIdx[curSlot][1]] - col
    if centerJump < step:
      step = centerJump
    var maxDiff = 0
    for rPos in 0 ..< rowSlotCount:
      let slot = rowSlotsUsed[rPos]
      for offPos in 0 .. 2:
        if slot == curSlot and offPos == 1:
          continue
        let probeCol = col + int64(offPos - 1)
        if probeCol < 0'i64:
          let jump = -probeCol
          if jump < step:
            step = jump
        elif probeCol < width:
          var idx = probeIdx[slot][offPos]
          while rowSegRight[slot][idx] <= probeCol:
            inc idx
          probeIdx[slot][offPos] = idx
          let neighborVal = rowSegVal[slot][idx]
          let diff = if centerVal >= neighborVal: centerVal - neighborVal else: neighborVal - centerVal
          if diff > maxDiff:
            maxDiff = diff
          let jump = rowSegRight[slot][idx] - probeCol
          if jump < step:
            step = jump
    emitRun(maxDiff, step)
    col += step

proc solveImage(width: int64) =
  var runCount = 0
  var totalPixels = 0'i64
  while true:
    var pixelValRaw = 0'i64
    var runLenRaw = 0'i64
    discard readNextInt64(pixelValRaw)
    discard readNextInt64(runLenRaw)
    if pixelValRaw == 0'i64 and runLenRaw == 0'i64:
      break
    runStart[runCount] = totalPixels
    totalPixels += runLenRaw
    runEnd[runCount] = totalPixels
    runVal[runCount] = int(pixelValRaw)
    inc runCount
  runStart[runCount] = totalPixels

  let totalRows = totalPixels div width
  writeSingleInt(width)

  var activeCount = 0
  var lastAdded = -1'i64
  for boundaryIdx in 0 .. runCount:
    let baseRow = runStart[boundaryIdx] div width
    for delta in -1'i64 .. 1'i64:
      let candidate = baseRow + delta
      if candidate >= 0'i64 and candidate < totalRows and candidate > lastAdded:
        activeRows[activeCount] = candidate
        inc activeCount
        lastAdded = candidate

  for slot in 0 ..< rowSlots:
    rowBuiltFor[slot] = -1'i64
  buildRunIdx = 0
  hasPending = false
  pendingVal = 0
  pendingLen = 0'i64

  var nextRow = 0'i64
  for activeIdx in 0 ..< activeCount:
    let activeRow = activeRows[activeIdx]
    if activeRow > nextRow:
      emitRun(0, (activeRow - nextRow) * width)
    processActiveRow(activeRow, totalRows, width, runCount)
    nextRow = activeRow + 1'i64
  if nextRow < totalRows:
    emitRun(0, (totalRows - nextRow) * width)

  flushPending()
  writePair(0, 0'i64)

proc main() =
  while true:
    var width = 0'i64
    if not readNextInt64(width):
      break
    if width == 0'i64:
      break
    solveImage(width)
  writeSingleInt(0'i64)
  flushOutput()

main()

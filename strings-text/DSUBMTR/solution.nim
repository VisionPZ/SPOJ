{.push checks: off.}
{.passC: "-O3".}

const
  MaxDimension = 128
  MaxCells = MaxDimension * MaxDimension
  MaxStates = 2 * MaxCells + 16
  MaxEdges = 3 * MaxCells + 64
  TableSize = 131072
  TableMask = TableSize - 1
  InputBufferSize = 1 shl 18
  OutputBufferSize = 1 shl 18
  HashMultiplier = 0x9E3779B1'u32

var
  inputBuffer = newString(InputBufferSize)
  inputPos = 0
  inputLen = 0
  outputBuffer: array[OutputBufferSize, char]
  outputPos = 0
  digitBuffer: array[24, char]

  matrix: array[MaxDimension, array[MaxDimension, uint8]]
  cellOrder: array[MaxCells, int32]
  tempOrder: array[MaxCells, int32]
  sliceId: array[MaxCells, int32]
  groupStart: array[MaxCells, int32]
  groupEnd: array[MaxCells, int32]
  nextGroupStart: array[MaxCells, int32]
  nextGroupEnd: array[MaxCells, int32]
  bucketCount: array[26, int32]
  bucketOffset: array[26, int32]
  bucketStamp: array[26, int32]
  activeBucketStamp: int32 = 0

  stateLen: array[MaxStates, int32]
  stateLink: array[MaxStates, int32]
  stateHead: array[MaxStates, int32]
  edgeSymbol: array[MaxEdges, int32]
  edgeTarget: array[MaxEdges, int32]
  edgeNext: array[MaxEdges, int32]
  tableKey: array[TableSize, uint32]
  tableEdge: array[TableSize, int32]
  tableStamp: array[TableSize, int32]
  automatonStamp: int32 = 0

proc readNextByte(): int =
  if inputPos >= inputLen:
    inputLen = stdin.readBuffer(addr inputBuffer[0], inputBuffer.len)
    inputPos = 0
    if inputLen == 0:
      return -1
  result = ord(inputBuffer[inputPos])
  inc inputPos

proc readInt(value: var int32): bool =
  var ch = readNextByte()
  while ch != -1 and ch <= 32:
    ch = readNextByte()
  if ch == -1:
    return false
  var number: int32 = 0
  while ch >= ord('0') and ch <= ord('9'):
    number = number * 10 + int32(ch - ord('0'))
    ch = readNextByte()
  value = number
  result = true

proc readUpperChar(): uint8 =
  var ch = readNextByte()
  while ch != -1 and (ch < ord('A') or ch > ord('Z')):
    ch = readNextByte()
  if ch == -1:
    return 0'u8
  result = uint8(ch - ord('A'))

proc flushOutput() =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputPos)
    outputPos = 0

proc appendChar(ch: char) =
  outputBuffer[outputPos] = ch
  inc outputPos

proc appendUnsigned(value: int64) =
  var num = value
  var length = 0
  if num == 0:
    digitBuffer[0] = '0'
    length = 1
  else:
    while num > 0:
      digitBuffer[length] = char(ord('0') + int(num mod 10))
      num = num div 10
      inc length
  while length > 0:
    dec length
    appendChar(digitBuffer[length])

proc writeCaseLine(caseNumber: int32; answer: int64) =
  if outputPos + 64 > OutputBufferSize:
    flushOutput()
  appendChar('C')
  appendChar('a')
  appendChar('s')
  appendChar('e')
  appendChar(' ')
  appendChar('#')
  appendUnsigned(int64(caseNumber))
  appendChar(':')
  appendChar(' ')
  appendUnsigned(answer)
  appendChar('\n')

proc tableSlot(key: uint32): int32 {.inline.} =
  result = int32(((key * HashMultiplier) shr 15) and uint32(TableMask))

proc resetAutomatonStamp() =
  automatonStamp = 1
  for i in 0 ..< TableSize:
    tableStamp[i] = 0

proc resetBucketStamp() =
  activeBucketStamp = 1
  for i in 0 ..< 26:
    bucketStamp[i] = 0

proc findEdge(key: uint32; foundSlot: var int32): int32 {.inline.} =
  var slot = tableSlot(key)
  while tableStamp[slot] == automatonStamp:
    if tableKey[slot] == key:
      foundSlot = slot
      return tableEdge[slot]
    slot = (slot + 1) and TableMask
  foundSlot = slot
  result = 0

proc cloneTransitionState(
    source: int32;
    targetLen: int32;
    symbol: int32;
    firstState: int32;
    firstEdge: int32;
    stateCount: var int32;
    edgeCount: var int32
): int32 =
  let clone = stateCount
  inc stateCount
  stateLen[clone] = targetLen
  stateLink[clone] = stateLink[source]
  stateHead[clone] = 0
  var copyEdge = stateHead[source]
  while copyEdge != 0:
    let sym = edgeSymbol[copyEdge]
    let tgt = edgeTarget[copyEdge]
    let newEdge = edgeCount
    inc edgeCount
    edgeSymbol[newEdge] = sym
    edgeTarget[newEdge] = tgt
    edgeNext[newEdge] = stateHead[clone]
    stateHead[clone] = newEdge
    let cloneKey = (uint32(clone) shl 14) or uint32(sym)
    var cloneSlot = tableSlot(cloneKey)
    while tableStamp[cloneSlot] == automatonStamp:
      cloneSlot = (cloneSlot + 1) and TableMask
    tableStamp[cloneSlot] = automatonStamp
    tableKey[cloneSlot] = cloneKey
    tableEdge[cloneSlot] = newEdge
    copyEdge = edgeNext[copyEdge]
  edgeTarget[firstEdge] = clone
  var cursor = stateLink[firstState]
  while cursor >= 0:
    let redirectKey = (uint32(cursor) shl 14) or uint32(symbol)
    var redirectSlot: int32 = 0
    let redirectEdge = findEdge(redirectKey, redirectSlot)
    if redirectEdge == 0 or edgeTarget[redirectEdge] != source:
      break
    edgeTarget[redirectEdge] = clone
    cursor = stateLink[cursor]
  stateLink[source] = clone
  result = clone

proc countDistinctHeight(rowCount, cols: int32): int64 =
  if automatonStamp >= high(int32) - 4:
    resetAutomatonStamp()
  else:
    inc automatonStamp
  var stateCount: int32 = 1
  var edgeCount: int32 = 1
  stateLen[0] = 0
  stateLink[0] = -1
  stateHead[0] = 0
  var distinctCount: int64 = 0
  var rowBase: int32 = 0
  for r in 0 ..< rowCount:
    var lastState: int32 = 0
    for c in 0 ..< cols:
      let sym = sliceId[rowBase + c]
      let key = (uint32(lastState) shl 14) or uint32(sym)
      var slot: int32 = 0
      let existing = findEdge(key, slot)
      if existing != 0:
        let nextState = edgeTarget[existing]
        if stateLen[lastState] + 1 == stateLen[nextState]:
          lastState = nextState
        else:
          lastState = cloneTransitionState(
            nextState,
            stateLen[lastState] + 1,
            sym,
            lastState,
            existing,
            stateCount,
            edgeCount
          )
      else:
        let current = stateCount
        inc stateCount
        stateLen[current] = stateLen[lastState] + 1
        stateHead[current] = 0
        stateLink[current] = 0
        edgeSymbol[edgeCount] = sym
        edgeTarget[edgeCount] = current
        edgeNext[edgeCount] = stateHead[lastState]
        stateHead[lastState] = edgeCount
        tableStamp[slot] = automatonStamp
        tableKey[slot] = key
        tableEdge[slot] = edgeCount
        inc edgeCount
        var cursor = stateLink[lastState]
        while cursor >= 0:
          let prevKey = (uint32(cursor) shl 14) or uint32(sym)
          var prevSlot: int32 = 0
          let prevEdge = findEdge(prevKey, prevSlot)
          if prevEdge != 0:
            let nextState = edgeTarget[prevEdge]
            if stateLen[cursor] + 1 == stateLen[nextState]:
              stateLink[current] = nextState
            else:
              stateLink[current] = cloneTransitionState(
                nextState,
                stateLen[cursor] + 1,
                sym,
                cursor,
                prevEdge,
                stateCount,
                edgeCount
              )
            break
          else:
            edgeSymbol[edgeCount] = sym
            edgeTarget[edgeCount] = current
            edgeNext[edgeCount] = stateHead[cursor]
            stateHead[cursor] = edgeCount
            tableStamp[prevSlot] = automatonStamp
            tableKey[prevSlot] = prevKey
            tableEdge[prevSlot] = edgeCount
            inc edgeCount
            cursor = stateLink[cursor]
        distinctCount += int64(stateLen[current] - stateLen[stateLink[current]])
        lastState = current
    rowBase += cols
  result = distinctCount

proc solveMatrix(rows, cols: int32): int64 =
  let allSubarrays = (int64(cols) * int64(cols + 1)) shr 1
  let initialCells = rows * cols
  for i in 0 ..< initialCells:
    cellOrder[i] = int32(i)
    sliceId[i] = 0
  groupStart[0] = 0
  groupEnd[0] = initialCells
  var groupCount: int32 = 1
  var totalDistinct: int64 = 0
  for height in 1 .. rows:
    let rowCount = rows - height + 1
    var nextGroupCount: int32 = 0
    var writeBase: int32 = 0
    var multiGroupCount: int32 = 0
    for groupIdx in 0 ..< groupCount:
      let left = groupStart[groupIdx]
      let right = groupEnd[groupIdx]
      if right - left == 1:
        let cell = cellOrder[left]
        if cell div cols < rowCount:
          tempOrder[writeBase] = cell
          sliceId[cell] = writeBase
          nextGroupStart[nextGroupCount] = writeBase
          nextGroupEnd[nextGroupCount] = writeBase + 1
          inc nextGroupCount
          inc writeBase
        continue
      if activeBucketStamp >= high(int32) - 4:
        resetBucketStamp()
      else:
        inc activeBucketStamp
      var lettersUsed: int32 = 0
      var keptCount: int32 = 0
      for pos in left ..< right:
        let cell = cellOrder[pos]
        let rr = cell div cols
        if rr < rowCount:
          let cc = cell - rr * cols
          let letter = int32(matrix[rr + height - 1][cc])
          if bucketStamp[letter] != activeBucketStamp:
            bucketStamp[letter] = activeBucketStamp
            bucketCount[letter] = 1
            inc lettersUsed
          else:
            inc bucketCount[letter]
          inc keptCount
      if keptCount == 0:
        continue
      if lettersUsed == 1:
        var writePos = writeBase
        for pos in left ..< right:
          let cell = cellOrder[pos]
          if cell div cols < rowCount:
            tempOrder[writePos] = cell
            sliceId[cell] = writeBase
            inc writePos
        nextGroupStart[nextGroupCount] = writeBase
        nextGroupEnd[nextGroupCount] = writePos
        inc nextGroupCount
        if keptCount >= 2:
          inc multiGroupCount
        writeBase = writePos
      else:
        var writePos = writeBase
        for letter in 0 ..< 26:
          if bucketStamp[letter] == activeBucketStamp:
            bucketOffset[letter] = writePos
            writePos += bucketCount[letter]
        for pos in left ..< right:
          let cell = cellOrder[pos]
          let rr = cell div cols
          if rr < rowCount:
            let cc = cell - rr * cols
            let letter = int32(matrix[rr + height - 1][cc])
            tempOrder[bucketOffset[letter]] = cell
            inc bucketOffset[letter]
        writePos = writeBase
        for letter in 0 ..< 26:
          if bucketStamp[letter] == activeBucketStamp:
            let size = bucketCount[letter]
            let subLeft = writePos
            let subRight = writePos + size
            for pos in subLeft ..< subRight:
              let cell = tempOrder[pos]
              sliceId[cell] = subLeft
            nextGroupStart[nextGroupCount] = subLeft
            nextGroupEnd[nextGroupCount] = subRight
            inc nextGroupCount
            if size >= 2:
              inc multiGroupCount
            writePos = subRight
        writeBase = writePos
    groupCount = nextGroupCount
    for pos in 0 ..< writeBase:
      cellOrder[pos] = tempOrder[pos]
    for groupIdx in 0 ..< groupCount:
      groupStart[groupIdx] = nextGroupStart[groupIdx]
      groupEnd[groupIdx] = nextGroupEnd[groupIdx]
    if multiGroupCount == 0:
      let remaining = int64(rowCount)
      totalDistinct += allSubarrays * ((remaining * (remaining + 1)) shr 1)
      break
    elif groupCount == 1:
      totalDistinct += int64(cols)
    else:
      totalDistinct += countDistinctHeight(rowCount, cols)
  result = totalDistinct

proc main() =
  var testCount: int32 = 0
  if not readInt(testCount):
    return
  for caseIndex in 1 .. testCount:
    var rawRows: int32 = 0
    var rawCols: int32 = 0
    if not readInt(rawRows) or not readInt(rawCols):
      break
    if rawRows <= rawCols:
      for r in 0 ..< rawRows:
        for c in 0 ..< rawCols:
          matrix[r][c] = readUpperChar()
      writeCaseLine(int32(caseIndex), solveMatrix(rawRows, rawCols))
    else:
      for r in 0 ..< rawRows:
        for c in 0 ..< rawCols:
          matrix[c][r] = readUpperChar()
      writeCaseLine(int32(caseIndex), solveMatrix(rawCols, rawRows))
  flushOutput()

main()

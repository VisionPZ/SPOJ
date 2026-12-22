{.push checks: off.}
{.passC: "-O3".}

const
  Modulus = 10007
  ChunkSize = 1 shl 18

proc readAllInput(): string =
  result = ""
  var chunk = newString(ChunkSize)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], ChunkSize)
    if bytesRead <= 0:
      break
    if bytesRead == ChunkSize:
      result.add(chunk)
    else:
      result.add(chunk[0 ..< bytesRead])

proc writeBufferedOutput(text: string) =
  var buffer = newString(ChunkSize)
  var bufferedLen = 0
  var cursor = 0
  while cursor < text.len:
    let remaining = text.len - cursor
    let space = ChunkSize - bufferedLen
    let copyLen = if remaining < space: remaining else: space
    for offset in 0 ..< copyLen:
      buffer[bufferedLen + offset] = text[cursor + offset]
    bufferedLen += copyLen
    cursor += copyLen
    if bufferedLen == ChunkSize:
      discard stdout.writeBuffer(addr buffer[0], bufferedLen)
      bufferedLen = 0
  if bufferedLen > 0:
    discard stdout.writeBuffer(addr buffer[0], bufferedLen)

proc solveProblem() =
  let rawInput = readAllInput()
  let inputLen = rawInput.len
  var cursor = 0
  while cursor < inputLen and rawInput[cursor] <= ' ':
    inc(cursor)
  if cursor >= inputLen:
    return

  var gridSize = 0
  while cursor < inputLen and rawInput[cursor] >= '0' and rawInput[cursor] <= '9':
    gridSize = gridSize * 10 + (ord(rawInput[cursor]) - ord('0'))
    inc(cursor)

  let totalCells = gridSize * gridSize
  var grid = newSeq[uint8](totalCells)
  var cellIndex = 0
  while cellIndex < totalCells and cursor < inputLen:
    let symbol = rawInput[cursor]
    inc(cursor)
    if symbol == 'C':
      grid[cellIndex] = 1'u8
      inc(cellIndex)
    elif symbol == 'B':
      grid[cellIndex] = 0'u8
      inc(cellIndex)

  var heights = newSeq[int32](gridSize)
  var stackCols = newSeq[int32](gridSize)
  var endCounts = newSeq[int32](gridSize)
  var prefixTL = newSeq[int16](totalCells)
  var prefixTR = newSeq[int16](totalCells)
  var endsBottom = newSeq[int32](gridSize)
  var endsRight = newSeq[int32](gridSize)
  var startsTop = newSeq[int32](gridSize)
  var startsLeft = newSeq[int32](gridSize)

  for row in 0 ..< gridSize:
    let rowBase = row * gridSize
    let prevRowBase = (row - 1) * gridSize
    for col in 0 ..< gridSize:
      if grid[rowBase + col] == 1'u8:
        heights[col] += 1
      else:
        heights[col] = 0

    var stackSize = 0
    var lastZero = -1'i32
    var rowPrefix = 0'i32
    for col in 0 ..< gridSize:
      let curHeight = heights[col]
      var validCount = 0'i32
      if curHeight == 0:
        stackSize = 0
        endCounts[col] = 0
        lastZero = col.int32
      else:
        while stackSize > 0 and heights[stackCols[stackSize - 1]] >= curHeight:
          dec(stackSize)
        var totalRects = 0'i32
        if stackSize == 0:
          totalRects = curHeight * (col.int32 - lastZero)
        else:
          let prevCol = stackCols[stackSize - 1]
          totalRects = endCounts[prevCol] + curHeight * (col.int32 - prevCol)
        stackCols[stackSize] = col.int32
        inc(stackSize)
        endCounts[col] = totalRects
        validCount = (totalRects - 1) mod Modulus

      rowPrefix += validCount
      if rowPrefix >= Modulus:
        rowPrefix -= Modulus
      var rightSum = endsRight[col] + validCount
      if rightSum >= Modulus:
        rightSum -= Modulus
      endsRight[col] = rightSum
      var abovePrefix = if row > 0: prefixTL[prevRowBase + col].int32 else: 0'i32
      abovePrefix += rowPrefix
      if abovePrefix >= Modulus:
        abovePrefix -= Modulus
      prefixTL[rowBase + col] = abovePrefix.int16

    endsBottom[row] = rowPrefix

    stackSize = 0
    lastZero = gridSize.int32
    var rowSuffix = 0'i32
    var col = gridSize - 1
    while col >= 0:
      let curHeight = heights[col]
      var validCount = 0'i32
      if curHeight == 0:
        stackSize = 0
        endCounts[col] = 0
        lastZero = col.int32
      else:
        while stackSize > 0 and heights[stackCols[stackSize - 1]] >= curHeight:
          dec(stackSize)
        var totalRects = 0'i32
        if stackSize == 0:
          totalRects = curHeight * (lastZero - col.int32)
        else:
          let prevCol = stackCols[stackSize - 1]
          totalRects = endCounts[prevCol] + curHeight * (prevCol - col.int32)
        stackCols[stackSize] = col.int32
        inc(stackSize)
        endCounts[col] = totalRects
        validCount = (totalRects - 1) mod Modulus

      rowSuffix += validCount
      if rowSuffix >= Modulus:
        rowSuffix -= Modulus
      var aboveSuffix = if row > 0: prefixTR[prevRowBase + col].int32 else: 0'i32
      aboveSuffix += rowSuffix
      if aboveSuffix >= Modulus:
        aboveSuffix -= Modulus
      prefixTR[rowBase + col] = aboveSuffix.int16
      dec(col)

  for col in 0 ..< gridSize:
    heights[col] = 0

  var diagTLBR = 0'i64
  var diagTRBL = 0'i64

  var row = gridSize - 1
  while row >= 0:
    let rowBase = row * gridSize
    let prevRowBase = (row - 1) * gridSize
    for col in 0 ..< gridSize:
      if grid[rowBase + col] == 1'u8:
        heights[col] += 1
      else:
        heights[col] = 0

    var stackSize = 0
    var lastZero = -1'i32
    for col in 0 ..< gridSize:
      let curHeight = heights[col]
      if curHeight == 0:
        stackSize = 0
        endCounts[col] = 0
        lastZero = col.int32
      else:
        while stackSize > 0 and heights[stackCols[stackSize - 1]] >= curHeight:
          dec(stackSize)
        var totalRects = 0'i32
        if stackSize == 0:
          totalRects = curHeight * (col.int32 - lastZero)
        else:
          let prevCol = stackCols[stackSize - 1]
          totalRects = endCounts[prevCol] + curHeight * (col.int32 - prevCol)
        stackCols[stackSize] = col.int32
        inc(stackSize)
        endCounts[col] = totalRects
        if row > 0 and col + 1 < gridSize:
          let validCount = (totalRects - 1) mod Modulus
          diagTRBL += validCount.int64 * prefixTR[prevRowBase + col + 1].int64

    stackSize = 0
    lastZero = gridSize.int32
    var rowTopTotal = 0'i32
    var col = gridSize - 1
    while col >= 0:
      let curHeight = heights[col]
      var validCount = 0'i32
      if curHeight == 0:
        stackSize = 0
        endCounts[col] = 0
        lastZero = col.int32
      else:
        while stackSize > 0 and heights[stackCols[stackSize - 1]] >= curHeight:
          dec(stackSize)
        var totalRects = 0'i32
        if stackSize == 0:
          totalRects = curHeight * (lastZero - col.int32)
        else:
          let prevCol = stackCols[stackSize - 1]
          totalRects = endCounts[prevCol] + curHeight * (prevCol - col.int32)
        stackCols[stackSize] = col.int32
        inc(stackSize)
        endCounts[col] = totalRects
        validCount = (totalRects - 1) mod Modulus
        if row > 0 and col > 0:
          diagTLBR += validCount.int64 * prefixTL[prevRowBase + col - 1].int64

      rowTopTotal += validCount
      if rowTopTotal >= Modulus:
        rowTopTotal -= Modulus
      var leftSum = startsLeft[col] + validCount
      if leftSum >= Modulus:
        leftSum -= Modulus
      startsLeft[col] = leftSum
      dec(col)

    startsTop[row] = rowTopTotal
    diagTLBR = diagTLBR mod Modulus
    diagTRBL = diagTRBL mod Modulus
    dec(row)

  var vertPairs = 0'i64
  var belowTotal = 0'i64
  var splitRow = gridSize - 2
  while splitRow >= 0:
    belowTotal += startsTop[splitRow + 1].int64
    if belowTotal >= Modulus:
      belowTotal -= Modulus
    vertPairs += endsBottom[splitRow].int64 * belowTotal
    dec(splitRow)
  vertPairs = vertPairs mod Modulus

  var horizPairs = 0'i64
  var rightTotal = 0'i64
  var splitCol = gridSize - 2
  while splitCol >= 0:
    rightTotal += startsLeft[splitCol + 1].int64
    if rightTotal >= Modulus:
      rightTotal -= Modulus
    horizPairs += endsRight[splitCol].int64 * rightTotal
    dec(splitCol)
  horizPairs = horizPairs mod Modulus

  var finalAnswer = (vertPairs + horizPairs - diagTLBR - diagTRBL) mod Modulus
  if finalAnswer < 0:
    finalAnswer += Modulus

  writeBufferedOutput($finalAnswer & "\n")

solveProblem()

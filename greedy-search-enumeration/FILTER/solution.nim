{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maxStateCount = 1 shl 16

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextImageRow(data: string, pos: var int, widthValue: int): int =
  while pos < data.len and (data[pos] == '\n' or data[pos] == '\r' or data[pos] == ' ' or data[pos] == '\t'):
    pos += 1
  var rowMask = 0
  for columnIndex in 0 .. widthValue - 1:
    if pos < data.len and data[pos] == '#':
      rowMask = rowMask or (1 shl columnIndex)
    pos += 1
  return rowMask

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var popcountValues = newSeq[int](256)
for valueIndex in 0 .. 255:
  var remaining = valueIndex
  var countBits = 0
  while remaining > 0:
    countBits += remaining and 1
    remaining = remaining div 2
  popcountValues[valueIndex] = countBits

type TripleTable = object
  starts: seq[int]
  bases: ptr UncheckedArray[uint16]
  followers: ptr UncheckedArray[uint8]
  pairMasks: seq[uint32]
  atLeastOne: seq[uint8]
  atLeastTwo: seq[uint8]
  atLeastThree: seq[uint8]
  firstStarts: seq[int]
  firstStates: seq[uint16]

var tableCache = newSeq[TripleTable](9)
var tableReady = newSeq[bool](9)

proc buildTable(widthValue: int): TripleTable =
  let rowValues = 1 shl widthValue
  var windowCounts = newSeq[uint8](rowValues * widthValue)
  var atLeastOne = newSeq[uint8](rowValues)
  var atLeastTwo = newSeq[uint8](rowValues)
  var atLeastThree = newSeq[uint8](rowValues)
  for rowValue in 0 .. rowValues - 1:
    var oneMask = 0
    var twoMask = 0
    var threeMask = 0
    for columnIndex in 0 .. widthValue - 1:
      let leftColumn = if columnIndex > 0: columnIndex - 1 else: 0
      let rightColumn = if columnIndex + 1 < widthValue: columnIndex + 1 else: widthValue - 1
      let totalCount = ((rowValue shr leftColumn) and 1) + ((rowValue shr columnIndex) and 1) + ((rowValue shr rightColumn) and 1)
      windowCounts[rowValue * widthValue + columnIndex] = uint8(totalCount)
      if totalCount >= 1:
        oneMask = oneMask or (1 shl columnIndex)
      if totalCount >= 2:
        twoMask = twoMask or (1 shl columnIndex)
      if totalCount >= 3:
        threeMask = threeMask or (1 shl columnIndex)
    atLeastOne[rowValue] = uint8(oneMask)
    atLeastTwo[rowValue] = uint8(twoMask)
    atLeastThree[rowValue] = uint8(threeMask)
  var pairMasks = newSeq[uint32](rowValues * rowValues)
  for upperRow in 0 .. rowValues - 1:
    for middleRow in 0 .. rowValues - 1:
      var fiveMask = 0
      var fourMask = 0
      var threeMask = 0
      var twoMask = 0
      for columnIndex in 0 .. widthValue - 1:
        let totalCount = int(windowCounts[upperRow * widthValue + columnIndex]) + int(windowCounts[middleRow * widthValue + columnIndex])
        if totalCount >= 5:
          fiveMask = fiveMask or (1 shl columnIndex)
        elif totalCount == 4:
          fourMask = fourMask or (1 shl columnIndex)
        elif totalCount == 3:
          threeMask = threeMask or (1 shl columnIndex)
        elif totalCount == 2:
          twoMask = twoMask or (1 shl columnIndex)
      pairMasks[upperRow * rowValues + middleRow] = uint32(fiveMask) or (uint32(fourMask) shl 8) or (uint32(threeMask) shl 16) or (uint32(twoMask) shl 24)
  var counts = newSeq[int](rowValues)
  for baseIndex in 0 .. rowValues * rowValues - 1:
    let packed = pairMasks[baseIndex]
    let fiveMask = packed and 0xFF
    let fourMask = (packed shr 8) and 0xFF
    let threeMask = (packed shr 16) and 0xFF
    let twoMask = (packed shr 24) and 0xFF
    for lowerRow in 0 .. rowValues - 1:
      let filteredRow = int(fiveMask or (fourMask and uint32(atLeastOne[lowerRow])) or (threeMask and uint32(atLeastTwo[lowerRow])) or (twoMask and uint32(atLeastThree[lowerRow])))
      counts[filteredRow] += 1
  var starts = newSeq[int](rowValues + 1)
  for valueIndex in 0 .. rowValues - 1:
    starts[valueIndex + 1] = starts[valueIndex] + counts[valueIndex]
  var cursors = newSeq[int](rowValues)
  for valueIndex in 0 .. rowValues - 1:
    cursors[valueIndex] = starts[valueIndex]
  var bases = cast[ptr UncheckedArray[uint16]](alloc(starts[rowValues] * 2))
  var followers = cast[ptr UncheckedArray[uint8]](alloc(starts[rowValues]))
  for baseIndex in 0 .. rowValues * rowValues - 1:
    let packed = pairMasks[baseIndex]
    let fiveMask = packed and 0xFF
    let fourMask = (packed shr 8) and 0xFF
    let threeMask = (packed shr 16) and 0xFF
    let twoMask = (packed shr 24) and 0xFF
    let baseValue = uint16(baseIndex)
    for lowerRow in 0 .. rowValues - 1:
      let filteredRow = int(fiveMask or (fourMask and uint32(atLeastOne[lowerRow])) or (threeMask and uint32(atLeastTwo[lowerRow])) or (twoMask and uint32(atLeastThree[lowerRow])))
      let writeAt = cursors[filteredRow]
      bases[writeAt] = baseValue
      followers[writeAt] = uint8(lowerRow)
      cursors[filteredRow] += 1
  var firstCounts = newSeq[int](rowValues)
  for upperRow in 0 .. rowValues - 1:
    let packed = pairMasks[upperRow * rowValues + upperRow]
    let fiveMask = packed and 0xFF
    let fourMask = (packed shr 8) and 0xFF
    let threeMask = (packed shr 16) and 0xFF
    let twoMask = (packed shr 24) and 0xFF
    for lowerRow in 0 .. rowValues - 1:
      let filteredRow = int(fiveMask or (fourMask and uint32(atLeastOne[lowerRow])) or (threeMask and uint32(atLeastTwo[lowerRow])) or (twoMask and uint32(atLeastThree[lowerRow])))
      firstCounts[filteredRow] += 1
  var firstStarts = newSeq[int](rowValues + 1)
  for valueIndex in 0 .. rowValues - 1:
    firstStarts[valueIndex + 1] = firstStarts[valueIndex] + firstCounts[valueIndex]
  var firstCursors = newSeq[int](rowValues)
  for valueIndex in 0 .. rowValues - 1:
    firstCursors[valueIndex] = firstStarts[valueIndex]
  var firstStates = newSeq[uint16](rowValues * rowValues)
  for upperRow in 0 .. rowValues - 1:
    let packed = pairMasks[upperRow * rowValues + upperRow]
    let fiveMask = packed and 0xFF
    let fourMask = (packed shr 8) and 0xFF
    let threeMask = (packed shr 16) and 0xFF
    let twoMask = (packed shr 24) and 0xFF
    let stateBase = upperRow shl widthValue
    for lowerRow in 0 .. rowValues - 1:
      let filteredRow = int(fiveMask or (fourMask and uint32(atLeastOne[lowerRow])) or (threeMask and uint32(atLeastTwo[lowerRow])) or (twoMask and uint32(atLeastThree[lowerRow])))
      let writeAt = firstCursors[filteredRow]
      firstStates[writeAt] = uint16(stateBase + lowerRow)
      firstCursors[filteredRow] += 1
  return TripleTable(starts: starts, bases: bases, followers: followers, pairMasks: pairMasks, atLeastOne: atLeastOne, atLeastTwo: atLeastTwo, atLeastThree: atLeastThree, firstStarts: firstStarts, firstStates: firstStates)

proc filteredFor(packed: uint32, lowerRow: int, atLeastOne, atLeastTwo, atLeastThree: seq[uint8]): int {.inline.} =
  let oneMask = uint32(atLeastOne[lowerRow])
  let twoMask = uint32(atLeastTwo[lowerRow])
  let threeMask = uint32(atLeastThree[lowerRow])
  return int((packed and 0xFF) or (((packed shr 8) and 0xFF) and oneMask) or (((packed shr 16) and 0xFF) and twoMask) or (((packed shr 24) and 0xFF) and threeMask))

var stateMinimumStore = newSeq[int](maxStateCount)
var stateMaximumStore = newSeq[int](maxStateCount)
var nextMinimumStore = newSeq[int](maxStateCount)
var nextMaximumStore = newSeq[int](maxStateCount)

proc solveImage(widthValue: int, heightValue: int, filteredRows: seq[int]): string =
  let rowValues = 1 shl widthValue
  let rowValueMask = rowValues - 1
  let stateCount = rowValues * rowValues
  var stateMinimum = cast[ptr UncheckedArray[int]](addr stateMinimumStore[0])
  var stateMaximum = cast[ptr UncheckedArray[int]](addr stateMaximumStore[0])
  var nextMinimum = cast[ptr UncheckedArray[int]](addr nextMinimumStore[0])
  var nextMaximum = cast[ptr UncheckedArray[int]](addr nextMaximumStore[0])
  if not tableReady[widthValue]:
    tableCache[widthValue] = buildTable(widthValue)
    tableReady[widthValue] = true
  let starts = tableCache[widthValue].starts
  let bases = tableCache[widthValue].bases
  let followers = tableCache[widthValue].followers
  let pairMasks = tableCache[widthValue].pairMasks
  let atLeastOne = tableCache[widthValue].atLeastOne
  let atLeastTwo = tableCache[widthValue].atLeastTwo
  let atLeastThree = tableCache[widthValue].atLeastThree
  let firstStarts = tableCache[widthValue].firstStarts
  let firstStates = tableCache[widthValue].firstStates
  if heightValue == 1:
    var bestMinimum = 1000
    var bestMaximum = -1
    for rowValue in 0 .. rowValues - 1:
      if filteredFor(pairMasks[rowValue * rowValues + rowValue], rowValue, atLeastOne, atLeastTwo, atLeastThree) != filteredRows[0]:
        continue
      let blackCount = int(popcountValues[rowValue])
      if blackCount < bestMinimum:
        bestMinimum = blackCount
      if blackCount > bestMaximum:
        bestMaximum = blackCount
    if bestMaximum < 0:
      return "Impossible"
    return $(bestMaximum - bestMinimum)
  for stateIndex in 0 .. stateCount - 1:
    stateMinimum[stateIndex] = -1
    stateMaximum[stateIndex] = -1
  for firstIndex in firstStarts[filteredRows[0]] .. firstStarts[filteredRows[0] + 1] - 1:
    let stateIndex = int(firstStates[firstIndex])
    let upperRow = stateIndex shr widthValue
    let lowerRow = stateIndex and rowValueMask
    let blackCount = popcountValues[upperRow] + popcountValues[lowerRow]
    stateMinimum[stateIndex] = blackCount
    stateMaximum[stateIndex] = blackCount
  var anyReachable = false
  for stateIndex in 0 .. stateCount - 1:
    if stateMinimum[stateIndex] >= 0:
      anyReachable = true
      break
  if not anyReachable:
    return "Impossible"
  for rowIndex in 1 .. heightValue - 2:
    for stateIndex in 0 .. stateCount - 1:
      nextMinimum[stateIndex] = -1
      nextMaximum[stateIndex] = -1
    let targetRow = filteredRows[rowIndex]
    for entryIndex in starts[targetRow] .. starts[targetRow + 1] - 1:
      let baseIndex = int(bases[entryIndex])
      if stateMinimum[baseIndex] < 0:
        continue
      let lowerRow = int(followers[entryIndex])
      let stateIndex = ((baseIndex and rowValueMask) shl widthValue) + lowerRow
      let addedCost = popcountValues[lowerRow]
      let candidateMinimum = stateMinimum[baseIndex] + addedCost
      let candidateMaximum = stateMaximum[baseIndex] + addedCost
      if candidateMinimum < nextMinimum[stateIndex] or nextMinimum[stateIndex] < 0:
        nextMinimum[stateIndex] = candidateMinimum
      if candidateMaximum > nextMaximum[stateIndex]:
        nextMaximum[stateIndex] = candidateMaximum
    swap(stateMinimum, nextMinimum)
    swap(stateMaximum, nextMaximum)
    anyReachable = false
    for stateIndex in 0 .. stateCount - 1:
      if stateMinimum[stateIndex] >= 0:
        anyReachable = true
        break
    if not anyReachable:
      return "Impossible"
  var bestMinimum = 1000
  var bestMaximum = -1
  let targetRow = filteredRows[heightValue - 1]
  for stateIndex in 0 .. stateCount - 1:
    if stateMinimum[stateIndex] < 0:
      continue
    let middleRow = stateIndex and rowValueMask
    if filteredFor(pairMasks[stateIndex], middleRow, atLeastOne, atLeastTwo, atLeastThree) != targetRow:
      continue
    if stateMinimum[stateIndex] < bestMinimum:
      bestMinimum = int(stateMinimum[stateIndex])
    if stateMaximum[stateIndex] > bestMaximum:
      bestMaximum = int(stateMaximum[stateIndex])
  if bestMaximum < 0:
    return "Impossible"
  return $(bestMaximum - bestMinimum)

var caseNumber = 1
while true:
  let inputWidth = nextInt(inputData, scanPos)
  let inputHeight = nextInt(inputData, scanPos)
  if inputWidth == 0 and inputHeight == 0:
    break
  var filteredRows = newSeq[int](inputHeight)
  for rowIndex in 0 .. inputHeight - 1:
    filteredRows[rowIndex] = nextImageRow(inputData, scanPos, inputWidth)
  var widthValue = inputWidth
  var heightValue = inputHeight
  if inputWidth > inputHeight:
    var transposed = newSeq[int](inputWidth)
    for columnIndex in 0 .. inputWidth - 1:
      var rowMask = 0
      for rowIndex in 0 .. inputHeight - 1:
        if ((filteredRows[rowIndex] shr columnIndex) and 1) == 1:
          rowMask = rowMask or (1 shl rowIndex)
      transposed[columnIndex] = rowMask
    filteredRows = transposed
    widthValue = inputHeight
    heightValue = inputWidth
  appendOutput("Case " & $caseNumber & ": " & solveImage(widthValue, heightValue, filteredRows))
  outputBuffer.add '\n'
  caseNumber += 1

stdout.write outputBuffer
outputBuffer.setLen 0
